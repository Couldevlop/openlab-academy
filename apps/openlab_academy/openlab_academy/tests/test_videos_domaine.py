"""Le nom d'une vidéo, et l'état d'une séance : décidés sans serveur, donc éprouvés sans site."""
import unittest

from openlab_academy.domain.videos import (
    TAILLE_MAX_O, EtatVideo, VideoRefusee, chemin_de_video, nom_de_video,
    refuser_si_ce_n_est_pas_une_video)

MP4 = b"\x00\x00\x00\x20ftypisom" + b"\x00" * 64


class TestLeNomD_uneVideo(unittest.TestCase):
    def test_une_seance_porte_son_numero(self):
        self.assertEqual(nom_de_video("03"), "s03-intro.mp4")

    def test_l_introduction_du_parcours_n_a_pas_de_numero(self):
        self.assertEqual(nom_de_video(""), "intro.mp4")

    def test_le_jalon_non_plus(self):
        self.assertEqual(nom_de_video("jalon"), "jalon-intro.mp4")

    def test_un_numero_a_un_chiffre_est_refuse(self):
        """« 3 » n'est pas « 03 » : déposé ainsi, le fichier de parcours ne le retrouverait pas."""
        with self.assertRaises(VideoRefusee):
            nom_de_video("3")

    def test_une_seance_inventee_est_refusee(self):
        with self.assertRaises(VideoRefusee):
            nom_de_video("../../etc")


class TestLeCheminD_uneVideo(unittest.TestCase):
    def test_il_joint_le_dossier_du_parcours_et_le_nom(self):
        self.assertEqual(chemin_de_video("19-agents-ia-comprendre", "02"),
                         "19-agents-ia-comprendre/s02-intro.mp4")

    def test_un_dossier_qui_remonte_l_arborescence_est_refuse(self):
        with self.assertRaises(VideoRefusee):
            chemin_de_video("../../../etc", "02")

    def test_un_dossier_sans_numero_est_refuse(self):
        with self.assertRaises(VideoRefusee):
            chemin_de_video("agents-ia-comprendre", "02")


class TestCeQuiEstAccepteAuDepot(unittest.TestCase):
    def test_un_mp4_passe(self):
        refuser_si_ce_n_est_pas_une_video(MP4)

    def test_un_fichier_qui_n_est_pas_un_mp4_est_refuse(self):
        """Le dossier est servi publiquement : du HTML déposé là s'exécuterait sur notre domaine."""
        with self.assertRaises(VideoRefusee):
            refuser_si_ce_n_est_pas_une_video(b"<html><script>alert(1)</script>")

    def test_le_jugement_porte_sur_les_octets_et_non_sur_le_nom(self):
        with self.assertRaises(VideoRefusee):
            refuser_si_ce_n_est_pas_une_video(b"\x00" * 32)

    def test_un_fichier_trop_lourd_est_refuse(self):
        with self.assertRaises(VideoRefusee):
            refuser_si_ce_n_est_pas_une_video(MP4 + b"\x00" * TAILLE_MAX_O)


class TestL_etatD_uneSeance(unittest.TestCase):
    def ligne(self, deposee, adresse):
        return EtatVideo(seance="02", titre="02 · Les modèles", chemin="19-x/s02-intro.mp4",
                         deposee=deposee, adresse=adresse)

    def test_deposee_et_jouee_par_la_lecon(self):
        self.assertEqual(self.ligne(True, "/files/videos/19-x/s02-intro.mp4").etat, "posee")

    def test_deposee_mais_que_la_lecon_ne_joue_pas(self):
        """Arrive apres une republication qui a repris la main sur le champ."""
        self.assertEqual(self.ligne(True, "").etat, "deposee")

    def test_absente(self):
        self.assertEqual(self.ligne(False, "").etat, "manquante")


if __name__ == "__main__":
    unittest.main()
