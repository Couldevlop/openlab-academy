"""L'API de la page d'accueil de l'espace et de l'écran d'administration générale.

Deux gardes comptent ici. Les parcours suivis ne se lisent que pour soi : l'apprenant n'est jamais un
paramètre. Et le bouton « Lancer maintenant » n'accepte qu'une tâche du catalogue, vérifiée côté
serveur, pour un administrateur seulement : la barre de navigation n'est pas un contrôle d'accès.
"""
import unittest.mock as mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.taches import TACHES
from openlab_academy.entrypoints import espace_api
from openlab_academy.infrastructure import espace_frappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours

APPRENANT = "apprenant.accueil@exemple.ci"


def _utilisateur(courriel: str, roles: tuple[str, ...] = ()) -> str:
    if not frappe.db.exists("User", courriel):
        frappe.get_doc({"doctype": "User", "email": courriel, "first_name": "Accueil",
                        "send_welcome_email": 0}).insert(ignore_permissions=True)
    if roles:
        frappe.get_doc("User", courriel).add_roles(*roles)
    return courriel


class TestMesParcours(FrappeTestCase):
    def setUp(self):
        self.cours = DepotFrappe(commit=False).creer(parcours(title="Parcours de test accueil"))
        self.lecons = frappe.get_all("Course Lesson", {"course": self.cours}, pluck="name", order_by="creation")
        _utilisateur(APPRENANT)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def inscrire(self, **champs):
        """Inscription posée telle quelle : la phase de lancement refuserait ce parcours d'essai, et
        ce n'est pas elle qu'on éprouve ici, mais la lecture de ce qui est inscrit."""
        frappe.get_doc({"doctype": "LMS Enrollment", "course": self.cours, "member": APPRENANT,
                        "member_type": "Student", **champs}).db_insert()

    def test_un_visiteur_est_refuse(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            espace_api.mes_parcours()

    def test_l_apprenant_voit_ses_parcours_et_rien_d_autre(self):
        self.inscrire(progress=40)
        frappe.set_user(APPRENANT)
        vu = espace_api.mes_parcours()
        self.assertEqual([p["cours"] for p in vu], [self.cours])
        self.assertEqual(vu[0]["progression"], 40)
        self.assertEqual(vu[0]["titre"], "Parcours de test accueil")

    def test_une_inscription_a_un_parcours_disparu_est_ignoree(self):
        frappe.get_doc({"doctype": "LMS Enrollment", "course": "parcours-disparu", "member": APPRENANT,
                        "member_type": "Student"}).db_insert()
        frappe.set_user(APPRENANT)
        self.assertEqual(espace_api.mes_parcours(), [])

    def test_sans_lecon_en_cours_le_lien_mene_au_parcours(self):
        self.inscrire()
        frappe.set_user(APPRENANT)
        self.assertEqual(espace_api.mes_parcours()[0]["lien"], f"/lms/courses/{self.cours}")

    def test_la_lecon_en_cours_mene_a_sa_page(self):
        """Deuxième leçon ouverte : le lien y ramène, au numéro que le LMS lui donne."""
        self.assertGreaterEqual(len(self.lecons), 2, "la fabrique doit poser deux leçons")
        self.inscrire(current_lesson=self.lecons[1])
        frappe.set_user(APPRENANT)
        lien = espace_api.mes_parcours()[0]["lien"]
        self.assertRegex(lien, rf"^/lms/courses/{self.cours}/learn/\d+-\d+$")
        self.assertNotEqual(lien, f"/lms/courses/{self.cours}/learn/1-1")


class TestLesTaches(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_un_apprenant_est_refuse(self):
        frappe.set_user(_utilisateur(APPRENANT))
        with self.assertRaises(frappe.PermissionError):
            espace_api.taches()
        with self.assertRaises(frappe.PermissionError):
            espace_api.lancer_tache(TACHES[0].methode)

    def test_l_etat_du_planificateur_est_dit(self):
        for arrete in (True, False):
            with self.subTest(arrete=arrete), mock.patch.object(espace_frappe, "is_scheduler_disabled",
                                                                return_value=arrete):
                self.assertIs(espace_api.taches()["planificateur_actif"], not arrete)

    def test_l_administrateur_voit_chaque_tache_du_catalogue(self):
        vu = espace_api.taches()["taches"]
        self.assertEqual([t["methode"] for t in vu], [t.methode for t in TACHES])
        for ligne in vu:
            with self.subTest(methode=ligne["methode"]):
                self.assertEqual(set(ligne), {"methode", "libelle", "role", "frequence", "active",
                                              "dernier_passage", "prochain_passage", "statut"})
                self.assertIn(ligne["statut"], ("reussie", "echec", "en_cours", "jamais", "inconnu"))
                if ligne["active"]:
                    self.assertTrue(ligne["prochain_passage"], "une tâche active a un prochain passage")

    def test_lancer_une_tache_hors_catalogue_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            espace_api.lancer_tache("frappe.utils.backups.new_backup")

    def test_lancer_une_tache_du_catalogue_la_met_en_file(self):
        methode = TACHES[3].methode
        with mock.patch("frappe.core.doctype.scheduled_job_type.scheduled_job_type.ScheduledJobType.enqueue",
                        return_value=True) as file:
            self.assertEqual(espace_api.lancer_tache(methode), {"en_file": True})
        file.assert_called_once_with(force=True)

    def test_une_tache_arretee_n_a_pas_de_prochain_passage(self):
        methode = TACHES[3].methode
        frappe.db.set_value("Scheduled Job Type", {"method": methode}, "stopped", 1)
        ligne = next(t for t in espace_api.taches()["taches"] if t["methode"] == methode)
        self.assertFalse(ligne["active"])
        self.assertEqual(ligne["prochain_passage"], "")

    def test_une_tache_que_le_planificateur_ignore(self):
        """Avant la migration qui l'inscrit : l'écran la montre inactive, et refuse de la lancer en le disant."""
        methode = TACHES[3].methode
        frappe.db.delete("Scheduled Job Type", {"method": methode})
        ligne = next(t for t in espace_api.taches()["taches"] if t["methode"] == methode)
        self.assertEqual((ligne["active"], ligne["dernier_passage"], ligne["statut"]), (False, "", "jamais"))
        with self.assertRaisesRegex(frappe.ValidationError, "migration"):
            espace_api.lancer_tache(methode)
