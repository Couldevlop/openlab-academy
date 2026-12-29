"""La date d'ouverture réglée dans l'écran gouverne la fenêtre, et pas seulement à la première ouverture.

Ces tests ne touchent que leurs propres données : un parcours jetable, sa cohorte, et le document de
réglages, qui est unique et ne peut pas avoir de double. Pour celui-là, le garde-fou du banc interdit
la validation et vérifie après coup que le lancement du site n'a pas bougé.
"""
import datetime

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.cohorte import Cohorte
from openlab_academy.domain.fenetre import un_mois_apres
from openlab_academy.domain.reglages import Reglages
from openlab_academy.entrypoints import lancement
from openlab_academy.infrastructure.depot_cohortes_frappe import DepotCohortesFrappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.garde_banc import SansAbimerLeBanc

REGLAGES = "Reglages OpenLab Academy"
TITRE = "Parcours ouverture réglée test"
HIER = datetime.date.today() - datetime.timedelta(days=1)


class TestOuvertureReglee(SansAbimerLeBanc, FrappeTestCase):
    def setUp(self):
        super().setUp()
        self.p = parcours(title=TITRE, acces_limite_a_la_cohorte=True)
        self.cours = DepotFrappe(commit=False).creer(self.p)
        self.depot = DepotCohortesFrappe()
        self.cohorte = self.depot.creer(Cohorte.fenetre(self.p, HIER, Reglages()))
        doc = frappe.get_doc(REGLAGES)
        doc.phase_lancement = 1
        doc.set("parcours_lancement", [{"cours": self.cours}])
        doc.ouverture_lancement = doc.fermeture_lancement = None
        doc.save(ignore_permissions=True)

    def regler(self, date):
        doc = frappe.get_doc(REGLAGES)
        doc.ouverture_lancement = date
        doc.save(ignore_permissions=True)

    def test_enregistrer_l_ecran_deplace_la_fenetre(self):
        voulue = datetime.date.today() + datetime.timedelta(days=10)
        self.regler(voulue)
        self.assertEqual(self.depot.dates(self.cohorte), (voulue, un_mois_apres(voulue)))

    def test_la_date_de_fin_reglee_ferme_la_fenetre_et_se_change_seule(self):
        debut = datetime.date.today() + datetime.timedelta(days=10)
        self.regler(debut)
        for jours in (100, 200):
            doc = frappe.get_doc(REGLAGES)
            doc.fermeture_lancement = debut + datetime.timedelta(days=jours)
            doc.save(ignore_permissions=True)
            self.assertEqual(self.depot.dates(self.cohorte), (debut, debut + datetime.timedelta(days=jours)))

    def test_la_phrase_lue_par_l_apprenant_suit_les_dates(self):
        """Les dates sont écrites deux fois : dans les champs, et en toutes lettres dans le détail."""
        voulue = datetime.date(2027, 3, 1)
        self.regler(voulue)
        self.assertIn("01/03/2027", frappe.db.get_value("LMS Batch", self.cohorte, "batch_details"))
        self.assertIn("01/04/2027", frappe.db.get_value("LMS Batch", self.cohorte, "batch_details"))

    def test_parcours_retire_du_catalogue_y_revient(self):
        """Le pendant du retrait quotidien : une fenêtre qui n'est plus terminée rend le parcours."""
        frappe.db.set_value("LMS Course", self.cours, "published", 0, update_modified=False)
        self.regler(datetime.date.today())
        self.assertEqual(frappe.db.get_value("LMS Course", self.cours, "published"), 1)

    def test_fenetre_deja_terminee_ne_republie_pas(self):
        passee = datetime.date.today() - datetime.timedelta(days=90)
        frappe.db.set_value("LMS Course", self.cours, "published", 0, update_modified=False)
        self.regler(passee)
        self.assertEqual(self.depot.dates(self.cohorte), (passee, un_mois_apres(passee)))
        self.assertEqual(frappe.db.get_value("LMS Course", self.cours, "published"), 0)

    def test_un_autre_reglage_ne_touche_pas_la_fenetre(self):
        """L'écran s'enregistre pour trente raisons ; une seule concerne la fenêtre."""
        doc = frappe.get_doc(REGLAGES)
        doc.places_par_cohorte = (doc.places_par_cohorte or 30) + 1
        doc.save(ignore_permissions=True)
        self.assertEqual(self.depot.dates(self.cohorte), (HIER, un_mois_apres(HIER)))

    def test_parcours_hors_lancement_jamais_deplace(self):
        """Seuls les parcours que l'écran désigne comme visibles suivent cette date."""
        doc = frappe.get_doc(REGLAGES)
        doc.set("parcours_lancement", [])
        doc.save(ignore_permissions=True)
        self.regler(datetime.date.today() + datetime.timedelta(days=5))
        self.assertEqual(self.depot.dates(self.cohorte), (HIER, un_mois_apres(HIER)))
