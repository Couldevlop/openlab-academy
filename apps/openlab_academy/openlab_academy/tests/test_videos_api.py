"""L'écran des vidéos : qui peut le lire, ce qu'il montre, et où un dépôt atterrit.

Le dossier des vidéos est servi publiquement, sans session. Les gardes qui comptent sont donc
celles du dépôt : le rôle, vérifié côté serveur et non dans la barre de navigation ; le chemin,
déduit de la séance et jamais pris du client ; le contenu, jugé sur ses octets.
"""
import pathlib
import tempfile
import unittest.mock as mock
from types import SimpleNamespace

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.videos import VideoRefusee
from openlab_academy.entrypoints import videos_api
from openlab_academy.infrastructure import inventaire_videos_frappe, videos_frappe

MP4 = b"\x00\x00\x00\x20ftypisom" + b"\x00" * 64


class _Envoi:
    def __init__(self, contenu):
        self.stream = __import__("io").BytesIO(contenu)


class TestL_acces(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_un_visiteur_est_refuse(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            videos_api.inventaire()

    def test_un_apprenant_est_refuse(self):
        """La barre de navigation n'est pas un controle d'acces."""
        courriel = "sans.droit.videos@exemple.ci"
        if not frappe.db.exists("User", courriel):
            frappe.get_doc({"doctype": "User", "email": courriel,
                            "first_name": "Sans"}).insert(ignore_permissions=True)
        frappe.set_user(courriel)
        with self.assertRaises(frappe.PermissionError):
            videos_api.inventaire()


class TestL_inventaire(FrappeTestCase):
    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_il_nomme_le_chemin_attendu_de_chaque_seance(self):
        vu = inventaire_videos_frappe.inventaire()
        self.assertTrue(vu, "aucun parcours livré n'a été lu")
        for parcours in vu:
            for ligne in parcours["videos"]:
                self.assertTrue(ligne["chemin"].startswith(parcours["dossier"] + "/"), ligne)
                self.assertTrue(ligne["chemin"].endswith(".mp4"), ligne)
                self.assertIn(ligne["etat"], ("posee", "deposee", "manquante"), ligne)

    def test_chaque_parcours_ouvre_par_son_introduction(self):
        """L'ordre de l'ecran est celui du parcours : on commence par ce qui s'ouvre."""
        for parcours in inventaire_videos_frappe.inventaire():
            self.assertEqual(parcours["videos"][0]["seance"], "", parcours["dossier"])


class TestLeDepot(FrappeTestCase):
    def setUp(self):
        self.dossier = tempfile.TemporaryDirectory()
        self.racine = pathlib.Path(self.dossier.name)
        self.patch = mock.patch.object(videos_frappe, "racine_par_defaut",
                                       lambda: self.racine)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.dossier.cleanup()
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_le_fichier_atterrit_a_la_place_que_la_regle_de_nommage_lui_donne(self):
        inventaire_videos_frappe.deposer("19-agents-ia-comprendre", "02", MP4)
        self.assertTrue((self.racine / "19-agents-ia-comprendre" / "s02-intro.mp4").is_file())

    def test_rien_n_est_ecrit_hors_du_dossier_des_videos(self):
        with self.assertRaises(VideoRefusee):
            inventaire_videos_frappe.deposer("../../../etc", "02", MP4)

    def test_aucun_fichier_partiel_ne_reste_apres_un_echec(self):
        """Un fichier a moitie ecrit servi en flux donnerait un lecteur casse a l'apprenant."""
        with mock.patch("os.replace", side_effect=OSError("disque plein")):
            with self.assertRaises(OSError):
                inventaire_videos_frappe.deposer("19-agents-ia-comprendre", "02", MP4)
        restes = list((self.racine / "19-agents-ia-comprendre").glob("*.partiel"))
        self.assertEqual(restes, [])

    def test_un_fichier_qui_n_est_pas_un_mp4_n_atteint_jamais_le_disque(self):
        frappe.local.request = mock.Mock(files={"fichier": _Envoi(b"<html><script>")})
        with self.assertRaises(frappe.ValidationError):
            videos_api.deposer(dossier="19-agents-ia-comprendre", seance="02")
        self.assertFalse((self.racine / "19-agents-ia-comprendre").exists())

    def test_sans_fichier_le_depot_est_refuse(self):
        frappe.local.request = mock.Mock(files={})
        with self.assertRaises(frappe.ValidationError):
            videos_api.deposer(dossier="19-agents-ia-comprendre", seance="02")

    def _requete(self, contenu=MP4):
        frappe.local.request_ip = "127.0.0.1"
        frappe.local.request = mock.Mock(files={"fichier": _Envoi(contenu)})

    def test_le_depot_complet_ecrit_le_fichier_et_fait_jouer_la_lecon(self):
        """Le chemin, le disque et le champ de la lecon disent la meme chose, ou rien ne sert."""
        parcours = next(iter(inventaire_videos_frappe._parcours_livres()))
        dossier, livre = parcours
        seance = next(s for s, _t, titre in inventaire_videos_frappe._seances(livre) if titre)
        self._requete()
        pose = videos_api.deposer(dossier=dossier, seance=seance)
        self.assertEqual(pose["chemin"], f"{dossier}/s{seance}-intro.mp4")
        self.assertTrue((self.racine / pose["chemin"]).is_file())
        self.assertTrue(pose["adresse"].endswith(pose["chemin"]))

    def test_l_introduction_se_pose_sur_la_carte_du_parcours_et_non_sur_une_lecon(self):
        """C'est la seule exception de l'ecran, et elle est ici pour qu'on ne l'oublie pas."""
        dossier, _livre = next(iter(inventaire_videos_frappe._parcours_livres()))
        self._requete()
        pose = videos_api.deposer(dossier=dossier, seance="")
        self.assertEqual(pose["chemin"], f"{dossier}/intro.mp4")

    def test_un_parcours_inconnu_est_refuse(self):
        self._requete()
        with self.assertRaises(frappe.ValidationError):
            videos_api.deposer(dossier="99-parcours-qui-n-existe-pas", seance="02")

    def test_un_lien_symbolique_a_la_place_du_fichier_est_refuse(self):
        """Un lien pose la ferait ecrire ailleurs, dans un dossier servi publiquement."""
        cible = self.racine / "19-agents-ia-comprendre" / "s02-intro.mp4"
        cible.parent.mkdir(parents=True, exist_ok=True)
        try:
            cible.symlink_to(self.racine / "ailleurs.mp4")
        except (OSError, NotImplementedError):
            self.skipTest("ce système ne permet pas de créer un lien symbolique ici")
        with self.assertRaises(videos_frappe.VideoAbsente):
            inventaire_videos_frappe.deposer("19-agents-ia-comprendre", "02", MP4)

    def test_une_lecon_absente_laisse_le_fichier_depose(self):
        """Le film est la, la lecon n'existe pas encore : on ne perd pas le depot pour autant."""
        inventaire_videos_frappe.poser_sur_la_lecon("Parcours qui n'existe pas", "01 · x", "/files/x.mp4")
        cours = frappe.db.get_value(
            "LMS Course", {"title": "Agents IA I : comprendre et piloter un modèle de langage"}, "name")
        if cours:
            inventaire_videos_frappe.poser_sur_la_lecon(
                "Agents IA I : comprendre et piloter un modèle de langage", "Leçon qui n'existe pas", "/x.mp4")

    def test_une_seance_sans_lecon_correspondante_laisse_le_film_depose(self):
        """Une seance qui n'est dans aucun bloc : le fichier est ecrit, aucune lecon ne le recoit."""
        dossier, _livre = next(iter(inventaire_videos_frappe._parcours_livres()))
        pose = inventaire_videos_frappe.deposer_et_poser(dossier, "99", MP4)
        self.assertEqual(pose["chemin"], f"{dossier}/s99-intro.mp4")
        self.assertTrue((self.racine / pose["chemin"]).is_file())

    def test_l_introduction_d_un_parcours_non_publie_reste_deposee(self):
        """Le parcours n'est pas sur ce site : le film est ecrit, rien ne le joue, et rien ne casse.

        La publication est simulee, et non cherchee parmi les parcours livres : sur un site ou ils
        sont tous publies, le cas ne se presenterait pas et la garde ne serait jamais eprouvee.
        """
        dossier, _livre = next(iter(inventaire_videos_frappe._parcours_livres()))
        with mock.patch.object(inventaire_videos_frappe.frappe.db, "get_value", return_value=None):
            pose = inventaire_videos_frappe.deposer_et_poser(dossier, "", MP4)
        self.assertTrue((self.racine / pose["chemin"]).is_file())

    def test_le_fichier_depose_est_lisible_par_le_serveur_de_fichiers(self):
        """0600 ici donnerait un 404 muet la ou nginx ne tourne pas sous le compte de l'application."""
        dossier, _livre = next(iter(inventaire_videos_frappe._parcours_livres()))
        inventaire_videos_frappe.deposer(dossier, "02", MP4)
        mode = (self.racine / dossier / "s02-intro.mp4").stat().st_mode & 0o777
        self.assertEqual(mode & 0o044, 0o044, f"mode {mode:o}")

    def test_la_deuxieme_barriere_tient_si_le_domaine_cede(self):
        """Elle est injoignable depuis l'API : c'est tout l'interet de la verifier ici."""
        with mock.patch.object(inventaire_videos_frappe, "chemin_de_video", return_value="../dehors.mp4"), \
                self.assertRaises(videos_frappe.VideoAbsente):
            inventaire_videos_frappe.deposer("19-agents-ia-comprendre", "02", MP4)

    def test_un_parcours_sans_dossier_sur_le_disque_n_a_aucune_video_deposee(self):
        self.assertEqual(inventaire_videos_frappe._deposees("parcours-sans-dossier"), frozenset())

    def test_un_parcours_non_publie_n_a_aucune_adresse_posee(self):
        self.assertEqual(inventaire_videos_frappe._adresses_des_lecons("Parcours qui n'existe pas"), {})


class TestL_inventaireParL_API(FrappeTestCase):
    """L'inventaire vu comme l'ecran le voit : par le point d'entree, avec son controle de role."""

    def test_l_administrateur_recoit_chaque_parcours_avec_l_etat_de_chaque_video(self):
        frappe.set_user("Administrator")
        vu = videos_api.inventaire()
        self.assertTrue(vu)
        for parcours in vu:
            self.assertEqual(set(parcours), {"dossier", "titre", "publie", "videos"})
            self.assertTrue(parcours["videos"], parcours["dossier"])
            for video in parcours["videos"]:
                self.assertEqual(set(video), {"seance", "titre", "chemin", "etat", "adresse"})
                self.assertIn(video["etat"], {"posee", "deposee", "manquante"})

    def test_un_parcours_sans_capstone_porte_son_jalon_sur_sa_seance_de_jalon(self):
        """La regle de nommage n'admet qu'un `jalon-intro.mp4` : les seances « J01 » s'y rangent."""
        seance = SimpleNamespace(num="J01", title="Atelier du jalon")
        bloc = SimpleNamespace(modules=[SimpleNamespace(num="01", title="Une séance"), seance])
        parcours = SimpleNamespace(blocs=[bloc], capstone=None)
        lignes = list(inventaire_videos_frappe._seances(parcours))
        self.assertEqual([s for s, _t, _l in lignes], ["", "01", "jalon"])
        self.assertEqual(lignes[-1][1], "J01 · Atelier du jalon")

    def test_un_parcours_sans_jalon_ni_capstone_n_a_pas_de_ligne_de_jalon(self):
        parcours = SimpleNamespace(blocs=[SimpleNamespace(modules=[SimpleNamespace(num="01", title="Une séance")])],
                                   capstone=None)
        self.assertEqual([s for s, _t, _l in inventaire_videos_frappe._seances(parcours)], ["", "01"])
