import datetime
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.fenetre import un_mois_apres
from openlab_academy.domain.reglages import TITRE_LANCEMENT
from openlab_academy.entrypoints import cohorte as commande
from openlab_academy.entrypoints import install
from openlab_academy.infrastructure import depot_filieres_frappe, reglages_frappe
from openlab_academy.infrastructure.champs_frappe import champ_personnalise
from openlab_academy.tests.garde_banc import SansAbimerLeBanc
from openlab_academy.tests.test_cohorte_frappe import supprimer_cohortes

REGLAGES = "Reglages OpenLab Academy"
FONDAMENTAUX = "Fondamentaux de la Data Science"
TITRE_FENETRE = f"Promo 1 — {TITRE_LANCEMENT}"


class TestReglages(SansAbimerLeBanc, FrappeTestCase):
    def test_plateforme_en_francais_fcfa_abidjan(self):
        reglages_frappe.appliquer()
        s = frappe.get_single("System Settings")
        self.assertEqual((s.language, s.time_zone, s.currency, s.date_format),
                         ("fr", "Africa/Abidjan", "XOF", "dd-mm-yyyy"))
        self.assertEqual(frappe.db.get_single_value("LMS Settings", "default_currency"), "XOF")
        w = frappe.get_single("Website Settings")
        self.assertEqual((w.app_name, w.app_logo), ("OpenLab Academy", "/assets/openlab_academy/images/logo.svg"))

    def test_devise_xof_sans_decimales(self):
        frappe.db.delete("Currency", {"name": "XOF"})
        reglages_frappe.appliquer()
        xof = frappe.get_doc("Currency", "XOF")
        self.assertEqual((xof.enabled, xof.symbol, xof.fraction_units), (1, "FCFA", 0))

    def test_idempotent(self):
        reglages_frappe.appliquer()
        reglages_frappe.appliquer()
        self.assertEqual(frappe.db.count("Currency", {"name": "XOF"}), 1)


def sans_publication():
    """Hook exerce sans republier le catalogue.

    `seed.run` republie les huit parcours, soit plus de mille sections : deux minutes par appel depuis que le
    parcours Python a ete reecrit. Les tests qui verifient l'orchestration du hook — champs personnalises, fin de
    l'assistant, choix de l'administrateur, passage au parcours de lancement — n'ont pas besoin de ce travail :
    le site de test est deja peuple par l'installation. Ils remplacent donc la publication par un mouchard et
    verifient qu'elle est bien demandee. La publication elle-meme reste couverte, sur le vrai catalogue, par
    test_after_install_configure_et_publie et test_after_migrate_republie_les_parcours.
    """
    return mock.patch.object(install.seed, "run", return_value={})


