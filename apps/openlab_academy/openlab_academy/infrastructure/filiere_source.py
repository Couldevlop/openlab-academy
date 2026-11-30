"""Adaptateur : les filières telles qu'elles sont livrées, en YAML.

Le fichier d'une filière vit hors de `data/parcours/`, et pour une raison précise : le chargeur de
parcours parcourt ce dossier au glob et attend de chaque fichier un parcours ou une annonce. Une
filière n'est ni l'un ni l'autre, et l'y poser forcerait le chargeur à trier des formes qu'il n'a
pas à connaître.

L'ordre des membres vient de leur **position** dans la liste. Un rang écrit à la main dans chaque
fiche s'est périmé deux fois en une soirée — à l'ajout d'un sous-parcours, puis à la scission d'un
autre. Une liste, elle, ne peut pas sauter un numéro.
"""
import pathlib

import yaml

from openlab_academy.domain.filiere import Filiere, Membre

FILIERES_DIR = pathlib.Path(__file__).parents[1] / "data" / "filieres"

_CHAMPS = ("cle", "titre", "introduction", "couverture", "domaine", "teinte")


class FiliereSourceInvalide(ValueError):
    """Fichier de filière que la plateforme refuse de charger.

    Distincte de `FiliereInvalide` : celle-ci dit « le fichier est mal formé », celle du domaine
    dit « la filière décrite est incohérente ». La première se corrige dans le YAML, la seconde
    dans le découpage.
    """


def _texte(valeur, champ: str, fichier: str) -> str:
    if not isinstance(valeur, str) or not valeur.strip():
        raise FiliereSourceInvalide(f"{fichier}: « {champ} » doit être un texte non vide")
    return valeur.strip()


def _une_filiere(donnees, fichier: str, titres: dict) -> Filiere:
    if not isinstance(donnees, dict):
        raise FiliereSourceInvalide(f"{fichier}: le fichier doit décrire une filière")

    manquants = [c for c in _CHAMPS if c not in donnees]
    if manquants:
        raise FiliereSourceInvalide(f"{fichier}: champs absents : {', '.join(manquants)}")

    membres_bruts = donnees.get("membres")
    if not isinstance(membres_bruts, list) or not membres_bruts:
        raise FiliereSourceInvalide(f"{fichier}: « membres » doit être une liste non vide")

    membres = []
    for rang, cle in enumerate(membres_bruts, start=1):
        cle = _texte(cle, f"membres[{rang - 1}]", fichier)
        if cle not in titres:
            raise FiliereSourceInvalide(
                f"{fichier}: le membre « {cle} » ne correspond à aucun parcours livré")
        membres.append(Membre(cle=cle, titre=titres[cle], rang=rang))

    return Filiere(membres=tuple(membres),
                   **{c: _texte(donnees[c], c, fichier) for c in _CHAMPS})


def charger_filieres(dossier: pathlib.Path, titres: dict) -> list[Filiere]:
    """Les filières du dossier, dans l'ordre des fichiers.

    `titres` associe la clé d'un parcours — le nom de son fichier sans extension — à son titre
    affiché. Le chargeur l'exige plutôt que de lire les parcours lui-même : il reste ainsi
    éprouvable sans le contenu livré, et l'appelant garde la main sur ce qui est visible.
    """
    filieres: list[Filiere] = []
    vues: dict[str, str] = {}
    appartenances: dict[str, str] = {}

    for fichier in sorted(dossier.glob("*.yaml")):
        try:
            donnees = yaml.safe_load(fichier.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            raise FiliereSourceInvalide(
                f"{fichier.name}: YAML invalide ou non sûr ({e.__class__.__name__})") from e

        filiere = _une_filiere(donnees, fichier.name, titres)
        if filiere.cle in vues:
            raise FiliereSourceInvalide(
                f"{fichier.name}: la clé « {filiere.cle} » est déjà prise par {vues[filiere.cle]}")
        vues[filiere.cle] = fichier.name

        for membre in filiere.membres:
            deja = appartenances.get(membre.cle)
            if deja:
                raise FiliereSourceInvalide(
                    f"{fichier.name}: « {membre.cle} » appartient déjà à la filière « {deja} » ; "
                    "un parcours ne se range que sous une carte")
            appartenances[membre.cle] = filiere.cle

        filieres.append(filiere)
    return filieres
