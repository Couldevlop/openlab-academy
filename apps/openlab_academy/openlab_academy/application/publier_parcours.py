"""Cas d'usage : publier un lot de parcours dans le catalogue, parcours par parcours."""
from collections.abc import Callable, Container, Iterable
from contextlib import AbstractContextManager
from enum import Enum
from typing import Protocol

from openlab_academy.domain.parcours import Annonce, Parcours

Element = Parcours | Annonce


class Statut(str, Enum):
    CREE = "cree"
    MAJ = "maj"
    IGNORE = "ignore"
    ECHEC = "echec"

    def __str__(self) -> str:
        return self.value


class DepotCatalogue(Protocol):
    """Port de persistance du catalogue de cours."""

    def trouver(self, titre: str) -> str | None: ...
    def a_des_inscrits(self, cours_id: str) -> bool: ...
    def a_des_travaux(self, cours_id: str) -> bool: ...
    def creer(self, parcours: Element) -> str: ...
    def remplacer(self, cours_id: str, parcours: Element) -> None: ...
    def completer(self, cours_id: str, parcours: Element) -> None: ...
    def mettre_a_jour(self, cours_id: str, parcours: Parcours) -> None: ...
    def unite_de_travail(self) -> AbstractContextManager: ...


class PublierParcours:
    def __init__(self, depot: DepotCatalogue, journal: Callable[[str], None]):
        self._depot = depot
        self._journal = journal

    def executer(self, lot: Iterable[Element], forcer: Container[str] = ()) -> dict[str, Statut]:
        """Publie le lot. `forcer` nomme les parcours à réécrire même s'ils ont des inscrits.

        Un parcours à inscrits n'est jamais réécrit sans qu'on le demande : il est mis à jour en
        place, et une correction atteint ainsi la cohorte ouverte sans effacer sa progression.
        Forcer, décidé titre par titre, réécrit tout, et n'est accepté que tant qu'aucun apprenant
        n'a rien produit.
        """
        return {p.title: self._publier(p, forcer) for p in lot}

    def _publier(self, parcours: Element, forcer: Container[str] = ()) -> Statut:
        try:
            with self._depot.unite_de_travail():
                cours_id = self._depot.trouver(parcours.title)
                if cours_id is None:
                    self._depot.creer(parcours)
                    return Statut.CREE
                if self._depot.a_des_inscrits(cours_id) and not self._peut_forcer(parcours, forcer):
                    if isinstance(parcours, Annonce):
                        self._depot.completer(cours_id, parcours)  # un plan annoncé n'a que sa vitrine
                        return Statut.IGNORE
                    # séances, quiz et devoirs gardent leurs identifiants : progression et copies suivent
                    self._depot.mettre_a_jour(cours_id, parcours)
                    self._journal(f"« {parcours.title} » a des inscrits : mis à jour en place")
                    return Statut.MAJ
                self._depot.remplacer(cours_id, parcours)
                return Statut.MAJ
        except Exception as e:  # un parcours en échec ne bloque pas les suivants
            self._journal(f"Échec de publication de « {parcours.title} » : {e.__class__.__name__}: {e}")
            return Statut.ECHEC

    def _peut_forcer(self, parcours: Element, forcer: Container[str]) -> bool:
        """Dit si ce parcours, qui a des inscrits, sera tout de même réécrit. Journalise dans tous les cas.

        Réécrire purge les séances, les quiz et les devoirs avant de les reposer : une copie rendue
        perdrait son énoncé, et une progression ses leçons. Le travail déjà fait par un apprenant
        passe donc avant la refonte, et le refus est dit plutôt que tu.
        """
        cours_id = self._depot.trouver(parcours.title)
        if parcours.title not in forcer:
            return False
        if self._depot.a_des_travaux(cours_id):
            self._journal(f"Republication forcée refusée : « {parcours.title} » porte "
                          f"des travaux d'apprenants ; mise à jour en place à la place")
            return False
        self._journal(f"Republication forcée : « {parcours.title} » a des inscrits, "
                      f"mais aucun travail rendu")
        return True
