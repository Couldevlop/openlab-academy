"""La vidéo d'une séance : résolution de son adresse, et refus de publier une vidéo absente.

Le contrôle est la raison d'être de ce lot. Sans lui, une erreur de frappe dans un fichier de parcours
publie un lecteur vide, et personne ne s'en aperçoit avant qu'un apprenant ne tombe dessus — c'est-à-dire
trop tard. Il vaut mieux qu'une publication échoue bruyamment.

Rien ici ne touche la base : `videos_frappe` ne lit que le disque, et c'est un dossier temporaire qu'on
lui donne.
"""
import pathlib
import tempfile
import unittest
from unittest import mock

from openlab_academy.domain.parcours import Niveau, ParcoursInvalide, valider_video
from openlab_academy.tests.fabriques import parcours, projet
from openlab_academy.infrastructure import depot_frappe, videos_frappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.infrastructure.yaml_source import FormatInvalide, depuis_dict
from openlab_academy.tests.fabriques import parcours_brut

INTRO = "06-ia-agentique/s01-intro.mp4"
DEMO = "01-developpeur-python/s03-demo-2.mp4"
PARCOURS = "06-ia-agentique/intro.mp4"  # l'introduction du parcours, distincte de celle de la séance 01


class TestLaFormeDUneVideo(unittest.TestCase):
    """La règle de nommage de `docs/produire-une-video.md` décide de toute la chaîne de montage : c'est
    elle qui permet au contrôle de retrouver le fichier."""

    def test_l_introduction_d_un_parcours_a_son_nom_a_elle(self):
        """Sans « s » et sans numéro de séance : c'est le parcours qu'elle ouvre, pas une séance.

        Les deux vidéos ne disent pas la même chose et ne durent pas la même chose. L'introduction
        du parcours dit à qui il s'adresse et où il mène ; l'intro de la séance 01 entre dans la
        matière. Les confondre, c'est promettre l'une et servir l'autre.
        """
        for chemin in (PARCOURS, "00-fondamentaux-data-science/intro.mp4"):
            with self.subTest(chemin):
                self.assertEqual(valider_video(chemin), chemin)

    def test_le_jalon_a_son_nom_a_lui(self):
        """`jalon-intro.mp4`, posé à la racine du dossier du parcours comme son introduction.

        Un jalon n'est pas une séance : il n'a pas de numéro dans la suite des séances, et le
        nommer `sNN-intro.mp4` lui en inventerait un. Il n'est pas non plus l'introduction du
        parcours, qui dit à qui il s'adresse — le jalon dit ce qu'on doit rendre et comment c'est
        noté.

        La forme n'admet qu'un seul fichier par parcours, et c'est ce qui décide du reste : le
        domaine refuse donc une vidéo sur un projet de portfolio, qui en compte un par module et
        dont les fichiers se marcheraient dessus.
        """
        for chemin in ("19-agents-ia-comprendre/jalon-intro.mp4",
                       "09-initiation-a-l-ia/jalon-intro.mp4"):
            with self.subTest(chemin):
                self.assertEqual(valider_video(chemin), chemin)

    def test_un_jalon_numerote_est_refuse(self):
        """Il n'y a qu'un jalon par parcours : un numéro laisserait croire le contraire."""
        for chemin in ("19-agents-ia-comprendre/jalon-1-intro.mp4",
                       "19-agents-ia-comprendre/s01-jalon.mp4",
                       "19-agents-ia-comprendre/jalon.mp4",
                       "19-agents-ia-comprendre/jalon-demo-1.mp4"):
            with self.subTest(chemin), self.assertRaises(ParcoursInvalide):
                valider_video(chemin)

    def test_un_chemin_d_atelier_a_la_regle_passe(self):
        for chemin in (INTRO, DEMO, "00-fondamentaux-data-science/s18-demo-10.mp4"):
            with self.subTest(chemin):
                self.assertEqual(valider_video(chemin), chemin)

    def test_une_adresse_https_passe(self):
        self.assertEqual(valider_video("https://video.openlab.ci/s01.mp4"),
                         "https://video.openlab.ci/s01.mp4")

    def test_rien_vaut_rien(self):
        self.assertEqual(valider_video(""), "")
        self.assertEqual(valider_video(None), "")

    def test_une_remontee_de_dossier_est_refusee(self):
        """OWASP A01 : la valeur vient d'un fichier de parcours, elle ne doit désigner que l'atelier."""
        for chemin in ("../../etc/passwd", "06-ia/../../secret.mp4", "/etc/passwd",
                       "06-ia-agentique/s01-intro.mp4/../../x.mp4", "06-ia-agentique/../intro.mp4"):
            with self.subTest(chemin), self.assertRaises(ParcoursInvalide):
                valider_video(chemin)

    def test_une_adresse_en_clair_est_refusee(self):
        """Une vidéo de cours servie en http se laisse remplacer en chemin."""
        with self.assertRaises(ParcoursInvalide):
            valider_video("http://video.openlab.ci/s01.mp4")

    def test_un_schema_qui_n_est_pas_une_adresse_est_refuse(self):
        for valeur in ("javascript:alert(1)", "data:video/mp4;base64,AAAA", "file:///etc/passwd"):
            with self.subTest(valeur), self.assertRaises(ParcoursInvalide):
                valider_video(valeur)

    def test_le_brut_de_captation_est_refuse(self):
        """`.mkv` est le format de captation d'OBS : il n'est pas lisible par un navigateur, et sa
        présence dans un parcours signale qu'on a publié avant de monter."""
        with self.assertRaises(ParcoursInvalide):
            valider_video("06-ia-agentique/s01-intro.mkv")

    def test_un_blanc_en_bordure_est_refuse(self):
        for valeur in (" " + INTRO, INTRO + "\n", INTRO + " "):
            with self.subTest(repr(valeur)), self.assertRaises(ParcoursInvalide):
                valider_video(valeur)


