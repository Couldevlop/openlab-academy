"""Construit l'archive de la caisse de pharmacie, l'application d'exercice du parcours Vibecoding.

    python docs/Ressources/construire_caisse.py             # écrit l'archive
    python docs/Ressources/construire_caisse.py --verifier  # échoue si elle a dérivé

L'application porte des défauts voulus, que les prompts du parcours font découvrir : la liste des ventes
s'ouvre lentement (le numéro de chaque vente relit tout le registre) et trois messages d'erreur de la caisse
n'aident pas (« Échec », « Champ obligatoire », « Erreur : montant invalide »). L'écran Ventes n'a pas de filtre par moyen de
paiement : c'est le fil rouge des séances. Corriger ces points ici viderait les exercices de leur objet.
"""
import argparse
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))  # `python -I` ne met pas le dossier du script sur le chemin

import arbre  # noqa: E402  (l'import suit l'ajout du dossier au chemin)
from construire_labs import DESTINATION, archiver  # noqa: E402

SOURCE = ICI / "caisse-pharmacie"
ARCHIVE = DESTINATION / "caisse-pharmacie.zip"


def main() -> int:
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--verifier", action="store_true", help="échoue si l'archive a dérivé")
    options = arguments.parse_args()
    contenu = arbre.fichiers(SOURCE)
    construite = archiver(contenu)
    if options.verifier:
        livree = ARCHIVE.read_bytes() if ARCHIVE.exists() else b""
        if arbre.servi(livree) != arbre.servi(construite):
            print(f"archive à reconstruire : {ARCHIVE.name}")
            return 1
        print("caisse : archive identique")
        return 0
    ARCHIVE.write_bytes(construite)
    print(f"{ARCHIVE.name} : {len(contenu)} fichiers, {len(construite)} octets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
