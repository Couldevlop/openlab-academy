"""La façade publique est une vitrine : elle montre tout le catalogue, et n'engage rien.

Deux exigences gouvernent ce fichier, et elles tirent en sens contraire.

La première : **tout le catalogue se montre**. Un parcours masqué par la phase de lancement est
visible du visiteur, fiche comprise. L'existence et le programme des parcours à venir sont devenus
l'argument de vente — c'est un renversement assumé de la précaution d'origine, qui les traitait
comme inexistants.

La seconde : **la vitrine ne livre que ce qu'elle annonce**. Le corps des séances reste aux
inscrits ; `published` reste l'interrupteur qui retire une page du site ; et une fiche qui
n'accueille personne n'affiche ni session, ni dates, ni places restantes.
"""
from pathlib import Path

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.cohorte import PLACES_FENETRE
from openlab_academy.entrypoints import site_api
from openlab_academy.infrastructure.inscriptions_frappe import (PLACES_PAR_DEFAUT,
                                                                CohortesPubliquesFrappe,
                                                                TarifsPublicsFrappe)
from openlab_academy.infrastructure import domaines_frappe
from openlab_academy.www import catalogue_public

DOCTYPE_REGLAGES = "Reglages OpenLab Academy"
CHAMP_GRATUIT = catalogue_public.CHAMP_GRATUIT
CORPS_SECRET = "Le corps de la séance, réservé aux inscrits."
TITRE_SEANCE = "Installer la chaîne de développement"


class TestLaVitrineMontreToutLeCatalogue(FrappeTestCase):
    def setUp(self):
        self.ouvert = self.cours("Vitrine — parcours ouvert")
        self.masque = self.cours("Vitrine — parcours masqué")
        self.depublie = self.cours("Vitrine — parcours retiré", publie=0)
        doc = frappe.get_single(DOCTYPE_REGLAGES)
        doc.phase_lancement = 1
        doc.set("parcours_lancement", [{"cours": self.ouvert}])
        doc.save(ignore_permissions=True)
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def cours(self, titre, publie=1):
        return frappe.get_doc({"doctype": "LMS Course", "title": titre, "short_introduction": "i",
                               "description": "d", "published": publie,
                               "instructors": [{"instructor": "Administrator"}]}
                              ).insert(ignore_permissions=True).name

    def noms_visibles(self):
        return [p.name for p in catalogue_public.parcours_visibles()]

    def test_un_parcours_masque_par_la_phase_de_lancement_est_au_catalogue(self):
        """C'est tout l'objet du lot : un catalogue de neuf entrées dont huit sont cachées se lit
        comme un catalogue d'une entrée."""
        self.assertIn(self.masque, self.noms_visibles())

    def test_le_parcours_du_lancement_y_est_aussi(self):
        self.assertIn(self.ouvert, self.noms_visibles())

    def test_un_parcours_retire_du_catalogue_n_y_est_pas(self):
        """`published` reste l'interrupteur : `retirer_parcours_echus` dépublie chaque nuit un
        parcours limité dont la fenêtre s'est fermée, et un brouillon commencé dans
        l'administration ne doit pas devenir public en naissant."""
        self.assertNotIn(self.depublie, self.noms_visibles())

    def test_la_fiche_d_un_parcours_masque_repond(self):
        self.assertEqual(site_api.parcours_du_catalogue(self.masque), self.masque)

    def test_la_fiche_d_un_parcours_retire_reste_introuvable(self):
        self.assertEqual(site_api.parcours_du_catalogue(self.depublie), "")

    def test_un_parcours_inconnu_reste_introuvable(self):
        self.assertEqual(site_api.parcours_du_catalogue("parcours-qui-n-existe-pas"), "")

    def test_un_nom_qui_n_est_pas_une_chaine_est_refuse(self):
        """Le nom vient de l'URL ou du client : il ne doit pas atteindre la base tel quel."""
        for valeur in (None, 0, [], {"name": "x"}):
            with self.subTest(repr(valeur)):
                self.assertEqual(site_api.parcours_du_catalogue(valeur), "")


class TestLaVitrineNeLivreQueCeQuElleAnnonce(FrappeTestCase):
    def setUp(self):
        self.masque = self.cours("Vitrine — contenu réservé")
        self.chapitre = frappe.get_doc({"doctype": "Course Chapter", "title": "Les bases",
                                        "course": self.masque}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Chapter Reference", "parent": self.masque,
                        "parenttype": "LMS Course", "parentfield": "chapters",
                        "chapter": self.chapitre.name, "idx": 1}).insert(ignore_permissions=True)
        lecon = frappe.get_doc({"doctype": "Course Lesson", "title": TITRE_SEANCE,
                                "chapter": self.chapitre.name, "course": self.masque,
                                "content": CORPS_SECRET}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Lesson Reference", "parent": self.chapitre.name,
                        "parenttype": "Course Chapter", "parentfield": "lessons",
                        "lesson": lecon.name, "idx": 1}).insert(ignore_permissions=True)
        doc = frappe.get_single(DOCTYPE_REGLAGES)
        doc.phase_lancement = 1
        doc.set("parcours_lancement", [])
        doc.save(ignore_permissions=True)
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def cours(self, titre):
        return frappe.get_doc({"doctype": "LMS Course", "title": titre, "short_introduction": "i",
                               "description": "d", "published": 1,
                               "instructors": [{"instructor": "Administrator"}]}
                              ).insert(ignore_permissions=True).name

    def test_le_programme_montre_les_titres_et_jamais_le_corps(self):
        from openlab_academy.www import parcours_public
        programme = parcours_public._programme(self.masque)
        rendu = repr(programme)
        self.assertIn(TITRE_SEANCE, rendu)
        self.assertNotIn(CORPS_SECRET, rendu)

    def test_un_chapitre_sans_titre_est_ecarte_du_programme(self):
        """Un bloc anonyme n'apprend rien au visiteur, et une puce vide dans un programme se voit."""
        from openlab_academy.www import parcours_public
        muet = frappe.get_doc({"doctype": "Course Chapter", "title": "À nommer",
                               "course": self.masque}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Chapter Reference", "parent": self.masque,
                        "parenttype": "LMS Course", "parentfield": "chapters",
                        "chapter": muet.name, "idx": 2}).insert(ignore_permissions=True)
        frappe.db.set_value("Course Chapter", muet.name, "title", "")
        titres = [bloc["titre"] for bloc in parcours_public._programme(self.masque)]
        self.assertEqual(titres, ["Les bases"])

    def test_une_seance_sans_titre_est_ecartee_du_bloc(self):
        from openlab_academy.www import parcours_public
        lecon = frappe.get_doc({"doctype": "Course Lesson", "title": "À nommer",
                                "chapter": self.chapitre.name, "course": self.masque,
                                "content": ""}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Lesson Reference", "parent": self.chapitre.name,
                        "parenttype": "Course Chapter", "parentfield": "lessons",
                        "lesson": lecon.name, "idx": 2}).insert(ignore_permissions=True)
        frappe.db.set_value("Course Lesson", lecon.name, "title", "")
        self.assertEqual(parcours_public._programme(self.masque)[0]["seances"], [TITRE_SEANCE])

    def test_l_offre_d_un_parcours_sans_cohorte_ne_promet_ni_date_ni_place(self):
        offre = site_api.offre(self.masque)
        self.assertFalse(offre["ouverte"])
        self.assertEqual(offre["session"], "")
        self.assertEqual((offre["debut"], offre["fin"]), ("", ""))
        self.assertEqual(offre["places_restantes"], 0)

    def test_l_offre_d_un_parcours_retire_est_refusee(self):
        depublie = self.cours("Vitrine — offre retirée")
        frappe.db.set_value("LMS Course", depublie, "published", 0)
        frappe.clear_document_cache("LMS Course", depublie)
        with self.assertRaises(frappe.DoesNotExistError):
            site_api.offre(depublie)


