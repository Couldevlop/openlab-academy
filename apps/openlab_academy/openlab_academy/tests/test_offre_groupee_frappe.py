"""Offre groupée sur le banc : saisie dans la console, une cohorte qui en réunit les parcours, un seul dossier porté
par le premier, et tous les parcours bloqués ou ouverts avec lui."""
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.application.acces_parcours import cours_bloques, parcours_bloque, redirection_paiement
from openlab_academy.domain.echeancier import Mode
from openlab_academy.entrypoints import paiement, site_api
from openlab_academy.infrastructure.depot_dossiers_frappe import DepotDossiersFrappe
from openlab_academy.infrastructure.gratuites_frappe import DOCTYPE as GRATUITE
from openlab_academy.infrastructure.gratuites_frappe import GratuitesFrappe
from openlab_academy.infrastructure.inscriptions_frappe import TarifsPublicsFrappe
from openlab_academy.infrastructure.offres_frappe import OffresFrappe
from openlab_academy.tests.menage import effacer_jetables
from openlab_academy.tests.sans_lancement import sans_phase_de_lancement
from openlab_academy.tests.test_paiement_donnees_frappe import ELEVE, cours, tarif, utilisateur
from openlab_academy.tests.test_paiement_inscription_frappe import AUJOURDHUI, cohorte, inscrire
from openlab_academy.tests.test_site_api_demande import DOCTYPE_REGLAGES, _inscriptions
from openlab_academy.www import parcours_public

OFFRE = "Offre Groupee OpenLab"
DOSSIER = "Dossier Paiement OpenLab"


def offre(titre, parcours, prix=15000, active=1):
    return frappe.get_doc({"doctype": OFFRE, "titre": titre, "prix": prix, "active": active,
                           "parcours": [{"cours": c} for c in parcours]})


def cohorte_de(parcours):
    lot = cohorte(parcours[0])
    doc = frappe.get_doc("LMS Batch", lot)
    for c in parcours[1:]:
        doc.append("courses", {"course": c})
    doc.save(ignore_permissions=True)
    return lot


