"""Commande : bench --site <site> execute openlab_academy.entrypoints.seed.run

Racine de composition : réglages (écran) -> source YAML -> cas d'usage -> dépôt Frappe.

Republier un parcours déjà ouvert, après une refonte de son contenu :

    bench --site <site> execute openlab_academy.entrypoints.seed.run --kwargs "{'forcer': ['<titre exact>']}"

La migration, elle, n'appelle jamais `run` avec `forcer` : un parcours qui a des inscrits reste
protégé tant que personne ne décide le contraire, titre par titre.
"""
import pathlib
from collections.abc import Iterable

import frappe

from openlab_academy.application.publier_filieres import PublierFilieres
from openlab_academy.application.publier_parcours import PublierParcours
from openlab_academy.infrastructure import (reglages_evaluation_frappe, reglages_frappe,
                                            reglages_source_frappe)
from openlab_academy.infrastructure import depot_filieres_frappe
from openlab_academy.infrastructure.depot_filieres_frappe import DepotFilieresFrappe
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.infrastructure.filiere_source import FILIERES_DIR, charger_filieres
from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier


def _journal(message: str) -> None:
    """Écrit sur la sortie *et* dans le journal des erreurs.

    Le journal seul ne suffit pas : un échec de publication y était bien enregistré, mais la
    commande affichait uniquement le tableau des statuts et rendait zéro. Il a fallu trois semis
    pour voir qu'une filière échouait, parce que rien ne le disait à l'écran. Le journal reste
    nécessaire, puisqu'une migration tourne sans personne devant la console ; la sortie s'y ajoute,
    pour la personne qui, elle, regarde.
    """
    print(f"openlab_academy : {message}")
    frappe.log_error(title="openlab_academy : publication des parcours", message=message)


def run(path: str | None = None, commit: bool = True,
        forcer: Iterable[str] = ()) -> dict[str, str]:
    reglages = reglages_source_frappe.charger()
    lot = charger_dossier(pathlib.Path(path) if path else PARCOURS_DIR, reglages)
    depot = DepotFrappe(commit=commit, reglages=reglages, evaluation=reglages_evaluation_frappe.charger())
    statuts = PublierParcours(depot, _journal).executer(lot, forcer=frozenset(forcer))
    resultat = {titre: statut.value for titre, statut in statuts.items()}

    # Les filières viennent après, et jamais avant : une filière ne publie que les sous-parcours
    # déjà en catalogue, et les publier d'abord la laisserait vide au premier passage.
    resultat.update(_publier_filieres(path))

    # Le verrou de progression se repose ici, et pour la même raison qu'il se reposait déjà dans
    # `after_install` et `after_migrate` : il vit sur le parcours, et le dépôt le réécrit depuis le
    # fichier à chaque publication, où il vaut faux par défaut. Les deux se sont contredits en
    # silence — la case restait cochée dans la console pendant que les parcours republiés ne
    # verrouillaient plus rien, ni le quiz, ni le livrable, ni l'avis. Ce que ne couvrait aucune des
    # deux migrations, c'est `run` appelé seul, qui est pourtant la commande de la republication
    # quotidienne. L'interrupteur d'administration fait donc foi, dans les deux sens, et le champ
    # `progression_sequentielle` des fichiers ne décide plus rien à lui seul.
    reglages_frappe.appliquer_progression_verrouillee()
    if commit:
        frappe.db.commit()

    print(resultat)
    return resultat


def _publier_filieres(path: str | None) -> dict[str, str]:
    """Publie les filières livrées. Un dossier absent n'est pas une erreur : une plateforme sans
    filière reste une plateforme valide, et le chemin passé en argument sert aux tests."""
    dossier = (pathlib.Path(path).parents[0] / "filieres") if path else FILIERES_DIR
    if not dossier.is_dir():
        return {}
    titres = {f.stem: p.title for f, p in zip(sorted(PARCOURS_DIR.glob("*.yaml")),
                                              charger_dossier(PARCOURS_DIR))}
    filieres = charger_filieres(dossier, titres)
    depot_filieres_frappe.preparer()
    statuts = PublierFilieres(DepotFilieresFrappe(), _journal).executer(filieres)
    return {titre: statut.value for titre, statut in statuts.items()}
