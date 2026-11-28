"""Illustrations rapportées du web : présentes, sous licence admise, et créditées là où on les voit.

Ce test est la contrepartie de `docs/Ressources/illustrations.py`. Le script vérifie la licence au
moment du téléchargement, en interrogeant la source ; ici, hors réseau, on vérifie ce que le dépôt
livre : le fichier est là, sa licence figure dans la liste admise, une ligne le crédite, et toute
figure sourcée citée par un parcours porte son crédit à la fin de sa légende.

Pourquoi la légende : CC BY et CC BY-SA demandent l'attribution là où l'image est vue. Le fichier
de crédits n'est pas servi aux apprenants, et une section de cours n'accepte que les clés `titre`,
`texte`, `figures`, `tableaux` et `code` ; une figure n'a que `nom` et `legende`. La fin de la
légende est donc le seul endroit où le crédit atteint le lecteur.
"""
import importlib.util
import pathlib
import unittest

from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

RACINE = pathlib.Path(__file__).resolve().parents[4]
RESSOURCES = RACINE / "apps" / "openlab_academy" / "openlab_academy" / "data" / "ressources"


def _charger_catalogue():
    chemin = RACINE / "docs" / "Ressources" / "illustrations.py"
    specification = importlib.util.spec_from_file_location("illustrations", chemin)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class TestIllustrationsSourcees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogue = _charger_catalogue()
        cls.credits = (RESSOURCES / "CREDITS-ILLUSTRATIONS.md").read_text(encoding="utf-8")

    def test_chaque_illustration_est_livree_et_entiere(self):
        for entree in self.catalogue.SOURCEES:
            with self.subTest(entree["nom"]):
                fichier = RESSOURCES / entree["nom"]
                self.assertTrue(fichier.exists(), "fichier absent du dossier des ressources")
                self.assertGreater(fichier.stat().st_size, 4096, "téléchargement tronqué")

    def test_aucune_licence_hors_de_la_liste_admise(self):
        """Une licence inconnue vaut une image non réutilisable : le catalogue ne la porte pas."""
        for entree in self.catalogue.SOURCEES:
            with self.subTest(entree["nom"]):
                self.assertIn(entree["licence"], self.catalogue.LICENCES_ADMISES)

    def test_chaque_illustration_a_sa_ligne_de_credit(self):
        for entree in self.catalogue.SOURCEES:
            with self.subTest(entree["nom"]):
                self.assertIn(f"`{entree['nom']}`", self.credits)
                self.assertIn(entree["auteur"].split(",")[0], self.credits)

    def test_toute_figure_sourcee_citee_porte_son_credit_dans_sa_legende(self):
        """Le crédit suit l'image jusqu'à l'écran de l'apprenant, séance par séance."""
        par_nom = {e["nom"]: e for e in self.catalogue.SOURCEES}
        posees = set()
        for parcours in charger_dossier(PARCOURS_DIR):
            # le dossier porte aussi des annonces, qui n'ont ni blocs ni figures
            if not getattr(parcours, "blocs", None):
                continue
            for figure, legende in self._figures(parcours):
                # le nom suffit à désigner une figure sourcée, mais une figure renommée hors du
                # catalogue doit être rattrapée aussi : les deux conditions sont donc réunies.
                if figure not in par_nom and not figure.startswith("source-"):
                    continue
                with self.subTest(parcours=parcours.title[:40], figure=figure):
                    self.assertIn(figure, par_nom, "figure sourcée absente du catalogue")
                    self.assertIn(self.catalogue.credit(par_nom[figure]), legende,
                                  "crédit absent de la fin de la légende")
                    posees.add(figure)
        # une figure rapportée, créditée et jamais posée est un octet livré pour rien : le
        # catalogue n'est pas une réserve, il décrit ce que les séances montrent vraiment.
        self.assertEqual(sorted(posees), sorted(par_nom),
                         "illustrations sourcées livrées mais citées par aucune séance")

    @staticmethod
    def _figures(parcours):
        sections = []
        for bloc in parcours.blocs:
            for module in bloc.modules:
                sections.extend(module.cours)
        if parcours.capstone:
            sections.extend(parcours.capstone.cours)
            for figure in parcours.capstone.figures:
                yield figure.nom, figure.legende
        for section in sections:
            for figure in section.figures:
                yield figure.nom, figure.legende


if __name__ == "__main__":
    unittest.main()
