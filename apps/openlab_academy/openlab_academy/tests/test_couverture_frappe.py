"""Image de couverture d'un parcours : livrée avec l'application, jointe au cours, publique.

La vignette s'affiche au catalogue, donc avant toute inscription : le fichier est public, à l'inverse
des archives et des figures de leçon, réservées aux membres. Le nom vient du fichier de parcours et ne
peut pas être un chemin.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.parcours import Annonce
from openlab_academy.infrastructure import ressources_frappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.domain.reglages import Reglages
from openlab_academy.infrastructure.yaml_source import FormatInvalide, _Lecteur
from openlab_academy.tests.fabriques import parcours, parcours_brut

COUVERTURE = "couverture-ia-agentique.jpg"
AUTRE_COUVERTURE = "couverture-developpeur-python.jpg"
TITRE = "Parcours couverture test"


class TestCouverture(FrappeTestCase):
    def setUp(self):
        self.depot = DepotFrappe(commit=False)

    def tearDown(self):
        frappe.db.rollback()

    def test_couverture_jointe_au_parcours_et_publique(self):
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        adresse = frappe.db.get_value("LMS Course", cours, "image")
        self.assertTrue(adresse)
        fichier = frappe.db.get_value("File", {"file_url": adresse.split("?")[0]},
                                      ["is_private", "attached_to_doctype", "attached_to_name"], as_dict=True)
        self.assertEqual((fichier.is_private, fichier.attached_to_doctype, fichier.attached_to_name),
                         (0, "LMS Course", cours))

    def test_sans_couverture_aucune_image(self):
        cours = self.depot.creer(parcours(title=TITRE))
        self.assertFalse(frappe.db.get_value("LMS Course", cours, "image"))

    def test_republication_ne_duplique_pas_le_fichier(self):
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        self.depot.remplacer(cours, parcours(title=TITRE, couverture=COUVERTURE))
        self.assertEqual(frappe.db.count("File", {"attached_to_doctype": "LMS Course",
                                                  "attached_to_name": cours}), 1)

    def test_une_nouvelle_couverture_remplace_l_ancienne(self):
        """Changer l'image d'un parcours ne laisse pas deux fichiers derrière elle."""
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        self.depot.remplacer(cours, parcours(title=TITRE, couverture=AUTRE_COUVERTURE))
        fichiers = frappe.get_all("File", {"attached_to_doctype": "LMS Course", "attached_to_name": cours},
                                  ["file_url"])
        self.assertEqual(len(fichiers), 1)
        self.assertEqual(frappe.db.get_value("LMS Course", cours, "image").split("?")[0], fichiers[0].file_url)

    def test_adresse_de_couverture_suit_le_contenu(self):
        """Deux contenus ne partagent jamais une adresse, un même contenu en garde une seule.

        C'est tout ce qu'il faut pour que le navigateur ne serve pas une image périmée : le nom du
        fichier demandé porte l'empreinte du contenu, donc une couverture redessinée est écrite sous
        un autre nom. Le test ne va pas jusqu'à exiger l'empreinte dans l'adresse rendue : quand la
        plateforme détient déjà ces octets, elle rend le chemin du fichier qu'elle a, et c'est le bon,
        puisque le contenu est le même.
        """
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        premiere = frappe.db.get_value("LMS Course", cours, "image")
        self.depot.remplacer(cours, parcours(title=TITRE, couverture=COUVERTURE))
        self.assertEqual(frappe.db.get_value("LMS Course", cours, "image"), premiere)

        self.depot.remplacer(cours, parcours(title=TITRE, couverture=AUTRE_COUVERTURE))
        self.assertNotEqual(frappe.db.get_value("LMS Course", cours, "image"), premiere)

    def test_adresse_de_couverture_est_celle_du_fichier_joint(self):
        """La plateforme revérifie, à chaque enregistrement du parcours, que la valeur du champ image
        désigne bien un fichier joint au document. Une adresse suivie d'un « ?v=… » n'en désignait
        aucun : à chaque sauvegarde du cours, la plateforme tentait d'attacher un fichier de plus,
        échouait sur un chemin qui n'existe pas (le « ?v=… » étant pris pour une partie du nom) et
        laissait une erreur au journal. Le marqueur est donc passé dans le nom du fichier."""
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        adresse = frappe.db.get_value("LMS Course", cours, "image")
        joints = frappe.get_all("File", {"attached_to_doctype": "LMS Course", "attached_to_name": cours},
                                pluck="file_url")
        self.assertEqual([adresse], joints)
        self.assertNotIn("?", adresse)

    def test_republication_ne_empile_pas_les_marqueurs(self):
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        self.depot.remplacer(cours, parcours(title=TITRE, couverture=COUVERTURE))
        adresse = frappe.db.get_value("LMS Course", cours, "image")
        self.assertEqual(adresse.count("?"), 0)
        self.assertEqual(adresse, frappe.get_all("File", {"attached_to_doctype": "LMS Course",
                                                          "attached_to_name": cours}, pluck="file_url")[0])

    def test_patch_retire_le_marqueur_laisse_par_les_anciennes_publications(self):
        """Une fiche retouchée ne repasse plus par la publication : son champ image garde la valeur
        écrite autrefois. Le correctif ne la rejoint donc jamais, et le patch est le seul chemin."""
        from openlab_academy.patches import retirer_marqueur_de_couverture
        cours = self.depot.creer(parcours(title=TITRE, couverture=COUVERTURE))
        adresse = frappe.db.get_value("LMS Course", cours, "image")
        frappe.db.set_value("LMS Course", cours, "image", f"{adresse}?v=0123456789ab", update_modified=False)

        retirer_marqueur_de_couverture.execute()

        self.assertEqual(frappe.db.get_value("LMS Course", cours, "image"), adresse)

    def test_parcours_a_inscrits_recoit_quand_meme_sa_couverture(self):
        """Un parcours que la publication laisse tel quel (inscrits) voit tout de même sa vitrine rafraîchie."""
        cours = self.depot.creer(parcours(title=TITRE))
        self.assertFalse(frappe.db.get_value("LMS Course", cours, "image"))
        self.depot.completer(cours, parcours(title=TITRE, couverture=COUVERTURE))
        self.assertTrue(frappe.db.get_value("LMS Course", cours, "image"))

    def test_fiche_retouchee_garde_sa_couverture(self):
        from openlab_academy.infrastructure.retouches_frappe import CHAMP
        cours = self.depot.creer(parcours(title=TITRE))
        frappe.db.set_value("LMS Course", cours, CHAMP, 1, update_modified=False)
        self.depot.completer(cours, parcours(title=TITRE, couverture=COUVERTURE))
        self.assertFalse(frappe.db.get_value("LMS Course", cours, "image"))

    def test_couverture_d_une_annonce(self):
        annonce = Annonce(title=TITRE, short_introduction="s", description="d", tags=("x",),
                          card_gradient="Blue", couverture=COUVERTURE)
        cours = self.depot.creer(annonce)
        self.assertTrue(frappe.db.get_value("LMS Course", cours, "image"))

    def test_image_absente_des_ressources_refusee(self):
        with self.assertRaises(ressources_frappe.RessourceInconnue):
            self.depot.creer(parcours(title=TITRE, couverture="absente.jpg"))

    def test_chemin_refuse_a_la_lecture(self):
        for nom in ("../secrets.jpg", "dossier/image.jpg", "image.exe"):
            with self.subTest(nom=nom):
                brut = parcours_brut()
                brut["couverture"] = nom
                with self.assertRaises(FormatInvalide):
                    _Lecteur("essai.yaml", Reglages()).parcours(brut)

    def test_couverture_lue_depuis_le_fichier(self):
        brut = parcours_brut()
        brut["couverture"] = COUVERTURE
        self.assertEqual(_Lecteur("essai.yaml", Reglages()).parcours(brut).couverture, COUVERTURE)
