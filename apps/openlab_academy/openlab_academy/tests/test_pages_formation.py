"""Les deux pages d'une formation : son déroulement, et l'aide. Servies à un visiteur anonyme."""
import json

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy import hooks
from openlab_academy.infrastructure import presentation_frappe, vitrine_frappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.sans_lancement import sans_phase_de_lancement
from openlab_academy.www import aide_formation, guide_formation, parcours_public


class Base(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        sans_phase_de_lancement(self)
        self.cours = DepotFrappe(commit=False).creer(parcours(title="Formation présentée"))

    def tearDown(self):
        frappe.form_dict = frappe._dict()
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def rendre(self, page, nom=None):
        frappe.set_user("Guest")
        frappe.form_dict = frappe._dict(parcours=nom or self.cours)
        contexte = frappe._dict()
        page.get_context(contexte)
        return contexte


class TestInventaire(Base):
    def test_compte_ce_qui_est_dans_les_lecons(self):
        lecon = frappe.get_all("Course Lesson", {"course": self.cours}, pluck="name", order_by="creation asc")[0]
        avant = presentation_frappe.inventaire(self.cours)
        blocs = [{"type": "image", "data": {}}, {"type": "assignment", "data": {}}, "illisible",
                 {"type": "paragraph", "data": {"text": "depart.zip"}}]
        frappe.db.set_value("Course Lesson", lecon, "content", json.dumps({"blocks": blocs}))
        apres = presentation_frappe.inventaire(self.cours)
        self.assertGreater(avant.seances, 0)
        self.assertEqual((apres.seances, apres.projets), (avant.seances, avant.projets))
        self.assertGreaterEqual(apres.figures, 1)
        self.assertGreaterEqual(apres.travaux, 1)
        self.assertGreaterEqual(apres.archives, 1)

    def test_une_lecon_illisible_ne_casse_pas_la_page(self):
        for contenu in ("pas du json", "[]", None):
            self.assertEqual(presentation_frappe._blocs(contenu), [])

    def test_une_formation_sans_chapitre(self):
        frappe.db.delete("Chapter Reference", {"parent": self.cours})
        self.assertEqual(presentation_frappe.inventaire(self.cours).seances, 0)

    def test_les_directs_a_venir_de_ses_promotions(self):
        self.assertEqual(presentation_frappe._directs(self.cours), 0)
        lot = f"lot-{frappe.generate_hash(length=8)}"
        frappe.get_doc({"doctype": "Batch Course", "parent": lot, "parenttype": "LMS Batch",
                        "parentfield": "courses", "course": self.cours}).db_insert()
        for decalage in (-1, 1):
            frappe.get_doc({"doctype": "LMS Live Class", "name": frappe.generate_hash(length=10),
                            "title": "Direct", "batch_name": lot,
                            "date": frappe.utils.add_days(frappe.utils.nowdate(), decalage)}).db_insert()
        self.assertEqual(presentation_frappe._directs(self.cours), 1)


class TestPages(Base):
    def test_le_deroulement_dit_les_supports_et_mene_a_l_aide(self):
        page = self.rendre(guide_formation)
        self.assertIn("Séances", [s.titre for s in page.supports])
        self.assertTrue(page.conseils)
        self.assertEqual(page.lien_aide, f"/parcours/{self.cours}/aide")

    def test_une_formation_inconnue_non_publiee_ou_a_venir_n_existe_pas(self):
        for page in (guide_formation, aide_formation):
            with self.assertRaises(frappe.DoesNotExistError):
                self.rendre(page, "nulle-part")
        frappe.db.set_value("LMS Course", self.cours, "upcoming", 1)
        with self.assertRaises(frappe.DoesNotExistError):
            self.rendre(guide_formation)
        frappe.db.set_value("LMS Course", self.cours, {"upcoming": 0, "published": 0})
        with self.assertRaises(frappe.DoesNotExistError):
            self.rendre(aide_formation)

    def test_l_aide_n_annonce_une_assistance_que_si_elle_est_reglee(self):
        for saisie, attendu in (("", ""), ("pas une adresse", ""), (" aide@openlab.test ", "aide@openlab.test")):
            frappe.db.set_single_value(vitrine_frappe.DOCTYPE, vitrine_frappe.CHAMP_ASSISTANCE, saisie)
            self.assertEqual(self.rendre(aide_formation).assistance, attendu)

    def test_la_fiche_mene_au_deroulement(self):
        self.assertEqual(self.rendre(parcours_public).lien_deroulement, f"/parcours/{self.cours}/deroulement")

    def test_les_deux_adresses_sont_routees(self):
        routes = {r["from_route"]: r["to_route"] for r in hooks.website_route_rules}
        self.assertEqual(routes["/parcours/<parcours>/deroulement"], "guide-formation")
        self.assertEqual(routes["/parcours/<parcours>/aide"], "aide-formation")
