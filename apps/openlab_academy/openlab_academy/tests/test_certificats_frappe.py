"""Un parcours gratuit ne délivre pas de certificat, et la page du cours n'en annonce pas."""
import datetime

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.cohorte import Cohorte
from openlab_academy.domain.reglages import Reglages
from openlab_academy.entrypoints import lms
from openlab_academy.infrastructure.depot_cohortes_frappe import DepotCohortesFrappe
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.patches import reserver_le_certificat_aux_payants as patch
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.sans_lancement import sans_parcours_limites, sans_phase_de_lancement
from openlab_academy.tests.test_blocage_frappe import suivre, utilisateur

ELEVE = "eleve.certificat@openlab.test"
DEBUT = datetime.date(2027, 1, 4)


class TestCertificatReserveAuxPayants(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")
        lms.vider_cache()
        frappe.db.rollback()

    def creer(self, titre: str, gratuit: bool) -> str:
        self.fiche = parcours(title=titre, gratuit=gratuit)
        return DepotFrappe(commit=False).creer(self.fiche)

    def annonce(self, cours: str) -> int:
        return int(frappe.db.get_value("LMS Course", cours, "enable_certification"))

    def cocher(self, cours: str, gratuit: int) -> None:
        doc = frappe.get_doc("LMS Course", cours)
        doc.set(CHAMP_GRATUIT, gratuit)
        doc.save(ignore_permissions=True)

    def test_la_publication_reserve_le_certificat_aux_payants(self):
        self.assertEqual(self.annonce(self.creer("Certificat essai gratuit", True)), 0)
        self.assertEqual(self.annonce(self.creer("Certificat essai payant", False)), 1)

    def test_la_case_gratuite_de_la_console_emporte_le_certificat(self):
        cours = self.creer("Certificat essai console", False)
        self.cocher(cours, 1)
        self.assertEqual(self.annonce(cours), 0)
        self.cocher(cours, 0)
        self.assertEqual(self.annonce(cours), 1)

    def test_un_payant_sans_certificat_par_choix_le_reste(self):
        cours = self.creer("Certificat essai choix", False)
        frappe.db.set_value("LMS Course", cours, "enable_certification", 0)
        frappe.get_doc("LMS Course", cours).save(ignore_permissions=True)
        self.assertEqual(self.annonce(cours), 0)

    def test_un_parcours_conserve_perd_aussi_l_annonce(self):
        cours = self.creer("Certificat essai conserve", True)
        frappe.db.set_value("LMS Course", cours, "enable_certification", 1)
        DepotFrappe(commit=False).completer(cours, self.fiche)
        self.assertEqual(self.annonce(cours), 0)

    def test_la_cohorte_d_un_gratuit_n_annonce_pas_de_certification(self):
        for titre, gratuit in (("Certificat cohorte gratuite", True), ("Certificat cohorte payante", False)):
            self.creer(titre, gratuit)
            lot = DepotCohortesFrappe().creer(Cohorte.fenetre(self.fiche, DEBUT, Reglages()))
            self.assertEqual(frappe.db.get_value("LMS Batch", lot, "certification"), int(not gratuit))

    def test_l_apprenant_qui_a_tout_fini_n_obtient_rien_sur_un_gratuit(self):
        cours = self.creer("Certificat essai fini", True)
        sans_phase_de_lancement(self)
        sans_parcours_limites(self)
        lms.vider_cache()
        utilisateur(ELEVE)
        suivre(cours, ELEVE)
        frappe.db.set_value("LMS Enrollment", {"course": cours, "member": ELEVE}, "progress", 100)
        frappe.set_user(ELEVE)
        with self.assertRaises(frappe.ValidationError):
            lms.create_certificate(cours)
        with self.assertRaisesRegex(frappe.PermissionError, "ne délivre pas de certificat"):
            frappe.get_doc({"doctype": "LMS Certificate", "member": ELEVE, "course": cours,
                            "issue_date": frappe.utils.nowdate()}).insert(ignore_permissions=True)
        self.assertFalse(frappe.db.exists("LMS Certificate", {"member": ELEVE, "course": cours}))

    def test_le_patch_corrige_les_gratuits_et_leurs_cohortes_seulement(self):
        etats = []
        for titre, gratuit in (("Certificat patch gratuit", True), ("Certificat patch payant", False)):
            cours = self.creer(titre, gratuit)
            lot = DepotCohortesFrappe().creer(Cohorte.fenetre(self.fiche, DEBUT, Reglages()))
            frappe.db.set_value("LMS Course", cours, "enable_certification", 1)
            frappe.db.set_value("LMS Batch", lot, "certification", 1)
            etats.append((cours, lot))
        patch.execute()
        self.assertEqual([(self.annonce(cours), frappe.db.get_value("LMS Batch", lot, "certification"))
                          for cours, lot in etats], [(0, 0), (1, 1)])