class TestLAdresseServie(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.racine = pathlib.Path(self.dossier.name)
        self.addCleanup(self.dossier.cleanup)

    def poser(self, chemin: str) -> None:
        fichier = self.racine / chemin
        fichier.parent.mkdir(parents=True, exist_ok=True)
        fichier.write_bytes(b"\x00\x00\x00\x18ftypmp42")

    def test_une_video_presente_rend_son_adresse_publique(self):
        self.poser(INTRO)
        self.assertEqual(videos_frappe.adresse(INTRO, racine=self.racine),
                         videos_frappe.PREFIXE + INTRO)

    def test_une_adresse_complete_passe_telle_quelle_sans_toucher_au_disque(self):
        """Une vidéo hébergée ailleurs n'est pas la nôtre : on ne peut pas vérifier qu'elle existe, et
        on ne prétend pas le faire."""
        adresse = "https://video.openlab.ci/s01.mp4"
        self.assertEqual(videos_frappe.adresse(adresse, racine=self.racine), adresse)

    def test_une_video_absente_refuse_la_publication(self):
        with self.assertRaises(videos_frappe.VideoAbsente) as refus:
            videos_frappe.adresse(INTRO, racine=self.racine)
        self.assertIn(INTRO, str(refus.exception))

    def test_un_dossier_portant_le_nom_d_une_video_ne_passe_pas_pour_elle(self):
        (self.racine / INTRO).mkdir(parents=True)
        with self.assertRaises(videos_frappe.VideoAbsente):
            videos_frappe.adresse(INTRO, racine=self.racine)

    def test_rien_ne_rend_rien(self):
        self.assertEqual(videos_frappe.adresse("", racine=self.racine), "")

    def test_la_sortie_du_dossier_est_barree_une_seconde_fois(self):
        """Le domaine a déjà refusé ces valeurs. On les repasse ici : deux barrières, comme pour les
        archives — un appelant futur pourrait court-circuiter la première."""
        for chemin in ("../s01-intro.mp4", "/etc/passwd", "06-ia/../../s01-intro.mp4"):
            with self.subTest(chemin), self.assertRaises(videos_frappe.VideoAbsente):
                videos_frappe.adresse(chemin, racine=self.racine)

    def test_un_lien_qui_sort_du_dossier_ne_passe_pas(self):
        """Un lien symbolique posé dans l'atelier ne doit pas servir de passerelle vers le disque."""
        dehors = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(lambda: [f.unlink() for f in dehors.iterdir()] and None)
        cible = dehors / "secret.mp4"
        cible.write_bytes(b"x")
        lien = self.racine / INTRO
        lien.parent.mkdir(parents=True, exist_ok=True)
        try:
            lien.symlink_to(cible)
        except (OSError, NotImplementedError):
            self.skipTest("liens symboliques indisponibles sur ce poste")
        with self.assertRaises(videos_frappe.VideoAbsente):
            videos_frappe.adresse(INTRO, racine=self.racine)


class TestUnSiteOuAucunMediaNEstDepose(unittest.TestCase):
    """Le dossier des vidéos n'existe pas encore : ce n'est pas une faute de frappe, c'est un site neuf.

    Le refus ci-dessus protège d'une vraie faute : un chemin mal écrit publiait un lecteur vide, et
    personne ne le voyait avant l'apprenant. Mais il ne distinguait pas cette faute d'un site où aucun
    média n'a encore été déposé — et c'est l'état de tout site à son installation, chaîne d'intégration
    comprise. L'installation y mourait : la publication des parcours échouait, puis l'ouverture de la
    cohorte pilote ne retrouvait pas son cours.

    Les deux cas se distinguent par le dossier lui-même. Absent, aucun média n'est déposé : la leçon se
    publie sans vidéo — pas un lecteur vide, pas de vidéo du tout. Présent, les vidéos sont déposées et
    celle qui manque manque vraiment : le refus reste entier.
    """

    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.addCleanup(self.dossier.cleanup)
        # le dossier des vidéos sous un parent qui existe, et qu'on ne crée pas
        self.jamais = pathlib.Path(self.dossier.name) / "videos"

    def test_sans_dossier_de_videos_la_lecon_se_publie_sans_video(self):
        self.assertEqual(videos_frappe.adresse(INTRO, racine=self.jamais), "")

    def test_sans_dossier_de_videos_rien_n_est_porte_manquant(self):
        self.assertEqual(videos_frappe.manquantes((INTRO, DEMO, PARCOURS), racine=self.jamais), ())

    def test_un_dossier_present_mais_vide_refuse_toujours(self):
        """Le contraste, et la raison d'être du garde-fou : là, la vidéo manque vraiment."""
        self.jamais.mkdir()
        with self.assertRaises(videos_frappe.VideoAbsente):
            videos_frappe.adresse(INTRO, racine=self.jamais)

    def test_la_tolerance_n_ouvre_pas_la_sortie_du_dossier(self):
        """Un chemin qui remonte ne doit pas devenir recevable parce que le dossier manque : ce serait
        échanger un garde-fou de publication contre un contournement de sécurité."""
        for chemin in ("../s01-intro.mp4", "/etc/passwd", "06-ia/../../s01-intro.mp4"):
            with self.subTest(chemin), self.assertRaises(videos_frappe.VideoAbsente):
                videos_frappe.adresse(chemin, racine=self.jamais)


class _SurUnSiteOuLesVideosSontDeposees(unittest.TestCase):
    """Les tests qui éprouvent le refus passent par `racine_par_defaut()`, donc par le dossier réel du
    site. Ils tenaient tant que l'absence d'un fichier suffisait à refuser, et ils sont devenus
    dépendants de l'environnement le jour où le dossier *absent* est devenu un cas à part : verts sur
    un poste où les films sont déposés, rouges sur un site neuf — la chaîne d'intégration — qui n'a
    pas de dossier du tout.

    Le dossier leur est donc donné : il existe, et il est vide. C'est l'état qu'ils veulent éprouver,
    et ils le disent maintenant au lieu de l'emprunter au poste qui les lance.
    """

    def setUp(self):
        super().setUp()
        self._videos = tempfile.TemporaryDirectory()
        self.addCleanup(self._videos.cleanup)
        depose = pathlib.Path(self._videos.name)
        patch = mock.patch.object(videos_frappe, "racine_par_defaut", return_value=depose)
        patch.start()
        self.addCleanup(patch.stop)


class TestCeQuUnParcoursReference(unittest.TestCase):
    def parcours(self, *videos):
        brut = parcours_brut()
        modules = brut["blocs"][0]["modules"]
        while len(modules) < len(videos):
            modules.append({**modules[0], "num": f"{len(modules) + 1:02d}"})
        for module, video in zip(modules, videos):
            if video:
                module["video"] = video
        return depuis_dict(brut, "t.yaml")

    def test_une_seance_sans_video_ne_compte_pas(self):
        self.assertEqual(self.parcours().videos(), ())

    def test_les_videos_viennent_dans_l_ordre_des_seances(self):
        self.assertEqual(self.parcours(INTRO, DEMO).videos(), (INTRO, DEMO))

    def test_une_meme_video_citee_deux_fois_n_est_comptee_qu_une(self):
        """Deux séances peuvent partager une démo ; le contrôle n'a pas à la chercher deux fois."""
        self.assertEqual(self.parcours(INTRO, INTRO).videos(), (INTRO,))


class TestLeManquantSeDit(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.racine = pathlib.Path(self.dossier.name)
        self.addCleanup(self.dossier.cleanup)

    def test_les_videos_manquantes_sont_toutes_nommees_d_un_coup(self):
        """Une publication qui s'arrête à la première absence oblige à recommencer autant de fois qu'il
        manque de vidéos. On les nomme toutes."""
        (self.racine / "06-ia-agentique").mkdir(parents=True)
        (self.racine / INTRO).write_bytes(b"x")
        manquantes = videos_frappe.manquantes([INTRO, DEMO, "https://ailleurs.ci/x.mp4", ""],
                                              racine=self.racine)
        self.assertEqual(manquantes, (DEMO,))

    def test_aucune_manquante_quand_tout_est_la(self):
        (self.racine / INTRO).parent.mkdir(parents=True)
        (self.racine / INTRO).write_bytes(b"x")
        self.assertEqual(videos_frappe.manquantes([INTRO, ""], racine=self.racine), ())


class TestLaPublicationRefuseUneVideoAbsente(_SurUnSiteOuLesVideosSontDeposees):
    """Le garde-fou du lot. Il s'exécute AVANT la purge du parcours : echouer apres avoir detruit le
    contenu existant laisserait le catalogue dans un etat pire qu'avant."""

    def parcours_avec(self, *videos):
        brut = parcours_brut()
        modules = brut["blocs"][0]["modules"]
        while len(modules) < len(videos):
            modules.append({**modules[0], "num": f"{len(modules) + 1:02d}"})
        for module, video in zip(modules, videos):
            module["video"] = video
        return depuis_dict(brut, "t.yaml")

    def test_un_parcours_sans_video_passe(self):
        DepotFrappe._refuser_videos_absentes(self.parcours_avec())  # ne lève pas

    def test_une_video_absente_du_serveur_arrete_la_publication(self):
        with self.assertRaises(videos_frappe.VideoAbsente) as refus:
            DepotFrappe._refuser_videos_absentes(self.parcours_avec(INTRO))
        self.assertIn(INTRO, str(refus.exception))

    def test_toutes_les_absentes_sont_nommees_dans_le_meme_refus(self):
        with self.assertRaises(videos_frappe.VideoAbsente) as refus:
            DepotFrappe._refuser_videos_absentes(self.parcours_avec(INTRO, DEMO))
        self.assertIn(INTRO, str(refus.exception))
        self.assertIn(DEMO, str(refus.exception))

    def test_une_video_hebergee_ailleurs_ne_bloque_rien(self):
        DepotFrappe._refuser_videos_absentes(self.parcours_avec("https://video.openlab.ci/s01.mp4"))

    def test_le_controle_precede_la_purge_dans_le_remplacement(self):
        source = pathlib.Path(depot_frappe.__file__).read_text(encoding="utf-8")
        corps = source.split("def _remplacer(")[1].split("@staticmethod")[0]
        self.assertLess(corps.index("_refuser_videos_absentes"), corps.index("self._purger("))


class TestLeFichierDeParcoursALeDernierMot(_SurUnSiteOuLesVideosSontDeposees):
    """Même règle que les retouches : ce qu'on a posé à la main dans l'application reste tant que le
    fichier ne le reprend pas."""

    def module(self, video=""):
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["video"] = video
        return depuis_dict(brut, "t.yaml").blocs[0].modules[0]

    def test_sans_cle_video_la_valeur_posee_a_la_main_est_conservee(self):
        self.assertEqual(DepotFrappe._video_de(self.module(), "/files/pose-a-la-main.mp4"),
                         "/files/pose-a-la-main.mp4")

    def test_avec_une_cle_video_le_fichier_reprend_la_main(self):
        adresse = "https://video.openlab.ci/s01.mp4"
        self.assertEqual(DepotFrappe._video_de(self.module(adresse), "/files/pose-a-la-main.mp4"), adresse)

    def test_une_cle_video_absente_du_serveur_leve_plutot_que_de_poser_un_lecteur_vide(self):
        with self.assertRaises(videos_frappe.VideoAbsente):
            DepotFrappe._video_de(self.module(INTRO), "")


class TestLaVideoDuParcours(_SurUnSiteOuLesVideosSontDeposees):
    """La vidéo d'introduction du parcours : celle que sa carte joue, avant d'ouvrir la moindre leçon.

    Elle ne suit pas une règle de nommage à elle. Un parcours n'a pas de vidéo propre à produire : son
    introduction *est* celle de sa première séance, et c'est ce fichier-là qu'on désigne. La même forme
    que pour une séance, donc, et le même contrôle d'existence.
    """

    def parcours(self, video=None, *videos_de_seances):
        brut = parcours_brut()
        brut.pop("domaine", None)  # le domaine irait lire la base ; il ne regarde pas la vidéo
        if video is not None:
            brut["video"] = video
        modules = brut["blocs"][0]["modules"]
        while len(modules) < len(videos_de_seances):
            modules.append({**modules[0], "num": f"{len(modules) + 1:02d}"})
        for module, v in zip(modules, videos_de_seances):
            module["video"] = v
        return depuis_dict(brut, "t.yaml")

    def test_sans_la_cle_le_parcours_n_a_pas_de_video(self):
        self.assertEqual(self.parcours().video, "")

    def test_la_cle_du_parcours_est_lue(self):
        self.assertEqual(self.parcours(INTRO).video, INTRO)

    def test_elle_suit_la_meme_regle_que_celle_d_une_seance(self):
        for valeur in ("../../etc/passwd", "http://video.openlab.ci/s01.mp4", "s01-intro.mp4"):
            with self.subTest(valeur), self.assertRaises(FormatInvalide):
                self.parcours(valeur)

    def test_elle_compte_parmi_les_videos_a_retrouver_sur_le_serveur(self):
        self.assertEqual(self.parcours(INTRO).videos(), (INTRO,))

    def test_elle_vient_avant_celles_des_seances(self):
        self.assertEqual(self.parcours(INTRO, DEMO).videos(), (INTRO, DEMO))

    def test_une_seance_qui_la_reprend_ne_la_compte_pas_deux_fois(self):
        """Le cas courant : l'introduction du parcours est la vidéo de sa séance 01."""
        self.assertEqual(self.parcours(INTRO, INTRO).videos(), (INTRO,))

    def test_son_absence_du_serveur_arrete_la_publication(self):
        with self.assertRaises(videos_frappe.VideoAbsente) as refus:
            DepotFrappe._refuser_videos_absentes(self.parcours(INTRO))
        self.assertIn(INTRO, str(refus.exception))

    def test_le_champ_video_du_cours_porte_son_adresse(self):
        """`video_link` est natif : la carte du parcours sait déjà jouer un fichier. Rien à dessiner."""
        with mock.patch.object(videos_frappe, "adresse", return_value="/files/videos/" + INTRO) as pose:
            champs = DepotFrappe._champs(self.parcours(INTRO), None)
        pose.assert_called_once_with(INTRO)
        self.assertEqual(champs[depot_frappe.CHAMP_VIDEO_PARCOURS], "/files/videos/" + INTRO)

    def test_sans_video_le_champ_n_est_pas_ecrit(self):
        """Même règle que pour la gratuité : le fichier qui se tait n'efface pas ce qui a été posé à la
        main dans l'application."""
        self.assertNotIn(depot_frappe.CHAMP_VIDEO_PARCOURS, DepotFrappe._champs(self.parcours(), None))


class TestLaVideoDuJalon(unittest.TestCase):
    """Le jalon peut porter une vidéo. Les projets du portfolio, non — et c'est la règle qui tranche.

    `jalon-intro.mp4` n'admet qu'un fichier par parcours. Si chaque projet du portfolio pouvait en
    déclarer un, ils viseraient tous le même nom : le dernier publié gagnerait, sans qu'on sache
    lequel, et les autres leçons porteraient un lecteur jouant le film d'un autre projet.

    Le refus est donc dans le domaine, au plus près de l'invariant, et non dans le lecteur de YAML :
    un parcours construit en mémoire doit se heurter à la même règle qu'un parcours lu d'un fichier.
    """

    JALON = "19-agents-ia-comprendre/jalon-intro.mp4"

    def test_le_jalon_porte_sa_video(self):
        self.assertEqual(projet(apres_module=None, video=self.JALON).video, self.JALON)

    def test_un_projet_du_portfolio_la_refuse(self):
        """Il suit un module : il y en a un par module, et un seul nom pour tous."""
        with self.assertRaises(ParcoursInvalide) as refus:
            projet(apres_module="03", video=self.JALON)
        self.assertIn("seul le jalon", str(refus.exception))
        self.assertIn("03", str(refus.exception))

    def test_une_video_hors_regle_sur_le_jalon_est_refusee(self):
        """La même forme que pour une séance : le domaine ne fait pas deux poids deux mesures."""
        with self.assertRaises(ParcoursInvalide):
            projet(apres_module=None, video="../ailleurs/jalon-intro.mp4")

    def test_un_jalon_sans_video_reste_valide(self):
        """La clé est facultative : aucun jalon n'est obligé d'avoir son film."""
        self.assertEqual(projet(apres_module=None).video, "")

    def test_la_video_du_jalon_compte_parmi_celles_du_parcours(self):
        """Sinon la publication ne chercherait jamais son fichier et poserait un lecteur sur rien.

        C'est `videos()` que `_refuser_videos_absentes` interroge avant d'écrire : un fichier qui
        n'y figure pas n'est jamais contrôlé, et l'absence ne se voit qu'à l'écran, après coup.
        """
        cours = parcours(capstone=projet(titre="Cap", apres_module=None, niveau=Niveau.AUTONOME,
                                         duree_h=60, video=self.JALON))
        self.assertIn(self.JALON, cours.videos())

    def test_elle_n_y_figure_qu_une_fois(self):
        self.assertEqual(sum(1 for v in parcours(
            capstone=projet(titre="Cap", apres_module=None, niveau=Niveau.AUTONOME, duree_h=60,
                            video=self.JALON)).videos() if v == self.JALON), 1)
