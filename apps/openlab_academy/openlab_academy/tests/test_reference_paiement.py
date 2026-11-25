"""Domaine de la référence de versement : aucune dépendance à Frappe."""
import itertools
import unittest

from openlab_academy.domain.reference_paiement import (ALPHABET, LONGUEUR, PREFIXE, engendrer,
                                                       formater, normaliser)


class TestAlphabet(unittest.TestCase):
    def test_aucun_caractere_ne_peut_etre_confondu(self):
        """La raison d'être de l'alphabet : on recopie cette chaîne à la main."""
        for interdit in "ILOU":
            with self.subTest(interdit=interdit):
                self.assertNotIn(interdit, ALPHABET)

    def test_l_alphabet_est_sans_doublon_et_en_majuscules(self):
        self.assertEqual(len(set(ALPHABET)), len(ALPHABET))
        self.assertEqual(ALPHABET, ALPHABET.upper())


class TestEngendrer(unittest.TestCase):
    def test_longueur_et_alphabet(self):
        for _ in range(200):
            r = engendrer()
            self.assertEqual(len(r), LONGUEUR)
            self.assertTrue(set(r) <= set(ALPHABET), r)

    def test_deux_references_ne_se_ressemblent_pas(self):
        """Pas une preuve d'unicité — c'est l'index de la base qui la porte — mais un garde-fou
        contre un tirage qui se serait figé."""
        self.assertGreater(len({engendrer() for _ in range(500)}), 450)

    def test_le_tirage_est_injectable_pour_les_tests(self):
        suite = itertools.cycle("7K4C8V84")
        self.assertEqual(engendrer(lambda: next(suite)), "7K4C8V84")


class TestFormater(unittest.TestCase):
    def test_la_forme_montree(self):
        self.assertEqual(formater("7K4C8V84"), "OL-7K4C-8V84")

    def test_le_formatage_met_en_majuscules_et_tolere_les_bords(self):
        self.assertEqual(formater("  7k4c8v84 "), "OL-7K4C-8V84")

    def test_rien_a_formater(self):
        for vide in ("", "   ", None):
            with self.subTest(vide=vide):
                self.assertEqual(formater(vide), "")


class TestNormaliser(unittest.TestCase):
    def test_aller_retour(self):
        for _ in range(100):
            r = engendrer()
            self.assertEqual(normaliser(formater(r)), r)

    def test_ce_qu_une_personne_pressee_ecrira_vraiment(self):
        attendu = "7K4C8V84"
        for saisie in ("OL-7K4C-8V84", "ol-7k4c-8v84", "7K4C8V84", "7k4c 8v84",
                       " OL 7K4C 8V84 ", "OL7K4C8V84", "ol_7k4c.8v84",
                       "OL-OL-7K4C-8V84", "7K4C-8V84 "):
            with self.subTest(saisie=saisie):
                self.assertEqual(normaliser(saisie), attendu)

    def test_les_confusions_de_caracteres_sont_rattrapees(self):
        """Quelqu'un qui lit « O » là où il y a un zéro, ou « l » pour un « 1 »."""
        self.assertEqual(normaliser("OL-O0I1-L1VU"), normaliser("OL-0011-11VV"))
        self.assertEqual(normaliser("OL-O0I1-L1VU"), "001111VV")

    def test_une_saisie_trop_courte_ou_trop_longue_ne_rend_rien(self):
        """Mieux vaut ne rien trouver que de desiigner un dossier au hasard."""
        for saisie in ("OL-7K4C", "7K4C8V8", "7K4C8V8456", "", None, "OL-", "????????"):
            with self.subTest(saisie=saisie):
                self.assertEqual(normaliser(saisie), "")

    def test_le_prefixe_seul_ne_vaut_rien(self):
        self.assertEqual(normaliser(PREFIXE), "")


class TestPrefixeMalRecopie(unittest.TestCase):
    """« OL » est fait des deux lettres qu'on confond le plus : il fallait les rattraper aussi."""

    def test_le_prefixe_tape_de_travers(self):
        for saisie in ("OL-7K4C-8V84", "0L-7K4C-8V84", "01-7K4C-8V84", "O1-7K4C-8V84",
                       "0l7k4c8v84", "ol-7K4C8V84"):
            with self.subTest(saisie=saisie):
                self.assertEqual(normaliser(saisie), "7K4C8V84")

    def test_une_reference_qui_commence_par_01_n_est_pas_rognee(self):
        """Le piège de la tolérance : rogner un début légitime. 01... sans préfixe fait huit
        caractères, donc rien n'est retiré."""
        self.assertEqual(normaliser("01ABCDEF"), "01ABCDEF")
        self.assertEqual(normaliser("OL-01AB-CDEF"), "01ABCDEF")
        self.assertEqual(normaliser("0L-01AB-CDEF"), "01ABCDEF")
