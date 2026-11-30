"""Les deux courriels de l'inscription : celui qui demande confirmation, celui qui accueille.

Trois choses sont vérifiées ici, et elles sont toutes de sécurité ou de respect de la personne.

**Aucun secret dans un courriel.** Ni mot de passe, ni secret de second facteur. Un courriel
traverse des serveurs qu'on ne possède pas et reste des années dans une boîte ; le seul secret
qu'il porte est un lien à usage unique et daté.

**L'envoi passe par la file**, jamais en ligne. Une route publique qui attend un serveur SMTP est
une route dont le temps de réponse dit si l'adresse existe, et qui tombe quand le serveur tombe.

**Le courriel d'accueil a deux branches.** Un compte qui existait déjà ne reçoit pas de lien de
création : il est invité à se connecter. Sans cette branche, demander une inscription au nom de
quelqu'un lui enverrait un lien pour reprendre son propre compte.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.infrastructure.courriels_inscription import (envoyer_bienvenue,
                                                                  envoyer_confirmation)

ADRESSE = "courriel@exemple.ci"
TITRE = "Python pour la data"
INTERDITS = ("mot de passe", "password", "otpauth://", "secret")


def _file() -> list:
    return frappe.get_all("Email Queue", fields=["name", "status", "message"],
                          order_by="creation desc")


def _corps() -> str:
    return _file()[0].message.lower()


COMPTE_ESSAI = "Envoi d essai inscription"


def _un_compte_sortant() -> None:
    """Un compte d'envoi d'essai, pour que la file accepte un dépôt.

    Frappe refuse `sendmail` sans compte sortant par défaut, et ce poste n'en a aucun : sans ce
    compte, ces tests ne mesureraient que la configuration du poste. Il ne sort rien — le dépôt
    dans la file est tout ce qu'on vérifie, et la file n'est jamais vidée ici.
    """
    if frappe.db.exists("Email Account", COMPTE_ESSAI):
        return
    frappe.get_doc({"doctype": "Email Account", "email_account_name": COMPTE_ESSAI,
                    "email_id": "essai@exemple.ci", "smtp_server": "localhost",
                    "smtp_port": 1025, "enable_outgoing": 1, "default_outgoing": 1,
                    "use_tls": 0, "login_id_is_different": 0,
                    "no_smtp_authentication": 1}).insert(ignore_permissions=True)


class TestCourriels(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        _un_compte_sortant()
        frappe.db.delete("Email Queue")
        frappe.db.delete("Email Queue Recipient")

    def test_la_confirmation_part_par_la_file(self):
        envoyer_confirmation(ADRESSE, TITRE, "https://academy.exemple.ci/c/abc")
        self.assertEqual(frappe.db.count("Email Queue", {"status": "Not Sent"}), 1)

    def test_la_confirmation_porte_le_lien_et_le_titre_du_parcours(self):
        envoyer_confirmation(ADRESSE, TITRE, "https://academy.exemple.ci/c/abc")
        corps = _corps()
        self.assertIn("academy.exemple.ci/c/abc", corps)
        self.assertIn("python pour la data", corps)

    def test_aucun_courriel_ne_porte_de_mot_de_passe(self):
        envoyer_confirmation(ADRESSE, TITRE, "https://academy.exemple.ci/c/abc")
        envoyer_bienvenue(ADRESSE, TITRE, "https://academy.exemple.ci/p/xyz", False)
        for ligne in _file():
            for interdit in INTERDITS:
                with self.subTest(interdit=interdit):
                    self.assertNotIn(interdit, ligne.message.lower())

    def test_un_compte_neuf_recoit_un_lien_de_premiere_connexion(self):
        envoyer_bienvenue(ADRESSE, TITRE, "https://academy.exemple.ci/p/xyz", False)
        corps = _corps()
        self.assertIn("academy.exemple.ci/p/xyz", corps)
        self.assertIn("choisir", corps)

    def test_un_compte_existant_recoit_une_invitation_a_se_connecter(self):
        envoyer_bienvenue(ADRESSE, TITRE, "https://academy.exemple.ci/login", True)
        corps = _corps()
        self.assertIn("connecter", corps)
        self.assertNotIn("choisir votre mot", corps)

    def test_un_lien_qui_n_est_pas_une_adresse_http_est_refuse(self):
        """Un lien forgé ne part pas : `javascript:` dans un courriel est un piège à clic."""
        for mauvais in ("javascript:alert(1)", "/relatif", "", "http://[oups"):
            with self.subTest(lien=mauvais), self.assertRaises(frappe.ValidationError):
                envoyer_confirmation(ADRESSE, TITRE, mauvais)
        self.assertEqual(frappe.db.count("Email Queue"), 0)

    def test_le_titre_du_parcours_est_echappe_dans_la_partie_html(self):
        """Le rendu Jinja de Frappe n'échappe rien : un titre est une valeur, pas du balisage.

        Le contrôle porte sur la partie HTML, et sur elle seule. Le sujet et la version texte
        brut n'ont pas de balisage à détourner, et les échapper n'y écrirait que des `&lt;`
        affichés tels quels — une laideur, pas une protection.
        """
        envoyer_confirmation(ADRESSE, "<script>alert(1)</script>",
                             "https://academy.exemple.ci/c/abc")
        self.assertIn("&lt;script&gt;", _file()[0].message)
