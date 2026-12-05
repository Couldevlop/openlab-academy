"""Les points d'entrée appliquent ce qui est réglé dans l'écran « Reglages OpenLab Academy »."""
import json
import pathlib
import tempfile

import frappe
import yaml
from frappe.tests.utils import FrappeTestCase

from openlab_academy.entrypoints import cohorte, seed
from openlab_academy.infrastructure import reglages_frappe, reglages_source_frappe
from openlab_academy.tests.fabriques import parcours_brut
from openlab_academy.tests.test_cohorte_frappe import supprimer_cohortes

TITRE = "Parcours réglages test"
FONDAMENTAUX = "Fondamentaux de la Data Science"  # parcours ordinaire : le parcours de lancement a une cohorte-fenêtre


def regler(**valeurs):
    """Repart des réglages par défaut (la base de dev peut contenir des réglages modifiés) puis applique."""
    doc = frappe.get_single("Reglages OpenLab Academy")
    doc.set("rythmes", [])
    doc.flags.ignore_validate = True
    doc.save(ignore_permissions=True)
    reglages_source_frappe.initialiser()
    doc = frappe.get_single("Reglages OpenLab Academy")
    rythmes = valeurs.pop("rythmes", [])
    doc.update(valeurs)
    for r in rythmes:
        doc.append("rythmes", r)
    doc.save(ignore_permissions=True)


