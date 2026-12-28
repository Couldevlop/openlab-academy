"""Points d'accroche dans Frappe LMS : ouverture des leçons, verrou des exercices et blocage des parcours impayés
(vérifiés côté serveur)."""
import datetime
from urllib.parse import unquote

import frappe
from frappe import _
from frappe.utils import getdate, now_datetime, nowdate
from lms.lms import api as lms_api
from lms.lms import utils as lms_utils
from lms.lms.doctype.course_lesson import course_lesson
from lms.lms.doctype.lms_certificate import lms_certificate
from lms.lms.doctype.lms_quiz import lms_quiz
from lms.lms.permissions import can_access_lesson

from openlab_academy.application.acces_exercices import EnregistrerOuverture, VerifierAccesExercices
from openlab_academy.application.acces_parcours import cours_bloques, parcours_bloque, redirection_paiement
from openlab_academy.application.achevement import AutoriserAchevement, seance_a_noter
from openlab_academy.domain.progression import AVIS, POINTS, SeanceVerrouillee
from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.progression_frappe import DepotProgressionFrappe
from openlab_academy.application.visibilite import Refus, Visibilite, redirection
from openlab_academy.domain.verrou import ExercicesVerrouilles
from openlab_academy.infrastructure import contenus_parcours_frappe as contenus
from openlab_academy.infrastructure import editorjs
from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.depot_dossiers_frappe import (DOSSIER, DepotDossiersFrappe,
                                                                  ParcoursGratuitsFrappe)
from openlab_academy.infrastructure.depot_ouvertures_frappe import DelaiExercicesFrappe, DepotOuverturesFrappe
from openlab_academy.infrastructure.visibilite_frappe import CHAMP_VIDEO, SourceVisibiliteFrappe

ROLES_NON_BLOQUES = {"System Manager", "Moderator", "Course Creator", "Batch Evaluator", "Intendant OpenLab"}
PREFIXE_CAS = "Mise en situation"
LECTURE = {"read", "select", "print"}
EVALUATIONS = ("LMS Quiz", "LMS Assignment", "LMS Programming Exercise")
CACHE = "openlab_blocages"
TITRE_ERREUR = "Blocage par parcours : calcul impossible"
TITRE_ERREUR_VISIBILITE = "Visibilité des parcours : calcul impossible"
TITRE_ERREUR_RESSOURCE = "Médias de leçon : références introuvables"


class ParcoursBloque(frappe.ValidationError):
    """Parcours en retard de paiement : le navigateur reçoit exc_type « ParcoursBloque » et `redirection`."""

    def __init__(self, cours: str):
        self.redirection = redirection_paiement(cours)
        super().__init__("Paiement requis")


class _ParcoursRefuse(frappe.ValidationError):
    """Parcours refusé par la visibilité : le navigateur reçoit exc_type (ParcoursFerme ou ParcoursCache) et
    `redirection`, calculée par le serveur (jamais fournie par le client)."""

    def __init__(self, cours: str, refus: Refus, message: str):
        self.redirection = redirection(refus, cours)
        super().__init__(message)


class ParcoursFerme(_ParcoursRefuse):
    def __init__(self, cours: str):
        super().__init__(cours, Refus.FERME, _("Parcours fermé"))


class ParcoursCache(_ParcoursRefuse):
    def __init__(self, cours: str):
        super().__init__(cours, Refus.CACHE, _("Parcours indisponible"))


# --- blocage par parcours : calculé depuis le dossier (une fois par requête), jamais stocké -----------------
# Fail-safe : une erreur de calcul est journalisée et ne bloque pas (le paiement ne doit pas fermer un parcours
# par accident) ; les règles d'accès du LMS continuent de s'appliquer.
def aujourd_hui() -> datetime.date:
    return getdate(nowdate())


def _cache() -> dict:
    cache = getattr(frappe.local, CACHE, None)
    if cache is None:
        cache = {}
        setattr(frappe.local, CACHE, cache)
    return cache


