"""Les dates d'une promotion : ce que l'administration peut demander, sans Frappe."""
import datetime
import unittest

from openlab_academy.application.promotions import ChangerDates, PromotionInconnue
from openlab_academy.domain.promotion import DatesInvalides, Promotion, dates_demandees, revient_au_catalogue

D = datetime.date


class FauxDepot:
    def __init__(self):
        self.p = Promotion("promo", "Promo 1", D(2026, 12, 28), D(2027, 1, 11), False, 3)
        self.ecritures = 0

    def trouver(self, nom):
        return self.p if nom == "promo" else None

    def enregistrer_dates(self, nom, debut, fin):
        self.ecritures += 1
        self.p = Promotion(nom, self.p.titre, debut, fin, False, 3)


class TestDates(unittest.TestCase):
    def test_deux_dates_iso(self):
        self.assertEqual(dates_demandees("2027-02-04", "2027-02-18"), (D(2027, 2, 4), D(2027, 2, 18)))

    def test_date_absente_ou_illisible_refusee(self):
        for debut, fin in (("", "2027-02-18"), ("2027-02-04", "bientôt"), (None, None)):
            with self.assertRaisesRegex(DatesInvalides, "date de début"):
                dates_demandees(debut, fin)

    def test_la_fin_suit_le_debut(self):
        for fin in ("2027-02-04", "2027-02-01"):
            with self.assertRaisesRegex(DatesInvalides, "suivre"):
                dates_demandees("2027-02-04", fin)

    def test_seule_une_promotion_finie_puis_prolongee_ramene_le_parcours(self):
        jour = D(2027, 2, 10)
        self.assertTrue(revient_au_catalogue(D(2027, 2, 9), jour, jour))
        self.assertFalse(revient_au_catalogue(jour, D(2027, 3, 1), jour))
        self.assertFalse(revient_au_catalogue(D(2027, 1, 1), D(2027, 2, 9), jour))


class TestChangerDates(unittest.TestCase):
    def test_les_nouvelles_dates_sont_enregistrees(self):
        depot = FauxDepot()
        p = ChangerDates(depot).executer("promo", "2027-02-04", "2027-02-18")
        self.assertEqual((p.debut, p.fin, depot.ecritures), (D(2027, 2, 4), D(2027, 2, 18), 1))

    def test_des_dates_inchangees_n_ecrivent_rien(self):
        depot = FauxDepot()
        ChangerDates(depot).executer("promo", "2026-12-28", "2027-01-11")
        self.assertEqual(depot.ecritures, 0)

    def test_promotion_inconnue(self):
        with self.assertRaises(PromotionInconnue):
            ChangerDates(FauxDepot()).executer("autre", "2027-02-04", "2027-02-18")