class TestInstallation(SansAbimerLeBanc, FrappeTestCase):
    def setUp(self):
        super().setUp()
        frappe.db.set_single_value(REGLAGES, "ouverture_lancement", None)  # indépendant de l'état du banc
        frappe.db.set_single_value(REGLAGES, "fermeture_lancement", None)

    def test_after_install_configure_et_publie(self):
        frappe.db.set_single_value(REGLAGES, "lancement_initialise", 0)
        supprimer_cohortes({"title": TITRE_FENETRE})
        install.after_install(commit=False)
        self.assertEqual(frappe.db.get_single_value("System Settings", "language"), "fr")
        self.assertTrue(frappe.db.exists("LMS Course", {"title": TITRE_LANCEMENT}))
        lot = frappe.get_doc("LMS Batch", {"title": TITRE_FENETRE})
        aujourd_hui = datetime.date.today()
        self.assertEqual((lot.start_date, lot.end_date), (aujourd_hui, un_mois_apres(aujourd_hui)))
        self.assertEqual(frappe.db.get_single_value(REGLAGES, "lancement_initialise"), 1)

    def test_sans_cours_de_lancement_aucune_ligne_de_parcours(self):
        """Jamais de ligne `cours=None` dans les parcours visibles pendant le lancement.

        Une telle ligne ne ferme pas la phase : elle la rend incohérente en silence, puisque la
        visibilité se lit sur des noms de cours et qu'un `None` n'en est pas un.
        """
        frappe.db.set_single_value(REGLAGES, "lancement_initialise", 0)
        # Les parcours de lancement du site ne sont pas renommés pour l'occasion : c'est
        # l'installation qui vise des titres absents du catalogue.
        absents = mock.patch.object(install, "TITRES_LANCEMENT",
                                    ("Parcours de lancement jamais publié", "Second jamais publié"))
        with absents, mock.patch.object(install.cohorte, "ouvrir_pilote"):
            install.preparer_lancement(commit=False)
        self.assertEqual(frappe.get_single(REGLAGES).get("parcours_lancement"), [])

    def test_le_lancement_expose_chaque_parcours_annonce(self):
        """Tous les parcours du lancement, et pas seulement le pilote.

        La phase cache tout ce qu'elle n'énumère pas : un parcours absent de la liste est introuvable
        et refuse les inscriptions, alors même qu'il est publié.
        """
        frappe.db.set_single_value(REGLAGES, "lancement_initialise", 0)
        with mock.patch.object(install.cohorte, "ouvrir_pilote"):
            install.preparer_lancement(commit=False)
        lignes = [ligne.cours for ligne in frappe.get_single(REGLAGES).parcours_lancement]
        attendus = [frappe.db.get_value("LMS Course", {"title": titre})
                    for titre in install.TITRES_LANCEMENT]
        self.assertEqual(lignes, attendus)
        self.assertNotIn(None, lignes)

    def test_migration_site_existant(self):
        """Un site déjà installé, réglé sur l'ancien parcours pilote, passe au parcours de lancement."""
        with sans_publication():
            install.after_migrate(commit=False)
        frappe.db.set_single_value(REGLAGES, "parcours_pilote", FONDAMENTAUX)
        commande.ouvrir_pilote(commit=False)
        supprimer_cohortes({"title": TITRE_FENETRE})
        doc = frappe.get_doc(REGLAGES)
        doc.phase_lancement = 0
        doc.set("parcours_lancement", [])
        doc.lancement_initialise = 0
        doc.save(ignore_permissions=True)
        avant = frappe.get_all("LMS Batch", {"title": ("like", f"Promo 1 — {FONDAMENTAUX}%")},
                               ["name", "start_date", "end_date"])
        self.assertTrue(avant)
        with sans_publication() as publication:
            install.after_migrate(commit=False)
        publication.assert_called_once()
        doc = frappe.get_doc(REGLAGES)
        self.assertEqual(doc.parcours_pilote, TITRE_LANCEMENT)
        self.assertEqual(doc.phase_lancement, 1)
        self.assertEqual([ligne.cours for ligne in doc.parcours_lancement],
                         [frappe.db.get_value("LMS Course", {"title": titre})
                          for titre in install.TITRES_LANCEMENT])
        self.assertEqual(doc.lancement_initialise, 1)
        self.assertTrue(frappe.db.exists("LMS Batch", {"title": TITRE_FENETRE}))
        apres = frappe.get_all("LMS Batch", {"title": ("like", f"Promo 1 — {FONDAMENTAUX}%")},
                               ["name", "start_date", "end_date"])
        self.assertEqual(apres, avant)

    def test_choix_de_l_administrateur_conserve(self):
        """Une fois le lancement initialisé, une migration ne remet rien en cause."""
        with sans_publication():
            install.after_migrate(commit=False)
        doc = frappe.get_doc(REGLAGES)
        doc.phase_lancement = 0
        doc.parcours_pilote = FONDAMENTAUX
        doc.set("parcours_lancement", [])
        doc.lancement_initialise = 1
        doc.save(ignore_permissions=True)
        with sans_publication():
            install.after_migrate(commit=False)
        doc = frappe.get_doc(REGLAGES)
        self.assertEqual((doc.phase_lancement, doc.parcours_pilote, len(doc.parcours_lancement)),
                         (0, FONDAMENTAUX, 0))

    def test_after_migrate_republie_les_parcours(self):
        self.assertIn("openlab_academy.entrypoints.install.after_migrate", frappe.get_hooks("after_migrate"))
        frappe.db.set_value("LMS Course", {"title": "AI Engineer"}, "short_introduction", "périmé")
        install.after_migrate(commit=False)
        self.assertNotEqual(frappe.db.get_value("LMS Course", {"title": "AI Engineer"}, "short_introduction"),
                            "périmé")

    def test_after_migrate_termine_l_assistant_d_installation(self):
        """Un site déjà installé reçoit aussi les réglages : sinon le bureau /app reste sur l'assistant, sans barre."""
        frappe.db.set_value("Installed Application", {"app_name": "lms"}, "is_setup_complete", 0)
        frappe.db.set_default("desktop:home_page", "setup-wizard")
        with sans_publication():
            install.after_migrate(commit=False)
        self.assertEqual(frappe.db.get_value("Installed Application", {"app_name": "lms"}, "is_setup_complete"), 1)
        self.assertEqual(frappe.db.get_default("desktop:home_page"), "workspace")

    def test_installation_non_exposee_a_l_api(self):
        """OWASP A01 : aucune fonction d'installation n'est appelable via /api/method."""
        for fonction in (install.after_install, install.after_migrate, reglages_frappe.appliquer):
            with self.subTest(fonction=fonction.__name__), self.assertRaises(frappe.PermissionError):
                frappe.is_whitelisted(fonction)


