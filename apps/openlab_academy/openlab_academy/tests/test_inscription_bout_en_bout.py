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
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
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


TITRE_PAYANT = "Parcours d essai payant des demandes"


def _un_parcours_payant() -> str:
    """Un parcours payant complet : tarif du jour et cohorte ouverte.

    Sans tarif, l'offre repond « pas encore ouvert » et rien ne s'eprouve. Sans cohorte d'accueil,
    l'inscription n'a nulle part ou aller.
    """
    cours = frappe.db.get_value("LMS Course", {"title": TITRE_PAYANT})
    if not cours:
        cours = frappe.get_doc({"doctype": "LMS Course", "title": TITRE_PAYANT, "published": 1,
                                "short_introduction": "i", "description": "d",
                                "instructors": [{"instructor": "Administrator"}]}
                               ).insert(ignore_permissions=True).name
    doc = frappe.get_doc("LMS Course", cours)
    doc.published = 1
    doc.set(CHAMP_GRATUIT, 0)
    doc.save(ignore_permissions=True)
    if not frappe.db.exists("Tarif Parcours OpenLab", cours):
        frappe.get_doc({"doctype": "Tarif Parcours OpenLab", "cours": cours,
                        "frais_inscription": 10000, "prix_une_fois": 100000,
                        "prix_deux_tranches": 110000, "prix_mensuel": 120000}
                       ).insert(ignore_permissions=True)
    aujourd_hui = frappe.utils.getdate()
    cohorte = frappe.db.get_value("LMS Batch", {"title": TITRE_PAYANT + " — cohorte"})
    if not cohorte:
        cohorte = frappe.get_doc({
            "doctype": "LMS Batch", "title": TITRE_PAYANT + " — cohorte", "published": 1,
            "medium": "Online", "start_date": frappe.utils.add_days(aujourd_hui, 7),
            "end_date": frappe.utils.add_days(aujourd_hui, 97),
            "start_time": "18:00:00", "end_time": "20:00:00", "timezone": "Africa/Abidjan",
            "description": "Cohorte d essai", "batch_details": "<p>Essai</p>",
            "instructors": [{"instructor": "Administrator"}], "courses": [{"course": cours}],
            "allow_self_enrollment": 1, "seat_count": 20, "certification": 1, "evaluation": 1,
        }).insert(ignore_permissions=True).name
    return cours


class TestLeCheminPayant(FrappeTestCase):
    """Un parcours payant, confirme depuis une demande anonyme.

    C'est ici qu'un contournement de paiement se verrait. Le cas d'usage passe par le port
    d'inscription, qui passe lui-meme par `InscrireAuParcours` : un parcours payant y ouvre sa
    cohorte et son dossier. Une inscription directe au parcours, elle, aurait donne l'acces sans
    aucun dossier — et donc sans jamais rien a payer.
    """

    def setUp(self):
        frappe.set_user("Administrator")
        _un_compte_sortant()
        _inscriptions(True)
        self.parcours = _un_parcours_payant()
        frappe.db.delete(DOCTYPE)
        frappe.db.delete("Email Queue")
        _sans_validation(self)
        self.apprenant = "payant-essai@exemple.ci"

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_un_parcours_payant_ouvre_sa_cohorte_et_son_dossier(self):
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        reponse = confirmer_demande(_jeton_du_dernier_courriel())

        frappe.set_user("Administrator")
        self.assertTrue(frappe.db.exists("User", self.apprenant))
        self.assertTrue(frappe.db.exists("LMS Batch Enrollment", {"member": self.apprenant}))
        self.assertTrue(frappe.db.exists("Dossier Paiement OpenLab",
                                         {"apprenant": self.apprenant, "cours": self.parcours}))
        # La destination mene au paiement, et non au cours : il n'est pas encore regle.
        self.assertNotIn("/lms/courses/", reponse["destination"])

    def test_l_inscription_porte_l_apprenant_comme_auteur(self):
        """Sans cela, la confirmation echoue des qu'un parcours a une cohorte.

        Une confirmation venue d'un courriel s'execute en session `Guest`. Le LMS valide que
        l'auteur d'une inscription a une cohorte soit le membre lui-meme — ou quelqu'un qui
        l'encadre — et `ignore_permissions` ne leve pas cette regle : ce n'est pas un controle de
        droits, c'est une validation. Vu au navigateur, et invisible autrement : les appels directs
        d'une suite ne s'executent pas en `Guest`.
        """
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        frappe.set_user("Administrator")
        auteurs = frappe.get_all("LMS Batch Enrollment", {"member": self.apprenant}, pluck="owner")
        self.assertTrue(auteurs, "aucune inscription a la cohorte")
        for auteur in auteurs:
            with self.subTest(auteur=auteur):
                self.assertEqual(auteur, self.apprenant)
                self.assertNotEqual(auteur, "Guest")

    def test_la_session_revient_a_sa_place_apres_l_inscription(self):
        """On emprunte la session de l'apprenant ; on ne la garde pas."""
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        self.assertEqual(frappe.session.user, "Guest")
        frappe.set_user("Administrator")

    def test_aucun_acces_au_parcours_sans_dossier(self):
        """La preuve en negatif : s'il existe une inscription, il existe un dossier."""
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", self.apprenant)
        confirmer_demande(_jeton_du_dernier_courriel())
        frappe.set_user("Administrator")
        inscriptions = frappe.db.count("LMS Enrollment",
                                       {"member": self.apprenant, "course": self.parcours})
        dossiers = frappe.db.count("Dossier Paiement OpenLab",
                                   {"apprenant": self.apprenant, "cours": self.parcours})
        self.assertTrue(inscriptions == 0 or dossiers >= 1)
