"""Garde-fou des suites qui traversent l'installation : le banc ne doit pas sortir changé d'un test.

Un test qui éprouve l'installation écrit sur des documents uniques — l'écran de réglages, la cohorte
de lancement, la devise, la page d'accueil du bureau — qu'aucune fixture ne peut remplacer. Il compte
donc sur le `frappe.db.rollback()` de son `tearDown`. Il suffit qu'une validation se glisse dans le
même passage pour que ce filet disparaisse : le site a perdu ainsi sa cohorte « Promo 1 », ses quatre
réglages de lancement et son parcours au catalogue, pendant une suite qui s'est déclarée verte.

Ce mélange interdit donc la validation pendant le test, relève l'état du lancement avant, et le
vérifie après l'annulation. Une fuite devient rouge au lieu d'abîmer le site en silence.
"""
from unittest import mock

import frappe

REGLAGES = "Reglages OpenLab Academy"
CHAMPS_LANCEMENT = ("parcours_pilote", "phase_lancement", "lancement_initialise", "ouverture_lancement",
                    "fermeture_lancement")


def etat_du_lancement() -> dict:
    """Ce que les suites d'installation touchent et que le site ne peut pas perdre."""
    reglages = frappe.get_single(REGLAGES)
    return {
        "reglages": {champ: str(reglages.get(champ)) for champ in CHAMPS_LANCEMENT},
        "parcours_lancement": sorted(ligne.cours or "" for ligne in reglages.get("parcours_lancement")),
        "parcours_limites": sorted(frappe.get_all("LMS Course", {"acces_limite_cohorte": 1},
                                                  ["name", "title", "published"], as_list=True)),
        "cohortes": sorted(frappe.get_all("LMS Batch", {"title": ["like", "Promo 1 %"]},
                                          ["name", "title", "published", "start_date", "end_date"],
                                          as_list=True)),
        "rattachements": sorted(frappe.get_all("Batch Course", {"parenttype": "LMS Batch"},
                                               ["parent", "course"], as_list=True)),
        "inscrits_cohortes": sorted(frappe.get_all("LMS Batch Enrollment", ["batch", "member"], as_list=True)),
        "devise": frappe.db.get_value("Currency", "XOF", ["enabled", "symbol", "fraction_units"]),
        "accueil_bureau": frappe.db.get_default("desktop:home_page"),
        "lms_installe": frappe.db.get_value("Installed Application", {"app_name": "lms"}, "is_setup_complete"),
    }


class SansAbimerLeBanc:
    """À mélanger devant `FrappeTestCase` : validation interdite, état du lancement vérifié après coup."""

    def setUp(self):
        super().setUp()
        validation = mock.patch.object(frappe.db, "commit")
        validation.start()
        self.addCleanup(validation.stop)
        self.banc_avant = etat_du_lancement()

    def tearDown(self):
        super().tearDown()
        frappe.db.rollback()
        frappe.clear_cache(doctype=REGLAGES)
        self.assertEqual(etat_du_lancement(), self.banc_avant,
                         "ce test a changé le lancement du site : une validation a échappé au rollback")
