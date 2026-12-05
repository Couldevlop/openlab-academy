"""La retouche d'image : tout ce qui décide, éprouvé sans ouvrir une vidéo.

Comme `test_montage.py`, aucun test ici ne lance ffmpeg. Ce qui est éprouvé, c'est la courbe : sa
monotonie, le fait qu'elle laisse le blanc blanc, et qu'elle amène le visage au niveau visé quelle
que soit l'exposition de la prise. C'est exactement ce qui se trompe en silence.
"""
import pathlib
import sys
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import retoucher  # noqa: E402

class TestLaCourbe(unittest.TestCase):
    def test_elle_est_strictement_croissante(self):
        """Une courbe qui redescend inverse des niveaux : un creux de joue passerait plus clair
        qu'une pommette. ffmpeg ne refuse pas, il rend une image solarisee."""
        for mediane in (0.35, 0.52, 0.62, 0.72, 0.85):
            points = retoucher.points_de_courbe(mediane)
            with self.subTest(mediane=mediane):
                self.assertEqual([e for e, _ in points], sorted({e for e, _ in points}))
                self.assertEqual([s for _, s in points], sorted({s for _, s in points}))

    def test_le_noir_reste_noir_et_le_blanc_reste_blanc(self):
        """Le mur est a 255 et doit y rester : c'est lui qui tient lieu de fond de studio. Le ramener
        sous 255 ferait un gris sale derriere l'orateur, et l'habillage le poserait tel quel."""
        points = retoucher.points_de_courbe(0.72)
        self.assertEqual(points[0], (0.0, 0.0))
        self.assertEqual(points[-1], (1.0, 1.0))

    def test_le_visage_arrive_au_niveau_vise(self):
        for mediane in (0.52, 0.62, 0.80):
            with self.subTest(mediane=mediane):
                self.assertAlmostEqual(retoucher.appliquer(mediane, mediane),
                                       retoucher.CIBLE_VISAGE, places=2)

    def test_une_prise_deja_bien_exposee_n_est_pas_eclaircie(self):
        """La courbe assombrit une prise trop claire. Elle ne doit jamais eclaircir : on remonterait
        le bruit des ombres sans rien gagner, et un visage deja juste virerait au gris laiteux."""
        for mediane in (0.20, 0.40, 0.46, 0.72):
            for entree, sortie in retoucher.points_de_courbe(mediane):
                with self.subTest(mediane=mediane, entree=entree):
                    self.assertLessEqual(sortie, entree + 1e-9)

    def test_une_prise_sous_exposee_est_laissee_telle_quelle(self):
        """Sous la cible, il n'y a rien a corriger ici : la courbe devient l'identite."""
        self.assertEqual(retoucher.points_de_courbe(0.30),
                         [(0.0, 0.0), (1.0, 1.0)])

    def test_la_courbe_s_ecrit_comme_ffmpeg_l_attend(self):
        self.assertRegex(retoucher.courbe(0.72), r"^0\.0/0\.0( [01]\.\d+/[01]\.\d+)+ 1\.0/1\.0$")


class TestLaMesure(unittest.TestCase):
    def test_la_mediane_est_prise_au_centre_du_cadre(self):
        """Mesurer tout le cadre donnerait la luminance du mur, qui occupe les trois quarts de
        l'image : la courbe serait reglee sur le mur et laisserait le visage ou il est."""
        x0, y0, x1, y1 = retoucher.boite_visage(1280, 720)
        self.assertTrue(0 < x0 < x1 < 1280 and 0 < y0 < y1 < 720)
        self.assertLess((x1 - x0) * (y1 - y0), 1280 * 720 * 0.2)

    def test_la_mediane_ignore_les_extremes(self):
        valeurs = [0] * 10 + [180] * 80 + [255] * 10
        self.assertAlmostEqual(retoucher.mediane(valeurs), 180 / 255, places=3)

    def test_une_mesure_vide_est_refusee(self):
        """Sans mesure, on ne devine pas l'exposition. Rendre quand meme, c'est appliquer une courbe
        au hasard sur une heure de video et ne le voir qu'au visionnage."""
        with self.assertRaises(ValueError):
            retoucher.mediane([])

    def test_plusieurs_images_donnent_une_seule_courbe(self):
        """L'exposition derive pendant la prise. On retient la mediane des medianes, pas la derniere
        image : une courbe qui suit l'image pompe, et ca se voit plus que le defaut."""
        self.assertAlmostEqual(retoucher.exposition([0.52, 0.70, 0.62]), 0.62, places=3)


class TestLaCommande(unittest.TestCase):
    def test_elle_sort_en_yuv420p(self):
        """La source est en yuvj422p, pleine échelle : la plupart des navigateurs ne lisent pas du
        4:2:2 en H.264, et la vidéo resterait noire chez l'apprenant sans message d'erreur."""
        cmd = retoucher.commande_de_rendu(pathlib.Path("a.mp4"), pathlib.Path("b.mp4"), 0.62)
        self.assertIn("yuv420p", cmd)
        self.assertEqual(cmd[-1], "b.mp4")

    def test_le_son_passe_sans_etre_reencode(self):
        """La retouche ne touche qu'à l'image. Réencoder le son ici, c'est une génération de perte
        de plus avant la normalisation de `decouper.py`."""
        cmd = retoucher.commande_de_rendu(pathlib.Path("a.mp4"), pathlib.Path("b.mp4"), 0.62)
        self.assertIn("copy", cmd[cmd.index("-c:a") + 1])

    def test_le_filtre_porte_la_courbe_calculee(self):
        cmd = retoucher.commande_de_rendu(pathlib.Path("a.mp4"), pathlib.Path("b.mp4"), 0.72)
        filtre = cmd[cmd.index("-vf") + 1]
        self.assertIn(retoucher.courbe(0.72), filtre)
        self.assertIn("hqdn3d", filtre)


if __name__ == "__main__":
    unittest.main()