class TestBranchementReglages(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def _publier(self, brut):
        with tempfile.TemporaryDirectory() as d:
            pathlib.Path(d, "a.yaml").write_text(yaml.safe_dump(brut, allow_unicode=True), encoding="utf-8")
            return seed.run(d, commit=False)

    def test_publication_utilise_les_reglages(self):
        regler(heures_par_module=6, formateur="Administrator")
        doc = frappe.get_single("Reglages OpenLab Academy")
        doc.bareme[0].nom, doc.bareme[0].poids, doc.bareme[1].poids = "Démo", 50, 15
        doc.set("exigences", [{"texte": "Exigence maison"}])
        doc.save(ignore_permissions=True)
        brut = parcours_brut()
        brut["title"] = TITRE
        self.assertEqual(self._publier(brut), {TITRE: "cree"})
        cours = frappe.db.get_value("LMS Course", {"title": TITRE})
        module = frappe.get_doc("Course Lesson", {"course": cours, "title": ["like", "01 ·%"]})
        projet = frappe.get_doc("Course Lesson", {"course": cours, "title": ["like", "Énoncé —%"]})
        self.assertIn("~6 h", module.content)
        contenu = json.dumps(json.loads(projet.content), ensure_ascii=False)
        self.assertIn("Exigence maison", contenu)
        self.assertIn("Démo : 50 %", contenu)

    def test_nombre_de_projets_regle(self):
        regler(projets_par_portfolio=3)
        brut = parcours_brut()
        brut["title"] = TITRE
        brut["portfolio"] = brut["portfolio"][:3]
        self.assertEqual(self._publier(brut), {TITRE: "cree"})

    def test_cohorte_avec_un_rythme_ajoute_dans_l_ecran(self):
        regler(parcours_pilote=FONDAMENTAUX,
               rythmes=[{"code": "week-end", "libelle": "Week-end", "samedi": 5, "dimanche": 5}])
        seed.run(commit=False)
        resultat = cohorte.ouvrir_pilote(rythme="week-end", commit=False)
        b = frappe.get_doc("LMS Batch", resultat["cohorte"])
        self.assertTrue(b.title.endswith("· Week-end 10 h"))
        self.assertIn("5 h les samedi et dimanche", b.batch_details)

    def test_horaires_de_seance_regles(self):
        regler(parcours_pilote=FONDAMENTAUX, heure_debut="19:00:00", heure_fin="21:00:00")
        seed.run(commit=False)
        supprimer_cohortes({"title": ["like", f"Promo 1 — {FONDAMENTAUX}%"]})
        b = frappe.get_doc("LMS Batch", cohorte.ouvrir_pilote(commit=False)["cohorte"])
        self.assertEqual((str(b.start_time), str(b.end_time)), ("19:00:00", "21:00:00"))

    def test_parcours_pilote_absent_message_explicite(self):
        regler(parcours_pilote="Parcours inexistant")
        with self.assertRaisesRegex(ValueError, "parcours pilote « Parcours inexistant » introuvable"):
            cohorte.ouvrir_pilote(commit=False)

    def test_autre_devise(self):
        regler(devise="EUR")
        reglages_frappe.appliquer()
        self.assertEqual(frappe.db.get_single_value("System Settings", "currency"), "EUR")
        self.assertEqual(frappe.db.get_value("Currency", "EUR", "enabled"), 1)

    def test_assistant_d_installation_marque_termine(self):
        """Langue, fuseau et devise sont réglés ici : l'assistant Frappe ne doit plus bloquer le bureau (/app)."""
        for app in frappe.get_all("Installed Application", pluck="name"):
            frappe.db.set_value("Installed Application", app, "is_setup_complete", 0)
        frappe.db.set_single_value("System Settings", "setup_complete", 0)
        reglages_frappe.appliquer()
        self.assertEqual(set(frappe.get_all("Installed Application", pluck="is_setup_complete")), {1})
        self.assertEqual(frappe.db.get_single_value("System Settings", "setup_complete"), 1)

    def test_logo_de_la_barre_laterale_du_lms(self):
        """Le LMS affiche Website Settings.banner_image, résolu par une fiche File ; sans elle, son logo par défaut."""
        from lms.lms.api import get_branding

        frappe.db.set_single_value("Website Settings", "banner_image", "")
        reglages_frappe.appliquer()
        reglages_frappe.appliquer()  # idempotent : une seule fiche File
        url = frappe.db.get_single_value("Website Settings", "banner_image")
        self.assertEqual(frappe.db.count("File", {"file_url": url}), 1)
        self.assertEqual(get_branding().banner_image["file_url"], url)

    def test_marque_de_la_plateforme_reglee(self):
        regler(nom_plateforme="Académie Test", devise="XOF", langue="fr")
        reglages_frappe.appliquer()
        self.assertEqual(frappe.db.get_single_value("Website Settings", "app_name"), "Académie Test")


LOGO = "/assets/openlab_academy/images/logo.svg"
SECOND_LOGO = "/assets/openlab_academy/images/logo-horizontal.svg"


class TestLeLogoRecopieDansLesFichiersPublics(FrappeTestCase):
    """Le LMS ne résout `banner_image` que par une fiche File, et Frappe n'en accepte pas sur /assets.

    Un logo livré par l'app est donc recopié une fois dans les fichiers publics. Trois chemins, et
    deux d'entre eux n'étaient pas éprouvés : le passage d'une adresse qui n'est pas un asset, et la
    première recopie. Une erreur ici ne casse pas un test, elle fait disparaître le logo du site.
    """

    def tearDown(self):
        frappe.db.rollback()

    def test_une_adresse_qui_n_est_pas_un_asset_passe_telle_quelle(self):
        """Un logo déjà hébergé ailleurs, ou déjà dans /files : rien à recopier."""
        for adresse in ("https://exemple.test/logo.png", "/files/logo.png", ""):
            with self.subTest(adresse):
                self.assertEqual(reglages_frappe._fichier_public(adresse), adresse)

    def test_un_asset_est_recopie_en_fiche_publique(self):
        """La lecture se fait dans le dossier public de l'app, et non dans sites/assets : celui-ci
        n'existe pas encore pendant `install-app`, moment ou ce code tourne pour la premiere fois.

        Le cas vise `logo-horizontal.svg` et non le logo de la marque : l'installation a deja
        recopie celui-ci, et l'eprouver ici suivrait le chemin du second appel au lieu de celui de
        la recopie. Verifie sur le banc : la fiche du premier existe, celle du second non.
        """
        url = reglages_frappe._fichier_public(SECOND_LOGO)
        self.assertEqual(url, "/files/marque-logo-horizontal.svg")
        self.assertEqual(frappe.db.get_value("File", {"file_url": url}, "is_private"), 0)

    def test_le_second_appel_reprend_la_fiche_deja_posee(self):
        """Sans cela, chaque passage de l'installation laisserait une fiche de plus."""
        self.assertEqual(reglages_frappe._fichier_public(LOGO),
                         reglages_frappe._fichier_public(LOGO))


class TestOuLeCatalogueRenvoie(FrappeTestCase):
    """`cible_du_catalogue` lit la redirection dans Website Settings, et non dans le code.

    C'est la ligne que l'administrateur voit et peut corriger. Absente, il n'y a rien à faire — et
    c'est ce cas-là qui n'était pas éprouvé : la case décochée retire la ligne, et la fonction doit
    rendre None plutôt que de renvoyer vers une page qui n'existe plus.
    """

    def tearDown(self):
        frappe.db.rollback()
        frappe.clear_cache(doctype="Website Settings")

    def test_sans_redirection_du_catalogue_il_n_y_a_pas_de_cible(self):
        site = frappe.get_single("Website Settings")
        site.set("route_redirects", [])
        site.save(ignore_permissions=True)
        frappe.clear_cache(doctype="Website Settings")
        self.assertIsNone(reglages_frappe.cible_du_catalogue())

    def test_une_redirection_etrangere_ne_tient_pas_lieu_de_cible(self):
        """Une autre redirection posée par l'administrateur ne doit pas être prise pour la nôtre."""
        site = frappe.get_single("Website Settings")
        site.set("route_redirects", [{"source": "/autre-chose", "target": "/ailleurs",
                                      "redirect_http_status": 301}])
        site.save(ignore_permissions=True)
        frappe.clear_cache(doctype="Website Settings")
        self.assertIsNone(reglages_frappe.cible_du_catalogue())