class TestLaPorteDInscriptionDuSite(FrappeTestCase):
    """`inscrire` est le seul point d'écriture de la façade, et il est fermé tant que les réglages
    ne l'ont pas réouvert. Un bouton caché dans un gabarit n'est pas une règle : c'est ici que le
    refus doit se voir."""

    def setUp(self):
        self.cours = frappe.get_doc(
            {"doctype": "LMS Course", "title": "Porte — parcours gratuit", "short_introduction": "i",
             "description": "d", "published": 1, CHAMP_GRATUIT: 1,
             "instructors": [{"instructor": "Administrator"}]}).insert(ignore_permissions=True).name
        self.apprenant = self.eleve("porte.eleve@example.ci")
        # La phase de lancement masque tout parcours hors de sa liste, et le crochet
        # `LMS Enrollment` du LMS refuse alors l'inscription — ce qui est son travail. Ici on
        # éprouve la porte de la façade, pas le masquage : on sort donc de la phase.
        doc = frappe.get_single(DOCTYPE_REGLAGES)
        doc.phase_lancement = 0
        doc.save(ignore_permissions=True)
        self.suspendre(True)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def eleve(self, courriel):
        if not frappe.db.exists("User", courriel):
            frappe.get_doc({"doctype": "User", "email": courriel, "first_name": "Porte",
                            "send_welcome_email": 0}).insert(ignore_permissions=True)
        return courriel

    def suspendre(self, suspendues):
        doc = frappe.get_single(DOCTYPE_REGLAGES)
        doc.inscriptions_ouvertes = 0 if suspendues else 1
        doc.save(ignore_permissions=True)

    def test_un_appel_direct_est_refuse_pendant_la_suspension(self):
        frappe.set_user(self.apprenant)
        with self.assertRaises(frappe.ValidationError):
            site_api.inscrire(self.cours)
        self.assertFalse(frappe.db.exists("LMS Enrollment",
                                          {"course": self.cours, "member": self.apprenant}))

    def test_un_parcours_retire_est_refuse_comme_inexistant(self):
        frappe.set_user(self.apprenant)
        with self.assertRaises(frappe.DoesNotExistError):
            site_api.inscrire("parcours-qui-n-existe-pas")

    def test_un_visiteur_sans_compte_est_refuse(self):
        """Garde-fou de dernier recours : la page ne montre le bouton qu'aux connectés, l'API ne
        s'y fie pas."""
        self.suspendre(False)
        frappe.set_user("Guest")
        with self.assertRaises(frappe.ValidationError):
            site_api.inscrire(self.cours)

    def test_reouverte_la_porte_inscrit_l_utilisateur_de_la_session(self):
        self.suspendre(False)
        frappe.set_user(self.apprenant)
        destination = site_api.inscrire(self.cours)["destination"]
        self.assertIn(self.cours, destination)
        self.assertTrue(frappe.db.exists("LMS Enrollment",
                                         {"course": self.cours, "member": self.apprenant}))

    def test_un_deuxieme_appel_ne_cree_pas_une_seconde_inscription(self):
        """Rejouable : deux clics, ou un double envoi, ne doivent pas doubler l'inscription."""
        self.suspendre(False)
        frappe.set_user(self.apprenant)
        site_api.inscrire(self.cours)
        site_api.inscrire(self.cours)
        self.assertEqual(frappe.db.count("LMS Enrollment",
                                         {"course": self.cours, "member": self.apprenant}), 1)

    def test_l_offre_est_lisible_par_un_visiteur_sans_compte(self):
        """C'est tout l'intérêt d'une façade : montrer avant d'exiger un compte."""
        frappe.set_user("Guest")
        offre = site_api.offre(self.cours)
        self.assertTrue(offre["gratuit"])
        self.assertFalse(offre["deja_inscrit"])

    def test_l_offre_ne_dit_deja_inscrit_que_de_l_utilisateur_de_la_session(self):
        self.suspendre(False)
        frappe.set_user(self.apprenant)
        site_api.inscrire(self.cours)
        self.assertTrue(site_api.offre(self.cours)["deja_inscrit"])
        frappe.set_user("Guest")
        self.assertFalse(site_api.offre(self.cours)["deja_inscrit"])