def vider_cache() -> None:
    setattr(frappe.local, CACHE, {})


def _exempte(utilisateur: str) -> bool:
    return bool(ROLES_NON_BLOQUES & set(frappe.get_roles(utilisateur)))


def _concerne(utilisateur: str | None) -> bool:
    return bool(utilisateur) and utilisateur != "Guest" and not _exempte(utilisateur)


def _journaliser(utilisateur: str, cours: str) -> None:
    """Seulement le nom du dossier et le parcours : jamais l'adresse de l'apprenant ni le détail du dossier."""
    try:
        dossier = frappe.db.get_value(DOSSIER, {"apprenant": utilisateur, "cours": cours}) or "inconnu"
    except Exception:
        dossier = "inconnu"
    frappe.log_error(title=TITRE_ERREUR, message=f"dossier {dossier}, parcours {cours}")


def bloque_pour(utilisateur: str, cours: str | None) -> bool:
    if not cours or not _concerne(utilisateur):
        return False
    cle = (utilisateur, cours, aujourd_hui())
    cache = _cache()
    if cle not in cache:
        try:
            cache[cle] = parcours_bloque(DepotDossiersFrappe(), utilisateur, cours, cle[2])
        except Exception:
            _journaliser(utilisateur, cours)
            return False
    return cache[cle]


# --- visibilité (fermeture hors fenêtre, masquage pendant la phase de lancement) : même principe, mais le visiteur
# est concerné et seuls les agents sont exemptés. Erreur de calcul : journalisée, FERME pour un parcours limité
# (fail-safe : la fenêtre ne s'ouvre pas par accident), aucun masquage sinon.
def _source() -> SourceVisibiliteFrappe:
    """Une source par requête : phase, limites et dates lues une fois (vider_cache l'oublie)."""
    cache = _cache()
    if "source" not in cache:
        cache["source"] = SourceVisibiliteFrappe()
    return cache["source"]


def _visibilite() -> Visibilite:
    return Visibilite(_source(), lambda: aujourd_hui())


def refus_pour(utilisateur: str, cours: str | None) -> Refus | None:
    if not cours or not utilisateur:
        return None
    cle = ("refus", utilisateur, cours, aujourd_hui())
    cache = _cache()
    if cle not in cache:
        try:
            cache[cle] = _visibilite().refus(cours, _exempte(utilisateur))
        except Exception:
            frappe.log_error(title=TITRE_ERREUR_VISIBILITE, message=f"parcours {cours}")
            try:
                limite = _source().limite(cours) and not _exempte(utilisateur)
            except Exception:
                limite = False
            cache[cle] = Refus.FERME if limite else None
    return cache[cle]


def _cours_refuses(utilisateur: str | None) -> tuple[str, ...]:
    if not utilisateur:
        return ()
    try:
        return tuple(sorted(_visibilite().refuses(_exempte(utilisateur))))
    except Exception:
        frappe.log_error(title=TITRE_ERREUR_VISIBILITE, message="liste des parcours refusés")
        try:
            return () if _exempte(utilisateur) else tuple(sorted(_source().cours_limites()))
        except Exception:
            return ()


def cours_refuses_courants() -> frozenset[str]:
    """Parcours refusés à l'utilisateur de la session (fermés ou cachés) ; vide pour les agents."""
    utilisateur = frappe.session.user
    return frozenset() if _exempte(utilisateur) else frozenset(_cours_refuses(utilisateur))


def lot_cache_pour(utilisateur: str, lot: str) -> bool:
    """Cohorte dont tous les parcours sont refusés à cet utilisateur, fermés ou cachés (sa page n'a plus rien à montrer,
    et les listes l'ont déjà retirée)."""
    try:
        cours = frappe.get_all("Batch Course", {"parent": lot, "parenttype": "LMS Batch"}, pluck="course")
    except Exception:
        frappe.log_error(title=TITRE_ERREUR_VISIBILITE, message=f"cohorte {lot}")
        return False
    return bool(cours) and all(refus_pour(utilisateur, c) is not None for c in cours)