class TestMigrationSansValidation(SansAbimerLeBanc, FrappeTestCase):
    """`commit=False` est un contrat, et c'est le seul filet des suites qui traversent l'installation.

    Une validation qui se glisse dans ce passage transforme en écriture définitive tout ce que le test
    avait posé avant elle, y compris la suppression d'une cohorte ou la remise à zéro des réglages de
    lancement. C'est ainsi que le site a perdu son parcours au catalogue pendant une suite verte.

    Le contrat porte sur un site déjà à jour, le seul cas où ces suites tournent : une vraie migration
    de schéma valide par elle-même, le DDL de MariaDB étant implicitement validé, et c'est son droit.
    """

    def test_migration_ne_valide_rien_quand_on_le_lui_interdit(self):
        with sans_publication():
            install.after_migrate(commit=False)
        frappe.db.commit.assert_not_called()

    def test_installation_ne_valide_rien_quand_on_le_lui_interdit(self):
        with sans_publication():
            install.after_install(commit=False)
        frappe.db.commit.assert_not_called()


class TestChampPersonnalise(FrappeTestCase):
    """Un champ déjà posé n'est pas réécrit, description en chevrons comprise.

    Frappe filtre le HTML des champs texte à l'enregistrement : la description « /filiere/<clé> »
    revient « /filiere/&lt;clé&gt; ». Comparée telle quelle à la valeur déclarée, elle montrait un
    écart éternel, le champ était réécrit à chaque migration, et `Custom Field.on_update` appelle
    `frappe.db.updatedb`, qui valide la transaction. Une seule description mal comparée suffisait
    donc à percer le `commit=False` de toute l'installation.
    """

    DT = "LMS Program"
    NOM = "ol_champ_essai"
    PROPRIETES = {"fieldtype": "Small Text", "label": "Essai",
                  "description": "Adresse publique de la filière, /filiere/<clé>."}

    def tearDown(self):
        frappe.db.rollback()
        frappe.db.delete("Custom Field", {"dt": self.DT, "fieldname": self.NOM})
        frappe.db.commit()
        frappe.clear_cache(doctype=self.DT)

    def test_description_en_chevrons_posee_une_seule_fois(self):
        champ_personnalise(self.DT, self.NOM, self.PROPRIETES)
        with mock.patch("frappe.model.document.Document.save") as ecrit:
            champ_personnalise(self.DT, self.NOM, self.PROPRIETES)
        ecrit.assert_not_called()

    def test_propriete_vraiment_changee_toujours_reecrite(self):
        champ_personnalise(self.DT, self.NOM, self.PROPRIETES)
        champ_personnalise(self.DT, self.NOM, {**self.PROPRIETES, "label": "Autre"})
        self.assertEqual(frappe.db.get_value("Custom Field", {"dt": self.DT, "fieldname": self.NOM}, "label"),
                         "Autre")

    def test_champs_de_la_filiere_stables_apres_une_migration(self):
        """Le cas réel : deux descriptions en chevrons sur « LMS Program »."""
        depot_filieres_frappe.preparer()
        with mock.patch("frappe.model.document.Document.save") as ecrit:
            depot_filieres_frappe.preparer()
        ecrit.assert_not_called()