class TestLesPagesPubliquesSeRendent(FrappeTestCase):
    """Les trois contrôleurs de page, exercés pour de vrai : ils sont la façade, et un contexte qui
    casse ne se voit qu'à l'écran."""

    def setUp(self):
        self.categorie = "Vitrine Data"
        if not frappe.db.exists("LMS Category", self.categorie):
            frappe.get_doc({"doctype": "LMS Category", "category": self.categorie}
                           ).insert(ignore_permissions=True)
        self.payant = frappe.get_doc(
            {"doctype": "LMS Course", "title": "Pages — parcours payant", "short_introduction": "a",
             "description": "d", "published": 1, "category": self.categorie,
             domaines_frappe.CHAMP: "ia",
             "instructors": [{"instructor": "Administrator"}]}).insert(ignore_permissions=True).name
        self.gratuit = frappe.get_doc(
            {"doctype": "LMS Course", "title": "Pages — parcours gratuit", "short_introduction": "a",
             "description": "d", "published": 1, CHAMP_GRATUIT: 1,
             "instructors": [{"instructor": "Administrator"}]}).insert(ignore_permissions=True).name
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_l_accueil_compte_ses_chiffres_et_met_des_parcours_en_vedette(self):
        from openlab_academy.www import accueil
        context = frappe._dict()
        accueil.get_context(context)
        self.assertGreaterEqual(context.chiffres["parcours"], 2)
        self.assertGreaterEqual(context.chiffres["gratuits"], 1)
        self.assertLessEqual(len(context.vedette), accueil.PARCOURS_EN_VEDETTE)
        self.assertEqual(context.lien_parcours, "/parcours")
        self.assertTrue(context.metatags["description"])

    def test_les_formations_se_comptent_comme_les_cartes(self):
        """Une filière de neuf sous-parcours est une formation, comme sur sa carte."""
        cours = catalogue_public.parcours_visibles()
        cartes = [{"name": "filiere-x"}, {"name": self.payant}]
        self.assertEqual(catalogue_public.chiffres(cours, cartes)["formations"], 2)
        self.assertEqual(catalogue_public.chiffres(cours)["formations"], len(cours))

    def test_la_date_des_chiffres_suit_la_derniere_modification(self):
        """La date du catalogue, pas celle du jour : un chiffre daté d'aujourd'hui sans avoir été
        recompté mentirait sur sa fraîcheur."""
        frappe.set_user("Administrator")
        chapitre = frappe.get_doc({"doctype": "Course Chapter", "title": "C",
                                   "course": self.payant}).insert(ignore_permissions=True)
        lecon = frappe.get_doc({"doctype": "Course Lesson", "title": "L", "chapter": chapitre.name,
                                "course": self.payant, "content": "x"}
                               ).insert(ignore_permissions=True)
        frappe.db.set_value("LMS Course", self.payant, "modified", "2031-01-02 10:00:00",
                            update_modified=False)
        frappe.db.set_value("Course Lesson", lecon.name, "modified", "2031-03-04 09:00:00",
                            update_modified=False)
        frappe.set_user("Guest")
        import datetime
        self.assertEqual(catalogue_public.date_du_catalogue([self.payant, self.gratuit]),
                         datetime.date(2031, 3, 4))
        self.assertEqual(catalogue_public.date_du_catalogue([self.gratuit]) is not None, True)

    def test_l_accueil_d_un_site_vide_se_rend(self):
        """Un site neuf, sans parcours publié, montre une page, pas une erreur."""
        from openlab_academy.www import accueil
        frappe.set_user("Administrator")
        frappe.db.sql("update `tabLMS Course` set published = 0")
        frappe.set_user("Guest")
        context = frappe._dict()
        accueil.get_context(context)
        self.assertEqual(context.chiffres["formations"], 0)
        self.assertIsNone(context.chiffres["date"])
        self.assertEqual(context.vedette, [])

    def test_sans_question_publiee_la_faq_est_vide(self):
        from openlab_academy.infrastructure import vitrine_frappe
        from openlab_academy.www import accueil
        frappe.set_user("Administrator")
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.set("questions", [])
        doc.save(ignore_permissions=True)
        frappe.set_user("Guest")
        context = frappe._dict()
        accueil.get_context(context)
        self.assertEqual(context.questions, [])
        self.assertEqual(context.avis, [])

    def test_l_accueil_porte_le_scenario_du_heros(self):
        from openlab_academy.www import accueil
        context = frappe._dict()
        accueil.get_context(context)
        self.assertIn("correctif", context.scenario)

    def test_l_accueil_met_les_parcours_ouverts_en_tete(self):
        """C'est sur eux qu'on peut agir aujourd'hui."""
        from openlab_academy.www import accueil
        context = frappe._dict()
        accueil.get_context(context)
        etats = [p["offre"]["ouverte"] for p in context.vedette]
        self.assertEqual(etats, sorted(etats, reverse=True))

    def test_le_catalogue_liste_les_parcours_avec_leur_prix_lisible(self):
        from openlab_academy.www import parcours
        context = frappe._dict()
        parcours.get_context(context)
        noms = [p["name"] for p in context.parcours]
        self.assertIn(self.payant, noms)
        self.assertIn(self.gratuit, noms)
        self.assertTrue(all("prix" in p for p in context.parcours))
        self.assertTrue(all("etat_libelle" in p for p in context.parcours))

    def test_le_catalogue_met_en_tete_ce_qu_on_peut_rejoindre(self):
        """Un parcours qui n'accueille personne ne doit pas ouvrir la page : le visiteur juge
        l'academie sur la premiere carte, et « en preparation » n'invite a rien."""
        from openlab_academy.www import parcours
        context = frappe._dict()
        parcours.get_context(context)
        rangs = [catalogue_public.RANG_DES_ETATS[p["etat"]] for p in context.parcours]
        self.assertEqual(rangs, sorted(rangs))

    def test_le_tri_par_etat_ne_perd_ni_n_invente_aucune_carte(self):
        cartes = [{"name": "a", "etat": catalogue_public.PREPARATION},
                  {"name": "b", "etat": catalogue_public.OUVERTE},
                  {"name": "c", "etat": catalogue_public.LIBRE},
                  {"name": "d", "etat": catalogue_public.BIENTOT}]
        range_ = catalogue_public.par_etat(cartes)
        self.assertEqual([c["name"] for c in range_], ["b", "c", "d", "a"])
        self.assertEqual(len(range_), len(cartes))

    def test_le_catalogue_ne_propose_que_des_familles_qui_filtrent_vraiment(self):
        """Un filtre qui ne filtre rien est un bouton qui déçoit : seules les familles présentes
        au catalogue sont proposées, et leur compte doit correspondre aux cartes affichées."""
        from openlab_academy.www import parcours
        context = frappe._dict()
        parcours.get_context(context)
        affichees = [p["domaine_libelle"] for p in context.parcours if p["domaine_libelle"]]
        for famille in context.familles:
            with self.subTest(famille["libelle"]):
                self.assertIn(famille["libelle"], affichees)
                self.assertEqual(famille["compte"], affichees.count(famille["libelle"]))
                self.assertTrue(famille["teinte"].startswith("#"))

    def test_une_famille_sans_parcours_n_apparait_pas_dans_les_filtres(self):
        from openlab_academy.www import parcours
        context = frappe._dict()
        parcours.get_context(context)
        proposees = {f["libelle"] for f in context.familles}
        self.assertIn("Intelligence artificielle", proposees)
        toutes = {d.libelle for d in domaines_frappe.tous()}
        self.assertTrue(proposees <= toutes)

    def test_la_fiche_porte_son_offre_et_son_lien_de_connexion(self):
        from openlab_academy.www import parcours_public
        context = frappe._dict()
        frappe.form_dict["parcours"] = self.gratuit
        try:
            parcours_public.get_context(context)
        finally:
            frappe.form_dict.pop("parcours", None)
        self.assertEqual(context.parcours, self.gratuit)
        self.assertTrue(context.offre["gratuit"])
        self.assertFalse(context.connecte)
        self.assertIn(self.gratuit, context.lien_connexion)
        self.assertEqual(context.metatags["title"], context.titre)

    def test_la_fiche_d_un_parcours_retire_est_une_page_absente(self):
        from openlab_academy.www import parcours_public
        frappe.db.set_value("LMS Course", self.payant, "published", 0)
        frappe.clear_document_cache("LMS Course", self.payant)
        frappe.form_dict["parcours"] = self.payant
        try:
            with self.assertRaises(frappe.DoesNotExistError):
                parcours_public.get_context(frappe._dict())
        finally:
            frappe.form_dict.pop("parcours", None)


