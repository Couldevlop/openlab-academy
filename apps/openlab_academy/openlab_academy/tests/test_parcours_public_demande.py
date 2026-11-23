"""La fiche publique et le visiteur anonyme : qui voit le formulaire de demande, et qui ne le voit pas.

La fiche montrait au visiteur sans compte un seul chemin — « Me connecter pour m'inscrire » — et il
ne menait nulle part, faute de page d'inscription. Le formulaire de demande prend cette place, et le
lien de connexion reste pour qui a déjà un compte.

Le bouton ne doit paraître que là où la demande aboutirait : parcours ouvert, inscriptions du site
ouvertes, visiteur anonyme. Un bouton qui promettrait ce que la route refuse userait la confiance
plus sûrement qu'une page sans bouton.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.reglages_source_frappe import DOCTYPE as DOCTYPE_REGLAGES
from openlab_academy.www import parcours_public

TITRE_OUVERT = "Parcours d essai de la fiche"
APPRENANT = "fiche.essai@exemple.ci"


def _le_gabarit() -> str:
    """Le gabarit de la fiche, lu sur le disque : c'est son HTML qui doit tenir sans JavaScript."""
    import pathlib
    # Le chemin vient du module de la page, et non de `get_app_path` : celui-ci normalise les
    # tirets en soulignés et ne trouverait pas « parcours-public.html ».
    dossier = pathlib.Path(parcours_public.__file__).resolve().parent
    return (dossier / "parcours-public.html").read_text(encoding="utf-8")


def _reglages(ouvertes: bool) -> None:
    doc = frappe.get_single(DOCTYPE_REGLAGES)
    doc.inscriptions_ouvertes = 1 if ouvertes else 0
    doc.phase_lancement = 0
    doc.save(ignore_permissions=True)


def _un_parcours(titre: str, publie: int = 1, gratuit: int = 1) -> str:
    existant = frappe.db.get_value("LMS Course", {"title": titre})
    if not existant:
        existant = frappe.get_doc({"doctype": "LMS Course", "title": titre, "published": publie,
                                   "short_introduction": "i", "description": "d",
                                   "instructors": [{"instructor": "Administrator"}]}
                                  ).insert(ignore_permissions=True).name
    frappe.db.set_value("LMS Course", existant,
                        {"published": publie, CHAMP_GRATUIT: gratuit})
    return existant


class TestFicheEtDemande(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        _reglages(True)
        self.ouvert = _un_parcours(TITRE_OUVERT)
        if not frappe.db.exists("User", APPRENANT):
            frappe.get_doc({"doctype": "User", "email": APPRENANT, "first_name": "Fiche",
                            "enabled": 1, "user_type": "Website User", "send_welcome_email": 0,
                            "roles": [{"role": "LMS Student"}]}).insert(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")

    def _contexte(self, cours: str, connecte: bool = False) -> frappe._dict:
        frappe.set_user(APPRENANT if connecte else "Guest")
        frappe.form_dict = frappe._dict(parcours=cours)
        contexte = frappe._dict()
        parcours_public.get_context(contexte)
        return contexte

    def test_un_visiteur_anonyme_peut_demander_sur_un_parcours_ouvert(self):
        self.assertTrue(self._contexte(self.ouvert).peut_demander)

    def test_un_parcours_ferme_ne_laisse_pas_demander(self):
        frappe.set_user("Administrator")
        ferme = _un_parcours("Parcours d essai ferme", gratuit=0)
        self.assertFalse(self._contexte(ferme).peut_demander)

    def test_pendant_une_suspension_la_demande_disparait_meme_en_acces_libre(self):
        frappe.set_user("Administrator")
        _reglages(False)
        try:
            self.assertFalse(self._contexte(self.ouvert).peut_demander)
        finally:
            frappe.set_user("Administrator")
            _reglages(True)

    def test_un_visiteur_connecte_garde_le_chemin_existant(self):
        contexte = self._contexte(self.ouvert, connecte=True)
        self.assertFalse(contexte.peut_demander)
        self.assertTrue(contexte.connecte)

    def test_le_gabarit_porte_le_formulaire_et_ses_trois_champs(self):
        """Le formulaire est dans le HTML rendu par le serveur, pas construit par le script."""
        gabarit = _le_gabarit()
        self.assertIn('data-role="demande"', gabarit)
        for champ in ('name="nom"', 'name="courriel"', 'name="telephone"'):
            with self.subTest(champ=champ):
                self.assertIn(champ, gabarit)

    def test_le_parcours_n_est_pas_un_champ_du_formulaire(self):
        """Il vient de l'URL : ce que le client ne fournit pas, il ne peut pas le falsifier."""
        gabarit = _le_gabarit()
        debut = gabarit.index('data-role="demande"')
        fin = gabarit.index("</form>", debut)
        self.assertNotIn('name="parcours"', gabarit[debut:fin])

    def test_le_formulaire_n_a_ni_action_ni_methode(self):
        """Un envoi natif partirait en GET sur la page et ecrirait l'adresse dans l'URL — donc dans
        l'historique du navigateur et dans les journaux du serveur. L'envoi passe par le script, et
        qui n'a pas JavaScript lit le `noscript`."""
        gabarit = _le_gabarit()
        debut = gabarit.index('data-role="demande"')
        balise = gabarit[gabarit.rindex("<form", 0, debut):gabarit.index(">", debut)]
        self.assertNotIn("action=", balise)
        self.assertNotIn("method=", balise)
        self.assertIn("<noscript>", gabarit[:debut])
