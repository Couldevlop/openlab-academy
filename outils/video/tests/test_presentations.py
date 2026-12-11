"""Les vidéos de présentation : une générale par filière, puis un explicatif par sous-parcours.

L'ordre est fixé : la générale ouvre la filière (le visage, puis la carte des parties en dessins),
et chaque sous-parcours a ensuite son explicatif, dans l'ordre de la carte de filière. Ce qui peut
dériver sans se voir à la relecture, et que ces tests tiennent :

* un explicatif qui manque à un sous-parcours, ou qui suit un ordre que la carte n'a plus ;
* un explicatif qui saute l'une des trois questions, ou les pose dans le désordre ;
* un chiffre dit qui ne correspond plus au contenu (« cinq séances » pour une partie qui en a six) ;
* une phrase trop longue pour un public large, ou un film qui dépasse les deux minutes du catalogue ;
* un prix, une gratuité, une date ou un numéro de version dit à voix haute : tout cela se périme, et
  une vidéo ne se corrige pas comme une page.
"""
import pathlib
import re
import sys
import tempfile
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import conducteurs  # noqa: E402
import presentations  # noqa: E402
import voix_off  # noqa: E402

try:  # python-docx est un moteur de rendu, pas une dependance de ce qui decide
    import docx  # noqa: F401
    RENDU_POSSIBLE = True
except ImportError:  # pragma: no cover
    RENDU_POSSIBLE = False

FILIERES = RACINE.parents[1] / "apps" / "openlab_academy" / "openlab_academy" / "data" / "filieres"
LIMITE_FILM = 120.0  # la règle du catalogue, habillage compris
MOTS_PAR_LIGNE = 18  # une respiration, et une phrase qu'un public large suit à l'oreille
INTERDITS = re.compile(r"gratuit|payant|tarif|F CFA|francs|\b20[0-9]{2}\b|version [0-9]", re.I)


def membres_de_la_carte(cle: str) -> list[str]:
    """Les sous-parcours de la carte de filière, dans l'ordre où elle les donne."""
    lignes = (FILIERES / f"{cle}.yaml").read_text(encoding="utf-8").splitlines()
    debut = lignes.index("membres:")
    return [l.strip()[2:] for l in lignes[debut + 1:] if l.startswith("  - ")]


def lignes_dites(blocs):
    return [l for _, lignes, _ in blocs for l in lignes]


class TestLOrganisation(unittest.TestCase):
    def test_les_deux_filieres_sont_presentes(self):
        self.assertEqual(set(presentations.FILIERES), {"vibecoding", "agents-ia"})

    def test_un_explicatif_par_sous_parcours_dans_l_ordre_de_la_carte(self):
        for cle, filiere in presentations.FILIERES.items():
            with self.subTest(filiere=cle):
                self.assertEqual([e.membre for e in filiere.explicatifs], membres_de_la_carte(cle))

    def test_les_cles_sont_uniques_y_compris_face_aux_scripts_existants(self):
        cles = [cle for cle, *_ in presentations.scripts_de_voix()]
        self.assertEqual(len(cles), len(set(cles)))
        self.assertFalse(set(cles) & {cle for cle, *_ in voix_off.VOIX_OFF})

    def test_la_generale_ouvre_sur_un_conducteur_qui_existe(self):
        """Le visage n'est pas réécrit ici : c'est l'ouverture déjà tournée ou à tourner."""
        existants = {cle for cle, *_ in conducteurs.CONDUCTEURS}
        for cle, filiere in presentations.FILIERES.items():
            with self.subTest(filiere=cle):
                self.assertIn(filiere.generale.visage, existants)

    def test_l_ordre_de_montage_est_generale_puis_explicatifs(self):
        for cle, filiere in presentations.FILIERES.items():
            ordre = presentations.ordre_de_montage(filiere)
            with self.subTest(filiere=cle):
                self.assertEqual(ordre[0], ("visage", filiere.generale.visage))
                self.assertEqual(ordre[1], ("voix", filiere.generale.cle))
                self.assertEqual([c for _, c in ordre[2:]],
                                 [e.cle for e in filiere.explicatifs])


class TestLesTroisQuestions(unittest.TestCase):
    def test_chaque_explicatif_pose_les_trois_questions_dans_l_ordre(self):
        for filiere in presentations.FILIERES.values():
            for e in filiere.explicatifs:
                with self.subTest(explicatif=e.cle):
                    self.assertEqual([titre for titre, _, _ in e.sections],
                                     list(presentations.SECTIONS))

    def test_chaque_question_a_au_moins_deux_phrases_et_une_image(self):
        for filiere in presentations.FILIERES.values():
            for e in filiere.explicatifs:
                for titre, lignes, image in e.sections:
                    with self.subTest(explicatif=e.cle, section=titre):
                        self.assertGreaterEqual(len(lignes), 2)
                        self.assertTrue(image.strip())

    def test_les_reperes_sont_calcules_et_portent_la_question(self):
        e = presentations.FILIERES["vibecoding"].explicatifs[0]
        blocs = presentations.blocs_de(e)
        self.assertTrue(blocs[0][0].startswith("0:00 – "))
        self.assertTrue(blocs[0][0].endswith(" · " + presentations.SECTIONS[0]))