class TestLesCohortesVuesDeLaFacade(FrappeTestCase):
    """L'adaptateur qui traduit une cohorte du LMS en candidate du domaine.

    Deux traductions s'y jouent et toutes deux se paient cher si elles glissent : une cohorte sans
    nombre de places n'est pas illimitée, elle est mal renseignée ; et la fenêtre d'accès libre se
    reconnaît à son nombre de places sentinelle, pas à un champ.
    """

    def setUp(self):
        self.cours = frappe.get_doc(
            {"doctype": "LMS Course", "title": "Cohortes — parcours", "short_introduction": "a",
             "description": "d", "published": 1,
             "instructors": [{"instructor": "Administrator"}]}).insert(ignore_permissions=True).name

    def tearDown(self):
        frappe.db.rollback()

    def lot(self, titre, places, debut, fin, publiee=1):
        return frappe.get_doc({
            "doctype": "LMS Batch", "title": titre, "start_date": debut, "end_date": fin,
            "seat_count": places, "published": publiee, "start_time": "09:00:00",
            "end_time": "12:00:00", "timezone": "Africa/Abidjan", "description": "d",
            "batch_details": "d", "medium": "Online",
            "instructors": [{"instructor": "Administrator"}],
            "courses": [{"course": self.cours}]}).insert(ignore_permissions=True)

    def cohorte(self, titre, places, debut, fin, publiee=1):
        return self.lot(titre, places, debut, fin, publiee).name

    def candidates(self):
        return CohortesPubliquesFrappe().candidates(self.cours)

    def test_un_parcours_sans_cohorte_n_a_aucune_candidate(self):
        self.assertEqual(self.candidates(), ())

    def test_une_cohorte_devient_une_candidate_avec_ses_places_restantes(self):
        self.cohorte("Promo mesurée", 30, "2026-12-01", "2027-03-01")
        candidate = self.candidates()[0]
        self.assertEqual(candidate.places, 30)
        self.assertEqual(candidate.places_restantes, 30)
        self.assertTrue(candidate.publiee)
        self.assertFalse(candidate.libre)

    def test_une_cohorte_sans_places_renseignees_n_est_pas_illimitee(self):
        self.cohorte("Promo mal renseignée", 0, "2026-12-01", "2027-03-01")
        self.assertEqual(self.candidates()[0].places, PLACES_PAR_DEFAUT)

    def test_une_fenetre_d_acces_libre_se_reconnait_a_ses_places(self):
        self.cohorte("Fenêtre libre", PLACES_FENETRE, "2026-01-01", "2027-12-31")
        self.assertTrue(self.candidates()[0].libre)

    def test_une_cohorte_sans_dates_est_ecartee(self):
        """Elle n'est pas une offre : on ne sait ni quand elle commence ni quand elle finit."""
        lot = self.lot("Promo sans dates", 10, "2026-12-01", "2027-03-01")
        frappe.db.set_value("LMS Batch", lot.name, "end_date", None)
        self.assertEqual(self.candidates(), ())

    def test_un_parcours_payant_sans_tarif_n_a_pas_de_montant(self):
        self.assertIsNone(TarifsPublicsFrappe().montant(self.cours))


