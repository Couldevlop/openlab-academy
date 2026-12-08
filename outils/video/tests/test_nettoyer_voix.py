"""Nettoyer une prise de voix off : ce qui est enleve, dans quel ordre, et ce qui ne doit pas bouger.

La prise de la seance 02 est entree dans le film telle qu'elle sortait du micro, parce qu'aucune
etape de la chaine ne touchait au son. Ces tests tiennent le traitement qui manquait, et surtout ses
bornes : un nettoyage trop zele coute plus cher que le bruit qu'il enleve.
"""
import pathlib
import sys
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import nettoyer_voix  # noqa: E402


class TestLaChaineDeFiltres(unittest.TestCase):
    """Quatre traitements, dans un ordre qui n'est pas decoratif."""

    def test_le_passe_haut_precede_le_debruiteur(self):
        """Sinon le debruiteur depense son budget sur un grondement qu'un pole enleve mieux."""
        chaine = nettoyer_voix.chaine_de_filtres()
        self.assertLess(chaine.index("highpass"), chaine.index("afftdn"), chaine)

    def test_la_porte_precede_la_normalisation(self):
        """Une porte reglee sur un niveau qui n'est pas celui du rendu se declenche a cote."""
        chaine = nettoyer_voix.chaine_de_filtres()
        self.assertLess(chaine.index("agate"), chaine.index("loudnorm"), chaine)

    def test_le_relachement_de_la_porte_est_long(self):
        """Une porte rapide avale le debut des mots : c'est le defaut le plus audible du genre."""
        self.assertIn("release=250", nettoyer_voix.chaine_de_filtres())

    def test_le_debruitage_reste_leger(self):
        """Le plancher mesure est a 43 dB sous la parole : au-dela, on metallise les consonnes
        pour retirer un bruit que personne n'entend."""
        self.assertLessEqual(nettoyer_voix.DEBRUITAGE_DB, 15)

    def test_la_cible_est_celle_du_catalogue(self):
        self.assertEqual((nettoyer_voix.CIBLE_LUFS, nettoyer_voix.CRETE_DBTP), (-16.0, -1.5))


class TestLaCommande(unittest.TestCase):

    def test_la_commande_porte_la_chaine_et_la_sortie(self):
        commande = nettoyer_voix.commande(pathlib.Path("a.m4a"), pathlib.Path("b.m4a"))
        self.assertEqual(commande[-1], "b.m4a")
        self.assertIn(nettoyer_voix.chaine_de_filtres(), commande)

    def test_aucun_filtre_ne_change_la_duree(self):
        """Les instants des dessins sont calcules sur la transcription de la prise : une bande
        raccourcie d'un dixieme de seconde decalerait tous les traits, sans qu'un test le voie.

        Les filtres qui coupent ou etirent le temps sont donc nommes, et interdits ici.
        """
        chaine = nettoyer_voix.chaine_de_filtres()
        for coupeur in ("silenceremove", "atrim", "atempo", "apad", "areverse"):
            self.assertNotIn(coupeur, chaine)

    def test_une_prise_absente_est_refusee(self):
        with self.assertRaises(nettoyer_voix.NettoyageImpossible):
            nettoyer_voix.nettoyer(pathlib.Path("prise-qui-n-existe-pas.m4a"),
                                   pathlib.Path("sortie.m4a"))


if __name__ == "__main__":
    unittest.main()
