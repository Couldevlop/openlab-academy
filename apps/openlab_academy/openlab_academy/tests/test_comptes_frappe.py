"""L'atelier de comptes : la seule fabrique de compte apprenant de la plateforme.

Elle existait déjà, au milieu d'un point d'entrée d'administration (`entrypoints/gratuites.py`).
L'inscription publique en avait besoin aussi, et deux fabriques auraient fini par diverger sur ce
qui compte le plus : la longueur minimale du mot de passe, le rôle accordé, et le fait qu'un compte
existant ne soit jamais réinitialisé.

Ce dernier point est le test qui compte. Une fabrique qui réinitialise en silence fait perdre son
accès à quelqu'un qui n'a rien demandé, et depuis une route publique elle deviendrait un outil de
reprise de compte : il suffirait de connaître l'adresse d'un apprenant pour lui en chasser.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.infrastructure.comptes_frappe import (LONGUEUR_MINIMALE, compte_existe, creer,
                                                           lien_de_premiere_connexion)

ROLE_APPRENANT = "LMS Student"


def _empreinte_du_mot_de_passe(adresse: str) -> str | None:
    """Ce que Frappe garde du mot de passe. Jamais le mot de passe lui-même."""
    lignes = frappe.db.sql("select `password` from `__Auth` where name=%s and doctype='User'",
                           (adresse,))
    return lignes[0][0] if lignes else None


class TestAtelierDeComptes(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        # Une adresse par test. `FrappeTestCase` annule la transaction à la fin de la *classe*, pas
        # de chaque test : un compte créé par l'un existe encore pour le suivant, et celui qui
        # attend une création fraîche recevrait « existe déjà ».
        self.adresse = f"atelier-{self._testMethodName}@exemple.ci".replace("_", "-")

    def test_un_compte_nait_actif_avec_le_role_apprenant(self):
        adresse, cree = creer(self.adresse, "Kone")
        self.assertTrue(cree)
        self.assertEqual(adresse, self.adresse)
        self.assertEqual(frappe.db.get_value("User", adresse, "enabled"), 1)
        self.assertIn(ROLE_APPRENANT, frappe.get_roles(adresse))

    def test_un_compte_existant_est_rendu_sans_etre_reinitialise(self):
        creer(self.adresse, "Kone")
        empreinte = _empreinte_du_mot_de_passe(self.adresse)
        adresse, cree = creer(self.adresse.upper(), "Kone")
        self.assertFalse(cree)
        self.assertEqual(adresse, self.adresse)
        self.assertEqual(_empreinte_du_mot_de_passe(adresse), empreinte)

    def test_une_adresse_connue_se_reconnait_quelle_que_soit_la_casse(self):
        creer(self.adresse, "Kone")
        self.assertTrue(compte_existe(self.adresse.upper()))

    def test_une_adresse_inconnue_n_existe_pas(self):
        self.assertFalse(compte_existe("jamais.vue@exemple.ci"))

    def test_un_compte_sans_adresse_ou_sans_nom_est_refuse(self):
        """Les deux champs sont la seule identite du compte : aucun des deux n'est facultatif."""
        with self.assertRaises(frappe.ValidationError):
            creer("   ", "Kone")
        with self.assertRaises(frappe.ValidationError):
            creer(self.adresse, "   ")

    def test_un_mot_de_passe_trop_court_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            creer("essai.court@exemple.ci", "Kone", mot_de_passe="1" * (LONGUEUR_MINIMALE - 1))

    def test_le_lien_de_premiere_connexion_porte_une_cle(self):
        creer(self.adresse, "Kone")
        lien = lien_de_premiere_connexion(self.adresse, heures=72)
        self.assertIn("/update-password?key=", lien)
        self.assertTrue(frappe.db.get_value("User", self.adresse, "reset_password_key"))

    def test_le_lien_d_un_compte_inconnu_est_refuse(self):
        with self.assertRaises(frappe.DoesNotExistError):
            lien_de_premiere_connexion("jamais.vue@exemple.ci", heures=72)
