import dataclasses
import datetime
import unittest

from openlab_academy.domain.reglages import (TITRE_LANCEMENT, CritereBareme, Reglages, ReglagesExercices,
                                             ReglagesInvalides, Rythme)

JOURS_SEMAINE = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")


def rythme(code="r", heures=(2, 0, 0, 0, 0, 3, 3), libelle="R"):
    return Rythme(code=code, libelle=libelle, heures_par_jour=heures)


class TestDatesDeLancement(unittest.TestCase):
    def test_la_fin_suit_l_ouverture(self):
        ouverture = datetime.date(2027, 2, 4)
        Reglages(ouverture_lancement=ouverture, fermeture_lancement=datetime.date(2027, 12, 31))
        with self.assertRaisesRegex(ReglagesInvalides, "date de fin"):
            Reglages(ouverture_lancement=ouverture, fermeture_lancement=ouverture)


class TestRythme(unittest.TestCase):
    def test_heures_et_semaine(self):
        r = rythme(heures=(2, 2, 2, 2, 2, 3, 3))
        self.assertEqual(r.heures, 16)
        self.assertEqual(r.semaine, tuple(zip(JOURS_SEMAINE, (2, 2, 2, 2, 2, 3, 3))))

    def test_descriptif_regroupe_les_jours(self):
        self.assertEqual(rythme(heures=(2, 2, 2, 2, 2, 3, 3)).descriptif,
                         "16 h par semaine : 2 h les lundi, mardi, mercredi, jeudi et vendredi, 3 h les samedi et dimanche")
        self.assertEqual(rythme(heures=(0, 0, 0, 0, 0, 4, 0)).descriptif, "4 h par semaine : 4 h le samedi")

    def test_sept_jours_obligatoires(self):
        with self.assertRaisesRegex(ReglagesInvalides, "7 valeurs"):
            rythme(heures=(2, 2))

    def test_heures_negatives_ou_nulles_refusees(self):
        with self.assertRaisesRegex(ReglagesInvalides, "rythme « r » : heures négatives"):
            rythme(heures=(-1, 0, 0, 0, 0, 0, 0))
        with self.assertRaisesRegex(ReglagesInvalides, "rythme « r » : aucune heure"):
            rythme(heures=(0,) * 7)

    def test_code_obligatoire(self):
        with self.assertRaisesRegex(ReglagesInvalides, "code de rythme manquant"):
            rythme(code=" ")


class TestReglagesParDefaut(unittest.TestCase):
    def test_valeurs_actuelles(self):
        r = Reglages()
        self.assertEqual((r.projets_par_portfolio, r.heures_par_module, r.delai_ouverture_semaines, r.jour_ouverture),
                         (10, 8, 2, 0))
        self.assertEqual((r.heure_debut, r.heure_fin, r.fuseau), ("18:30", "20:30", "Africa/Abidjan"))
        self.assertEqual((r.parcours_pilote, r.formateur), (TITRE_LANCEMENT, "Administrator"))
        self.assertIsNone(r.ouverture_lancement)
        self.assertIsNone(r.fermeture_lancement)
        self.assertEqual([(c.nom, c.poids) for c in r.bareme],
                         [("Fonctionnel", 40), ("Qualité & tests", 25), ("Architecture", 15), ("Sécurité", 10),
                          ("Documentation", 10)])
        self.assertIn("Tests automatisés, couverture ≥ 70 %", r.exigences_communes)
        self.assertEqual([(x.code, x.heures) for x in r.rythmes], [("standard", 12), ("intensif", 16)])

    def test_places_par_cohorte(self):
        self.assertEqual(Reglages().places_par_cohorte, 30)
        with self.assertRaisesRegex(ReglagesInvalides, "places_par_cohorte doit être positif"):
            Reglages(places_par_cohorte=0)

    def test_exercices_par_defaut(self):
        r = Reglages()
        self.assertEqual((r.questions_par_quiz, r.tentatives_max, r.score_min, r.delai_exercices_minutes),
                         (5, 3, 100, 60))

    def test_immuable(self):
        with self.assertRaises(dataclasses.FrozenInstanceError):
            Reglages().heures_par_module = 4


