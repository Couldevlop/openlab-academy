"""Vidéo d'une leçon : insérée en tête du contenu servi par get_lesson, sans écriture en base ; lien refusé ignoré."""
import json

import frappe
from frappe.tests.utils import FrappeTestCase
from lms.lms import utils as lms_utils

from openlab_academy.domain.parcours import Bloc
from openlab_academy.entrypoints import lms
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.infrastructure.visibilite_frappe import CHAMP_VIDEO
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.test_exercices_frappe import module

YOUTUBE = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"


class TestVideoLecon(FrappeTestCase):
    def setUp(self):
        from openlab_academy.domain.reglages import Reglages
        self.cours = DepotFrappe(commit=False, reglages=Reglages()).creer(
            parcours(title="Parcours vidéo test", questions_par_quiz=5, blocs=(Bloc("B1", (module(),)),)))
        self.lecon = frappe.db.get_value("Course Lesson", {"course": self.cours, "title": ["like", "01 ·%"]})

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def poser(self, video):
        frappe.db.set_value("Course Lesson", self.lecon, CHAMP_VIDEO, video)

    def test_lecon_avec_video_commence_par_le_bloc(self):
        self.poser(YOUTUBE)
        details = lms.get_lesson(self.cours, 1, 1)
        blocs = json.loads(details["content"])["blocks"]
        self.assertEqual(blocs[0]["type"], "embed")
        self.assertEqual(blocs[0]["data"]["embed"], "dQw4w9WgXcQ")
        brut = json.loads(lms_utils.get_lesson(self.cours, 1, 1)["content"])["blocks"]
        self.assertEqual(blocs[1:], brut)
        self.assertNotIn("dQw4w9WgXcQ", frappe.db.get_value("Course Lesson", self.lecon, "content"))  # rien écrit

    def test_fichier_video_en_tete(self):
        self.poser("/files/intro.mp4")
        blocs = json.loads(lms.get_lesson(self.cours, 1, 1)["content"])["blocks"]
        self.assertEqual(blocs[0], {"type": "upload", "data": {
            "file_url": "/files/intro.mp4", "file_type": "mp4", "quizzes": []}})

    def test_lecon_sans_video_inchangee(self):
        self.assertEqual(lms.get_lesson(self.cours, 1, 1)["content"], lms_utils.get_lesson(self.cours, 1, 1)["content"])

    def test_lien_refuse_ignore(self):
        for lien in ("javascript:alert(1)", "http://exemple.ci/v.mp4", "https://evil.com/watch?v=dQw4w9WgXcQ"):
            with self.subTest(lien=lien):
                self.poser(lien)
                details = lms.get_lesson(self.cours, 1, 1)
                self.assertEqual(details["content"], lms_utils.get_lesson(self.cours, 1, 1)["content"])
                self.assertNotIn(lien, json.dumps(details, default=str))


class TestLaVideoDuJalonALaPublication(FrappeTestCase):
    """La vidéo déclarée sur le jalon doit arriver sur sa leçon, comme celle d'une séance.

    Le domaine sait depuis peu la porter, et la règle de nommage lui donne un nom. Restait le
    dernier maillon : la leçon du jalon est créée par un autre chemin que celle d'une séance
    (`_lecon_projet` et non `_lecon_module`), et ce chemin ignorait la clé. Un jalon pouvait donc
    déclarer sa vidéo, le fichier être contrôlé présent, et la leçon sortir sans lecteur — un
    silence parfait, du fichier de parcours jusqu'à l'écran.

    L'adresse est en https et non un chemin d'atelier : le contrôle de présence ne touche alors pas
    au disque, et ce cas n'a pas besoin qu'un fichier soit déposé sur ce banc.
    """

    JALON = "https://video.openlab.ci/jalon-i.mp4"

    def _publier(self, **sur_le_jalon):
        from openlab_academy.domain.parcours import Niveau
        from openlab_academy.domain.reglages import Reglages
        from openlab_academy.tests.fabriques import projet
        cours = DepotFrappe(commit=False, reglages=Reglages()).creer(parcours(
            title="Parcours jalon video", questions_par_quiz=5, blocs=(Bloc("B1", (module(),)),),
            capstone=projet(titre="Jalon I", apres_module=None, niveau=Niveau.AUTONOME,
                            duree_h=60, **sur_le_jalon)))
        return cours

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_la_lecon_du_jalon_porte_la_video_declaree(self):
        cours = self._publier(video=self.JALON)
        pose = frappe.db.get_value("Course Lesson",
                                   {"course": cours, "title": ["like", "Énoncé — Jalon I%"]},
                                   CHAMP_VIDEO)
        self.assertEqual(pose, self.JALON)

    def test_un_jalon_sans_video_laisse_sa_lecon_sans_lecteur(self):
        """La clé est facultative : son absence ne doit pas écrire une chaîne vide qui vaut vidéo."""
        cours = self._publier()
        pose = frappe.db.get_value("Course Lesson",
                                   {"course": cours, "title": ["like", "Énoncé — Jalon I%"]},
                                   CHAMP_VIDEO)
        self.assertFalse(pose)

    def test_la_seance_du_meme_parcours_n_herite_pas_de_la_video_du_jalon(self):
        """Les deux leçons passent par le même dictionnaire de vidéos retenues : il ne doit pas
        servir de fourre-tout où la vidéo de l'un retombe sur l'autre."""
        cours = self._publier(video=self.JALON)
        seance = frappe.db.get_value("Course Lesson",
                                     {"course": cours, "title": ["like", "01 ·%"]}, CHAMP_VIDEO)
        self.assertFalse(seance)
