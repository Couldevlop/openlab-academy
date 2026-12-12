"""Mise à jour en place d'un parcours qui a des inscrits.

Une republication ordinaire détruit les séances, les quiz et les devoirs, puis les recrée : la
progression d'un apprenant et ses copies, qui les citent par identifiant, se retrouvaient orphelines.
Un parcours ouvert restait donc figé sur sa première version. Ici, chaque pièce est retrouvée et
réécrite sans changer d'identifiant : la correction arrive, le travail déjà fait reste attaché.
"""
import json

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.parcours import Bloc, Module
from openlab_academy.infrastructure import retouches_frappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours, question

TITRE = "Parcours de test en place"
APPRENANT = "Administrator"


def seance(num="01", titre="Séance", contenu="c", n_questions=3, **autres):
    return Module(num, titre, contenu, "l", quiz=tuple(question(enonce=f"Q{i} ?") for i in range(n_questions)),
                  mise_en_situation="Cas pratique", **autres)


def version(*modules, **autres):
    return parcours(title=TITRE, blocs=(Bloc("B1", modules or (seance(),)),), **autres)


def lecon_de(cours, num):
    return frappe.db.get_value("Course Lesson", {"course": cours, "title": ["like", f"{num} · %"]})


def identifiants(cours):
    """Tout ce qu'un travail d'apprenant peut citer, par doctype."""
    return {doctype: sorted(frappe.get_all(doctype, {"course": cours}, pluck="name"))
            for doctype in ("Course Chapter", "Course Lesson", "LMS Quiz", "LMS Assignment")}


