"""Cas d'usage : l'administration change les dates d'une promotion."""
from datetime import date
from typing import Protocol

from openlab_academy.domain.promotion import Promotion, dates_demandees


class PromotionInconnue(LookupError):
    """Aucune promotion publiée ne porte ce nom."""


class DepotPromotions(Protocol):
    def trouver(self, nom: str) -> Promotion | None: ...
    def enregistrer_dates(self, nom: str, debut: date, fin: date) -> None: ...


class ChangerDates:
    def __init__(self, depot: DepotPromotions):
        self._depot = depot

    def executer(self, nom: str, debut: str, fin: str) -> Promotion:
        """Renvoie la promotion telle qu'elle est après coup. Des dates inchangées n'écrivent rien."""
        promotion = self._depot.trouver(nom)
        if promotion is None:
            raise PromotionInconnue("Cette promotion n'existe pas ou n'est plus publiée.")
        du, au = dates_demandees(debut, fin)
        if (du, au) == (promotion.debut, promotion.fin):
            return promotion
        self._depot.enregistrer_dates(nom, du, au)
        return self._depot.trouver(nom)
