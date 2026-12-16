import pathlib
from types import SimpleNamespace
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy import hooks
from openlab_academy.infrastructure.reglages_evaluation_frappe import ROLE
from openlab_academy.tests.menage import effacer_jetables
from openlab_academy.www import espace

GABARIT = pathlib.Path(espace.__file__).with_suffix(".html")


class TestPageEspace(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")

    def contexte(self, chemin="/espace/retour/C1"):
        context = frappe._dict()
        with mock.patch.object(frappe.local, "request", SimpleNamespace(path=chemin), create=True), \
                mock.patch.object(espace.frappe.db, "commit") as commit:
            espace.get_context(context)
        return context, commit

    def test_visiteur_renvoye_vers_la_connexion_puis_vers_la_page(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.Redirect):
            self.contexte("/espace/correcteur/C7")
        self.assertEqual(frappe.local.flags.redirect_location, "/login?redirect-to=%2Fespace%2Fcorrecteur%2FC7")

    def test_utilisateur_connecte_recoit_le_jeton_csrf_de_sa_session(self):
        frappe.set_user("Administrator")
        with mock.patch.object(espace, "version", return_value="42"):
            context, commit = self.contexte()
        self.assertEqual(context.csrf_token, frappe.sessions.get_csrf_token())
        self.assertEqual(context.version, "42")
        commit.assert_called_once()

    def test_droits_des_ecrans_selon_les_roles(self):
        """Seuls les liens des écrans sont masqués ; l'API refuse elle-même les rôles non habilités."""
        cas = {"Intendant OpenLab": {"intendance": True, "finances": False, "pilotage": False,
                                     "videos": False, "administration": False, "paiements": []},
               "System Manager": {"intendance": True, "finances": True, "pilotage": True,
                                  "videos": True, "administration": True, "paiements": []},
               ROLE: {"intendance": False, "finances": False, "pilotage": True,
                      "videos": False, "administration": False, "paiements": []},
               "LMS Student": {"intendance": False, "finances": False, "pilotage": False,
                               "videos": False, "administration": False, "paiements": []}}
        for role, attendu in cas.items():
            with self.subTest(role=role), mock.patch.object(espace.frappe, "get_roles", return_value=[role]):
                context, _ = self.contexte()
                self.assertEqual(context.droits, attendu)

    def test_parcours_avec_dossier_de_paiement_de_l_apprenant(self):
        """Lien « Mes paiements » de chaque parcours payant de l'apprenant, hors dossier dispensé."""
        from openlab_academy.tests.test_paiement_donnees_frappe import cours, dossier, utilisateur
        self.addCleanup(frappe.db.rollback)
        payant, dispense = cours("Parcours payant espace"), cours("Parcours dispensé espace")
        dossier(payant).db_insert()
        dossier(dispense, dispense=1).db_insert()
        frappe.set_user(utilisateur())
        context, _ = self.contexte()
        self.assertEqual(context.droits["paiements"], [{"cours": payant, "titre": "Parcours payant espace"}])

    def test_version_du_paquet_construit_ou_zero(self):
        with mock.patch.object(espace.os.path, "getmtime", return_value=1700000000.7):
            self.assertEqual(espace.version(), "1700000000")
        with mock.patch.object(espace.os.path, "getmtime", side_effect=FileNotFoundError):
            self.assertEqual(espace.version(), "0")

    def test_gabarit_sans_donnee_et_jeton_echappe(self):
        """OWASP A03 : le jeton est sérialisé en JSON échappé ; la page ne porte aucune donnée d'évaluation."""
        html = frappe.render_template(GABARIT.read_text(encoding="utf-8"),
                                      {"csrf_token": '</script><img src=x onerror=alert(1)>', "version": "1",
                                       "droits": {"intendance": True, "finances": False}})
        self.assertNotIn("</script><img", html)
        self.assertNotIn("<img", html)
        self.assertIn('/assets/openlab_academy/espace/espace.js?v=1', html)
        self.assertIn('/assets/openlab_academy/css/openlab.css', html)
        self.assertIn('<div id="espace"></div>', html)
        self.assertIn("window.espace_droits = {", html)
        self.assertIn('"intendance": true', html)
        self.assertIn('"finances": false', html)

    def test_page_sans_cache_et_routee(self):
        self.assertEqual(espace.no_cache, 1)
        self.assertIn({"from_route": "/espace/<path:app_path>", "to_route": "espace"}, hooks.website_route_rules)


def tearDownModule():
    """Les parcours d'essai ne restent pas dans le catalogue du banc, même si un point
    d'entrée a validé la transaction pendant un test."""
    effacer_jetables()
