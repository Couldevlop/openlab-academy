"""Règles du catalogue limité aux parcours visibles, sans accès à la base : quelles cohortes sont entièrement refusées,
comment un filtre de nom déjà posé se combine à l'exclusion, comment une liste déjà calculée se refiltre."""
from collections.abc import Collection, Iterable, Mapping
from typing import Protocol


class SourceCatalogue(Protocol):
    """Port de lecture du catalogue (adapté sur la base par `infrastructure.catalogue_frappe`)."""

    def cours_par_cohorte(self, lot: str | None = None) -> Mapping[str, Collection[str]]: ...
    def derniers_parcours_inscrits(self, membre: str, exclus: Collection[str], limite: int) -> list[str]: ...
    def parcours_de_repli(self, exclus: Collection[str], limite: int) -> list[str]: ...
    def dernieres_cohortes_inscrites(self, membre: str, exclus: Collection[str], limite: int) -> list[str]: ...
    def cohortes_a_venir(self, exclus: Collection[str], limite: int) -> list[str]: ...
    def categories_hors(self, exclus: Collection[str]) -> frozenset[str]: ...
    def statistiques_hors(self, exclus: Collection[str]) -> dict[str, int]: ...


def lots_entierement_refuses(cours_par_lot: Mapping[str, Collection[str]], refuses: Collection[str]) -> frozenset[str]:
    """Cohortes dont TOUS les parcours sont refusés (une cohorte sans parcours reste visible)."""
    if not refuses:
        return frozenset()
    return frozenset(lot for lot, cours in cours_par_lot.items() if cours and set(cours) <= set(refuses))




def filtre_de_nom(actuel, exclus: Collection[str]) -> list:
    """Filtre `name` conforme à l'exclusion. Aucun filtre posé : `not in exclus`. Le « in » que le LMS pose pour les
    onglets « inscrits » et « créés » est amputé des exclus. Le LMS refuse un filtre de nom venu du client : toute
    autre forme est donc inattendue, et ne laisse rien passer."""
    if actuel is None:
        return ["not in", list(exclus)]
    if isinstance(actuel, list | tuple) and len(actuel) == 2 and actuel[0] == "in" and isinstance(actuel[1], list | tuple):
        return ["in", [n for n in actuel[1] if n not in exclus]]
    return ["in", []]


def sans_les_exclus(lignes: Iterable[Mapping], exclus: Collection[str], cle: str = "name") -> list:
    return [ligne for ligne in lignes if ligne.get(cle) not in exclus]
