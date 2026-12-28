"""La présentation d'une formation n'annonce que ce qui existe."""
import unittest

from openlab_academy.domain.presentation import Inventaire, conseils, supports


def titres(inv):
    return [s.titre for s in supports(inv)]


class TestSupports(unittest.TestCase):
    def test_un_support_absent_n_est_pas_annonce(self):
        self.assertEqual(titres(Inventaire(seances=4)), ["Séances"])
        self.assertEqual(titres(Inventaire(seances=0)), [])

    def test_tous_les_supports_dans_l_ordre(self):
        complet = Inventaire(seances=6, figures=53, videos=1, archives=2, quiz=6, score_min=80, tentatives=3,
                             travaux=13, projets=1, directs=2)
        self.assertEqual(titres(complet), ["Séances en direct", "Séances", "Vidéos", "Fichiers à télécharger",
                                           "Quiz", "Travaux à rendre", "Projets"])

    def test_les_nombres_s_accordent(self):
        un = {s.titre: s.texte for s in supports(Inventaire(seances=1, figures=1, quiz=1, tentatives=1, travaux=1))}
        self.assertIn("1 séance écrite,", un["Séances"])
        self.assertIn("1 illustration accompagne ", un["Séances"])
        self.assertIn("1 quiz vérifie ", un["Quiz"])
        self.assertIn("1 tentative par quiz", un["Quiz"])
        self.assertIn("1 travail est à rendre", un["Travaux à rendre"])
        deux = {s.titre: s.texte for s in supports(Inventaire(seances=2, quiz=2, tentatives=3))}
        self.assertIn("2 séances écrites,", deux["Séances"])
        self.assertIn("3 tentatives par quiz", deux["Quiz"])

    def test_une_regle_de_quiz_absente_n_est_pas_inventee(self):
        texte = supports(Inventaire(seances=0, quiz=2))[0].texte
        self.assertNotIn("%", texte)
        self.assertNotIn("tentative", texte)


class TestConseils(unittest.TestCase):
    def test_les_regles_de_la_formation_sont_dites(self):
        texte = " ".join(conseils(Inventaire(seances=1, travaux=1, sequentiel=True, en_promotion=True)))
        for attendu in ("s'ouvrent dans l'ordre", "avec une promotion", "au fur et à mesure", "Le certificat"):
            self.assertIn(attendu, texte)

    def test_une_formation_gratuite_ne_promet_pas_de_certificat(self):
        lignes = conseils(Inventaire(seances=1, gratuit=True))
        self.assertEqual(len(lignes), 1)
        self.assertNotIn("certificat", lignes[0])