class TestLesPetitsOutilsDuCatalogue(FrappeTestCase):
    def periode(self, debut, fin, langue="fr"):
        avant = frappe.local.lang
        frappe.local.lang = langue
        try:
            return catalogue_public.periode_lisible(debut, fin)
        finally:
            frappe.local.lang = avant

    def test_une_periode_se_lit_en_toutes_lettres(self):
        self.assertEqual(self.periode("2027-01-04", "2027-02-04"), "4 janvier au 4 février 2027")

    def test_l_annee_se_repete_quand_elle_change_et_le_premier_s_ecrit_1er(self):
        self.assertEqual(self.periode("2026-12-01", "2027-01-01"), "1er décembre 2026 au 1er janvier 2027")

    def test_une_periode_se_lit_aussi_en_anglais(self):
        self.assertEqual(self.periode("2027-01-04", "2027-02-04", "en"), "January 4, 2027 to February 4, 2027")

    def test_sans_dates_la_periode_est_vide(self):
        self.assertEqual(self.periode(None, "2027-02-04"), "")
        self.assertEqual(self.periode("2027-01-04", ""), "")

    def test_la_fiche_affiche_la_periode_et_non_les_dates_brutes(self):
        gabarit = (Path(catalogue_public.__file__).parent / "parcours-public.html").read_text(encoding="utf-8")
        self.assertIn('data-role="session-dates">{{ periode | e }}</dd>', gabarit)

    def tearDown(self):
        frappe.db.rollback()

    def test_un_montant_se_lit_sans_se_couper_en_fin_de_ligne(self):
        """Les deux espaces sont insécables, et c'est le but : ni le millier ni la devise ne doivent
        passer à la ligne suivante. D'où les caractères nommés plutôt qu'une espace ordinaire, qui
        rendrait ce test vert par accident le jour où quelqu'un les remplacerait."""
        fine = " "      # espace fine insécable, séparateur de milliers
        insecable = " "  # espace insécable, avant la devise
        self.assertEqual(catalogue_public.montant_lisible(250000),
                         f"250{fine}000{insecable}F CFA")
        self.assertEqual(catalogue_public.montant_lisible("250000"),
                         f"250{fine}000{insecable}F CFA")
        self.assertEqual(catalogue_public.montant_lisible(0), "")
        self.assertEqual(catalogue_public.montant_lisible(None), "")

    def test_le_lien_d_un_parcours_ne_peut_pas_sortir_de_son_prefixe(self):
        """Le nom vient de la base, mais rien n'empêche un titre d'y mettre une barre oblique."""
        self.assertEqual(catalogue_public.lien_de("mon-parcours"), "/parcours/mon-parcours")
        self.assertEqual(catalogue_public.lien_de("a/b"), "/parcours/a%2Fb")
        self.assertEqual(catalogue_public.lien_de("a b"), "/parcours/a%20b")

    def test_un_catalogue_vide_compte_zero_plutot_que_de_casser(self):
        self.assertEqual(catalogue_public.chiffres([]),
                         {"parcours": 0, "formations": 0, "seances": 0, "gratuits": 0,
                          "date": None})

    def test_un_catalogue_vide_n_a_pas_de_date(self):
        self.assertIsNone(catalogue_public.date_du_catalogue([]))


class TestLesQuatreEtatsHonnetes(FrappeTestCase):
    """Ce qu'une carte a le droit d'annoncer. « Fermé » n'en fait plus partie.

    Pour un parcours dont la conception n'est pas terminée, « fermé » se lit comme un refus alors
    qu'il s'agit d'une préparation : le visiteur s'en va au lieu de revenir.
    """

    def test_un_parcours_annonce_est_en_preparation(self):
        self.assertEqual(catalogue_public.etat_de({"upcoming": 1, "offre": {"ouverte": True}}),
                         catalogue_public.PREPARATION)

    def test_la_preparation_prime_sur_l_offre(self):
        """Un parcours annoncé n'a pas de contenu : quoi que dise l'offre, on ne vend pas du vide."""
        for offre in ({"ouverte": True, "gratuit": True}, {"ouverte": False}, {}):
            with self.subTest(offre):
                self.assertEqual(catalogue_public.etat_de({"upcoming": 1, "offre": offre}),
                                 catalogue_public.PREPARATION)

    def test_une_offre_fermee_est_bientot_ouverte(self):
        self.assertEqual(catalogue_public.etat_de({"upcoming": 0, "offre": {"ouverte": False}}),
                         catalogue_public.BIENTOT)

    def test_une_offre_ouverte_et_payante_annonce_ses_inscriptions(self):
        self.assertEqual(
            catalogue_public.etat_de({"upcoming": 0, "offre": {"ouverte": True, "gratuit": False}}),
            catalogue_public.OUVERTE)

    def test_l_acces_libre_exige_une_offre_reellement_ouverte(self):
        """Pendant une suspension, même un parcours gratuit n'accueille personne. L'annoncer libre
        serait un mensonge que le visiteur découvrirait au clic suivant."""
        self.assertEqual(
            catalogue_public.etat_de({"upcoming": 0, "offre": {"ouverte": False, "gratuit": True}}),
            catalogue_public.BIENTOT)
        self.assertEqual(
            catalogue_public.etat_de({"upcoming": 0, "offre": {"ouverte": True, "gratuit": True}}),
            catalogue_public.LIBRE)

    def test_une_offre_absente_ne_fait_pas_tomber_la_page(self):
        self.assertEqual(catalogue_public.etat_de({}), catalogue_public.BIENTOT)

    def test_chaque_etat_porte_un_libelle_et_aucun_ne_dit_ferme(self):
        for etat in (catalogue_public.PREPARATION, catalogue_public.BIENTOT,
                     catalogue_public.OUVERTE, catalogue_public.LIBRE):
            with self.subTest(etat):
                libelle = catalogue_public.libelle_etat(etat)
                self.assertTrue(libelle)
                self.assertNotIn("ferm", libelle.lower())

    def test_un_etat_inconnu_ne_rend_rien(self):
        self.assertEqual(catalogue_public.libelle_etat("n-importe-quoi"), "")

    def test_aucune_date_n_est_annoncee_dans_un_libelle(self):
        """Nous ne tenons aucune date d'ouverture : une date manquée coûte plus cher que son absence."""
        for etat in (catalogue_public.PREPARATION, catalogue_public.BIENTOT):
            with self.subTest(etat):
                libelle = catalogue_public.libelle_etat(etat)
                self.assertNotRegex(libelle, r"\d")


