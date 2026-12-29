"""Cas d'usage : déplacer la fenêtre d'un parcours limité, quand l'administration change sa date d'ouverture.

Ouvrir et redater sont deux gestes différents, et c'est voulu. `OuvrirCohorte` est rejouable et ne
déplace jamais une cohorte existante : une tâche qui repasse, une migration, un semis ne doivent pas
faire bouger les dates sous les pieds des inscrits. Redater, au contraire, est l'acte explicite d'une
personne qui ouvre l'écran de réglages et change la date : elle sait ce qu'elle fait, et la fenêtre
suit. Sans cela, la date d'ouverture ne serait réglable qu'une fois, avant la première ouverture.
"""
import datetime
from collections.abc import Callable
from typing import Protocol

from openlab_academy.domain.fenetre import fin_de_fenetre


class DepotFenetre(Protocol):
    """Port : la cohorte-fenêtre d'un parcours, et ses dates."""

    def fenetre_de(self, cours: str) -> str | None: ...
    def dates(self, cohorte: str) -> tuple[datetime.date, datetime.date] | None: ...
    def redater(self, cohorte: str, debut: datetime.date, fin: datetime.date) -> None: ...


class RedaterFenetre:
    def __init__(self, depot: DepotFenetre, journal: Callable[[str], None] = lambda message: None):
        self._depot = depot
        self._journal = journal

    def executer(self, cours: str, debut: datetime.date, fermeture: datetime.date | None = None) -> bool:
        """Place la fenêtre du parcours de `debut` à `fermeture`, un mois à défaut. Renvoie vrai si elle a bougé.

        Sans cohorte-fenêtre, il n'y a rien à déplacer et ce n'est pas une erreur : le parcours n'a
        pas encore été ouvert, et l'ouverture lira la même date. Des dates déjà bonnes n'écrivent
        rien : l'écran de réglages s'enregistre pour trente raisons, et une seule concerne la fenêtre.
        """
        nom = self._depot.fenetre_de(cours)
        if nom is None:
            return False
        fin = fin_de_fenetre(debut, fermeture)
        if self._depot.dates(nom) == (debut, fin):
            return False
        self._depot.redater(nom, debut, fin)
        self._journal(f"Fenêtre de « {cours} » déplacée : du {debut} au {fin}")
        return True
