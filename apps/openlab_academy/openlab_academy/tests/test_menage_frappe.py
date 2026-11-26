"""Le filet qui empêche un parcours d'essai de rester dans le catalogue du banc."""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.reglages import Reglages
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests import menage
from openlab_academy.tests.fabriques import parcours

TITRE = "Parcours jetable du menage"


class TestEffacerJetables(FrappeTestCase):
    def tearDown(self):
        menage.effacer_jetables()
        frappe.db.rollback()

    def test_un_parcours_valide_ne_survit_pas_a_son_module(self):
        """Le cas réel : un point d'entrée a validé, donc le rollback ne suffit plus."""
        cours = menage.jetable(DepotFrappe(commit=True, reglages=Reglages()).creer(parcours(title=TITRE)))
        self.assertTrue(frappe.db.exists("LMS Course", cours))

        menage.effacer_jetables()

        self.assertFalse(frappe.db.exists("LMS Course", cours))
        self.assertEqual(frappe.get_all("Course Lesson", filters={"course": cours}), [])
        self.assertEqual(frappe.get_all("Course Chapter", filters={"course": cours}), [])
        self.assertEqual(frappe.get_all("LMS Quiz", filters={"course": cours}), [])
        self.assertEqual(frappe.get_all("LMS Assignment", filters={"course": cours}), [])

    def test_un_parcours_deja_disparu_ne_fait_pas_echouer_le_menage(self):
        menage.jetable("parcours-qui-n-a-jamais-existe")

        menage.effacer_jetables()  # ne lève pas

    def test_le_menage_vide_sa_liste(self):
        menage.jetable(DepotFrappe(commit=True, reglages=Reglages()).creer(parcours(title=TITRE)))

        menage.effacer_jetables()
        menage.effacer_jetables()  # le second passage n'a plus rien à faire

        self.assertEqual(menage._jetables, [])