class TestCeQuUneCartePorte(FrappeTestCase):
    def setUp(self):
        self.categorie_doctype = "LMS Category"
        self.cours = frappe.get_doc({
            "doctype": "LMS Course", "title": "Parcours pour cartes", "short_introduction": "s",
            "description": "d", "published": 1,
            domaines_frappe.CHAMP: "ia"}).insert(ignore_permissions=True).name
        chapitre = frappe.get_doc({"doctype": "Course Chapter", "title": "Bloc",
                                   "course": self.cours}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Chapter Reference", "parent": self.cours,
                        "parenttype": "LMS Course", "parentfield": "chapters",
                        "chapter": chapitre.name, "idx": 1}).insert(ignore_permissions=True)
        for i in range(3):
            frappe.get_doc({"doctype": "Course Lesson", "title": f"Séance {i}", "chapter": chapitre.name,
                            "course": self.cours, "content": ""}).insert(ignore_permissions=True)

    def tearDown(self):
        frappe.db.rollback()

    def test_la_carte_porte_la_famille_et_sa_teinte(self):
        carte = catalogue_public.pour_les_cartes(catalogue_public.avec_offre(
            [c for c in catalogue_public.parcours_visibles() if c.name == self.cours]))[0]
        self.assertEqual(carte["domaine_libelle"], "Intelligence artificielle")
        self.assertTrue(carte["domaine_teinte"].startswith("#"))

    def test_un_parcours_sans_famille_ne_fait_pas_tomber_la_carte(self):
        """Il prendra la teinte neutre de la charte ; il ne casse pas la page."""
        frappe.db.set_value("LMS Course", self.cours, domaines_frappe.CHAMP, None)
        carte = catalogue_public.pour_les_cartes(catalogue_public.avec_offre(
            [c for c in catalogue_public.parcours_visibles() if c.name == self.cours]))[0]
        self.assertEqual((carte["domaine_libelle"], carte["domaine_teinte"]), ("", ""))

    def test_la_carte_compte_ses_seances(self):
        """Compté, jamais estimé : une carte qui ment sur la taille fait perdre son temps."""
        self.assertEqual(catalogue_public.seances_par_parcours([self.cours])[self.cours], 3)

    def test_un_parcours_sans_chapitre_compte_zero_seance(self):
        vide = frappe.get_doc({"doctype": "LMS Course", "title": "Parcours vide",
                               "short_introduction": "s", "description": "d"}
                              ).insert(ignore_permissions=True).name
        self.assertEqual(catalogue_public.seances_par_parcours([vide]), {vide: 0})

    def test_sans_parcours_rien_n_est_compte(self):
        self.assertEqual(catalogue_public.seances_par_parcours([]), {})

    def test_le_comptage_ne_melange_pas_deux_parcours(self):
        """Deux requêtes pour tout le catalogue : l'erreur guettée est d'attribuer à l'un les
        séances de l'autre."""
        autre = frappe.get_doc({"doctype": "LMS Course", "title": "Autre parcours",
                                "short_introduction": "s", "description": "d"}
                               ).insert(ignore_permissions=True).name
        chapitre = frappe.get_doc({"doctype": "Course Chapter", "title": "Bloc autre",
                                   "course": autre}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Course Lesson", "title": "Unique", "chapter": chapitre.name,
                        "course": autre, "content": ""}).insert(ignore_permissions=True)
        compte = catalogue_public.seances_par_parcours([self.cours, autre])
        self.assertEqual((compte[self.cours], compte[autre]), (3, 1))


class TestPagesDAuthentification(FrappeTestCase):
    """`/login` et `/update-password` sont celles de Frappe, habillees en CSS seul.

    Ce sont les pages que l'inscription atteint : au lien de premiere connexion, puis a chaque
    retour. Elles sont donc habillees — mais sans surcharger le gabarit de Frappe ni le recopier
    dans l'application : une mise a jour de Frappe ne doit rien casser, et il n'y a pas de gabarit
    duplique a tenir.

    **Le test qui compte confronte les selecteurs au HTML reellement servi.** Une feuille de style
    dont les selecteurs ne designent rien passe tous les controles de texte et n'habille rien : la
    premiere version de cette section visait `.login-content .page-card-head`, alors que les deux
    classes sont sur des elements voisins, et `/update-password` n'a aucun `.login-content`.
    """

    PRISES = (".page-card", ".page-card-head", ".btn-primary")
    PAGES = ("/login", "/update-password?key=inexistante")

    @staticmethod
    def _servie(chemin: str) -> str:
        return _page_servie(chemin)

    def test_notre_feuille_de_style_est_servie_sur_les_pages_web(self):
        from openlab_academy import hooks
        self.assertIn("/assets/openlab_academy/css/openlab.css", hooks.web_include_css)

    def test_les_prises_de_la_feuille_existent_vraiment_dans_le_html_servi(self):
        for chemin in self.PAGES:
            page = self._servie(chemin)
            for prise in self.PRISES:
                with self.subTest(chemin=chemin, prise=prise):
                    self.assertIn(prise.lstrip("."), page)

    def test_le_titre_du_mot_de_passe_oublie_est_en_francais(self):
        """Frappe passe ce titre en clair a son gabarit, qui le traduit : la cle existe, la
        traduction francaise non. L'ecran affichait donc « Forgot Password » en tete d'une page
        entierement francaise, juste au-dessus d'un bouton « Reinitialiser Mot de Passe ». La
        traduction vit dans notre `fr.csv`, sans toucher au gabarit de Frappe."""
        page = self._servie("/login")
        self.assertIn("<h4>Mot de passe oublié</h4>", page)
        self.assertNotIn("<h4>Forgot Password</h4>", page)

    def test_la_portee_de_la_section_est_une_section_que_la_page_porte(self):
        """Sans quoi la section habillerait, ou n'habillerait pas, au hasard."""
        css = _la_section()
        self.assertIn(".for-login ", css)
        self.assertIn(".for-reset-password ", css)
        self.assertIn("for-login", self._servie("/login"))
        self.assertIn("for-reset-password", self._servie("/update-password?key=inexistante"))
        # Et la portee de `/login` n'est pas celle de `/update-password` : chacune doit etre
        # nommee, sinon l'une des deux pages reste en gris.
        self.assertNotIn("for-login", self._servie("/update-password?key=inexistante"))

    def test_le_bouton_n_emploie_pas_l_orange_vif_sous_du_blanc(self):
        regle = _regle_de(".for-login .btn-login")
        self.assertNotIn("#EC7623", regle.upper())
        self.assertIn("--ol-orange-deep", regle)

    def test_aucune_couleur_en_dur_dans_la_section(self):
        """Les jetons de la charte, et eux seuls : une couleur en dur echappe au theme."""
        import re
        self.assertEqual(re.findall(r"#[0-9A-Fa-f]{3,8}", _la_section()), [])

    def test_le_focus_reste_visible_dans_la_carte(self):
        """Au clavier seul, le parcours de tabulation doit rester lisible de bout en bout."""
        self.assertIn(":focus-visible", _la_section())