class TestInvariantsReglages(unittest.TestCase):
    def test_bareme_doit_totaliser_100(self):
        with self.assertRaisesRegex(ReglagesInvalides, "barème : total 90 % au lieu de 100 %"):
            Reglages(bareme=(CritereBareme("A", 50), CritereBareme("B", 40)))

    def test_poids_negatif_refuse(self):
        with self.assertRaisesRegex(ReglagesInvalides, "barème : poids négatif pour « B »"):
            Reglages(bareme=(CritereBareme("A", 110), CritereBareme("B", -10)))

    def test_au_moins_un_rythme(self):
        with self.assertRaisesRegex(ReglagesInvalides, "au moins un rythme"):
            Reglages(rythmes=())

    def test_codes_de_rythme_uniques(self):
        with self.assertRaisesRegex(ReglagesInvalides, "code de rythme « r » en double"):
            Reglages(rythmes=(rythme(), rythme()))

    def test_seance_coherente(self):
        with self.assertRaisesRegex(ReglagesInvalides, "la séance doit finir après son début"):
            Reglages(heure_debut="20:30", heure_fin="18:30")

    def test_format_heure(self):
        with self.assertRaisesRegex(ReglagesInvalides, "heure « 25:00 » invalide"):
            Reglages(heure_debut="25:00", heure_fin="26:00")

    def test_valeurs_positives(self):
        for champ in ("projets_par_portfolio", "heures_par_module"):
            with self.subTest(champ=champ), self.assertRaisesRegex(ReglagesInvalides, f"{champ} doit être positif"):
                Reglages(**{champ: 0})
        with self.assertRaisesRegex(ReglagesInvalides, "delai_ouverture_semaines ne peut pas être négatif"):
            Reglages(delai_ouverture_semaines=-1)

    def test_reglages_d_exercices_coherents(self):
        for champ in ("questions_par_quiz", "tentatives_max"):
            with self.subTest(champ=champ), self.assertRaisesRegex(ReglagesInvalides, f"{champ} doit être positif"):
                Reglages(**{champ: 0})
        for score in (0, 101):
            with self.subTest(score=score), self.assertRaisesRegex(ReglagesInvalides, "score_min entre 1 et 100"):
                Reglages(score_min=score)
        with self.assertRaisesRegex(ReglagesInvalides, "delai_exercices_minutes ne peut pas être négatif"):
            Reglages(delai_exercices_minutes=-5)

    def test_jour_ouverture_valide(self):
        with self.assertRaisesRegex(ReglagesInvalides, "jour_ouverture"):
            Reglages(jour_ouverture=7)

    def test_textes_obligatoires(self):
        for champ in ("parcours_pilote", "formateur", "fuseau"):
            with self.subTest(champ=champ), self.assertRaisesRegex(ReglagesInvalides, f"{champ} manquant"):
                Reglages(**{champ: ""})


class TestSourcePyodide(unittest.TestCase):
    """L'atelier de code charge son interpréteur Python depuis une adresse réglable.

    Un établissement sans accès au CDN, ou qui veut figer la version pour une promotion entière,
    doit pouvoir servir Pyodide depuis son propre domaine sans toucher au code.
    """

    def test_valeur_par_defaut(self):
        self.assertTrue(Reglages().source_pyodide.startswith("https://"))
        self.assertTrue(Reglages().source_pyodide.endswith("/"))

    def test_une_adresse_locale_est_acceptee(self):
        adresse = "/assets/openlab_academy/pyodide/"
        self.assertEqual(Reglages(source_pyodide=adresse).source_pyodide, adresse)

    def test_une_adresse_sans_barre_finale_est_refusee(self):
        """Le code concatène « pyodide.js » : sans la barre, le chargement échoue à l'ouverture."""
        with self.assertRaisesRegex(ReglagesInvalides, "source_pyodide"):
            Reglages(source_pyodide="https://exemple.test/pyodide/v0.28.3/full")

    def test_une_adresse_sans_schema_sur_est_refusee(self):
        for adresse in ("http://exemple.test/pyodide/", "javascript:alert(1)/", "ftp://x/y/"):
            with self.subTest(adresse=adresse), self.assertRaisesRegex(ReglagesInvalides, "source_pyodide"):
                Reglages(source_pyodide=adresse)

    def test_une_adresse_vide_est_refusee(self):
        with self.assertRaisesRegex(ReglagesInvalides, "source_pyodide"):
            Reglages(source_pyodide="   ")


class TestRechercheRythme(unittest.TestCase):
    def test_par_code(self):
        self.assertEqual(Reglages().rythme("intensif").heures, 16)

    def test_code_inconnu(self):
        with self.assertRaisesRegex(ReglagesInvalides, r"rythme « turbo » inconnu : \['standard', 'intensif'\]"):
            Reglages().rythme("turbo")


class TestReglagesExercices(unittest.TestCase):
    def test_tires_des_reglages_de_la_plateforme(self):
        e = Reglages(delai_exercices_minutes=45, tentatives_max=2, score_min=80).exercices
        self.assertEqual((e.delai_minutes, e.tentatives_max, e.score_min), (45, 2, 80))

    def test_delai_negatif_refuse(self):
        with self.assertRaisesRegex(ReglagesInvalides, "delai_exercices_minutes ne peut pas être négatif"):
            ReglagesExercices(delai_minutes=-1, tentatives_max=3, score_min=100)

    def test_tentatives_positives(self):
        with self.assertRaisesRegex(ReglagesInvalides, "tentatives_max doit être positif"):
            ReglagesExercices(delai_minutes=60, tentatives_max=0, score_min=100)

    def test_score_entre_1_et_100(self):
        for valeur in (0, 101):
            with self.subTest(valeur), self.assertRaisesRegex(ReglagesInvalides, "score_min entre 1 et 100"):
                ReglagesExercices(delai_minutes=60, tentatives_max=3, score_min=valeur)