def _lever(refus: Refus, cours: str) -> None:
    e = ParcoursFerme(cours) if refus is Refus.FERME else ParcoursCache(cours)
    frappe.local.response["redirection"] = e.redirection
    raise e


def _refuser(cours: str | None, utilisateur: str | None = None) -> None:
    """Refus de visibilité d'abord (le visiteur y est soumis), puis blocage pour paiement."""
    utilisateur = utilisateur or frappe.session.user
    if refus := refus_pour(utilisateur, cours):
        _lever(refus, cours)
    if bloque_pour(utilisateur, cours):
        e = ParcoursBloque(cours)
        frappe.local.response["redirection"] = e.redirection
        raise e


def refuser_visibilite(cours: str | None) -> None:
    """Refuse (visiteur compris) l'accès aux données d'un parcours fermé ou caché ; les agents ne le sont jamais."""
    if isinstance(cours, str) and (refus := refus_pour(frappe.session.user, cours)):
        _lever(refus, cours)


def refuser_inscription(membre: str, cours: str) -> None:
    """Inscription à un parcours fermé (hors fenêtre) ou caché (phase de lancement) refusée ; les agents ne le sont
    jamais. Le message est traduit dans la langue de la requête."""
    refus = refus_pour(membre, cours)
    if refus is Refus.FERME:
        frappe.throw(_("Les inscriptions à ce parcours sont fermées."), frappe.ValidationError)
    if refus is Refus.CACHE:
        frappe.throw(_("Ce parcours n'est pas disponible pour le moment."), frappe.ValidationError)


def annoncer_cohorte(membre: str, lot: str) -> None:
    """Retient, pour la requête, que l'inscription de ce membre à cette cohorte est en cours d'enregistrement ; posé par
    le crochet de l'inscription à la cohorte, jamais par le client."""
    _cache()[("cohorte_en_cours", membre, lot)] = True


def issue_de_cohorte(doc) -> bool:
    """Inscription au parcours créée par le LMS pour une inscription à une cohorte qui porte ce parcours : soit en cours
    d'enregistrement (premier enregistrement), soit déjà enregistrée (l'équipe ré-enregistre l'inscription après avoir
    ajouté un parcours à la cohorte). Le drapeau `via_batch_enrollment` ne suffit pas (un code ou une entrée mal
    formée peut le poser) : la cohorte doit porter le parcours et l'inscription du membre exister côté serveur."""
    lot = doc.enrollment_from_batch
    if not (lot and doc.flags.get("via_batch_enrollment")):
        return False
    if not frappe.db.exists("Batch Course", {"parent": lot, "parenttype": "LMS Batch", "course": doc.course}):
        return False
    return bool(_cache().get(("cohorte_en_cours", doc.member, lot))
                or frappe.db.exists("LMS Batch Enrollment", {"batch": lot, "member": doc.member}))


def _cours_bloquants(utilisateur: str, doctype: str, nom: str) -> list[str]:
    """Parcours bloqués qui portent l'évaluation, si TOUS ses parcours le sont (sinon aucun) : une évaluation
    partagée reste ouverte tant qu'un de ses parcours l'est."""
    try:
        cours = contenus.cours_de_l_evaluation(doctype, nom)
    except Exception:
        frappe.log_error(title=TITRE_ERREUR, message=f"évaluation {doctype} {nom}")
        return []
    bloques = sorted(c for c in cours if bloque_pour(utilisateur, c))
    return bloques if cours and len(bloques) == len(cours) else []


