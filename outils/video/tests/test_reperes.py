"""Caler un script de voix off sur la prise : à quelle seconde chaque bloc est réellement dit.

Les repères écrits dans un script sont une prévision, faite à un débit supposé. La prise, elle, a
son propre tempo. Sur la séance 02, l'écart va jusqu'à sept secondes — assez pour qu'un dessin
arrive après la phrase qu'il illustre, ce qui est pire que pas de dessin du tout.

On les prend donc sur la bande. Le transcripteur se trompe beaucoup — « Yamsukro » pour
« Yamoussoukro », « un test » pour « un texte » — alors la correspondance est approchée, et c'est
le seul endroit où ce module a le droit d'être approximatif.

Deux refus valent mieux qu'un calage muet :

* un bloc qu'on ne retrouve pas dans la bande arrête tout, plutôt que de poser ses images au hasard ;
* des repères qui ne vont pas en croissant arrêtent tout aussi, parce qu'un bloc calé avant son
  prédécesseur ne se voit pas à la lecture et se voit très bien à l'écran.

Rien ici n'appelle whisper ni ffmpeg : ce qui décide est pur, et s'éprouve sans bande son.
"""
import pathlib
import sys
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import reperes  # noqa: E402

# Un script de trois blocs, de la forme de `voix_off.VOIX_OFF` : (repère écrit, lignes, image).
BLOCS = (
    ("0:00 – 0:10 · Un", ["La capitale politique de la Côte d'Ivoire est…", "Il classe."], "Dessin A"),
    ("0:10 – 0:20 · Deux", ["Pour chaque mot, il calcule une probabilité."], "Dessin B"),
    ("0:20 – 0:30 · Trois", ["Le texte est découpé en jetons."], "Dessin C"),
)

# Ce que le transcripteur rend : les mêmes phrases, abîmées, avec leurs instants.
BANDE = (
    (0.0, "La capitale politique de la Côte-voix est, vous attendez une réponse, il classe."),
    (8.4, "Pour chaque mot de son vocabulaire, il calcule une probabilité."),
    (19.2, "Le texte est découpé en jetons."),
    (24.0, "Et la boucle repart."),
)
FIN = 30.0


class TestLeCalageSurLaPrise(unittest.TestCase):
    def test_le_premier_bloc_part_de_zero(self):
        """Quoi qu'en dise la bande : le film commence, et le premier dessin est déjà là."""
        self.assertEqual(reperes.caler(BLOCS, BANDE, FIN)[0].debut, 0.0)

    def test_chaque_bloc_est_cale_sur_l_instant_ou_sa_premiere_ligne_est_dite(self):
        poses = reperes.caler(BLOCS, BANDE, FIN)
        self.assertEqual([r.debut for r in poses], [0.0, 8.4, 19.2])

    def test_un_bloc_finit_ou_le_suivant_commence(self):
        """Sans trou ni recouvrement : un trou montre le fond nu, un recouvrement cache un dessin."""
        poses = reperes.caler(BLOCS, BANDE, FIN)
        self.assertEqual([(r.debut, r.fin) for r in poses], [(0.0, 8.4), (8.4, 19.2), (19.2, FIN)])

    def test_le_dernier_bloc_tient_jusqu_au_bout_de_la_bande(self):
        """La bande dit encore quelque chose après la dernière ligne du script : le dessin reste."""
        self.assertEqual(reperes.caler(BLOCS, BANDE, FIN)[-1].fin, FIN)

    def test_l_image_du_bloc_suit_son_repere(self):
        self.assertEqual([r.image for r in reperes.caler(BLOCS, BANDE, FIN)],
                         ["Dessin A", "Dessin B", "Dessin C"])

    def test_la_correspondance_resiste_aux_fautes_du_transcripteur(self):
        """« Yamsukro » pour « Yamoussoukro » : c'est la règle, pas l'exception."""
        blocs = (("0:00 · Un", ["Yamoussoukro passe devant Abidjan."], "A"),
                 ("0:05 · Deux", ["L'échantillonnage en tire un."], "B"))
        bande = ((0.0, "Yamsukro passe devant Abijan et il en tire un."),
                 (6.5, "L'échantillonage en tire un, et la boucle repart."))
        self.assertEqual([r.debut for r in reperes.caler(blocs, bande, 12.0)], [0.0, 6.5])


class TestCeQuiEstRefuse(unittest.TestCase):
    def test_un_bloc_introuvable_dans_la_bande_arrete_tout(self):
        """Poser ses images au hasard coûte un remontage ; s'arrêter coûte une minute."""
        blocs = BLOCS + (("0:30 · Quatre", ["Une phrase que personne n'a jamais dite ici."], "D"),)
        with self.assertRaises(reperes.BlocIntrouvable) as refus:
            reperes.caler(blocs, BANDE, FIN)
        self.assertIn("Quatre", str(refus.exception))

    def test_un_script_dans_un_autre_ordre_que_la_bande_arrete_tout(self):
        """Un bloc déplacé dans le script sans l'être dans la prise : le calage doit s'arrêter.

        Il s'arrête en disant « introuvable » plutôt que « désordonné », et c'est voulu : la
        recherche est linéaire, chaque bloc étant cherché à partir de l'instant du précédent. Un
        bloc dont la phrase n'est dite qu'*avant* ce point n'est donc pas trouvé du tout, au lieu
        d'être calé à rebours. Le refus arrive plus tôt, et il nomme le bloc fautif.
        """
        blocs = (BLOCS[0],
                 ("0:10 · Trois d'abord", ["Le texte est découpé en jetons."], "C"),
                 ("0:20 · Deux ensuite", ["Pour chaque mot, il calcule une probabilité."], "B"))
        with self.assertRaises(reperes.CalageImpossible) as refus:
            reperes.caler(blocs, BANDE, FIN)
        self.assertIn("Deux ensuite", str(refus.exception))

    def test_une_bande_vide_arrete_tout(self):
        with self.assertRaises(reperes.BlocIntrouvable):
            reperes.caler(BLOCS, (), FIN)

    def test_un_dernier_bloc_cale_apres_la_fin_arrete_tout(self):
        """Une durée qui ne vient pas de la même prise : le dernier bloc durerait moins que rien."""
        with self.assertRaises(reperes.ReperesDesordonnes):
            reperes.caler(BLOCS, BANDE, 10.0)


class TestLaLectureDUneTranscription(unittest.TestCase):
    """Le JSON de whisper.cpp, réduit à ce qui sert : l'instant et le texte de chaque segment."""

    BRUT = {"transcription": [
        {"timestamps": {"from": "00:00:00,000"}, "text": " La capitale politique."},
        {"timestamps": {"from": "00:01:23,480"}, "text": " La séance 2 ouvre la boîte."},
    ]}

    def test_les_instants_sont_lus_en_secondes(self):
        self.assertEqual([t for t, _ in reperes.segments(self.BRUT)], [0.0, 83.48])

    def test_le_texte_est_degage_de_ses_espaces(self):
        self.assertEqual([t for _, t in reperes.segments(self.BRUT)],
                         ["La capitale politique.", "La séance 2 ouvre la boîte."])

    def test_une_transcription_sans_segments_est_vide_et_non_en_erreur(self):
        """Le refus appartient à `caler`, qui dira quel bloc manque : ici on ne fait que lire."""
        self.assertEqual(reperes.segments({"transcription": []}), ())


if __name__ == "__main__":
    unittest.main()
