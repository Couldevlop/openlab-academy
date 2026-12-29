"""Domaine : une promotion telle que l'administration la voit, et la règle de ses dates.

Aucune dépendance Frappe."""
import datetime
from dataclasses import dataclass


class DatesInvalides(ValueError):
    """Les dates demandées ne font pas une promotion."""


@dataclass(frozen=True)
class Promotion:
    nom: str
    titre: str
    debut: datetime.date
    fin: datetime.date
    acces_libre: bool
    inscrits: int


def dates_demandees(debut: str, fin: str) -> tuple[datetime.date, datetime.date]:
    """Dates ISO venues de l'écran. Une promotion finit après avoir commencé, comme à sa création."""
    try:
        du, au = datetime.date.fromisoformat(debut), datetime.date.fromisoformat(fin)
    except (TypeError, ValueError):
        raise DatesInvalides("Indiquez une date de début et une date de fin.") from None
    if au <= du:
        raise DatesInvalides("La date de fin doit suivre la date de début.")
    return du, au


def revient_au_catalogue(ancienne_fin: datetime.date, nouvelle_fin: datetime.date, jour: datetime.date) -> bool:
    """Un parcours limité à ses dates quitte le catalogue quand sa promotion est finie. Il n'y revient que si
    c'est la prolongation qui le justifie : retiré à la main avant la fin, il reste retiré."""
    return ancienne_fin < jour <= nouvelle_fin