class Base(FrappeTestCase):
    """Quatre parcours créés une fois pour la classe ; l'offre, elle, renaît à chaque test. La création d'une
    cohorte valide la transaction : le rollback ne suffit pas, l'offre est effacée à la main."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.c = [cours(f"Parcours offre {n}") for n in ("VII", "VIII", "IX", "X")]
        frappe.db.commit()

    def setUp(self):
        sans_phase_de_lancement(self)
        utilisateur()
        self.offre = offre("Offre test VII à X", self.c).insert(ignore_permissions=True).name

    def tearDown(self):
        frappe.db.rollback()
        for nom in frappe.get_all(DOSSIER, filters={"cours": ["in", self.c]}, pluck="name"):
            frappe.delete_doc(DOSSIER, nom, force=True, ignore_permissions=True)
        for nom in frappe.get_all("LMS Enrollment", filters={"course": ["in", self.c]}, pluck="name"):
            frappe.delete_doc("LMS Enrollment", nom, force=True, ignore_permissions=True)
        for lot in set(frappe.get_all("Batch Course", filters={"course": ["in", self.c], "parenttype": "LMS Batch"},
                                      pluck="parent")):
            for nom in frappe.get_all("LMS Batch Enrollment", filters={"batch": lot}, pluck="name"):
                frappe.delete_doc("LMS Batch Enrollment", nom, force=True, ignore_permissions=True)
            frappe.delete_doc("LMS Batch", lot, force=True, ignore_permissions=True)
        for nom in frappe.get_all(GRATUITE, filters={"parcours": ["in", self.c]}, pluck="name"):
            frappe.delete_doc(GRATUITE, nom, force=True, ignore_permissions=True)
        for nom in frappe.get_all(OFFRE, pluck="name"):
            if nom.startswith(("Offre test", "Seconde offre")):
                frappe.delete_doc(OFFRE, nom, force=True, ignore_permissions=True)
        frappe.db.commit()


def tearDownModule():
    effacer_jetables()


class TestLaConsole(Base):
    def test_l_offre_se_lit_dans_l_ordre_de_la_console(self):
        o = OffresFrappe().de_parcours(self.c[2])
        self.assertEqual((o.nom, o.prix, o.parcours, o.porteur), (self.offre, 15000, tuple(self.c), self.c[0]))

    def test_une_offre_inactive_ne_vend_rien(self):
        frappe.db.set_value(OFFRE, self.offre, "active", 0)
        self.assertIsNone(OffresFrappe().de_parcours(self.c[0]))

    def test_un_site_pas_encore_migre_n_a_aucune_offre(self):
        with mock.patch.object(frappe.db, "table_exists", return_value=False):
            self.assertIsNone(OffresFrappe().de_parcours(self.c[0]))

    def test_le_prix_doit_etre_un_multiple_de_5(self):
        with self.assertRaisesRegex(frappe.ValidationError, "multiple de 5"):
            offre("Offre mauvais prix", [cours("A1"), cours("A2")], prix=15002).insert(ignore_permissions=True)

    def test_un_parcours_dans_deux_offres_actives_est_refuse(self):
        with self.assertRaisesRegex(frappe.ValidationError, "déjà dans l'offre active"):
            offre("Seconde offre", [self.c[3], cours("B1")]).insert(ignore_permissions=True)

    def test_un_parcours_gratuit_ne_peut_entrer_dans_l_offre(self):
        libre = cours("Parcours libre")
        frappe.db.set_value("LMS Course", libre, "parcours_gratuit", 1)
        with self.assertRaisesRegex(frappe.ValidationError, "coché gratuit"):
            offre("Offre avec un gratuit", [libre, cours("C1")]).insert(ignore_permissions=True)

    def test_un_parcours_qui_a_son_tarif_ne_peut_entrer_dans_l_offre(self):
        tarife = cours("Parcours tarifé")
        tarif(tarife).insert(ignore_permissions=True)
        with self.assertRaisesRegex(frappe.ValidationError, "propre tarif"):
            offre("Offre avec un tarifé", [tarife, cours("D1")]).insert(ignore_permissions=True)

    def test_un_parcours_de_l_offre_ne_recoit_pas_de_tarif_propre(self):
        with self.assertRaisesRegex(frappe.ValidationError, "offre groupée"):
            tarif(self.c[1]).insert(ignore_permissions=True)

    def test_la_fiche_de_chaque_parcours_affiche_le_prix_de_l_offre(self):
        self.assertEqual({TarifsPublicsFrappe().montant(c) for c in self.c}, {15000})


class TestLInscription(Base):
    def setUp(self):
        super().setUp()
        self.lot = cohorte_de(self.c)
        inscrire(self.lot, ELEVE)
        self.depot = DepotDossiersFrappe()

    def test_un_seul_dossier_porte_par_le_premier_parcours(self):
        dossiers = frappe.get_all(DOSSIER, {"apprenant": ELEVE}, ["cours", "offre_groupee", "parcours_couverts",
                                                                   "mode"])
        self.assertEqual(len(dossiers), 1)
        d = dossiers[0]
        self.assertEqual((d.cours, d.offre_groupee, d.mode), (self.c[0], self.offre, Mode.UNE_FOIS.value))
        self.assertEqual(d.parcours_couverts.splitlines(), self.c)

    def test_le_prix_entier_est_du_le_jour_de_l_inscription(self):
        d = self.depot.charger(ELEVE, self.c[0])
        self.assertEqual([(e.date_limite, e.montant) for e in d.dossier.echeances], [(AUJOURDHUI, 15000)])

    def test_chaque_parcours_trouve_le_dossier_de_l_offre(self):
        noms = {self.depot.charger(ELEVE, c).nom for c in self.c}
        self.assertEqual(len(noms), 1)
        self.assertEqual(set(self.depot.cours_de(ELEVE)), set(self.c))

    def test_impaye_les_quatre_parcours_sont_bloques_paye_ils_s_ouvrent(self):
        self.assertTrue(all(parcours_bloque(self.depot, ELEVE, c, AUJOURDHUI) for c in self.c))
        self.assertEqual(set(cours_bloques(self.depot, ELEVE, AUJOURDHUI)), set(self.c))
        nom = self.depot.charger(ELEVE, self.c[0]).nom
        self.depot.enregistrer_versement(nom, 15000, "virement", "VIR-OFFRE-1", AUJOURDHUI, "Administrator")
        self.assertFalse(any(parcours_bloque(self.depot, ELEVE, c, AUJOURDHUI) for c in self.c))

    def test_la_page_de_paiement_d_un_module_montre_l_offre(self):
        vue = paiement.mon_dossier(ELEVE, self.c[2])
        self.assertEqual((vue["titre"], vue["offre_groupee"], vue["reste"]), (self.offre, True, 15000))

    def test_un_changement_de_prix_ne_touche_que_les_nouveaux_inscrits(self):
        frappe.db.set_value(OFFRE, self.offre, "prix", 20000)
        self.assertEqual(self.depot.charger(ELEVE, self.c[1]).dossier.total, 15000)
        autre = utilisateur("autre.offre@example.ci")
        inscrire(self.lot, autre)
        self.assertEqual(self.depot.charger(autre, self.c[0]).dossier.total, 20000)

    def test_un_site_pas_encore_migre_ne_cherche_pas_les_parcours_couverts(self):
        with mock.patch.object(frappe.db, "has_column", return_value=False):
            self.assertIsNone(self.depot.charger(ELEVE, self.c[1]))
        self.assertIsNotNone(self.depot.charger(ELEVE, self.c[1]))

    def test_un_parcours_devenu_gratuit_ne_dispense_pas_le_dossier_de_l_offre(self):
        self.assertEqual(self.depot.a_dispenser(self.c[0]), ())


class TestDepuisLaFiche(Base):
    """Le chemin réel du visiteur : la fiche publique, puis le bouton d'inscription."""

    def setUp(self):
        super().setUp()
        reglages = frappe.get_single(DOCTYPE_REGLAGES)
        avant = {"inscriptions_ouvertes": reglages.inscriptions_ouvertes, "phase_lancement": reglages.phase_lancement}
        # la création de cohorte valide la transaction : les réglages sont remis à la main
        self.addCleanup(frappe.db.commit)  # les nettoyages passent en ordre inverse : celui-ci en dernier
        self.addCleanup(frappe.db.set_single_value, DOCTYPE_REGLAGES, avant)
        _inscriptions(True)  # le site de la CI laisse les inscriptions publiques suspendues
        self.seul = cohorte(self.c[1])  # la cohorte d'un module seul, que la facturation refuserait
        self.lot = cohorte_de(self.c)

    def test_chaque_fiche_propose_la_cohorte_de_l_offre_au_prix_de_l_offre(self):
        for c in self.c:
            o = site_api._usage().offre(c, ELEVE)
            with self.subTest(cours=c):
                self.assertTrue(o.etat.ouverte)
                self.assertEqual(o.montant, 15000)
                self.assertEqual(o.session, frappe.db.get_value("LMS Batch", self.lot, "title"))

    def test_s_inscrire_depuis_un_module_ouvre_le_dossier_de_l_offre(self):
        destination = site_api._usage().executer(self.c[2], ELEVE)
        self.assertEqual(destination, redirection_paiement(self.c[2]))
        self.assertEqual(frappe.get_all(DOSSIER, {"apprenant": ELEVE}, pluck="cours"), [self.c[0]])
        self.assertEqual(set(frappe.get_all("LMS Enrollment", {"member": ELEVE, "course": ["in", self.c]},
                                            pluck="course")), set(self.c))

    def test_la_fiche_dit_l_offre_et_le_paiement_unique(self):
        frappe.db.set_value("LMS Course", self.c[1], "published", 1)
        frappe.set_user("Guest")
        try:
            frappe.form_dict = frappe._dict(parcours=self.c[1])
            contexte = frappe._dict()
            parcours_public.get_context(contexte)
        finally:
            frappe.set_user("Administrator")
        self.assertEqual(contexte.offre_groupee, self.offre)

    def test_une_place_offerte_sur_le_porteur_ouvre_les_quatre_parcours(self):
        GratuitesFrappe().accorder(ELEVE, self.c[0], "Administrator", "sponsor")
        site_api._usage().executer(self.c[0], ELEVE)
        depot = DepotDossiersFrappe()
        self.assertTrue(depot.charger(ELEVE, self.c[3]).dossier.dispense)
        self.assertFalse(any(parcours_bloque(depot, ELEVE, c, AUJOURDHUI) for c in self.c))


class TestLesCohortesRefusees(Base):
    def test_un_dossier_anterieur_hors_offre_refuse_l_inscription(self):
        frappe.get_doc({"doctype": DOSSIER, "apprenant": ELEVE, "cours": self.c[0], "mode": "une_fois",
                        "frais_inscription": 5, "prix_une_fois": 10, "prix_deux_tranches": 15, "prix_mensuel": 20,
                        "dispense": 1}).insert(ignore_permissions=True)
        with self.assertRaisesRegex(frappe.ValidationError, "hors de l'offre"):
            inscrire(cohorte_de(self.c), ELEVE)

    def test_une_cohorte_d_un_seul_module_est_refusee(self):
        with self.assertRaisesRegex(frappe.ValidationError, "offre groupée"):
            inscrire(cohorte(self.c[1]), ELEVE)

    def test_une_cohorte_qui_porte_une_partie_de_l_offre_est_refusee(self):
        with self.assertRaisesRegex(frappe.ValidationError, "offre groupée"):
            inscrire(cohorte_de(self.c[1:]), ELEVE)
