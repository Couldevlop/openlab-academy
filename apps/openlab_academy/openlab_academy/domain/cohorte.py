"""Domaine : une cohorte (promotion) qui suit un parcours à dates fixes, selon un rythme réglé par l'administration."""
import datetime
from dataclasses import dataclass

from openlab_academy.domain.fenetre import fin_de_fenetre
from openlab_academy.domain.parcours import Parcours
from openlab_academy.domain.reglages import Reglages, Rythme

PLACES_FENETRE = 10_000  # fenêtre d'accès libre : pas de limite pratique d'inscrits


class CohorteInvalide(ValueError):
    """Un invariant de la cohorte n'est pas respecté."""


@dataclass(frozen=True)
class Cohorte:
    titre: str
    cours: str
    debut: datetime.date
    fin: datetime.date
    fuseau: str
    rythme: Rythme | None
    places: int = 30

    def __post_init__(self):
        if self.fin <= self.debut:
            raise CohorteInvalide("la fin doit suivre le début")
        if self.places <= 0:
            raise CohorteInvalide("il faut au moins une place")

    @classmethod
    def pilote(cls, parcours: Parcours, debut: datetime.date, rythme: Rythme, reglages: Reglages) -> "Cohorte":
        """Promo 1 : durée calée sur la charge du parcours et le rythme choisi, travail à toute heure. Seul un autre
        rythme que celui par défaut figure au titre, qui distingue les promotions d'un même parcours."""
        suffixe = "" if rythme == reglages.rythmes[0] else f" · {rythme.libelle}"
        return cls(
            titre=f"Promo 1 — {parcours.title}{suffixe}", cours=parcours.title,
            debut=debut, fin=debut + datetime.timedelta(weeks=parcours.duree_semaines(rythme.heures)),
            fuseau=reglages.fuseau, rythme=rythme,
            places=reglages.places_par_cohorte,
        )

    @classmethod
    def fenetre(cls, parcours: Parcours, debut: datetime.date, reglages: Reglages) -> "Cohorte":
        """Parcours limité à ses dates : ouvert à toute heure, sans rythme, du début à la fin réglée, sinon un mois."""
        return cls(
            titre=f"Promo 1 — {parcours.title}", cours=parcours.title, debut=debut,
            fin=fin_de_fenetre(debut, reglages.fermeture_lancement),
            fuseau=reglages.fuseau, rythme=None, places=PLACES_FENETRE,
        )
