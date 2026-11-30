"""Le patch qui retire du catalogue le parcours « IA agentique » d'un bloc, au profit de la filière.

Un patch de migration ne tourne qu'une fois, sur des sites qu'on ne voit pas : il n'a pas de seconde
chance, et le lire ne dit pas ce qu'il fait d'un site réel. Ces cas l'exercent donc sur le banc, avec
des parcours jetables — jamais les vrais titres, que ce banc porte et que le patch dépublierait.

Trois décisions valent d'être figées ici, et aucune n'est cosmétique :

1. **sans la filière semée, le patch ne fait rien.** Dépublier le parcours d'un bloc priverait alors
   le site de son seul parcours d'IA ;
2. **le choix de l'administrateur n'est pas écrasé.** Une liste de parcours exposés garnie ailleurs
   reste telle quelle : le patch ne remplace que la sienne, ou le vide ;
3. **une cohorte qui manque n'arrête pas la migration.** Elle est journalisée, et le reste aboutit.
"""
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.patches import retirer_le_parcours_d_un_bloc as patch
from openlab_academy.tests.garde_banc import SansAbimerLeBanc

REGLAGES = "Reglages OpenLab Academy"
BLOC = "Parcours d un bloc jetable"
PARTIES = tuple(f"Partie jetable {n}" for n in ("I", "II", "III", "IV"))


def cours(titre: str) -> str:
    """Un parcours nu : le patch ne lit que son titre, sa publication et ses cohortes."""
    return frappe.get_doc({"doctype": "LMS Course", "title": titre, "published": 1,
                           "short_introduction": titre, "description": titre}).insert(
        ignore_permissions=True).name


class Base(SansAbimerLeBanc, FrappeTestCase):
    """Le bloc et les quatre parties existent, et le patch vise leurs titres au lieu des vrais."""

    def setUp(self):
        super().setUp()
        for cible, valeur in (("TITRE_BLOC", BLOC), ("TITRES_LANCEMENT", PARTIES)):
            correctif = mock.patch.object(patch, cible, valeur)
            correctif.start()
            self.addCleanup(correctif.stop)
        self.ouvrir = mock.patch("openlab_academy.entrypoints.cohorte.ouvrir_pilote").start()
        self.addCleanup(mock.patch.stopall)
        self.bloc = cours(BLOC)
        self.parties = [cours(titre) for titre in PARTIES]
        reglages = frappe.get_single(REGLAGES)
        reglages.parcours_pilote = BLOC
        reglages.set("parcours_lancement", [{"cours": self.bloc}])
        reglages.save(ignore_permissions=True)

    def tearDown(self):
        frappe.db.rollback()
        super().tearDown()

    def exposes(self) -> list:
        return [ligne.cours for ligne in frappe.get_single(REGLAGES).get("parcours_lancement")]


class TestMigration(Base):
    def test_le_parcours_d_un_bloc_quitte_le_catalogue_et_la_filiere_le_remplace(self):
        patch.execute()

        self.assertEqual(frappe.db.get_value("LMS Course", self.bloc, "published"), 0)
        self.assertEqual(self.exposes(), self.parties)
        self.assertEqual(frappe.db.get_single_value(REGLAGES, "parcours_pilote"), PARTIES[0])

    def test_rien_n_est_detruit_avec_lui(self):
        """Dépublié n'est pas supprimé : le parcours, ses contenus et ses inscrits restent, et un
        `published = 1` le ramènerait tel quel."""
        patch.execute()

        self.assertTrue(frappe.db.exists("LMS Course", self.bloc))
        self.assertEqual(frappe.db.get_value("LMS Course", self.bloc, "title"), BLOC)

    def test_la_cohorte_de_la_premiere_partie_est_ouverte(self):
        patch.execute()

        self.ouvrir.assert_called_once_with(commit=False)

    def test_une_partie_qui_a_deja_sa_cohorte_n_en_recoit_pas_une_seconde(self):
        lot = frappe.get_doc({"doctype": "LMS Batch", "title": "Promo jetable", "start_date": "2037-01-01",
                              "end_date": "2037-02-01", "timezone": "Africa/Abidjan", "description": "Essai",
                              "batch_details": "Essai", "instructors": [{"instructor": "Administrator"}],
                              "courses": [{"course": self.parties[0]}]}).insert(ignore_permissions=True)
        self.addCleanup(lambda: frappe.delete_doc("LMS Batch", lot.name, force=True, ignore_permissions=True))

        patch.execute()

        self.ouvrir.assert_not_called()

    def test_une_cohorte_impossible_a_ouvrir_n_arrete_pas_la_migration(self):
        """Le reste est déjà juste ; l'administration ouvrira la cohorte depuis son écran. La taire,
        en revanche, laisserait une filière sans porte d'entrée sans que personne le sache."""
        self.ouvrir.side_effect = RuntimeError("pas de fenêtre")

        with mock.patch.object(frappe, "log_error") as journal:
            patch.execute()

        self.assertEqual(frappe.db.get_value("LMS Course", self.bloc, "published"), 0)
        self.assertIn(self.parties[0], journal.call_args.kwargs["message"])


class TestCeQueLePatchNeTouchePas(Base):
    def test_sans_la_filiere_semee_le_patch_s_abstient(self):
        """Dépublier le bloc avant que ses parties existent priverait le site de son seul parcours
        d'IA. Le patch repassera après le semis."""
        for nom in self.parties:
            frappe.db.set_value("LMS Course", nom, "title", f"autre {nom}", update_modified=False)

        patch.execute()

        self.assertEqual(frappe.db.get_value("LMS Course", self.bloc, "published"), 1)
        self.assertEqual(self.exposes(), [self.bloc])
        self.ouvrir.assert_not_called()

    def test_une_liste_de_parcours_exposes_garnie_ailleurs_est_conservee(self):
        """Le patch remplace la liste qu'il a posée, ou le vide, jamais le choix d'un administrateur."""
        autre = cours("Choix de l administrateur")
        reglages = frappe.get_single(REGLAGES)
        reglages.set("parcours_lancement", [{"cours": autre}])
        reglages.save(ignore_permissions=True)

        patch.execute()

        self.assertEqual(self.exposes(), [autre])

    def test_un_pilote_qui_n_est_pas_le_bloc_reste_le_pilote(self):
        frappe.db.set_single_value(REGLAGES, "parcours_pilote", "Fondamentaux de la Data Science")

        patch.execute()

        self.assertEqual(frappe.db.get_single_value(REGLAGES, "parcours_pilote"),
                         "Fondamentaux de la Data Science")

    def test_sans_le_doctype_des_parcours_le_patch_sort_sans_rien_lire(self):
        """Sur un site ou le LMS n'est pas installe, un patch de l'app ne doit pas lever."""
        with mock.patch.object(frappe.db, "exists", return_value=False) as existe:
            patch.execute()

        existe.assert_called_once_with("DocType", "LMS Course")
        self.ouvrir.assert_not_called()