class TestMiseAJourEnPlace(FrappeTestCase):
    def setUp(self):
        self.depot = DepotFrappe(commit=False)

    def tearDown(self):
        frappe.db.rollback()

    def _inscrire(self, cours):
        frappe.get_doc({"doctype": "LMS Enrollment", "course": cours, "member": APPRENANT,
                        "member_type": "Student"}).insert(ignore_permissions=True)

    def _terminer(self, cours, lecon):
        return frappe.get_doc({"doctype": "LMS Course Progress", "course": cours, "lesson": lecon,
                               "chapter": frappe.db.get_value("Course Lesson", lecon, "chapter"),
                               "member": APPRENANT, "status": "Complete"}).insert(ignore_permissions=True)

    def _repondre_au_quiz(self, cours, lecon):
        quiz = frappe.db.get_value("LMS Quiz", {"lesson": lecon})
        questions = frappe.get_all("LMS Quiz Question", {"parent": quiz}, pluck="question", order_by="idx")
        return frappe.get_doc({
            "doctype": "LMS Quiz Submission", "quiz": quiz, "course": cours, "member": APPRENANT,
            "score": 1, "score_out_of": len(questions), "percentage": 33, "passing_percentage": 50,
            "result": [{"question": "Q", "question_name": q, "answer": "b", "is_correct": 1, "marks": 1,
                        "marks_out_of": 1} for q in questions],
        }).insert(ignore_permissions=True)

    def _rendre_le_devoir(self, cours, num):
        devoir = frappe.db.get_value("LMS Assignment", {"course": cours, "title": ["like", f"Livrable {num} —%"]})
        return frappe.get_doc({"doctype": "LMS Assignment Submission", "course": cours, "member": APPRENANT,
                               "assignment": devoir, "answer": "https://exemple.ci/copie-rendue",
                               "status": "Not Graded"}).insert(ignore_permissions=True)

    # --- le cas qui motive tout ----------------------------------------------------------------
    def test_une_correction_garde_progression_quiz_et_copie(self):
        cours = self.depot.creer(version(seance(contenu="Texte avec une faute")))
        self._inscrire(cours)
        lecon = lecon_de(cours, "01")
        progression = self._terminer(cours, lecon)
        soumission = self._repondre_au_quiz(cours, lecon)
        copie = self._rendre_le_devoir(cours, "01")
        avant = identifiants(cours)

        self.depot.mettre_a_jour(cours, version(seance(contenu="Texte corrigé")))

        self.assertEqual(identifiants(cours), avant)
        texte = json.dumps(json.loads(frappe.db.get_value("Course Lesson", lecon, "content")), ensure_ascii=False)
        self.assertIn("Texte corrigé", texte)
        self.assertNotIn("Texte avec une faute", texte)
        self.assertTrue(frappe.db.exists("LMS Course Progress", progression.name))
        self.assertEqual(frappe.db.get_value("LMS Course Progress", progression.name, ["lesson", "chapter"]),
                         (lecon, frappe.db.get_value("Course Lesson", lecon, "chapter")))
        resultats = frappe.get_all("LMS Quiz Result", {"parent": soumission.name}, pluck="question_name")
        self.assertTrue(all(frappe.db.exists("LMS Question", q) for q in resultats))
        self.assertTrue(frappe.db.exists("LMS Assignment", frappe.db.get_value(
            "LMS Assignment Submission", copie.name, "assignment")))

    def test_la_lecon_cite_encore_son_quiz_et_ses_devoirs(self):
        cours = self.depot.creer(version())
        self.depot.mettre_a_jour(cours, version(seance(contenu="autre")))
        lecon = frappe.get_doc("Course Lesson", lecon_de(cours, "01"))
        cites = {(a.assessment_type, a.assessment_name) for a in lecon.assessments}
        for type_, nom in cites:
            self.assertTrue(frappe.db.exists(type_, nom), nom)
            self.assertIn(nom, lecon.content)
        self.assertEqual({t for t, _ in cites}, {"LMS Quiz", "LMS Assignment"})

    def test_deux_publications_identiques_ne_changent_rien(self):
        cours = self.depot.creer(version())
        avant = identifiants(cours)
        questions = frappe.db.count("LMS Question")
        self.depot.mettre_a_jour(cours, version())
        self.depot.mettre_a_jour(cours, version())
        self.assertEqual(identifiants(cours), avant)
        self.assertEqual(frappe.db.count("LMS Question"), questions)

    # --- la forme du parcours change --------------------------------------------------------------
    def test_une_seance_ajoutee_est_creee_et_rangee(self):
        cours = self.depot.creer(version(seance("01")))
        lecon = lecon_de(cours, "01")
        self.depot.mettre_a_jour(cours, version(seance("01"), seance("02", "Nouvelle")))
        self.assertEqual(lecon_de(cours, "01"), lecon)
        nouvelle = lecon_de(cours, "02")
        self.assertTrue(nouvelle)
        chapitre = frappe.get_doc("Course Chapter", frappe.db.get_value("Course Lesson", lecon, "chapter"))
        self.assertEqual([l.lesson for l in chapitre.lessons], [lecon, nouvelle])

    def test_une_seance_renommee_garde_son_identifiant(self):
        cours = self.depot.creer(version(seance("01", "Ancien titre")))
        lecon = lecon_de(cours, "01")
        self.depot.mettre_a_jour(cours, version(seance("01", "Titre relu")))
        self.assertEqual(lecon_de(cours, "01"), lecon)
        self.assertEqual(frappe.db.get_value("Course Lesson", lecon, "title"), "01 · Titre relu")

    def test_une_seance_retiree_sans_travail_disparait(self):
        cours = self.depot.creer(version(seance("01"), seance("02")))
        retiree = lecon_de(cours, "02")
        quiz = frappe.db.get_value("LMS Quiz", {"lesson": retiree})
        self.depot.mettre_a_jour(cours, version(seance("01")))
        self.assertFalse(frappe.db.exists("Course Lesson", retiree))
        self.assertFalse(frappe.db.exists("LMS Quiz", quiz))

    def test_une_seance_retiree_qui_porte_du_travail_reste(self):
        """Personne ne perd ce qu'il a fait parce que le programme a changé après coup."""
        cours = self.depot.creer(version(seance("01"), seance("02")))
        self._inscrire(cours)
        retiree = lecon_de(cours, "02")
        self._terminer(cours, retiree)
        self.depot.mettre_a_jour(cours, version(seance("01")))
        self.assertTrue(frappe.db.exists("Course Lesson", retiree))
        chapitres = frappe.get_all("Course Chapter", {"course": cours}, pluck="name")
        rangees = frappe.get_all("Lesson Reference", {"parent": ["in", chapitres]}, pluck="lesson")
        self.assertIn(retiree, rangees)

    def test_une_question_en_trop_deja_repondue_reste_en_base(self):
        cours = self.depot.creer(version(seance(n_questions=3)))
        self._inscrire(cours)
        lecon = lecon_de(cours, "01")
        soumission = self._repondre_au_quiz(cours, lecon)
        self.depot.mettre_a_jour(cours, version(seance(n_questions=2)))
        quiz = frappe.db.get_value("LMS Quiz", {"lesson": lecon})
        self.assertEqual(frappe.db.count("LMS Quiz Question", {"parent": quiz}), 2)
        for q in frappe.get_all("LMS Quiz Result", {"parent": soumission.name}, pluck="question_name"):
            self.assertTrue(frappe.db.exists("LMS Question", q))

    def test_une_question_en_trop_jamais_repondue_est_supprimee(self):
        cours = self.depot.creer(version(seance(n_questions=3)))
        quiz = frappe.db.get_value("LMS Quiz", {"lesson": lecon_de(cours, "01")})
        derniere = frappe.get_all("LMS Quiz Question", {"parent": quiz}, pluck="question", order_by="idx")[-1]
        self.depot.mettre_a_jour(cours, version(seance(n_questions=2)))
        self.assertFalse(frappe.db.exists("LMS Question", derniere))

    def test_la_question_corrigee_garde_son_identifiant(self):
        cours = self.depot.creer(version(seance(n_questions=1)))
        quiz = frappe.db.get_value("LMS Quiz", {"lesson": lecon_de(cours, "01")})
        q = frappe.get_all("LMS Quiz Question", {"parent": quiz}, pluck="question")[0]
        corrigee = Module("01", "Séance", "c", "l", quiz=(question(enonce="Énoncé relu ?"),),
                          mise_en_situation="Cas pratique")
        self.depot.mettre_a_jour(cours, version(corrigee))
        self.assertEqual(frappe.get_all("LMS Quiz Question", {"parent": quiz}, pluck="question"), [q])
        self.assertEqual(frappe.db.get_value("LMS Question", q, "question"), "Énoncé relu ?")

    # --- ce qui a été retouché dans l'application ------------------------------------------------
    def test_une_lecon_retouchee_garde_son_contenu(self):
        cours = self.depot.creer(version())
        lecon = lecon_de(cours, "01")
        frappe.db.set_value("Course Lesson", lecon, {"content": "Retouche en ligne", retouches_frappe.CHAMP: 1})
        self.depot.mettre_a_jour(cours, version(seance(contenu="Fichier")))
        self.assertEqual(frappe.db.get_value("Course Lesson", lecon, "content"), "Retouche en ligne")

    # --- ce que voit l'apprenant ---------------------------------------------------------------
    def test_la_progression_affichee_suit_le_nombre_de_seances(self):
        cours = self.depot.creer(version(seance("01"), seance("02")))
        self._inscrire(cours)
        self._terminer(cours, lecon_de(cours, "01"))
        total = frappe.db.count("Course Lesson", {"course": cours})
        self.depot.mettre_a_jour(cours, version(seance("01"), seance("02"), seance("03")))
        attendu = round(100 / (total + 1), 1)
        progression = frappe.db.get_value("LMS Enrollment", {"course": cours, "member": APPRENANT}, "progress")
        self.assertAlmostEqual(float(progression), attendu, places=0)