def _refus_evaluation(utilisateur: str, doctype: str, nom: str) -> tuple[Refus, str] | None:
    """Refus de visibilité d'une évaluation, si TOUS ses parcours sont refusés (une évaluation partagée reste
    ouverte tant qu'un de ses parcours l'est). La fermeture prime sur le masquage, quel que soit l'ordre des
    parcours. Les agents n'y sont jamais soumis."""
    if _exempte(utilisateur):
        return None
    try:
        cours = sorted(contenus.cours_de_l_evaluation(doctype, nom))
    except Exception:
        frappe.log_error(title=TITRE_ERREUR_VISIBILITE, message=f"évaluation {doctype} {nom}")
        return None
    refus = [refus_pour(utilisateur, c) for c in cours]
    if not cours or not all(refus):
        return None
    rang = refus.index(Refus.FERME) if Refus.FERME in refus else 0
    return refus[rang], cours[rang]


def _refuser_evaluation_bloquee(utilisateur: str, doctype: str, nom: str) -> None:
    if refus := _refus_evaluation(utilisateur, doctype, nom):
        _lever(*refus)
    if _concerne(utilisateur) and (bloques := _cours_bloquants(utilisateur, doctype, nom)):
        _refuser(bloques[0], utilisateur)


def lecture_permise(doc, ptype="read", user=None, debug=False):
    """Hook has_permission (leçons, chapitres, évaluations) : refuse la lecture d'un parcours fermé, caché (visiteur
    compris) ou bloqué, sinon sans avis (None). Jamais True : Frappe retient le premier avis non nul, un True
    court-circuiterait les refus du LMS."""
    utilisateur = user or frappe.session.user
    if ptype not in LECTURE or _exempte(utilisateur):
        return None
    if doc.doctype in EVALUATIONS:
        refuse = bool(_refus_evaluation(utilisateur, doc.doctype, doc.name)) or (
            _concerne(utilisateur) and bool(_cours_bloquants(utilisateur, doc.doctype, doc.name)))
    else:
        cours = doc.get("course")
        refuse = bool(refus_pour(utilisateur, cours)) or (_concerne(utilisateur) and bloque_pour(utilisateur, cours))
    return False if refuse else None


def _cours_bloques(utilisateur: str | None) -> tuple[str, ...]:
    if not _concerne(utilisateur):
        return ()
    try:
        return cours_bloques(DepotDossiersFrappe(), utilisateur, aujourd_hui())
    except Exception:
        frappe.log_error(title=TITRE_ERREUR, message="liste des parcours bloqués")
        return ()


def _cours_exclus(utilisateur: str | None) -> tuple[str, ...]:
    """Parcours retirés des listes : bloqués pour paiement, fermés ou cachés."""
    return tuple(sorted(set(_cours_bloques(utilisateur)) | set(_cours_refuses(utilisateur))))


def conditions_lecons(user=None, doctype=None) -> str:
    """Listes de leçons (corps compris) : celles des parcours bloqués, fermés ou cachés en sont retirées."""
    return contenus.condition_lecons(_cours_exclus(user or frappe.session.user))


def conditions_chapitres(user=None, doctype=None) -> str:
    """Listes de chapitres : ceux des parcours bloqués, fermés ou cachés en sont retirés (leurs titres)."""
    return contenus.condition_chapitres(_cours_exclus(user or frappe.session.user))


def conditions_quiz(user=None, doctype=None) -> str:
    return contenus.condition_evaluations("LMS Quiz", _cours_exclus(user or frappe.session.user), True, True)


def conditions_devoirs(user=None, doctype=None) -> str:
    return contenus.condition_evaluations("LMS Assignment", _cours_exclus(user or frappe.session.user), True, False)


def conditions_exercices(user=None, doctype=None) -> str:
    return contenus.condition_evaluations("LMS Programming Exercise", _cours_exclus(user or frappe.session.user),
                                          False, False)


