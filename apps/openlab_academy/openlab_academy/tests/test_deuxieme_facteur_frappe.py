"""Le second facteur posé dans Frappe : réglages du site, drapeau des rôles, et le verrou d'accès.

Le test qui compte est celui qui refuse l'activation quand plus personne ne peut entrer. Un second
facteur mal posé ne se répare pas depuis l'écran qu'il vient de fermer.
"""
import unittest.mock

import frappe
import pyotp
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.deuxieme_facteur import (METHODE_PAR_DEFAUT, ROLES_PAR_DEFAUT, Reglage,
                                                     SecondFacteurInvalide)
from openlab_academy.entrypoints.securite import retirer_le_second_facteur_d_un_role
from openlab_academy.infrastructure import deuxieme_facteur_frappe as second

ROLE = "System Manager"
AUTRE_ROLE = "Course Creator"
# Le rôle que tout le monde porte, apprenants compris : voir le test qui le surveille.
TOUS = "All"


class _Socle(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        self.comptes = []
        self.compte = self.utilisateur("porteur.2fa@essai.test")

    def tearDown(self):
        # La marque d'inscription est aussi tenue en cache : le `rollback` défait la ligne en base
        # mais pas le cache, et un test suivant croirait le compte déjà inscrit. On l'efface
        # explicitement. En service il n'y a pas de rollback, donc rien à corriger de ce côté.
        for compte in self.comptes:
            second.oublier(compte)
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def utilisateur(self, courriel, role=ROLE):
        if not frappe.db.exists("User", courriel):
            frappe.get_doc({"doctype": "User", "email": courriel, "first_name": "Essai",
                            "enabled": 1, "send_welcome_email": 0,
                            "roles": [{"role": role}]}).insert(ignore_permissions=True)
        self.comptes.append(courriel)
        return courriel

    def role_sans_porteur(self):
        """Un rôle que personne ne tient, créé pour le test.

        Viser « System Manager » rendait ce test dépendant de la population du site : sur un banc
        où un administrateur a vraiment inscrit son second facteur, un porteur existe, l'activation
        passe, et le test échoue sans qu'aucun code ait changé. Le vide se fabrique donc ici.
        """
        nom = "Essai sans porteur OpenLab"
        if not frappe.db.exists("Role", nom):
            frappe.get_doc({"doctype": "Role", "role_name": nom}).insert(ignore_permissions=True)
        return nom

    def inscrire(self, compte):
        """Enrôle réellement le compte : on vérifie un code produit par la même horloge."""
        code = pyotp.TOTP(second.secret(compte)).now()
        self.assertTrue(second.confirmer(compte, code))
        return compte


class TestLInscription(_Socle):
    def test_un_compte_neuf_n_est_pas_inscrit(self):
        self.assertFalse(second.inscrit(self.compte))

    def test_le_lien_d_inscription_porte_le_compte_et_le_secret(self):
        lien = second.lien_d_inscription(self.compte)
        self.assertTrue(lien.startswith("otpauth://totp/"))
        self.assertIn("secret=", lien)
        self.assertIn("porteur.2fa", lien)

    def test_le_secret_est_stable_entre_deux_lectures(self):
        """Sinon le QR photographié ne vaudrait plus rien à la vérification suivante."""
        self.assertEqual(second.secret(self.compte), second.secret(self.compte))

    def test_un_code_juste_inscrit_le_compte(self):
        self.inscrire(self.compte)
        self.assertTrue(second.inscrit(self.compte))

    def test_un_code_faux_n_inscrit_rien(self):
        self.assertFalse(second.confirmer(self.compte, "000000"))
        self.assertFalse(second.inscrit(self.compte))

    def test_un_code_vide_n_inscrit_rien(self):
        self.assertFalse(second.confirmer(self.compte, ""))
        self.assertFalse(second.inscrit(self.compte))

    def test_oublier_remet_le_compte_a_l_enrolement(self):
        self.inscrire(self.compte)
        second.oublier(self.compte)
        self.assertFalse(second.inscrit(self.compte))


class TestLesPorteurs(_Socle):
    def test_seuls_les_comptes_inscrits_comptent(self):
        self.assertNotIn(self.compte, second.porteurs((ROLE,)))
        self.inscrire(self.compte)
        self.assertIn(self.compte, second.porteurs((ROLE,)))

    def test_un_compte_desactive_ne_compte_pas(self):
        """Il ne pourra pas ouvrir la porte : le compter laisserait croire qu'il le peut."""
        self.inscrire(self.compte)
        frappe.db.set_value("User", self.compte, "enabled", 0)
        self.assertNotIn(self.compte, second.porteurs((ROLE,)))

    def test_un_compte_d_un_autre_role_ne_compte_pas(self):
        autre = self.utilisateur("autre.2fa@essai.test", role=AUTRE_ROLE)
        self.inscrire(autre)
        self.assertNotIn(autre, second.porteurs((ROLE,)))

    def test_sans_role_demande_il_n_y_a_aucun_porteur(self):
        self.inscrire(self.compte)
        self.assertEqual(second.porteurs(()), ())


class TestLeVerrouALApplication(_Socle):
    """Ce que le garde-fou empêche, mesuré sur la vraie base."""

    def test_activer_sans_porteur_est_refuse_et_ne_touche_a_rien(self):
        avant = frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth")
        with self.assertRaises(SecondFacteurInvalide):
            second.appliquer(Reglage(actif=True, methode="OTP App",
                                     roles=(self.role_sans_porteur(),)))
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), avant)

    def test_activer_avec_un_porteur_pose_le_reglage_du_site(self):
        self.inscrire(self.compte)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 1)
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "two_factor_method"), "OTP App")
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 1)

    def test_un_role_retire_du_reglage_cesse_d_etre_soumis(self):
        """Sinon décocher dans l'administration ne changerait rien, ce qui est le pire des deux."""
        self.inscrire(self.compte)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE, AUTRE_ROLE)))
        self.assertEqual(frappe.db.get_value("Role", AUTRE_ROLE, "two_factor_auth"), 1)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        self.assertEqual(frappe.db.get_value("Role", AUTRE_ROLE, "two_factor_auth"), 0)
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 1)

    def test_activer_ne_soumet_pas_tout_le_monde_par_le_role_All(self):
        """Frappe marque « All » dès que le second facteur passe de éteint à allumé.

        `system_settings.py` appelle `toggle_two_factor_auth(True, roles=["All"])` sur le seul
        changement de valeur. « All », tout le monde le porte, apprenants compris : la bascule
        imposerait donc un téléphone à chaque apprenant, ce que le domaine refuse. Le drapeau
        vient de notre propre écriture, donc c'est à nous de le défaire.
        """
        self.inscrire(self.compte)
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 0)
        frappe.db.set_value("Role", TOUS, "two_factor_auth", 0)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        self.assertEqual(frappe.db.get_value("Role", TOUS, "two_factor_auth"), 0)
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 1)

    def test_un_All_demande_explicitement_reste_marque(self):
        """On ne retire que l'effet de bord, jamais un choix écrit dans le réglage."""
        self.inscrire(self.compte)
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 0)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE, TOUS)))
        self.assertEqual(frappe.db.get_value("Role", TOUS, "two_factor_auth"), 1)

    def test_eteindre_ce_qu_on_a_pose_fonctionne_meme_sans_aucun_porteur(self):
        """On doit toujours pouvoir rouvrir, sans avoir à toucher la base à la main."""
        self.inscrire(self.compte)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        second.oublier(self.compte)
        second.appliquer(Reglage(actif=False, methode="OTP App", roles=()))
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 0)
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 0)


