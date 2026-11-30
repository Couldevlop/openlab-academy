"""Les refus de la trousse de dessin, éprouvés un par un.

Ces gardes existent parce que leurs défauts sont **muets** : un SVG qui porte une flèche sans
pointe, un texte qui sort du cadre ou une valeur de graphique qui déborde se construit sans une
erreur, se livre, et ne se voit qu'à l'écran de l'apprenant. L'aperçu ne les rattrape pas : les
rasteriseurs disponibles sur le poste rendent dans une police de repli plus étroite que le
`system-ui` livré, si bien qu'une ligne trop longue y tient encore.

Un garde sans test est une intention. Chacun est donc appelé ici sur le cas qu'il doit refuser,
et sur le cas voisin qu'il doit laisser passer.

Usage :

    python -m pytest docs/Ressources/schemas/test_trousse.py
"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from trousse import Dessin  # noqa: E402  (le chemin doit être posé avant l'import)


def _dessin() -> Dessin:
    return Dessin(400, 200, "banc d'essai")


class TestTexteQuiDeborde:
    def test_une_ligne_trop_longue_est_refusee(self):
        with pytest.raises(ValueError, match="déborde du dessin"):
            _dessin().texte(200, 100, "x" * 400, taille=13)

    def test_le_message_dit_quoi_faire(self):
        with pytest.raises(ValueError, match="Couper la ligne en deux"):
            _dessin().texte(200, 100, "x" * 400, taille=13)

    def test_un_texte_ancre_a_gauche_qui_sort_par_la_droite_est_refuse(self):
        with pytest.raises(ValueError, match="déborde"):
            _dessin().texte(380, 100, "un libellé qui dépasse", ancre="start")

    def test_un_texte_ancre_a_droite_qui_sort_par_la_gauche_est_refuse(self):
        with pytest.raises(ValueError, match="déborde"):
            _dessin().texte(20, 100, "un libellé qui dépasse", ancre="end")

    def test_une_ligne_qui_tient_passe(self):
        _dessin().texte(200, 100, "elle tient", taille=12)

    def test_le_gras_est_compte_plus_large(self):
        """Le gras est mesuré 4 % plus large : la limite n'est donc pas la même."""
        d = Dessin(400, 200, "banc d'essai")
        limite = "x" * 55
        d.texte(200, 100, limite, taille=13)          # maigre : 393 points estimés, ça passe
        with pytest.raises(ValueError):
            d.texte(200, 120, limite, taille=13, gras=True)


class TestFlecheSansPointe:
    def test_une_teinte_sans_marqueur_est_refusee(self):
        """Le cas réel : `attention` n'a pas de `<marker>`, la flèche sortait sans pointe."""
        with pytest.raises(ValueError, match="aucune pointe n'est déclarée"):
            _dessin().fleche(10, 10, 100, 10, teinte="attention")

    def test_le_message_nomme_les_teintes_possibles(self):
        with pytest.raises(ValueError, match="attenue"):
            _dessin().fleche(10, 10, 100, 10, teinte="attention")

    def test_chaque_teinte_declaree_passe(self):
        d = _dessin()
        for teinte in Dessin.TEINTES_FLECHE:
            d.fleche(10, 10, 100, 10, teinte=teinte)

    def test_la_pointe_de_chaque_teinte_est_bien_rendue(self):
        """Le garde ne vaut que si la liste correspond aux marqueurs réellement écrits."""
        rendu = _dessin().rendre()
        for teinte in Dessin.TEINTES_FLECHE:
            assert f'id="pointe-{teinte}"' in rendu


class TestValeurDHistogrammeQuiDeborde:
    def test_une_unite_trop_longue_est_refusee(self):
        with pytest.raises(ValueError, match="déborde du dessin"):
            _dessin().histogramme(10, 20, 380, 60, [("libellé", 100)],
                                  unite="unités de mesure très longues", colonne_libelle=200)

    def test_le_message_propose_les_trois_sorties(self):
        with pytest.raises(ValueError, match="sous-titre"):
            _dessin().histogramme(10, 20, 380, 60, [("libellé", 100)],
                                  unite="unités de mesure très longues", colonne_libelle=200)

    def test_une_valeur_courte_passe(self):
        _dessin().histogramme(10, 20, 300, 60, [("a", 10), ("b", 20)], colonne_libelle=80)


class TestNombresEnFrancais:
    def test_le_millier_prend_une_espace_insecable_fine(self):
        d = Dessin(900, 200, "banc d'essai")
        d.histogramme(10, 20, 860, 60, [("a", 7_730_000)], colonne_libelle=200)
        assert "7 730 000" in d.rendre()

    def test_la_decimale_prend_une_virgule(self):
        d = Dessin(900, 200, "banc d'essai")
        d.histogramme(10, 20, 860, 60, [("a", 0.6)], colonne_libelle=200, decimales=2)
        assert "0,60" in d.rendre()
