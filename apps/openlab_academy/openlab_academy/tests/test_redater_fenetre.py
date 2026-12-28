import datetime
import unittest

from openlab_academy.application.redater_fenetre import RedaterFenetre

AUJOURD_HUI = datetime.date(2026, 11, 26)
DANS_UN_MOIS = datetime.date(2026, 12, 26)


class DepotFenetreEnMemoire:
    """Implémentation réelle du port DepotFenetre, en mémoire."""

    def __init__(self, fenetres=None):
        self.fenetres = dict(fenetres or {})  # cours -> (cohorte, debut, fin)
        self.ecritures = []

    def fenetre_de(self, cours):
        trouvee = self.fenetres.get(cours)
        return trouvee[0] if trouvee else None

    def dates(self, cohorte):
        for nom, debut, fin in self.fenetres.values():
            if nom == cohorte:
                return (debut, fin)
        return None

    def redater(self, cohorte, debut, fin):
        self.ecritures.append((cohorte, debut, fin))
        for cours, (nom, _, _) in list(self.fenetres.items()):
            if nom == cohorte:
                self.fenetres[cours] = (nom, debut, fin)


class TestRedaterFenetre(unittest.TestCase):
    def setUp(self):
        self.journal = []
        self.depot = DepotFenetreEnMemoire({"ia": ("Promo 1 — IA", AUJOURD_HUI, DANS_UN_MOIS)})
        self.cas = RedaterFenetre(self.depot, self.journal.append)

    def test_la_fenetre_suit_la_date_reglee(self):
        """Le cas qui manquait : la date d'ouverture reste réglable après la première ouverture."""
        nouvelle = datetime.date(2027, 1, 11)
        self.assertTrue(self.cas.executer("ia", nouvelle))
        self.assertEqual(self.depot.dates("Promo 1 — IA"), (nouvelle, datetime.date(2027, 2, 11)))
        self.assertIn("déplacée", self.journal[0])

    def test_la_fin_reglee_remplace_le_mois(self):
        debut, fin = datetime.date(2027, 2, 4), datetime.date(2027, 12, 31)
        self.assertTrue(self.cas.executer("ia", debut, fin))
        self.assertEqual(self.depot.dates("Promo 1 — IA"), (debut, fin))
        self.assertFalse(self.cas.executer("ia", debut, fin))

    def test_dates_deja_bonnes_n_ecrivent_rien(self):
        """L'écran de réglages s'enregistre pour trente raisons, une seule concerne la fenêtre."""
        self.assertFalse(self.cas.executer("ia", AUJOURD_HUI))
        self.assertEqual(self.depot.ecritures, [])
        self.assertEqual(self.journal, [])

    def test_sans_cohorte_rien_a_deplacer(self):
        """Parcours jamais ouvert : l'ouverture lira la même date, ce n'est pas une erreur."""
        self.assertFalse(self.cas.executer("jamais-ouvert", AUJOURD_HUI))
        self.assertEqual(self.depot.ecritures, [])

    def test_fenetre_d_un_mois_quelle_que_soit_la_date(self):
        for debut, fin in ((datetime.date(2027, 1, 31), datetime.date(2027, 2, 28)),
                           (datetime.date(2027, 2, 1), datetime.date(2027, 3, 1))):
            with self.subTest(debut=debut):
                self.assertTrue(self.cas.executer("ia", debut))
                self.assertEqual(self.depot.dates("Promo 1 — IA"), (debut, fin))