class TestLaLectureDuReglage(_Socle):
    def test_le_reglage_est_lu_depuis_l_administration(self):
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        frappe.db.set_single_value(second.REGLAGES, "methode_deuxieme_facteur", "Email")
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", f"{ROLE}\n{AUTRE_ROLE}")
        r = second.reglage()
        self.assertTrue(r.actif)
        self.assertEqual(r.methode, "Email")
        self.assertEqual(r.roles, (ROLE, AUTRE_ROLE))

    def test_un_role_mal_orthographie_est_refuse_a_la_lecture(self):
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", "System Manger")
        with self.assertRaises(SecondFacteurInvalide):
            second.reglage()

    def test_preparer_n_active_pas_sur_un_reglage_intenable(self):
        """Une migration ne verrouille pas le site faute de porteur — et ne désarme rien non plus."""
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 0)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        for compte in second.porteurs((ROLE,)):
            second.oublier(compte)
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 0)


class TestLesValeursPosees(_Socle):
    """Un réglage neuf, jamais rempli, doit sortir de la migration utilisable."""

    def test_un_reglage_vide_recoit_les_roles_par_defaut(self):
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", "   ")
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 0)
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.REGLAGES, "roles_deuxieme_facteur"),
                         "\n".join(ROLES_PAR_DEFAUT))

    def test_un_reglage_sans_methode_recoit_la_methode_par_defaut(self):
        frappe.db.set_single_value(second.REGLAGES, "methode_deuxieme_facteur", "")
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 0)
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.REGLAGES, "methode_deuxieme_facteur"),
                         METHODE_PAR_DEFAUT)


