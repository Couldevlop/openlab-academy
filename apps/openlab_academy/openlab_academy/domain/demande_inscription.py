"""Demande d'inscription à un parcours : ce qu'elle contient, et quand elle est encore recevable.

Aucune dépendance à Frappe. Une demande est inerte : elle n'ouvre aucun droit et ne crée aucun
compte. Elle enregistre seulement qu'une personne, à une date, a voulu rejoindre un parcours.

**L'adresse se compare normalisée, jamais telle que saisie.** « Awa@Exemple.CI » et
« awa@exemple.ci » désignent la même personne ; comparer les formes brutes ferait naître deux
comptes pour elle, un à chaque demande. La normalisation est donc une règle du domaine et non une
commodité d'affichage : tout ce qui compare une adresse passe par `adresse_normalisee`.

**La recevabilité se revérifie à la confirmation.** Trente jours peuvent séparer la demande du clic
sur son lien, et la fenêtre d'inscription a pu se refermer entre les deux. Vérifier à la réception
seulement laisserait un lien d'un mois rouvrir une porte fermée depuis. C'est pourquoi `recevable`
reçoit l'état du jour — inscriptions ouvertes ou non, date du jour — plutôt que de se fier à ce qui
était vrai quand la demande est arrivée.
"""
import datetime
import enum
from dataclasses import dataclass

# Au-delà, ce n'est plus un nom : c'est un champ qu'on essaie de faire déborder.
LONGUEUR_MAXIMALE_DU_NOM = 140


class Statut(enum.Enum):
    """Où en est une demande. Seule `RECUE` peut encore devenir un compte."""

    RECUE = "recue"
    CONFIRMEE = "confirmee"
    REFUSEE = "refusee"
    EXPIREE = "expiree"


class DemandeInvalide(ValueError):
    """La demande ne peut pas être enregistrée, ou ne peut plus être confirmée."""


@dataclass(frozen=True)
class Demande:
    """Une demande telle qu'elle est conservée. Le courriel y est déjà normalisé."""

    parcours: str
    nom: str
    courriel: str
    telephone: str
    statut: Statut
    recue_le: datetime.date


def adresse_normalisee(brut: str) -> str:
    """L'adresse sous la seule forme qui serve à comparer : sans espaces de bord, sans casse.

    `casefold` plutôt que `lower` : il replie aussi les casses que `lower` laisse passer, et deux
    adresses qui ne diffèrent que par là sont la même boîte.
    """
    propre = (brut or "").strip().casefold() if isinstance(brut, str) else ""
    if not propre:
        raise DemandeInvalide("Une adresse électronique est nécessaire.")
    if "@" not in propre or propre.startswith("@") or propre.endswith("@"):
        raise DemandeInvalide("Cette adresse électronique n'est pas utilisable.")
    return propre


def nom_valide(brut: str) -> str:
    """Le nom, débarrassé de ses espaces de bord, et borné."""
    propre = (brut or "").strip() if isinstance(brut, str) else ""
    if not propre:
        raise DemandeInvalide("Un nom est nécessaire.")
    if len(propre) > LONGUEUR_MAXIMALE_DU_NOM:
        raise DemandeInvalide("Ce nom est trop long.")
    return propre


def recevable(demande: Demande, inscriptions_ouvertes: bool, aujourd_hui: datetime.date,
              jours_de_validite: int) -> None:
    """Dit si la demande peut encore devenir un compte. Ne rend rien ; lève, avec le motif.

    L'ordre des trois refus n'est pas indifférent. Le statut passe en premier parce qu'une demande
    déjà confirmée n'est pas un cas limite mais un lien rejoué, et le dire ainsi évite de laisser
    croire que le délai ou la suspension y sont pour quelque chose.
    """
    if demande.statut is not Statut.RECUE:
        raise DemandeInvalide("Cette demande a déjà été traitée.")
    # Le jour anniversaire est encore bon : un lien reçu il y a exactement trente jours s'ouvre.
    if (aujourd_hui - demande.recue_le).days > jours_de_validite:
        raise DemandeInvalide("Cette demande a expiré.")
    if not inscriptions_ouvertes:
        raise DemandeInvalide("Les inscriptions ne sont pas ouvertes pour ce parcours.")
