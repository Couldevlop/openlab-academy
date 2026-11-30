"""Cas d'usage : publier les filières du catalogue.

Une filière se publie **après** ses membres, et avec ceux qui existent. Le choix mérite d'être
dit : refuser de publier une filière dont un sous-parcours manque encore interdirait d'ouvrir une
filière progressivement, ce qui est précisément la façon dont elle se construit. La filière
affiche donc ce qui est prêt, et le journal nomme ce qui manque, afin que le silence ne passe pas
pour une réussite.
"""
from collections.abc import Callable, Iterable
from enum import Enum
from typing import Protocol

from openlab_academy.domain.filiere import Filiere


class Statut(str, Enum):
    CREE = "cree"
    MAJ = "maj"
    IGNORE = "ignore"
    ECHEC = "echec"

    def __str__(self) -> str:
        return self.value


class DepotFilieres(Protocol):
    """Port de persistance des filières."""

    def trouver(self, cle: str) -> str | None: ...
    def cours_de(self, cles: Iterable[str]) -> dict: ...
    def creer(self, filiere: Filiere, cours: list) -> str: ...
    # Rend l'identifiant à jour : le dépôt peut avoir renommé le document, et la suite doit
    # travailler sur le nouveau nom.
    def remplacer(self, identifiant: str, filiere: Filiere, cours: list) -> str: ...
    def joindre_couverture(self, identifiant: str, nom: str) -> None: ...


class PublierFilieres:
    def __init__(self, depot: DepotFilieres, journal: Callable[[str], None]):
        self._depot = depot
        self._journal = journal

    def executer(self, filieres: Iterable[Filiere]) -> dict[str, Statut]:
        return {f.titre: self._publier(f) for f in filieres}

    def _publier(self, filiere: Filiere) -> Statut:
        try:
            cles = [m.cle for m in filiere.membres]
            connus = self._depot.cours_de(cles)
            absents = [c for c in cles if c not in connus]
            if absents:
                self._journal(f"filière {filiere.cle} : sous-parcours pas encore publiés, "
                              f"ignorés pour l'instant : {', '.join(absents)}")
            cours = [connus[c] for c in cles if c in connus]
            if not cours:
                self._journal(f"filière {filiere.cle} : aucun sous-parcours publié, rien à montrer")
                return Statut.IGNORE

            identifiant = self._depot.trouver(filiere.cle)
            if identifiant is None:
                identifiant = self._depot.creer(filiere, cours)
                statut = Statut.CREE
            else:
                identifiant = self._depot.remplacer(identifiant, filiere, cours)
                statut = Statut.MAJ
            self._depot.joindre_couverture(identifiant, filiere.couverture)
            return statut
        except Exception as e:  # noqa: BLE001 — une filière en échec ne doit pas emporter les autres
            self._journal(f"filière {filiere.cle} : échec, {e.__class__.__name__}: {e}")
            return Statut.ECHEC