class TestCeQuiNeNousAppartientPas(_Socle):
    """La plateforme ne retire jamais un second facteur qu'elle n'a pas posé.

    Le sens « ne pas fermer la porte » vaut pour l'activation. Pris à l'envers, il autoriserait une
    migration à éteindre une protection mise par quelqu'un d'autre, ou une faute de frappe dans un
    nom de rôle à désarmer un site entier. C'est la direction dangereuse : on ne descend jamais le
    niveau d'authentification sans un ordre explicite.
    """

    def test_une_migration_n_eteint_pas_un_second_facteur_pose_ailleurs(self):
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 1)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 0)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur_poses", "")
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 1)

    def test_une_migration_ne_desarme_pas_un_role_pose_ailleurs(self):
        frappe.db.set_value("Role", AUTRE_ROLE, "two_factor_auth", 1)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur_poses", "")
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        self.inscrire(self.compte)
        second.preparer()
        self.assertEqual(frappe.db.get_value("Role", AUTRE_ROLE, "two_factor_auth"), 1)

    def test_un_reglage_illisible_ne_desarme_rien(self):
        """Une faute de frappe dans un nom de rôle ne doit pas valoir extinction du site."""
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 1)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", "System Manger")
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 1)

    def test_sans_porteur_la_migration_n_active_pas_mais_n_eteint_pas_non_plus(self):
        frappe.db.set_single_value(second.SYSTEME, "enable_two_factor_auth", 1)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        for compte in second.porteurs((ROLE,)):
            second.oublier(compte)
        second.preparer()
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 1)

    def test_ce_que_la_plateforme_a_pose_est_trace_et_repris(self):
        """Décocher dans l'administration doit encore retirer ce que la plateforme avait posé."""
        self.inscrire(self.compte)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        self.assertEqual(frappe.db.get_single_value(second.REGLAGES,
                                                    "roles_deuxieme_facteur_poses"), ROLE)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 0)
        second.preparer()
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 0)
        self.assertEqual(frappe.db.get_single_value(second.SYSTEME, "enable_two_factor_auth"), 0)


class TestLeRetraitDUnRoleMarqueHorsTrace(_Socle):
    """Le rôle `All` porte `two_factor_auth` sans que la plateforme l'ait posé.

    `appliquer` ne retire que ce qu'elle a posé, et cette asymétrie est voulue : une migration de
    routine ne doit pas désarmer une protection qu'elle n'a pas mise. Il faut donc une commande
    explicite, un rôle à la fois, nommé — jamais un balayage.

    Le rôle `All` est porté par tout le monde, apprenants compris : marqué, il impose un second
    facteur à chaque apprenant sur un téléphone, ce que la plateforme refuse par ailleurs.

    La commande valide sa transaction — il le faut, c'est une commande de terminal. Ici elle est
    neutralisée : sans cela, un enrôlement d'essai survivrait au `rollback` de la classe et ferait
    échouer les tests voisins, qui comptent les porteurs.
    """

    def setUp(self):
        super().setUp()
        self._sans_commit = unittest.mock.patch.object(frappe.db, "commit")
        self._sans_commit.start()
        self.addCleanup(self._sans_commit.stop)

    def test_un_role_marque_hors_trace_se_retire_un_par_un(self):
        frappe.db.set_value("Role", "All", "two_factor_auth", 1)
        retirer_le_second_facteur_d_un_role("All")
        self.assertEqual(frappe.db.get_value("Role", "All", "two_factor_auth"), 0)

    def test_un_role_deja_sans_second_facteur_est_rejouable_sans_erreur(self):
        frappe.db.set_value("Role", "All", "two_factor_auth", 0)
        retirer_le_second_facteur_d_un_role("All")
        self.assertEqual(frappe.db.get_value("Role", "All", "two_factor_auth"), 0)

    def test_un_role_inconnu_est_refuse(self):
        with self.assertRaises(SystemExit):
            retirer_le_second_facteur_d_un_role("Role Qui N Existe Pas")

    def test_un_role_vide_est_refuse(self):
        with self.assertRaises(SystemExit):
            retirer_le_second_facteur_d_un_role("")

    def test_retirer_le_dernier_role_protege_est_refuse_quand_le_facteur_est_actif(self):
        """Sinon la commande éteindrait la protection sans le dire, par la petite porte."""
        self.inscrire(self.compte)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        with self.assertRaises(SystemExit):
            retirer_le_second_facteur_d_un_role(ROLE)
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 1)

    def test_un_role_hors_trace_se_retire_meme_quand_le_facteur_est_actif(self):
        """`All` n'est pas un rôle protégé par nous : le retirer ne laisse le site sans rien."""
        self.inscrire(self.compte)
        frappe.db.set_single_value(second.REGLAGES, "roles_deuxieme_facteur", ROLE)
        frappe.db.set_single_value(second.REGLAGES, "deuxieme_facteur", 1)
        second.appliquer(Reglage(actif=True, methode="OTP App", roles=(ROLE,)))
        frappe.db.set_value("Role", "All", "two_factor_auth", 1)
        retirer_le_second_facteur_d_un_role("All")
        self.assertEqual(frappe.db.get_value("Role", "All", "two_factor_auth"), 0)
        self.assertEqual(frappe.db.get_value("Role", ROLE, "two_factor_auth"), 1)
