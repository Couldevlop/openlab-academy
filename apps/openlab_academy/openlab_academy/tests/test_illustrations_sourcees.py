"""Illustrations rapportées du web : présentes, entières, sous licence admise, et créditées à l'écran.

Contrepartie hors réseau de `docs/Ressources/illustrations.py`. Le script vérifie la licence au
moment du téléchargement, en interrogeant la source ; ici on vérifie ce que le dépôt livre : le
fichier est là, entier, sa licence figure dans la liste admise, une ligne le crédite, et toute
figure sourcée citée par une séance porte son crédit à la fin de sa légende.

Le catalogue est lu dans `data/ressources/illustrations.json`, **pas** dans `docs/`. Le banc Frappe
ne reçoit que `apps/openlab_academy` : un test qui serait allé chercher le catalogue dans `docs/`
aurait été rouge dans le conteneur, c'est à dire précisément là où la suite complète tourne.

Pourquoi le crédit dans la légende : CC BY et CC BY-SA demandent l'attribution là où l'image est
vue. Le fichier de crédits n'est pas servi aux apprenants, une section de cours n'accepte que les
clés `titre`, `texte`, `figures`, `tableaux` et `code`, et une figure n'a que `nom` et `legende`.
La fin de la légende est le seul endroit où le crédit atteint le lecteur.
"""
import hashlib
import json
import pathlib
import unittest

from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

RESSOURCES = pathlib.Path(__file__).resolve().parents[1] / "data" / "ressources"
CATALOGUE = RESSOURCES / "illustrations.json"
CREDITS = RESSOURCES / "CREDITS-ILLUSTRATIONS.md"
TAILLE_MINIMALE = 4096  # en deçà, le téléchargement a été tronqué et la figure est illisible

# La liste des licences réutilisables est écrite ici, en code, et non relue du catalogue : une
# liste d'autorisation qui vient du fichier qu'elle contrôle ne contrôle rien, puisqu'il suffirait
# d'y ajouter « Tous droits réservés » pour que la vérification passe. Le catalogue est donc
# confronté à cette liste là, et toute ouverture à une nouvelle licence se voit dans un diff de
# code, relu, et non dans une ligne de données.
LICENCES_REUTILISABLES = frozenset({
    "CC BY 4.0", "CC BY-SA 4.0", "CC BY-SA 3.0", "CC BY 3.0", "CC BY-SA 2.5", "CC0",
    "Domaine public",
})


def _credit_attendu(entree: dict) -> str:
    """La règle du crédit visible, réécrite ici pour pouvoir confronter celle du catalogue.

    Elle est volontairement dupliquée depuis `docs/Ressources/illustrations.py` : si le test
    réutilisait la valeur enregistrée, il vérifierait qu'une chaîne est égale à elle même. Les
    deux écritures doivent dire la même chose, et c'est ce que `test_le_credit_enregistre_suit_la_regle`
    vérifie.
    """
    return f"{entree['oeuvre']}, {entree.get('auteur_court') or entree['auteur']}, {entree['licence']}"


class TestIllustrationsSourcees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        donnees = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.figures = donnees["figures"]
        cls.licences_du_catalogue = donnees["licences_admises"]
        cls.credits = CREDITS.read_text(encoding="utf-8")

    def test_chaque_illustration_est_livree_et_entiere(self):
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                fichier = RESSOURCES / entree["nom"]
                self.assertTrue(fichier.exists(), "fichier absent du dossier des ressources")
                self.assertGreater(fichier.stat().st_size, TAILLE_MINIMALE, "fichier tronqué")

    def test_le_fichier_livre_est_celui_qui_a_ete_verifie(self):
        """L'empreinte ferme la porte au remplacement discret d'une figure par une autre.

        Sans elle, « sous licence vérifiée » ne vaudrait que pour le nom du fichier : n'importe
        quelle image déposée à la place passerait pour l'originale, licence comprise.
        """
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn("empreinte", entree, "empreinte absente du catalogue")
                relevee = hashlib.sha256((RESSOURCES / entree["nom"]).read_bytes()).hexdigest()
                self.assertEqual(relevee, entree["empreinte"])

    def test_aucune_licence_hors_de_la_liste_admise(self):
        """Une licence inconnue vaut une image non réutilisable : le catalogue ne la porte pas."""
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn(entree["licence"], LICENCES_REUTILISABLES)

    def test_la_liste_du_catalogue_ne_s_ouvre_pas_toute_seule(self):
        """Le catalogue ne peut pas s'autoriser une licence que le code n'admet pas.

        Sans ce test, ajouter une ligne au `licences_admises` du fichier de données suffirait à
        faire entrer n'importe quelle image : le script, lui, lit bien cette liste là.
        """
        self.assertLessEqual(set(self.licences_du_catalogue), LICENCES_REUTILISABLES,
                             "le catalogue admet une licence que le code ne reconnaît pas")

    def test_le_credit_enregistre_suit_la_regle(self):
        """Le crédit stocké est confronté à la règle, et n'est jamais vide.

        Une légende contient toujours la chaîne vide : sans ce contrôle, un crédit effacé du
        catalogue rendrait la vérification des légendes silencieusement inutile.
        """
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertTrue(entree.get("credit", "").strip(), "crédit vide dans le catalogue")
                self.assertEqual(entree["credit"], _credit_attendu(entree))
                for champ in ("oeuvre", "auteur", "licence", "adresse"):
                    self.assertTrue(str(entree.get(champ, "")).strip(), f"{champ} manquant")

    def test_chaque_illustration_a_sa_ligne_de_credit(self):
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn(f"`{entree['nom']}`", self.credits)
                self.assertIn(entree["auteur"].split(",")[0], self.credits)

    def test_toute_figure_sourcee_citee_porte_son_credit_dans_sa_legende(self):
        """Le crédit suit l'image jusqu'à l'écran de l'apprenant, séance par séance."""
        par_nom = {e["nom"]: e for e in self.figures}
        posees = set()
        for parcours in charger_dossier(PARCOURS_DIR):
            # le dossier porte aussi des annonces, qui n'ont ni blocs ni figures
            if not getattr(parcours, "blocs", None):
                continue
            for figure, legende in self._figures(parcours):
                # le préfixe suffit d'ordinaire, mais une figure sourcée renommée hors convention
                # doit être rattrapée aussi : les deux conditions sont donc réunies
                if figure not in par_nom and not figure.startswith("source-"):
                    continue
                with self.subTest(parcours=parcours.title[:40], figure=figure):
                    self.assertIn(figure, par_nom, "figure sourcée absente du catalogue")
                    attendu = _credit_attendu(par_nom[figure])
                    self.assertTrue(legende.rstrip().endswith(attendu)
                                    or attendu + "," in legende or attendu + " " in legende,
                                    "la légende ne finit pas par le crédit : " + attendu)
                    posees.add(figure)
        # une figure rapportée, créditée et montrée nulle part est un octet livré pour rien : le
        # catalogue n'est pas une réserve, il décrit ce que les séances montrent vraiment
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
