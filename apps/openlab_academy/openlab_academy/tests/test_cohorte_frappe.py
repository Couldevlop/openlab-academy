import dataclasses
import datetime
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.cohorte import Cohorte
from openlab_academy.domain.reglages import Reglages
from openlab_academy.entrypoints import cohorte as commande
from openlab_academy.infrastructure.depot_cohortes_frappe import DepotCohortesFrappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.menage import effacer_jetables, jetable

LUNDI = datetime.date(2026, 11, 2)
STANDARD = Reglages().rythme("standard")
PILOTE_LIMITE = "Parcours limite essai cohorte"
PILOTE_ORDINAIRE = "Parcours pilote essai cohorte"
PILOTE_VALIDE = "Parcours valide essai cohorte"


def supprimer_cohortes(filtre: dict) -> None:
    """Supprime les cohortes et leurs lignes (parcours, formateurs) : une suppression brute de LMS Batch laissait des
    lignes orphelines qu'une cohorte recréée sous le même nom reprenait, en doublon, après un commit."""
    lots = frappe.get_all("LMS Batch", filtre, pluck="name")
    if lots:
        frappe.db.delete("Batch Course", {"parent": ["in", lots]})
        frappe.db.delete("Course Instructor", {"parent": ["in", lots], "parenttype": "LMS Batch"})
        frappe.db.delete("LMS Batch", {"name": ["in", lots]})


