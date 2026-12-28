"""La fiche Vitrine : la FAQ de l'accueil, préremplie une fois puis laissée à la console."""
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.vitrine import ASSISTANCE_INITIALE, FAQ_INITIALE
from openlab_academy.infrastructure import vitrine_frappe


class TestLaFicheVitrine(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.set("questions", [])
        doc.faq_preremplie = 0
        doc.courriel_assistance = ""
        doc.save(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_preparer_remplit_une_vitrine_vide(self):
        vitrine_frappe.preparer()
        lignes = frappe.get_single(vitrine_frappe.DOCTYPE).questions
        self.assertEqual([r.question for r in lignes], [q.question for q in FAQ_INITIALE])

    def test_preparer_pose_l_adresse_d_assistance_sans_ecraser_celle_de_la_console(self):
        vitrine_frappe.preparer()
        self.assertEqual(vitrine_frappe.courriel_assistance(), ASSISTANCE_INITIALE)
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.update({"faq_preremplie": 0, "courriel_assistance": "aide@openlab.test"})
        doc.save(ignore_permissions=True)
        vitrine_frappe.preparer()
        self.assertEqual(vitrine_frappe.courriel_assistance(), "aide@openlab.test")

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

    def test_une_faq_videe_dans_la_console_reste_vide(self):
        """Vider la FAQ est un choix : la migration suivante ne la regarnit pas."""
        vitrine_frappe.preparer()
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.set("questions", [])
        doc.save(ignore_permissions=True)
        vitrine_frappe.preparer()
        self.assertEqual(frappe.get_single(vitrine_frappe.DOCTYPE).questions, [])

    def test_une_faq_deja_saisie_est_marquee_sans_etre_touchee(self):
        """Un site qui avait sa FAQ avant la case la garde telle quelle, et la case se coche."""
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.append("questions", {"question": "Q ?", "reponse": "R.", "ordre": 1, "publiee": 1})
        doc.save(ignore_permissions=True)
        vitrine_frappe.preparer()
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        self.assertEqual([r.question for r in doc.questions], ["Q ?"])
        self.assertTrue(doc.faq_preremplie)

    def test_sans_table_migree_l_accueil_n_a_pas_de_faq(self):
        """Un site pas encore migré sert son accueil sans FAQ, pas une erreur 500."""
        absente = frappe.db.ProgrammingError(1146, "Table 'tabQuestion Frequente OpenLab' doesn't exist")
        with mock.patch.object(frappe.db, "table_exists", return_value=False), \
                mock.patch.object(frappe, "get_all", side_effect=absente):
            self.assertEqual(vitrine_frappe.questions(), [])
