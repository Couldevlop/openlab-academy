"""Reprise des documents d'un parcours que l'on met à jour en place.

Un parcours qui a des inscrits n'est plus détruit puis recréé : ses chapitres, ses séances, ses quiz et
ses devoirs sont retrouvés et réécrits, et gardent leur identifiant. C'est ce qui garde attachés à
eux la progression d'un apprenant (`LMS Course Progress`), ses réponses de quiz (`LMS Quiz Result`
cite chaque question) et ses copies (`LMS Assignment Submission`).

L'appariement :

- un chapitre, par son titre, sinon par son rang parmi ceux qui restent ; un chapitre renommé garde
  donc son identifiant tant que l'ordre ne change pas ;
- une séance, par son numéro (`« 04 · … »`), qui survit à une relecture du titre ;
- l'énoncé d'un projet, par le chapitre qui le porte : plusieurs projets peuvent avoir le même titre ;
- un quiz, par la séance qui le porte ; un devoir, par sa séance et sa nature (livrable, mise en
  situation, projet).

Ce que le fichier ne demande plus est retiré, sauf s'il porte le travail d'un apprenant : il reste
alors rangé dans le parcours, et la publication le dit.
"""
import re

import frappe

from openlab_academy.infrastructure import depot_copies_frappe

LECON = "Course Lesson"
CHAPITRE = "Course Chapter"
QUIZ = "LMS Quiz"
DEVOIR = "LMS Assignment"
QUESTION = "LMS Question"

_NUMERO = re.compile(r"^(\S+) · ")
LIVRABLE = "Livrable "
CAS = "Mise en situation "
PROJET = "projet"


def nature(titre_devoir: str) -> str:
    if titre_devoir.startswith(LIVRABLE):
        return LIVRABLE
    if titre_devoir.startswith(CAS):
        return CAS
    return PROJET


class Reprise:
    """Les documents d'un parcours, relevés avant sa mise à jour, et distribués une seule fois chacun."""

    def __init__(self, cours_id: str):
        self.cours_id = cours_id
        cours = frappe.get_doc("LMS Course", cours_id)
        rangs = [r.chapter for r in cours.get("chapters", [])]
        tous = frappe.get_all(CHAPITRE, {"course": cours_id}, ["name", "title"])
        tous.sort(key=lambda c: rangs.index(c.name) if c.name in rangs else len(rangs))
        self._chapitres = tous
        self._chapitres_pris: set[str] = set()
        self._lecons = frappe.get_all(LECON, {"course": cours_id}, ["name", "title", "chapter"])
        self._lecons_prises: set[str] = set()
        self._exercices_pris: set[str] = set()
        self._ordre_chapitre = {c.name: [r.lesson for r in frappe.get_all(
            "Lesson Reference", {"parent": c.name}, ["lesson"], order_by="idx")] for c in tous}
        # relevés avant toute écriture : réécrire la séance reconstruit la liste de ses évaluations
        self._devoirs = {l.name: _devoirs_cites(l.name) for l in self._lecons}

    # --- distribution -----------------------------------------------------------------------------
    def chapitre(self, titre: str) -> str | None:
        libres = [c for c in self._chapitres if c.name not in self._chapitres_pris]
        trouve = next((c for c in libres if c.title == titre), None) or (libres[0] if libres else None)
        if trouve:
            self._chapitres_pris.add(trouve.name)
            return trouve.name
        return None

    def lecon_module(self, num: str) -> str | None:
        for l in self._lecons:
            m = _NUMERO.match(l.title or "")
            if l.name not in self._lecons_prises and m and m.group(1) == num:
                self._lecons_prises.add(l.name)
                return l.name
        return None

    def lecon_projet(self, chapitre: str | None) -> str | None:
        """L'énoncé déjà rangé dans ce chapitre, s'il n'est pas une séance numérotée."""
        if not chapitre:
            return None
        for nom in self._ordre_chapitre.get(chapitre, []):
            titre = next((l.title for l in self._lecons if l.name == nom), "")
            if nom not in self._lecons_prises and not _NUMERO.match(titre or ""):
                self._lecons_prises.add(nom)
                return nom
        return None

    def devoir(self, lecon: str | None, nature_voulue: str) -> str | None:
        if not lecon:
            return None
        for d in self._devoirs_de(lecon):
            if d.name not in self._exercices_pris and nature(d.title) == nature_voulue:
                self._exercices_pris.add(d.name)
                return d.name
        return None

    def quiz(self, lecon: str | None) -> str | None:
        if not lecon:
            return None
        for q in frappe.get_all(QUIZ, {"lesson": lecon}, pluck="name", order_by="creation"):
            if q not in self._exercices_pris:
                self._exercices_pris.add(q)
                return q
        return None

    def _devoirs_de(self, lecon: str) -> list:
        return self._devoirs.get(lecon) or _devoirs_cites(lecon)

    # --- ce qui reste ------------------------------------------------------------------------------
    def ranger_le_reste(self, chapitres_publies: list[str], journal) -> list[str]:
        """Retire ce que le fichier ne demande plus, garde ce qui porte un travail. Rend la liste
        complète des chapitres du parcours, dans l'ordre."""
        gardees: dict[str, list[str]] = {}
        for l in self._lecons:
            if l.name in self._lecons_prises:
                continue
            if self._lecon_travaillee(l.name):
                chapitre = l.chapter if l.chapter in chapitres_publies or l.chapter in self._chapitres_libres() \
                    else chapitres_publies[-1]
                gardees.setdefault(chapitre, []).append(l.name)
                journal(f"Séance « {l.title} » retirée du fichier mais gardée : un apprenant y a travaillé")
            else:
                self._supprimer_lecon(l.name)
        self._supprimer_exercices_orphelins()
        ordre = list(chapitres_publies)
        for c in self._chapitres_libres():
            if c in gardees:
                ordre.append(c)
            else:
                frappe.delete_doc(CHAPITRE, c, force=True, ignore_permissions=True, delete_permanently=True)
        for chapitre, lecons in gardees.items():
            doc = frappe.get_doc(CHAPITRE, chapitre)
            deja = [r.lesson for r in doc.lessons] if chapitre in chapitres_publies else []
            doc.set("lessons", [{"lesson": n} for n in deja + lecons])
            doc.save(ignore_permissions=True)
            for lecon in lecons:
                frappe.db.set_value(LECON, lecon, "chapter", chapitre)
                rattacher_progression(lecon, chapitre)
        return ordre

    def _chapitres_libres(self) -> list[str]:
        return [c.name for c in self._chapitres if c.name not in self._chapitres_pris]

    def _lecon_travaillee(self, lecon: str) -> bool:
        if frappe.db.exists("LMS Course Progress", {"lesson": lecon}):
            return True
        quiz = frappe.get_all(QUIZ, {"lesson": lecon}, pluck="name")
        if quiz and frappe.db.exists("LMS Quiz Submission", {"quiz": ["in", quiz]}):
            return True
        devoirs = [d.name for d in self._devoirs_de(lecon)]
        return bool(devoirs) and bool(frappe.db.exists("LMS Assignment Submission",
                                                       {"assignment": ["in", devoirs]}))

    def _supprimer_lecon(self, lecon: str) -> None:
        quiz = frappe.get_all(QUIZ, {"lesson": lecon}, pluck="name")
        devoirs = [d.name for d in self._devoirs_de(lecon)]
        frappe.delete_doc(LECON, lecon, force=True, ignore_permissions=True, delete_permanently=True)
        for q in quiz:
            supprimer_quiz(q)
        for d in devoirs:
            supprimer_devoir(d)

    def _supprimer_exercices_orphelins(self) -> None:
        """Un exercice qu'une séance gardée ne porte plus (le livrable retiré du fichier, par exemple)."""
        for q in frappe.get_all(QUIZ, {"course": self.cours_id}, pluck="name"):
            lecon = frappe.db.get_value(QUIZ, q, "lesson")
            if q not in self._exercices_pris and lecon in self._lecons_prises:
                supprimer_quiz(q)
        for d in frappe.get_all(DEVOIR, {"course": self.cours_id}, pluck="name"):
            cite = frappe.db.exists("LMS Lesson Assessment", {"assessment_name": d})
            if d not in self._exercices_pris and not cite:
                supprimer_devoir(d)


