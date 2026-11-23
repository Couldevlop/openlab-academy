"""De la fiche anonyme jusqu'au cours, par les routes et les courriels réels.

Les autres suites éprouvent chaque pièce. Celle-ci éprouve la chaîne : un visiteur qui n'a rien,
une demande postée, un courriel déposé, le jeton lu **dans ce courriel** et non en base, le clic, le
compte, l'inscription, et le second courriel.

Deux propriétés ne se voient qu'ici. Le jeton qui circule est bien celui que la personne reçoit —
une suite qui le lirait en base passerait même si le courriel partait vide. Et l'apprenant n'est
jamais soumis au second facteur : l'exiger de lui ferait dépendre chaque inscription d'un téléphone,
sans rien protéger de plus qu'un compte qui n'ouvre que ses propres cours.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.deuxieme_facteur import ROLE_APPRENANT
from openlab_academy.entrypoints.site_api import confirmer_demande, demander_inscription
from openlab_academy.infrastructure import deuxieme_facteur_frappe as second
from openlab_academy.infrastructure.demandes_frappe import DOCTYPE
from openlab_academy.tests.test_courriels_inscription import _un_compte_sortant
from openlab_academy.tests.test_site_api_demande import (_inscriptions, _jeton_du_dernier_courriel,
                                                         _sans_validation, _un_parcours)

GABARIT_APPRENANT = "bout-en-bout-{0}@exemple.ci"


class TestLeParcoursComplet(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        _un_compte_sortant()
        _inscriptions(True)
        self.parcours = _un_parcours()
        frappe.db.delete(DOCTYPE)
        frappe.db.delete("Email Queue")
        frappe.cache().delete_keys("rate-limit-*")
        _sans_validation(self)
        # Une adresse par test : `FrappeTestCase` annule la transaction à la fin de la *classe*,
        # pas de chaque test. Un compte créé par l'un existerait encore pour le suivant, qui
        # prendrait alors la branche « compte existant » et ne mesurerait plus la création.
        self.apprenant = GABARIT_APPRENANT.format(self._testMethodName.replace("_", "-"))

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_d_une_fiche_anonyme_jusqu_au_cours(self):
        frappe.set_user("Guest")
        self.assertEqual(demander_inscription(self.parcours, "Kone", self.apprenant), {"recu": True})
        # Aucun compte à ce stade : c'est toute la protection du chemin.
        frappe.set_user("Administrator")
        self.assertFalse(frappe.db.exists("User", self.apprenant))

        jeton = _jeton_du_dernier_courriel()
        frappe.set_user("Guest")
        reponse = confirmer_demande(jeton)

        frappe.set_user("Administrator")
        self.assertTrue(frappe.db.exists("User", self.apprenant))
        self.assertEqual(frappe.db.get_value("User", self.apprenant, "enabled"), 1)
        self.assertTrue(frappe.db.exists("LMS Enrollment",
                                         {"member": self.apprenant, "course": self.parcours}))
        self.assertIn(self.parcours, reponse["destination"])
        # Deux courriels, et deux seulement : la confirmation, puis l'accueil.
        self.assertEqual(frappe.db.count("Email Queue"), 2)
        self.assertEqual(frappe.db.get_value(DOCTYPE, {"courriel": self.apprenant}, "statut"),
                         "confirmee")

    def test_aucun_courriel_du_parcours_ne_porte_de_secret(self):
        """« password » n'est pas cherché seul : `/update-password` est la route de Frappe où la
        personne *choisit* son mot de passe, et son nom n'est pas un secret. Ce qui est interdit,
        c'est un mot de passe, un secret TOTP, ou le champ qui en porte un."""
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        frappe.set_user("Administrator")
        for ligne in frappe.get_all("Email Queue", fields=["message"]):
            corps = ligne.message.lower()
            for interdit in ("mot de passe", "otpauth://", "new_password"):
                with self.subTest(interdit=interdit):
                    self.assertNotIn(interdit, corps)

    def test_l_apprenant_n_est_jamais_soumis_au_second_facteur(self):
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        frappe.set_user("Administrator")
        self.assertIn(ROLE_APPRENANT, frappe.get_roles(self.apprenant))
        self.assertNotIn(ROLE_APPRENANT, second.reglage().roles)
        self.assertNotEqual(frappe.db.get_value("Role", ROLE_APPRENANT, "two_factor_auth"), 1)

    def test_le_lien_de_premiere_connexion_mene_a_la_page_de_mot_de_passe(self):
        """Le compte naît sans mot de passe connu de personne : ce lien est la seule entrée."""
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        frappe.set_user("Administrator")
        accueil = frappe.get_all("Email Queue", fields=["message"],
                                 order_by="creation desc")[0].message
        self.assertIn("update-password", accueil.replace("=\r\n", "").replace("=3D", "="))
        self.assertTrue(frappe.db.get_value("User", self.apprenant, "reset_password_key"))
