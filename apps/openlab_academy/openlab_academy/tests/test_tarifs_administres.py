"""Aucun montant de parcours n'est écrit dans le dépôt : tout vient de l'administration.

Changer un prix doit être un geste d'intendance, pas une livraison de code. Ce module tient cette
règle au niveau des fichiers, parce qu'un prix en dur ne se voit pas : il marche, il est juste
impossible à corriger sans redéployer, et il diverge en silence de ce que l'administration affiche.
"""
import pathlib
import re
import unittest

import openlab_academy
from openlab_academy.infrastructure.depot_dossiers_frappe import TarifsFrappe

RACINE = pathlib.Path(openlab_academy.__file__).parent
CHAMPS_TARIF = ("frais_inscription", "prix_une_fois", "prix_deux_tranches", "prix_mensuel")
# le jeu de démonstration *doit* poser des montants : c'est son objet, et la CI ne le joue jamais
DISPENSES = {"jeu_essai.py"}


class TestAucunTarifDansLesParcours(unittest.TestCase):
    def test_aucun_fichier_de_parcours_ne_porte_de_tarif(self):
        """Un parcours décrit ce qu'on y apprend, jamais ce qu'il coûte."""
        for fichier in sorted((RACINE / "data" / "parcours").glob("*.yaml")):
            texte = fichier.read_text(encoding="utf-8")
            for champ in CHAMPS_TARIF + ("tarif",):
                with self.subTest(fichier=fichier.name, champ=champ):
                    # une clé YAML en début de ligne ; « prix » dans une phrase de cours est libre
                    self.assertIsNone(re.search(rf"^\s*{champ}\s*:", texte, re.M),
                                      f"{fichier.name} porte un tarif : il doit venir de l'administration")

    def test_aucun_module_de_production_ne_pose_de_montant(self):
        """Seuls les tests et le jeu d'essai ont le droit d'écrire des montants.

        Zéro est tenu pour l'absence de prix, et non pour un prix : c'est ce qu'écrit un dossier
        dispensé, qui ne doit rien. Seule une valeur non nulle est un tarif.
        """
        for module in sorted(RACINE.rglob("*.py")):
            relatif = module.relative_to(RACINE)
            if "tests" in relatif.parts or module.name in DISPENSES:
                continue
            texte = module.read_text(encoding="utf-8")
            for champ in CHAMPS_TARIF:
                with self.subTest(module=str(relatif), champ=champ):
                    # « "prix_une_fois": 300000 » ou « prix_une_fois = 300000 » : une valeur, pas un nom de champ
                    self.assertIsNone(re.search(rf"{champ}\"?\s*[:=]\s*[1-9]\d*", texte),
                                      f"{relatif} fixe {champ} : ce montant doit venir de l'administration")


class TestLeTarifVientDeLAdministration(unittest.TestCase):
    def test_sans_tarif_administre_rien_n_est_suppose(self):
        """Pas de prix par défaut : un parcours sans tarif n'est pas un parcours à zéro franc.

        C'est la moitié qui compte de la règle. Interdire les montants en dur ne sert à rien si
        l'absence de tarif se replie silencieusement sur une valeur.
        """
        source = pathlib.Path(TarifsFrappe.charger.__code__.co_filename).read_text(encoding="utf-8")
        corps = source[source.index("class TarifsFrappe"):]
        corps = corps[:corps.index("\n\n\n")]
        self.assertIn("if t else None", corps,
                      "charger doit rendre None quand aucun tarif n'est administré")
        self.assertIsNone(re.search(r"Tarif\(\s*\d", corps), "aucun tarif constant dans l'adaptateur")
