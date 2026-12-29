"""Changer les dates d'une promotion depuis l'administration, ou depuis le bureau : même effet."""
import datetime

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.cohorte import Cohorte
from openlab_academy.domain.reglages import Reglages
from openlab_academy.entrypoints import promotions_api
from openlab_academy.infrastructure.depot_cohortes_frappe import DepotCohortesFrappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.garde_banc import SansAbimerLeBanc

AUJOURD_HUI = datetime.date.today()
APPRENANT = "apprenant.promotions@example.com"
EVALUATEUR = "evaluateur.promotions@example.com"


def jour(n: int) -> datetime.date:
    return AUJOURD_HUI + datetime.timedelta(days=n)


class TestPromotionsApi(SansAbimerLeBanc, FrappeTestCase):
    def setUp(self):
        super().setUp()
        p = parcours(title="Parcours dates de promotion test", acces_limite_a_la_cohorte=True)
        self.cours = DepotFrappe(commit=False).creer(p)
        self.lot = DepotCohortesFrappe().creer(Cohorte.fenetre(p, jour(-60), Reglages()))

    def tearDown(self):
        frappe.set_user("Administrator")
        super().tearDown()

    def changer(self, debut, fin):
        return promotions_api.changer_dates(self.lot, debut.isoformat(), fin.isoformat())

    def publie(self):
        return frappe.db.get_value("LMS Course", self.cours, "published")

    def details(self):
        return frappe.db.get_value("LMS Batch", self.lot, "batch_details")

    def test_la_liste_montre_les_promotions_publiees(self):
        vue = {p["nom"]: p for p in promotions_api.promotions()}
        self.assertEqual(vue[self.lot]["debut"], jour(-60).isoformat())
        self.assertTrue(vue[self.lot]["acces_libre"])
        frappe.db.set_value("LMS Batch", self.lot, "published", 0)
        self.assertNotIn(self.lot, {p["nom"] for p in promotions_api.promotions()})

    def test_les_dates_et_la_phrase_changent_ensemble(self):
        rendu = self.changer(jour(10), jour(50))
        self.assertEqual((rendu["debut"], rendu["fin"]), (jour(10).isoformat(), jour(50).isoformat()))
        self.assertEqual(DepotCohortesFrappe().dates(self.lot), (jour(10), jour(50)))
        self.assertIn(f"{jour(10):%d/%m/%Y} au {jour(50):%d/%m/%Y}", self.details())

    def test_depuis_le_bureau_la_phrase_suit_aussi(self):
        lot = frappe.get_doc("LMS Batch", self.lot)
        lot.start_date, lot.end_date = jour(1), jour(9)
        lot.save()
        self.assertIn(f"{jour(1):%d/%m/%Y} au {jour(9):%d/%m/%Y}", self.details())

    def test_un_detail_reecrit_a_la_main_est_garde(self):
        frappe.db.set_value("LMS Batch", self.lot, "batch_details", "<p>Promotion des boursiers.</p>")
        self.changer(jour(1), jour(9))
        self.assertIn("Promotion des boursiers.", self.details())

    def test_prolonger_une_promotion_finie_rend_le_parcours_au_catalogue(self):
        frappe.db.set_value("LMS Course", self.cours, "published", 0)
        self.changer(jour(-60), jour(-2))
        self.assertEqual(self.publie(), 0)
        self.changer(jour(-60), jour(5))
        self.assertEqual(self.publie(), 1)

    def test_un_autre_role_change_les_dates_sans_publier_le_parcours(self):
        self.changer(jour(-60), jour(-2))
        frappe.db.set_value("LMS Course", self.cours, "published", 0)
        if not frappe.db.exists("User", EVALUATEUR):
            frappe.get_doc({"doctype": "User", "email": EVALUATEUR, "first_name": "Eval",
                            "send_welcome_email": 0}).insert(ignore_permissions=True)
        frappe.get_doc("User", EVALUATEUR).add_roles("Batch Evaluator")
        frappe.set_user(EVALUATEUR)
        lot = frappe.get_doc("LMS Batch", self.lot)
        lot.end_date = jour(5)
        lot.save(ignore_permissions=True)
        self.assertEqual(DepotCohortesFrappe().dates(self.lot)[1], jour(5))
        self.assertEqual(self.publie(), 0)

    def test_un_parcours_retire_a_la_main_reste_retire(self):
        self.changer(jour(-5), jour(5))
        frappe.db.set_value("LMS Course", self.cours, "published", 0)
        self.changer(jour(-5), jour(20))
        self.assertEqual(self.publie(), 0)

    def test_dates_incoherentes_ou_promotion_inconnue_refusees(self):
        with self.assertRaisesRegex(frappe.ValidationError, "suivre"):
            self.changer(jour(9), jour(1))
        with self.assertRaisesRegex(frappe.ValidationError, "n'existe pas"):
            promotions_api.changer_dates("promotion-inconnue", jour(1).isoformat(), jour(9).isoformat())

    def test_reserve_a_l_administrateur(self):
        if not frappe.db.exists("User", APPRENANT):
            frappe.get_doc({"doctype": "User", "email": APPRENANT, "first_name": "Promo",
                            "send_welcome_email": 0}).insert(ignore_permissions=True)
        for personne in (APPRENANT, "Guest"):
            frappe.set_user(personne)
            with self.assertRaises(frappe.PermissionError):
                promotions_api.promotions()
            with self.assertRaises(frappe.PermissionError):
                self.changer(jour(1), jour(9))
