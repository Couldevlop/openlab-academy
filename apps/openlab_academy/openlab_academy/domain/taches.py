"""Les tâches planifiées de l'application, telles que l'écran d'administration les montre et les relance.

Le catalogue est fermé : seules ces méthodes peuvent être lancées à la main. Le bouton « Lancer
maintenant » reçoit un nom de méthode venu du navigateur ; s'il acceptait autre chose qu'une entrée
d'ici, il deviendrait un moyen d'exécuter n'importe quelle fonction du serveur (OWASP A01). Un test
confronte ce catalogue à `hooks.scheduler_events`, pour qu'aucune tâche planifiée n'y manque.
"""
from dataclasses import dataclass


class TacheInconnue(ValueError):
    """La méthode demandée n'est pas une tâche planifiée de l'application."""


@dataclass(frozen=True)
class Tache:
    methode: str
    libelle: str
    role: str  # ce que fait la tâche, en une phrase
    frequence: str  # quand elle passe, en toutes lettres


TACHES: tuple[Tache, ...] = (
    Tache("openlab_academy.entrypoints.evaluation.instantaner_rendus", "Instantané des rendus",
          "Fige les dépôts rendus après le délai de regroupement, pour corriger ce qui a été rendu.",
          "Chaque minute"),
    Tache("openlab_academy.entrypoints.evaluation.traiter_echeances", "Échéances de correction",
          "Applique l'action réglée aux relectures et corrections échues, puis libère les notes en attente.",
          "Toutes les heures"),
    Tache("openlab_academy.entrypoints.paiement.envoyer_rappels", "Rappels de paiement",
          "Prévient les apprenants d'une échéance proche ou dépassée.",
          "Chaque jour à 8 h"),
    Tache("openlab_academy.entrypoints.lancement.retirer_parcours_echus", "Retrait des parcours échus",
          "Retire du catalogue les parcours limités dont la fenêtre de cohorte est terminée.",
          "Chaque jour à 0 h 05"),
)

_PAR_METHODE = {t.methode: t for t in TACHES}

# Les états du journal de Frappe (Scheduled Job Log), lus en toutes lettres.
_STATUTS = {"Complete": "reussie", "Failed": "echec", "Start": "en_cours"}


def tache(methode: str) -> Tache:
    """La tâche du catalogue, ou un refus : jamais une méthode prise telle quelle."""
    trouvee = _PAR_METHODE.get(methode)
    if trouvee is None:
        raise TacheInconnue(f"« {methode} » n'est pas une tâche planifiée de l'application.")
    return trouvee


def statut(journal: str | None) -> str:
    """L'état du dernier passage. Un état inattendu n'est pas pris pour une réussite."""
    if not journal:
        return "jamais"
    return _STATUTS.get(journal, "inconnu")
