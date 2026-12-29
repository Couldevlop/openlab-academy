"""API de la section « Dates des promotions » de l'administration générale.

Réservée à l'administrateur, contrôlé ici à chaque appel et non dans l'écran (OWASP A01)."""
import frappe
from frappe.rate_limiter import rate_limit

from openlab_academy.application.promotions import ChangerDates, PromotionInconnue
from openlab_academy.domain.promotion import DatesInvalides, Promotion
from openlab_academy.entrypoints.espace_api import _administrateur
from openlab_academy.infrastructure.promotions_frappe import PromotionsFrappe

HEURE = 3600
LIMITE_CHANGEMENTS = 120  # par heure : de quoi redater tout le catalogue plusieurs fois


def _en_dict(p: Promotion) -> dict:
    return {"nom": p.nom, "titre": p.titre, "debut": p.debut.isoformat(), "fin": p.fin.isoformat(),
            "acces_libre": p.acces_libre, "inscrits": p.inscrits}


@frappe.whitelist(methods=["GET"])
def promotions() -> list[dict]:
    """Les promotions publiées, de la première ouverte à la dernière."""
    _administrateur()
    return [_en_dict(p) for p in PromotionsFrappe().toutes()]


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=LIMITE_CHANGEMENTS, seconds=HEURE)
def changer_dates(promotion: str, debut: str, fin: str) -> dict:
    """Pose de nouvelles dates sur une promotion. Les échéances de paiement déjà fixées ne bougent pas."""
    _administrateur()
    try:
        return _en_dict(ChangerDates(PromotionsFrappe()).executer(str(promotion), str(debut), str(fin)))
    except (DatesInvalides, PromotionInconnue) as refus:
        frappe.throw(str(refus), frappe.ValidationError)