def _devoirs_cites(lecon: str) -> list:
    cites = frappe.get_all("LMS Lesson Assessment", {"parent": lecon, "assessment_type": DEVOIR},
                           pluck="assessment_name", order_by="idx")
    return frappe.get_all(DEVOIR, {"name": ["in", cites]}, ["name", "title"]) if cites else []


def supprimer_quiz(quiz: str) -> None:
    """Un quiz rendu par un apprenant reste : sa copie le cite."""
    if frappe.db.exists("LMS Quiz Submission", {"quiz": quiz}):
        return
    questions = frappe.get_all("LMS Quiz Question", {"parent": quiz}, pluck="question")
    frappe.delete_doc(QUIZ, quiz, force=True, ignore_permissions=True, delete_permanently=True)
    for q in questions:
        supprimer_question(q)


def supprimer_question(question: str) -> None:
    """Une question déjà répondue reste en base : le résultat de l'apprenant la cite."""
    if frappe.db.exists("LMS Quiz Result", {"question_name": question}):
        return
    if frappe.db.exists("LMS Quiz Question", {"question": question}):
        return  # encore posée par un autre quiz
    frappe.delete_doc(QUESTION, question, force=True, ignore_permissions=True, delete_permanently=True)


def supprimer_devoir(devoir: str) -> None:
    if frappe.db.exists("LMS Assignment Submission", {"assignment": devoir}):
        return
    depot_copies_frappe.supprimer_grilles_sans_copie([devoir])
    frappe.delete_doc(DEVOIR, devoir, force=True, ignore_permissions=True, delete_permanently=True)


def rattacher_progression(lecon: str, chapitre: str) -> None:
    """La progression cite aussi le chapitre : une séance qui change de chapitre l'emmène avec elle."""
    for nom in frappe.get_all("LMS Course Progress", {"lesson": lecon, "chapter": ["!=", chapitre]}, pluck="name"):
        frappe.db.set_value("LMS Course Progress", nom, "chapter", chapitre, update_modified=False)


def recalculer_progressions(cours_id: str) -> None:
    """Le pourcentage affiché à l'apprenant est mémorisé sur son inscription : il suit le nombre de séances."""
    from lms.lms.utils import recalculate_course_progress
    for membre in frappe.get_all("LMS Enrollment", {"course": cours_id}, pluck="member"):
        recalculate_course_progress(cours_id, membre)