# --- surcharges des méthodes whitelistées du LMS ----------------------------------------------------------
@frappe.whitelist(allow_guest=True)
def get_lesson(course: str, chapter: int, lesson: int) -> dict:
    """Surcharge de lms.lms.utils.get_lesson : refus d'un parcours bloqué avant toute lecture, puis même réponse
    et première ouverture enregistrée."""
    _refuser(course)
    _exiger_avis_de_la_precedente(course, contenus.lecon_numerotee(course, chapter, lesson))
    details = lms_utils.get_lesson(course, chapter, lesson)
    utilisateur = frappe.session.user
    if utilisateur != "Guest" and isinstance(details, dict) and details.get("name"):
        EnregistrerOuverture(DepotOuverturesFrappe(), now_datetime).executer(utilisateur, details["name"])
    if isinstance(details, dict) and details.get("name"):
        bloc = editorjs.bloc_video(frappe.db.get_value("Course Lesson", details["name"], CHAMP_VIDEO))
        if bloc:  # vidéo en tête du contenu servi, sans écrire en base
            details["content"] = editorjs.avec_video_en_tete(details.get("content"), bloc)
    return details


def _exiger_avis_de_la_precedente(cours: str, lecon: str | None) -> None:
    """Ouvrir une séance demande l'avis de celle qui la précède, quand celle-ci est achevée.

    C'est **ici** que « obliger à laisser un avis » se tient, et nulle part ailleurs. Terminer une
    séance ne le demande pas : l'apprenant la finit et l'envoie comme n'importe quelle autre. La
    question se pose au passage à la suivante, qui est aussi le seul moment où elle a du sens — on
    note une leçon qu'on vient de faire, pas une qu'on n'a pas encore ouverte.

    Le navigateur reçoit `manques`, `lecon` et `titre`, et en fait le choix des cinq étoiles ; la
    demande refusée est rejouée dès la note déposée. Sans ce script, le refus reste un refus : la
    règle est tenue par le serveur, pas par l'écran.

    L'ordre, les séances achevées et les exemptions (auteur, modérateur, non-inscrit) viennent du
    LMS, qui en est la seule source.
    """
    from lms.lms.permissions import enforces_lesson_completion
    from lms.lms.utils import get_completed_lessons, get_ordered_lesson_rows

    if not isinstance(cours, str) or not isinstance(lecon, str) or not lecon:
        return
    if not enforces_lesson_completion(cours):
        return
    lignes = get_ordered_lesson_rows(cours)
    precedente = seance_a_noter([l.name for l in lignes], get_completed_lessons(cours, lignes), lecon)
    if not precedente:
        return
    apprenant = frappe.session.user
    autorisation = AutoriserAchevement(DepotProgressionFrappe(), reglages_source_frappe.charger().score_min)
    if not autorisation.avis_manquant(apprenant, precedente):
        return
    # Même mécanique que `redirection` : la charge est posée sur la réponse avant de lever.
    frappe.local.response["manques"] = [AVIS]
    frappe.local.response["lecon"] = precedente
    frappe.local.response["titre"] = frappe.db.get_value("Course Lesson", precedente, "title") or ""
    # Les propositions voyagent avec le refus : le script les affiche sans les connaître, et il n'y
    # a qu'un endroit où les écrire, les relire ou les traduire.
    frappe.local.response["points"] = [{"code": code, "libelle": _(libelle)} for code, libelle in POINTS]
    raise SeanceInachevee(_("Donnez votre avis sur la leçon précédente pour continuer."), (AVIS,))


@frappe.whitelist(allow_guest=True)
def get_course_outline(course: str, progress: bool = False) -> list:
    """Surcharge : le plan d'un parcours fermé ou caché (titres de chapitres et de leçons) n'est pas servi, visiteur
    compris ; les agents ne sont jamais refusés."""
    refuser_visibilite(course)
    return lms_utils.get_course_outline(course, progress)


@frappe.whitelist(allow_guest=True)
def get_course_details(course: str) -> dict:
    """Surcharge : la présentation d'un parcours bloqué, ouverte en naviguant dans l'interface (sans chargement de
    page, donc sans before_request), renvoie elle aussi vers la page de paiement."""
    _refuser(course)
    return lms_utils.get_course_details(course)


@frappe.whitelist()
def get_quiz_with_questions(quiz: str) -> dict:
    """Surcharge : questions d'un quiz d'un parcours bloqué jamais servies."""
    _refuser_evaluation_bloquee(frappe.session.user, "LMS Quiz", quiz)
    return lms_utils.get_quiz_with_questions(quiz)