class TestChampsLancement(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()
        install.preparer_champs_lancement()
        frappe.db.commit()

    def test_champs_de_lancement_crees(self):
        frappe.db.delete("Custom Field", {"fieldname": ["in", ["acces_limite_cohorte", "video_lecon",
                                                               "delai_exercices_minutes"]]})
        install.preparer_champs_lancement()
        install.preparer_champs_lancement()
        (limite,) = frappe.get_all("Custom Field", {"dt": "LMS Course", "fieldname": "acces_limite_cohorte"},
                                   ["fieldtype", "label", "permlevel"])
        self.assertEqual((limite.fieldtype, limite.label, limite.permlevel),
                         ("Check", "Accès limité aux dates de la cohorte", 1))
        (video,) = frappe.get_all("Custom Field", {"dt": "Course Lesson", "fieldname": "video_lecon"},
                                  ["fieldtype", "label", "description", "insert_after"])
        self.assertEqual((video.fieldtype, video.label, video.description, video.insert_after),
                         ("Attach", "Vidéo de la leçon",
                          "Lien YouTube, Vimeo ou fichier vidéo ; affichée en tête de la leçon.", "title"))
        (delai,) = frappe.get_all("Custom Field", {"dt": "LMS Course", "fieldname": "delai_exercices_minutes"},
                                  ["fieldtype", "label", "permlevel"])
        self.assertEqual((delai.fieldtype, delai.label, delai.permlevel),
                         ("Int", "Délai avant les exercices (minutes)", 1))

    def test_champs_remis_a_jour_et_appel_a_l_installation(self):
        nom = frappe.db.get_value("Custom Field", {"dt": "LMS Course", "fieldname": "acces_limite_cohorte"})
        frappe.db.set_value("Custom Field", nom, {"permlevel": 0, "label": "Ancien"})
        install.preparer_champs_lancement()
        self.assertEqual(frappe.db.get_value("Custom Field", nom, ["permlevel", "label"]),
                         (1, "Accès limité aux dates de la cohorte"))
        for fonction in (install.after_install, install.after_migrate):
            frappe.db.delete("Custom Field", {"fieldname": "video_lecon"})
            with sans_publication() as publication:
                fonction(commit=False)
            publication.assert_called_once()
            self.assertTrue(frappe.db.exists("Custom Field", {"dt": "Course Lesson", "fieldname": "video_lecon"}))


class TestContenuLongDesLecons(FrappeTestCase):
    """Une leçon riche dépasse 65 535 octets : la colonne doit l'accepter, sinon la publication échoue.

    Le champ `content` de « Course Lesson » est déclaré Text par l'application LMS, donc stocké en `text`
    dans MariaDB. Les séances de ce parcours, avec leurs tableaux, leurs figures et leurs extraits de code,
    passent cette limite : MariaDB refuse alors l'insertion avec « Data too long for column 'content' », et
    tout le parcours échoue à la publication. L'installation élargit donc la colonne, par le mécanisme
    prévu pour cela, et cette garantie est vérifiée ici.
    """

    def tearDown(self):
        frappe.db.rollback()

    def test_colonne_contenu_au_dela_de_65535_octets(self):
        install.preparer_contenu_long()
        type_colonne = frappe.db.sql(
            """select data_type from information_schema.columns
               where table_schema = database() and table_name = 'tabCourse Lesson'
                 and column_name = 'content'""")[0][0]
        self.assertIn(type_colonne.lower(), ("mediumtext", "longtext"))

    def test_une_lecon_de_quatre_vingt_mille_octets_s_enregistre(self):
        install.preparer_contenu_long()
        cours = frappe.get_doc({"doctype": "LMS Course", "title": "Contenu long essai",
                                "short_introduction": "x", "description": "x"}).insert(ignore_permissions=True)
        chapitre = frappe.get_doc({"doctype": "Course Chapter", "title": "Chapitre",
                                   "course": cours.name}).insert(ignore_permissions=True)
        lecon = frappe.get_doc({"doctype": "Course Lesson", "title": "Leçon longue", "course": cours.name,
                                "chapter": chapitre.name, "content": "é" * 40000}).insert(ignore_permissions=True)
        self.assertEqual(len(frappe.db.get_value("Course Lesson", lecon.name, "content")), 40000)