def _la_feuille() -> str:
    import pathlib
    from openlab_academy import hooks
    racine = pathlib.Path(hooks.__file__).resolve().parent
    return (racine / "public" / "css" / "openlab.css").read_text(encoding="utf-8")


MARQUE_SECTION = "/* ---- Pages d'authentification"
MARQUE_FIN = "/* ---- Fin des pages d'authentification"


def _la_section() -> str:
    """La section d'habillage des pages d'authentification, et elle seule."""
    css = _la_feuille()
    return css[css.index(MARQUE_SECTION):css.index(MARQUE_FIN)]


def _regle_de(selecteur: str) -> str:
    section = _la_section()
    debut = section.index(selecteur)
    return section[debut:section.index("}", debut)]


class TestLaBarreDeLaFacadeSaitQuiRegarde(FrappeTestCase):
    """La barre proposait « Se connecter » a tout le monde, connectes compris.

    Vu au navigateur : l'apprenant venait de se connecter, lisait la page de son parcours, et la
    barre l'invitait encore a se connecter — le seul lien qui lui etait offert le renvoyait a une
    page de connexion dont il n'avait plus besoin, et aucun ne menait a son espace.
    """

    @staticmethod
    def _rendu() -> str:
        return frappe.render_template("templates/site_public.html", {})

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_un_visiteur_est_invite_a_se_connecter(self):
        frappe.set_user("Guest")
        rendu = self._rendu()
        self.assertIn('href="/login"', rendu)
        self.assertNotIn("/espace", rendu)

    def test_une_personne_connectee_est_menee_a_son_espace(self):
        frappe.set_user("Administrator")
        rendu = self._rendu()
        self.assertIn('href="/espace"', rendu)
        self.assertNotIn('href="/login"', rendu)

    def test_aucune_page_de_la_facade_n_est_mise_en_cache(self):
        """Frappe met le HTML en cache par **chemin et langue, sans l'utilisateur**
        (`website/utils.py: cache_html`). La barre dependant desormais de la session, une page de la
        facade qui se laisserait mettre en cache servirait a tout le monde la barre du premier
        visiteur rendu : « Mon espace » a un inconnu, ou « Se connecter » a l'apprenant qui vient
        d'entrer. Le banc ne peut pas le montrer (`developer_mode` desactive le cache), d'ou ce
        controle sur les declarations elles-memes.
        """
        import pathlib

        import openlab_academy
        www = pathlib.Path(openlab_academy.__file__).parent / "www"
        pages = [f for f in sorted(www.glob("*.html"))
                 if "site_public.html" in f.read_text(encoding="utf-8")]
        self.assertTrue(pages, "aucune page n'etend le gabarit : le controle ne mesure plus rien")
        for page in pages:
            module = www / (page.stem.replace("-", "_") + ".py")
            with self.subTest(page=page.name):
                self.assertTrue(module.exists(), f"{page.name} n'a pas de controleur")
                self.assertIn("no_cache = 1", module.read_text(encoding="utf-8"))

    def test_les_deux_liens_de_la_page_suivent_la_meme_regle(self):
        """La barre du haut et le pied doivent dire la meme chose, sinon l'un contredit l'autre."""
        frappe.set_user("Administrator")
        rendu = self._rendu()
        self.assertEqual(rendu.count('href="/espace"'), 2)


class TestLeJetonCsrfDeLaFacade(FrappeTestCase):
    """Le jeton CSRF doit etre pose sur la facade, sinon toute personne connectee est bloquee.

    Ce defaut n'a ete vu qu'au navigateur, et seulement en etant connecte. Le controle de Frappe
    (`auth.py`, `validate_csrf_token`) se laisse passer quand la session ne porte aucun jeton :
    un visiteur anonyme ecrit donc sans encombre, et toute la recette faite en anonyme passait au
    vert. Des qu'on s'est connecte par `/login`, la session porte un jeton, le controle s'applique,
    le script envoie un en-tete vide et Frappe refuse par « Requete invalide ».
    """

    GABARIT = "apps/openlab_academy/openlab_academy/templates/site_public.html"

    @staticmethod
    def _base() -> str:
        import pathlib

        import openlab_academy
        racine = pathlib.Path(openlab_academy.__file__).parent
        return (racine / "templates" / "site_public.html").read_text(encoding="utf-8")

    def test_le_gabarit_porte_le_commentaire_que_frappe_remplace(self):
        """Frappe cherche cette chaine **litterale**, et ne pose rien si elle manque."""
        from frappe.website.page_renderers.base_template_page import BaseTemplatePage
        import inspect
        source = inspect.getsource(BaseTemplatePage.add_csrf_token)
        self.assertIn("<!-- csrf_token -->", source,
                      "Frappe ne cherche plus cette chaine : le gabarit doit suivre")
        self.assertIn("<!-- csrf_token -->", self._base())

    def test_l_objet_frappe_existe_avant_l_injection(self):
        """Le script injecte affecte `frappe.csrf_token` sans declarer `frappe`."""
        base = self._base()
        self.assertIn("window.frappe = window.frappe || {}", base)
        self.assertLess(base.index("window.frappe = window.frappe || {}"),
                        base.index("<!-- csrf_token -->"),
                        "l'objet doit exister avant que Frappe n'injecte son affectation")

    def test_le_commentaire_ne_parait_qu_une_fois(self):
        """Frappe remplace **toutes** les occurrences : une seule doit exister, dans le balisage."""
        self.assertEqual(self._base().count("<!-- csrf_token -->"), 1)

    @staticmethod
    def _script() -> str:
        import pathlib

        import openlab_academy
        racine = pathlib.Path(openlab_academy.__file__).parent
        return (racine / "public" / "site" / "inscription.js").read_text(encoding="utf-8")

    def test_le_script_lit_le_jeton_la_ou_frappe_le_pose(self):
        script = self._script()
        self.assertIn("frappe.csrf_token", script)
        self.assertIn("X-Frappe-CSRF-Token", script)

    def test_le_script_tient_la_chaine_none_pour_une_absence(self):
        """L'injecteur de Frappe ecrit « None » quand la session n'a pas encore de jeton.

        Un en-tete absent n'est pas controle ; un en-tete present qui ne correspond pas est
        refuse. Envoyer « None » serait donc pire que ne rien envoyer.
        """
        self.assertIn("'None'", self._script())

    def test_aucune_ecriture_ne_pose_l_entete_en_dur(self):
        """Les deux ecritures passent par la meme fabrique d'en-tetes, sinon l'une repart vide."""
        script = self._script()
        self.assertEqual(script.count("headers: entetes()"), 2)
        self.assertEqual(script.count("X-Frappe-CSRF-Token"), 1,
                         "l'en-tete ne se pose qu'a un seul endroit")