@frappe.whitelist()
def check_answer(quiz: str, question: str, question_type: str, answers: str):
    """Surcharge : bonnes réponses d'un quiz d'un parcours bloqué jamais révélées."""
    _refuser_evaluation_bloquee(frappe.session.user, "LMS Quiz", quiz)
    return lms_quiz.check_answer(quiz, question, question_type, answers)


class SeanceInachevee(frappe.ValidationError):
    """Séance inachevée : le navigateur reçoit exc_type « SeanceInachevee » et `manques`, la liste
    de ce qui reste à faire, pour allumer le bouton et le popup au bon moment."""

    def __init__(self, message: str, restant: tuple):
        self.manques = list(restant)
        super().__init__(message)


def _exiger_achevement(cours: str | None, lecon: str | None) -> None:
    """Refuse d'écrire la progression d'une séance dont le travail n'est pas fait.

    Le LMS verrouille déjà la leçon suivante tant que la précédente n'est pas « Complete », et il le
    fait bien : côté serveur, en exemptant auteurs et modérateurs, en ignorant les non-inscrits, et
    en couvrant l'adresse tapée à la main. Ce qu'il ne fait pas, c'est exiger quoi que ce soit avant
    d'écrire « Complete » : un clic suffit.

    On ne pose donc pas un second verrou à côté du sien. Deux verrous, ce sont deux vérités à tenir
    d'accord, et un jour elles divergent. On resserre ce que « Complete » veut dire, et le verrou
    natif devient exigeant sans qu'une ligne de son code change.

    L'exemption est la sienne, `enforces_lesson_completion` : s'en écarter rendrait l'un sévère là
    où l'autre est clément, et l'apprenant ne saurait plus lequel lui parle.
    """
    from lms.lms.permissions import enforces_lesson_completion

    if not isinstance(cours, str) or not isinstance(lecon, str) or not lecon:
        return
    if not enforces_lesson_completion(cours):
        return
    autorisation = AutoriserAchevement(DepotProgressionFrappe(),
                                       reglages_source_frappe.charger().score_min)
    apprenant = frappe.session.user
    try:
        autorisation.executer(apprenant, lecon)
    except SeanceVerrouillee as refus:
        restant = autorisation.travail_manquant(apprenant, lecon)
        frappe.local.response["manques"] = list(restant)
        raise SeanceInachevee(str(refus), restant) from None


@frappe.whitelist()
def mark_lesson_progress(course: str, chapter_number: int, lesson_number: int):
    """Surcharge : pas de progression sur un parcours bloqué, ni sur une séance inachevée."""
    _refuser(course)
    _exiger_achevement(course, contenus.lecon_numerotee(course, chapter_number, lesson_number))
    return lms_api.mark_lesson_progress(course, chapter_number, lesson_number)


@frappe.whitelist()
def save_progress(lesson: str, course: str | None = None, scorm_details: dict = None):
    """Surcharge : idem pour l'enregistrement direct (SCORM) ; le parcours retenu est celui de la leçon."""
    cours = contenus.cours_de_la_lecon(lesson)
    _refuser(cours)
    _exiger_achevement(cours, lesson)
    return course_lesson.save_progress(lesson, course, scorm_details)


@frappe.whitelist()
def create_certificate(course: str):
    """Surcharge : pas de certificat sur un parcours bloqué, même au contenu achevé."""
    _refuser(course)
    return lms_certificate.create_certificate(course)


def _sans_controle(texte: str) -> str:
    """Adresse fournie par le client, rendue sûre pour un journal : sans saut de ligne ni autre caractère de contrôle
    (aucune fausse ligne ne peut s'y glisser)."""
    return "".join(c for c in texte if c.isprintable())


