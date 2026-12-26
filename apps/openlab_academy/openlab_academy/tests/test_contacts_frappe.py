"""Le téléphone d'un contact ne se lit pas sans droit sur ce contact.

Frappe 15 rend le numéro de n'importe quel contact à tout compte connecté : sa condition vérifie qu'un lien
existe quelque part, pas qu'il appartient au contact demandé. La version 16 est corrigée, la 15 ne l'est pas.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy import hooks
from openlab_academy.entrypoints import contacts

METHODE = "frappe.core.doctype.sms_settings.sms_settings.get_contact_number"
CURIEUX = "contacts.curieux@essai.test"
NUMERO = "+2250700000001"


class TestTelephoneDesContacts(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        if not frappe.db.exists("User", CURIEUX):
            frappe.get_doc({"doctype": "User", "email": CURIEUX, "first_name": "Curieux", "enabled": 1,
                            "send_welcome_email": 0, "roles": [{"role": "LMS Student"}]}).insert(ignore_permissions=True)
        self.contact = self.creer("Avec lien", links=[{"link_doctype": "User", "link_name": "Administrator"}])
        self.isole = self.creer("Sans lien")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def creer(self, prenom, **champs):
        return frappe.get_doc({"doctype": "Contact", "first_name": prenom,
                               "phone_nos": [{"phone": NUMERO, "is_primary_mobile_no": 1}],
                               **champs}).insert(ignore_permissions=True).name

    def test_la_methode_de_frappe_est_remplacee(self):
        self.assertEqual(hooks.override_whitelisted_methods[METHODE],
                         "openlab_academy.entrypoints.contacts.get_contact_number")
        self.assertIn(contacts.get_contact_number, frappe.whitelisted)
        self.assertNotIn(contacts.get_contact_number, frappe.guest_methods)

    def test_un_apprenant_ne_lit_pas_le_numero_d_autrui(self):
        frappe.set_user(CURIEUX)
        with self.assertRaises(frappe.PermissionError):
            contacts.get_contact_number(self.contact, "User", "Administrator")

    def test_un_agent_habilite_lit_le_numero_du_contact_lie(self):
        self.assertEqual(contacts.get_contact_number(self.contact, "User", "Administrator"), NUMERO)

    def test_un_contact_sans_ce_lien_ne_rend_rien(self):
        self.assertEqual(contacts.get_contact_number(self.isole, "User", "Administrator"), "")
