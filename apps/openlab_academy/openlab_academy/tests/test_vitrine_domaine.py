"""Les questions fréquentes de l'accueil : décidées sans serveur, donc éprouvées sans site."""
import unittest

from openlab_academy.domain.vitrine import FAQ_INITIALE, Question, questions_publiees


class TestLesQuestions(unittest.TestCase):
    def test_les_questions_non_publiees_ou_vides_sont_ecartees(self):
        lignes = [Question("Q1", "R1", 1, True), Question("Q2", "R2", 2, False),
                  Question("  ", "R3", 3, True), Question("Q4", " ", 4, True)]
        self.assertEqual([q.question for q in questions_publiees(lignes)], ["Q1"])

    def test_les_questions_suivent_leur_ordre(self):
        lignes = [Question("B", "r", 2, True), Question("A", "r", 1, True),
                  Question("C", "r", 2, True)]
        self.assertEqual([q.question for q in questions_publiees(lignes)], ["A", "B", "C"])

    def test_la_faq_initiale_dit_les_faits_du_porteur(self):
        reponses = " ".join(q.reponse for q in FAQ_INITIALE)
        self.assertIn("pas de certificat", reponses)
        self.assertIn("aussi corrigés", reponses)
        self.assertIn("à votre rythme", reponses)
        self.assertNotIn("heure fixe", reponses)  # aucune séance en direct n'est programmée
        self.assertIn("connexion internet stable", reponses)
        self.assertIn("Wave", reponses)
        apres = [q for q in FAQ_INITIALE if "après la formation" in q.question.lower()]
        self.assertEqual(len(apres), 1)
        self.assertFalse(apres[0].publiee)