class TestCeQuiEstDit(unittest.TestCase):
    def test_le_titre_vient_du_yaml(self):
        e = presentations.FILIERES["vibecoding"].explicatifs[2]
        self.assertEqual(presentations.titre_du_parcours(e.membre),
                         "Vibecoding III : de l'idée au MVP, cadrage produit et interface")

    def test_le_nombre_de_seances_est_compte_et_non_ecrit(self):
        self.assertEqual(presentations.nombre_de_seances("25-vibecoding-cadrage-et-mvp"), 5)
        self.assertEqual(presentations.nombre_de_seances("26-vibecoding-construire-l-application"), 6)
        texte = " ".join(lignes_dites(presentations.blocs_de(
            presentations.FILIERES["vibecoding"].explicatifs[3])))
        self.assertIn("six séances", texte)
        self.assertNotIn("{", texte)

    def test_la_generale_compte_parties_et_seances(self):
        texte = " ".join(lignes_dites(presentations.blocs_de_la_generale(
            presentations.FILIERES["vibecoding"])))
        self.assertIn("dix parties", texte)
        self.assertIn("cinquante-trois séances", texte)

    def test_nombres_en_lettres(self):
        self.assertEqual(presentations.en_lettres(4), "quatre")
        self.assertEqual(presentations.en_lettres(18), "dix-huit")
        self.assertEqual(presentations.en_lettres(21), "vingt et un")
        self.assertEqual(presentations.en_lettres(53), "cinquante-trois")

    def test_phrases_courtes(self):
        for cle, _, _, blocs in presentations.scripts_de_voix():
            for ligne in lignes_dites(blocs):
                with self.subTest(script=cle, ligne=ligne):
                    self.assertLessEqual(len(ligne.split()), MOTS_PAR_LIGNE)

    def test_rien_qui_se_perime(self):
        for cle, _, _, blocs in presentations.scripts_de_voix():
            for ligne in lignes_dites(blocs):
                with self.subTest(script=cle, ligne=ligne):
                    self.assertIsNone(INTERDITS.search(ligne))

    def test_pas_de_tiret_cadratin_dans_ce_qui_est_dit(self):
        for cle, _, _, blocs in presentations.scripts_de_voix():
            for ligne in lignes_dites(blocs):
                with self.subTest(script=cle):
                    self.assertNotIn("—", ligne)


class TestLaDuree(unittest.TestCase):
    def test_chaque_film_de_voix_tient_sous_deux_minutes(self):
        for cle, _, _, blocs in presentations.scripts_de_voix():
            with self.subTest(script=cle):
                self.assertLessEqual(voix_off.duree_film(blocs), LIMITE_FILM)

    def test_un_explicatif_n_est_pas_une_annonce_de_vingt_secondes(self):
        for cle, _, _, blocs in presentations.scripts_de_voix():
            with self.subTest(script=cle):
                self.assertGreaterEqual(voix_off.duree_dite(blocs), 60.0)


class TestLeMontageLesTrouve(unittest.TestCase):
    def test_monter_voix_off_connait_les_explicatifs(self):
        import monter_voix_off
        cles = {cle for cle, *_ in monter_voix_off.scripts_montables()}
        for filiere in presentations.FILIERES.values():
            self.assertIn(filiere.generale.cle, cles)
            for e in filiere.explicatifs:
                self.assertIn(e.cle, cles)


@unittest.skipUnless(RENDU_POSSIBLE, "python-docx absent")
class TestLeRendu(unittest.TestCase):
    def test_main_ecrit_les_fichiers_et_la_fiche_de_montage(self):
        with tempfile.TemporaryDirectory() as dossier:
            self.assertEqual(presentations.main([dossier]), 0)
            noms = {p.name for p in pathlib.Path(dossier).iterdir()}
        for cle, *_ in presentations.scripts_de_voix():
            self.assertIn(cle + ".voix.docx", noms)
            self.assertIn(cle + ".prompteur.html", noms)
        self.assertIn("vibecoding.montage.md", noms)
        self.assertIn("agents-ia.montage.md", noms)

    def test_l_aide_ne_cree_pas_de_dossier(self):
        self.assertEqual(presentations.main(["--aide"]), 0)
        self.assertFalse(pathlib.Path("--aide").exists())


if __name__ == "__main__":
    unittest.main()
