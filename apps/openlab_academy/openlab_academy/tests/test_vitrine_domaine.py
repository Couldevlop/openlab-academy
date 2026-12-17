"""Les portes de l'accueil et ses questions fréquentes : décidées sans serveur, donc éprouvées sans site."""
import unittest

from openlab_academy.domain.vitrine import (FAQ_INITIALE, Question, questions_publiees,
                                            resoudre_portes)


class TestLesPortes(unittest.TestCase):
    def test_une_porte_suit_sa_filiere_quand_elle_est_au_catalogue(self):
        cartes = [{"name": "filiere-vibecoding", "lien": "/filiere/vibecoding",
                   "etat_libelle": "Bientôt ouvert"}]
        porte = resoudre_portes(cartes)[0]
        self.assertEqual(porte.lien, "/filiere/vibecoding")
        self.assertEqual(porte.etat_libelle, "Bientôt ouvert")

    def test_une_porte_sans_filiere_publiee_mene_au_catalogue(self):
        portes = resoudre_portes([])
        self.assertEqual(len(portes), 3)
        self.assertTrue(all(p.lien == "/parcours" and p.etat_libelle == "" for p in portes))

    def test_la_porte_des_curieux_mene_toujours_au_catalogue(self):
        """Elle n'a pas de filière : la cyber, la data et le DevOps sont plusieurs cartes."""
        cartes = [{"name": "", "lien": "/ailleurs", "etat_libelle": "x"}]
        self.assertEqual(resoudre_portes(cartes)[2].lien, "/parcours")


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
        self.assertIn("connexion internet stable", reponses)
        self.assertIn("Wave", reponses)
        apres = [q for q in FAQ_INITIALE if "après la formation" in q.question.lower()]
        self.assertEqual(len(apres), 1)
        self.assertFalse(apres[0].publiee)
