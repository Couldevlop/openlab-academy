"""La fiche Vitrine : la FAQ de l'accueil, préremplie une fois puis laissée à la console."""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.vitrine import FAQ_INITIALE
from openlab_academy.infrastructure import vitrine_frappe


class TestLaFicheVitrine(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.set("questions", [])
        doc.save(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_preparer_remplit_une_vitrine_vide(self):
        vitrine_frappe.preparer()
        lignes = frappe.get_single(vitrine_frappe.DOCTYPE).questions
        self.assertEqual([r.question for r in lignes], [q.question for q in FAQ_INITIALE])

    def test_preparer_ne_touche_pas_une_faq_deja_saisie(self):
        """Une réponse réécrite dans la console survit à la migration suivante."""
        vitrine_frappe.preparer()
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.questions[0].reponse = "Réécrite à la main."
        doc.save(ignore_permissions=True)
        vitrine_frappe.preparer()
        lignes = frappe.get_single(vitrine_frappe.DOCTYPE).questions
        self.assertEqual(lignes[0].reponse, "Réécrite à la main.")
        self.assertEqual(len(lignes), len(FAQ_INITIALE))

    def test_un_invite_lit_les_questions(self):
        vitrine_frappe.preparer()
        frappe.set_user("Guest")
        questions = vitrine_frappe.questions()
        self.assertEqual(len(questions), len(FAQ_INITIALE))
        self.assertTrue(questions[0].question)
        self.assertFalse(questions[-1].publiee)

    def test_une_vitrine_vide_ne_donne_aucune_question(self):
        frappe.set_user("Guest")
        self.assertEqual(vitrine_frappe.questions(), [])