def _page_servie(chemin: str, utilisateur: str = "Guest") -> str:
    """Le HTML d'une vraie requete HTTP.

    `frappe.website.serve.get_response_content` ne suffit pas : hors contexte de requete il rend la
    page d'erreur, dont le `<style>` contient par hasard les noms de classes cherches — un test bati
    sur elle passe au vert en ne mesurant rien. Un client de requete, lui, traverse le routage, les
    droits et les gabarits comme un navigateur.
    """
    from werkzeug.test import Client
    import frappe.app
    reponse = Client(frappe.app.application).get(
        chemin, headers={"Host": frappe.local.site})
    return reponse.get_data(as_text=True)


class TestLaCoquilleDuSite(FrappeTestCase):
    """La barre et le pied, communs à toutes les pages publiques."""

    def setUp(self):
        self.html = _page_servie("/parcours")

    def test_la_coquille_garde_le_jeton_csrf(self):
        """Sans lui, toute écriture d'une personne connectée part avec un en-tête vide."""
        self.assertIn("window.frappe = window.frappe || {}", self.html)
        self.assertIn("frappe.csrf_token", self.html)

    def test_la_coquille_mene_aux_questions(self):
        self.assertIn('href="/accueil#questions"', self.html)
        self.assertIn('href="/accueil#methode"', self.html)

    def test_le_pied_nomme_les_moyens_de_paiement(self):
        pied = self.html[self.html.index('<footer'):]
        for moyen in ("Orange Money", "MTN MoMo", "Moov", "Wave", "Carte bancaire", "Virement"):
            self.assertIn(moyen, pied)

    def test_les_fichiers_de_l_accueil_ne_chargent_que_sur_l_accueil(self):
        """`site.css` est inclus partout ; les animations de l'accueil n'ont rien à faire ailleurs."""
        self.assertNotIn("accueil.css", self.html)
        self.assertNotIn("accueil.js", self.html)


class TestLaPageDAccueil(FrappeTestCase):
    """Le gabarit de l'accueil, rendu avec son vrai contexte."""

    GABARIT = Path(__file__).resolve().parents[1] / "www" / "accueil.html"

    def setUp(self):
        frappe.set_user("Administrator")
        from openlab_academy.infrastructure import vitrine_frappe
        self.vitrine = frappe.get_single(vitrine_frappe.DOCTYPE)
        self.vitrine.set("questions", [])
        self.vitrine.append("questions", {"question": "Faut-il <b>coder</b> ?",
                                          "reponse": "Non <script>x()</script>", "ordre": 1,
                                          "publiee": 1})
        self.vitrine.save(ignore_permissions=True)
        frappe.set_user("Guest")
        # Les textes cherchés sont les clés françaises : la langue d'un site neuf de la CI est
        # l'anglais, et l'accueil y est désormais traduit.
        self.langue = getattr(frappe.local, "lang", None)
        frappe.local.lang = "fr"

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.local.lang = self.langue
        frappe.db.rollback()

    def rendre(self):
        from openlab_academy.www import accueil
        context = frappe._dict()
        accueil.get_context(context)
        return context, frappe.render_template(self.GABARIT.read_text(encoding="utf-8"), context)

    def test_l_accueil_ne_contient_aucun_chiffre_de_maquette(self):
        _, html = self.rendre()
        for intrus in ("Maquette", "612", "Awa", "42 tests", "7 failles corrigées"):
            self.assertNotIn(intrus, html)

    def test_l_accueil_annonce_ses_seances_comptees_et_datees(self):
        context, html = self.rendre()
        self.assertIn(f'data-compte="{context.chiffres["seances"]}"', html)
        if context.chiffres["date"]:
            self.assertIn(context.chiffres["date"].strftime("%d/%m/%Y"), html)

    def test_la_faq_est_rendue_echappee(self):
        _, html = self.rendre()
        self.assertIn("Faut-il &lt;b&gt;coder&lt;/b&gt; ?", html)
        self.assertNotIn("<script>x()</script>", html)

    def test_sans_question_l_ancre_questions_disparait(self):
        frappe.set_user("Administrator")
        self.vitrine.set("questions", [])
        self.vitrine.save(ignore_permissions=True)
        frappe.set_user("Guest")
        _, html = self.rendre()
        self.assertNotIn('id="questions"', html)

    def test_aucun_avis_ni_formateur_n_est_rendu(self):
        _, html = self.rendre()
        self.assertNotIn("ol-a-avis", html)
        self.assertNotIn("Qui vous forme", html)

    def test_le_texte_se_lit_sans_script(self):
        _, html = self.rendre()
        for texte in ("De belles idées, des applis fragiles.", "Les agents IA, sans le bruit.",
                      "Clé d'API écrite dans le code", "Mise en ligne faite à la main",
                      "Requête SQL construite à la main"):
            self.assertIn(texte, html)

    def test_le_scenario_est_servi_en_donnees(self):
        _, html = self.rendre()
        self.assertIn('id="ol-scenario"', html)
        self.assertIn("medicament", html)

    def test_l_accueil_n_annonce_que_des_parcours_du_catalogue(self):
        """Pas de bloc « Vous êtes… » qui promette une formation : seules les cartes des parcours
        publiés, comme avant la refonte."""
        context, html = self.rendre()
        self.assertNotIn("portes", context)
        for absent in ("J'ai des idées, je vibecode", "Je suis dev, je veux maîtriser les agents IA",
                       'class="cartes"', "portes, un objectif"):
            self.assertNotIn(absent, html)

    def test_les_fichiers_de_l_accueil_sont_charges(self):
        _, html = self.rendre()
        self.assertIn("/assets/openlab_academy/css/accueil.css", html)
        self.assertIn("/assets/openlab_academy/site/accueil.js", html)
        self.assertIn("ol-corps--accueil", html)
