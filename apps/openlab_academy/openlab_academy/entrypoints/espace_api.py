"""API de la page d'accueil de l'espace et de l'écran d'administration générale.

* `mes_parcours` : les parcours suivis par la personne connectée, leur progression et le lien de reprise.
  L'apprenant est toujours la session, jamais un paramètre : on ne lit pas les parcours d'un autre.
* `taches` et `lancer_tache` : les tâches planifiées de l'application, pour l'administrateur seul,
  contrôlé ici et non dans la barre de navigation (OWASP A01). Seule une tâche du catalogue
  (`domain.taches`) peut être lancée : le nom de méthode venu du navigateur n'est jamais exécuté tel quel.
"""
import frappe
from frappe.rate_limiter import rate_limit

from openlab_academy.domain.taches import TACHES, TacheInconnue, tache
from openlab_academy.infrastructure import espace_frappe

HEURE = 3600
LIMITE_LANCEMENTS = 30  # lancements manuels par heure : on relance une tâche, on ne la martèle pas
ADMINISTRATEUR = "System Manager"


def _connecte() -> str:
    if frappe.session.user == "Guest":
        frappe.throw("Connectez-vous pour voir vos parcours.", frappe.PermissionError)
    return frappe.session.user


def _administrateur() -> None:
    if frappe.session.user == "Guest" or ADMINISTRATEUR not in frappe.get_roles(frappe.session.user):
        frappe.throw("Accès réservé à l'administrateur.", frappe.PermissionError)


@frappe.whitelist(methods=["GET"])
def mes_parcours() -> list[dict]:
    """Les parcours de la personne connectée, les plus récemment commencés d'abord."""
    return espace_frappe.parcours_suivis(_connecte())


@frappe.whitelist(methods=["GET"])
def taches() -> dict:
    """Chaque tâche planifiée de l'application, et si le planificateur du site tourne : arrêté, aucune ne
    passe seule, et un « prochain passage » affiché seul laisserait croire le contraire."""
    _administrateur()
    return {"planificateur_actif": espace_frappe.planificateur_actif(),
            "taches": [espace_frappe.etat_tache(t) for t in TACHES]}


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=LIMITE_LANCEMENTS, seconds=HEURE)
def lancer_tache(methode: str) -> dict:
    """Met la tâche en file tout de suite, sans attendre son prochain passage."""
    _administrateur()
    try:
        return {"en_file": espace_frappe.mettre_en_file(tache(str(methode)))}
    except TacheInconnue as refus:
        frappe.throw(str(refus), frappe.ValidationError)
    except espace_frappe.TacheNonInscrite:
        frappe.throw("Cette tâche n'est pas encore inscrite au planificateur : lancez une migration.",
                     frappe.ValidationError)