def _journaliser_refus_ressource(file_url: str, motif: str) -> None:
    """Même trace d'audit que le LMS (journal `lms.security`) : membre, adresse nettoyée et motif, rien de plus."""
    frappe.logger("lms.security").warning(
        "Lesson resource access denied: user=%s file_url=%s reason=%s", frappe.session.user,
        _sans_controle(file_url), motif)


def _refuser_ressource(utilisateur: str, file_url: str) -> None:
    """Fichier privé de leçon : décidé leçon par leçon, comme le LMS. Servi seulement si une référence avouée a un
    parcours ni refusé ni bloqué pour ce membre ET une leçon qui lui est accessible ; sinon refus sans redirection (il
    se charge comme une image ou une vidéo). Agents exemptés avant tout calcul ; un calcul impossible refuse (échec
    fermé) et se journalise. Fichier cité par aucune référence avouée : le refus appartient au LMS."""
    if _exempte(utilisateur):
        return
    adresse = unquote(file_url)
    try:
        references = contenus.references_avouees(adresse)
    except Exception:
        cache = _cache()  # au plus un rapport par requête : une page de dix médias n'écrit pas dix erreurs
        if not cache.get("erreur_ressource"):
            cache["erreur_ressource"] = True
            frappe.log_error(title=TITRE_ERREUR_RESSOURCE)
            _journaliser_refus_ressource(adresse, "calcul impossible des références")
        raise frappe.PermissionError
    if not references:
        return
    for lecon, reservee, cours in references:
        if (not (refus_pour(utilisateur, cours) or bloque_pour(utilisateur, cours))
                and can_access_lesson(lecon, instructor_only=reservee)):
            return
    _journaliser_refus_ressource(adresse, "aucune référence ouverte et accessible")
    raise frappe.PermissionError


@frappe.whitelist(allow_guest=True)  # nosemgrep: frappe-semgrep-rules.rules.security.guest-whitelisted-method
def serve_resource(file_url: str):
    """Surcharge de lms...course_lesson.serve_resource : un média privé n'est pas servi hors du parcours ouvert
    (fermé, caché ou bloqué pour paiement), même à qui a gardé son adresse ; le LMS applique ensuite ses règles."""
    if isinstance(file_url, str):
        _refuser_ressource(frappe.session.user, file_url)
    return course_lesson.serve_resource(file_url)


def avant_certificat(doc, method=None) -> None:
    """Tout autre chemin de création du certificat : refusé à l'apprenant bloqué ; un membre de l'équipe qui le
    délivre (évaluateur, administrateur) n'est jamais arrêté par le paiement."""
    if _concerne(frappe.session.user):
        _refuser(doc.course, doc.member)
        if ParcoursGratuitsFrappe().gratuit(doc.course):
            frappe.throw("Un parcours gratuit ne délivre pas de certificat.", frappe.PermissionError)


# --- soumissions : parcours bloqué, puis verrou des exercices ----------------------------------------------
def _verifier(apprenant: str, lecon: str | None) -> None:
    if not lecon or ROLES_NON_BLOQUES & set(frappe.get_roles(apprenant)):
        return
    try:
        VerifierAccesExercices(DepotOuverturesFrappe(), reglages_source_frappe.charger(), now_datetime,
                               DelaiExercicesFrappe()).executer(apprenant, lecon)
    except ExercicesVerrouilles as e:
        frappe.throw(str(e), title="Exercices verrouillés")


def avant_soumission_quiz(doc, method=None) -> None:
    _refuser_evaluation_bloquee(doc.member, "LMS Quiz", doc.quiz)
    _verifier(doc.member, frappe.db.get_value("LMS Quiz", doc.quiz, "lesson"))


def avant_soumission_devoir(doc, method=None) -> None:
    _refuser_evaluation_bloquee(doc.member, "LMS Assignment", doc.assignment)
    if not (frappe.db.get_value("LMS Assignment", doc.assignment, "title") or "").startswith(PREFIXE_CAS):
        return
    lecon = frappe.db.get_value("LMS Lesson Assessment", {"assessment_name": doc.assignment}, "parent")
    _verifier(doc.member, lecon)