class TestDepotCohortesFrappe(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def test_creation_lms_batch(self):
        p = parcours(title="Parcours cohorte test")
        cours = DepotFrappe(commit=False).creer(p)
        depot = DepotCohortesFrappe()
        nom = depot.creer(Cohorte.pilote(p, LUNDI, STANDARD, Reglages()))
        self.assertEqual(depot.trouver("Promo 1 — Parcours cohorte test · Standard 12 h"), nom)
        b = frappe.get_doc("LMS Batch", nom)
        self.assertEqual([c.course for c in b.courses], [cours])
        self.assertEqual((b.paid_batch, b.published, b.medium, b.timezone), (0, 1, "Online", "Africa/Abidjan"))
        self.assertEqual((str(b.start_date), str(b.end_date)), ("2026-11-02", "2027-02-22"))
        self.assertEqual((str(b.start_time), str(b.end_time)), ("18:30:00", "20:30:00"))
        self.assertEqual((b.allow_self_enrollment, b.certification, b.evaluation), (1, 1, 1))
        self.assertIn("12 h par semaine", b.batch_details)
        self.assertIn("Séances de 18 h 30 à 20 h 30 (heure d'Abidjan).", b.batch_details)
        # sans places, le LMS masque « Enroll Now » : aucune inscription autonome possible
        self.assertEqual(b.seat_count, 30)

    def test_places_et_seances_des_reglages(self):
        p = parcours(title="Parcours cohorte réglée")
        DepotFrappe(commit=False).creer(p)
        reglages = Reglages(heure_debut="19:00", heure_fin="21:00", places_par_cohorte=12)
        b = frappe.get_doc("LMS Batch", DepotCohortesFrappe().creer(Cohorte.pilote(p, LUNDI, STANDARD, reglages)))
        self.assertEqual(b.seat_count, 12)
        self.assertIn("Séances de 19 h à 21 h", b.batch_details)
        self.assertNotIn("18 h 30", b.batch_details)

    def test_lot_fenetre_cree(self):
        p = parcours(title="Parcours fenêtre test", acces_limite_a_la_cohorte=True)
        cours = DepotFrappe(commit=False).creer(p)
        depot = DepotCohortesFrappe()
        nom = depot.creer(Cohorte.fenetre(p, LUNDI, Reglages()))
        self.assertEqual(depot.trouver("Promo 1 — Parcours fenêtre test"), nom)
        b = frappe.get_doc("LMS Batch", nom)
        self.assertEqual([c.course for c in b.courses], [cours])
        self.assertEqual((str(b.start_date), str(b.end_date)), ("2026-11-02", "2026-12-02"))
        self.assertEqual((str(b.start_time).zfill(8), str(b.end_time)), ("00:00:00", "23:59:00"))
        self.assertEqual((b.allow_self_enrollment, b.seat_count, b.published), (1, 10_000, 1))
        self.assertEqual(b.description, "Parcours en vidéo, à votre rythme : quiz, exercices et projet final "
                                        "corrigé sur la plateforme.")
        self.assertEqual(b.batch_details, "<p>Ouvert du 02/11/2026 au 02/12/2026 inclus, à toute heure.</p>")

    def test_cours_absent_refuse(self):
        with self.assertRaisesRegex(ValueError, "cours « Inconnu » introuvable"):
            DepotCohortesFrappe().creer(Cohorte.pilote(parcours(title="Inconnu"), LUNDI, STANDARD, Reglages()))

    def test_inconnue(self):
        self.assertIsNone(DepotCohortesFrappe().trouver("Promo 1 — rien"))


class TestCommandeCohorte(FrappeTestCase):
    """La commande est exercée sur des parcours à elle, jamais sur le parcours de lancement du site.

    `test_ouverture_validee_en_base` valide en base — c'est tout son objet —, donc sans retour possible.
    Il ouvrait le vrai parcours de lancement après avoir supprimé sa cohorte : la fenêtre du site se
    retrouvait déplacée au jour du test, et la vitrine avec elle. Les réglages ne sont plus écrits non
    plus : le parcours pilote est donné par les réglages chargés, que ces tests remplacent.
    """

    def setUp(self):
        self.limite = parcours(title=PILOTE_LIMITE, acces_limite_a_la_cohorte=True)
        self.ordinaire = parcours(title=PILOTE_ORDINAIRE)
        for p in (self.limite, self.ordinaire):
            jetable(DepotFrappe(commit=False, reglages=Reglages()).creer(p))
        self.fichiers = mock.patch.object(commande, "charger_dossier",
                                          return_value=[self.limite, self.ordinaire]).start()
        self.reglages = mock.patch.object(commande.reglages_source_frappe, "charger").start()
        self.addCleanup(mock.patch.stopall)
        self.pilote(PILOTE_LIMITE)

    def tearDown(self):
        frappe.db.rollback()

    def pilote(self, titre, **autres):
        self.reglages.return_value = dataclasses.replace(Reglages(), parcours_pilote=titre, **autres)

    def test_ouvrir_pilote_idempotent(self):
        premiere = commande.ouvrir_pilote(commit=False)
        self.assertTrue(premiere["creee"])
        self.assertEqual(frappe.db.get_value("LMS Batch", premiere["cohorte"], "title"),
                         f"Promo 1 — {PILOTE_LIMITE}")
        self.assertEqual(commande.ouvrir_pilote(commit=False), {"cohorte": premiere["cohorte"], "creee": False})

    def test_ouvrir_pilote_intensif(self):
        self.pilote(PILOTE_ORDINAIRE)
        resultat = commande.ouvrir_pilote(rythme="intensif", commit=False)
        b = frappe.get_doc("LMS Batch", resultat["cohorte"])
        self.assertTrue(b.title.endswith("· Intensif 16 h"))
        self.assertIn("3 h les samedi et dimanche", b.batch_details)

    def test_rythme_inconnu_refuse(self):
        with self.assertRaisesRegex(ValueError, "rythme « turbo » inconnu"):
            commande.ouvrir_pilote(rythme="turbo", commit=False)

    def test_parcours_pilote_absent_message_explicite(self):
        self.pilote("Parcours jamais livré")
        with self.assertRaisesRegex(ValueError, "parcours pilote « Parcours jamais livré » introuvable"):
            commande.ouvrir_pilote(commit=False)

    def test_ouverture_validee_en_base(self):
        # Seul test de la suite à valider : il ouvre un parcours qui n'est qu'à lui, et ses données ne
        # lui survivent pas. Sans cela, la cohorte validée restait en place et les tests suivants
        # trouvaient leur parcours déjà ouvert.
        self.addCleanup(effacer_jetables)
        valide = parcours(title=PILOTE_VALIDE, acces_limite_a_la_cohorte=True)
        jetable(DepotFrappe(commit=False, reglages=Reglages()).creer(valide))
        self.fichiers.return_value = [valide]
        self.pilote(PILOTE_VALIDE)
        nom = commande.ouvrir_pilote(commit=True)["cohorte"]
        frappe.db.rollback()
        self.assertTrue(frappe.db.exists("LMS Batch", nom))
        # rouverte après un commit, la cohorte ne reprend aucune ligne de la précédente
        self.assertEqual(frappe.db.count("Batch Course", {"parent": nom}), 1)

    def test_non_exposee_a_l_api(self):
        """OWASP A01."""
        with self.assertRaises(frappe.PermissionError):
            frappe.is_whitelisted(commande.ouvrir_pilote)


def tearDownModule():
    """`test_ouverture_validee_en_base` valide : ses parcours et leurs cohortes ne survivent pas au module."""
    effacer_jetables()
