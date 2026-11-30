"""Domaine : paiement par mobile money annoncé sur la page de l'apprenant.

Ce module ne fait *pas* encaisser. Il décrit ce qu'on montre à quelqu'un qui doit payer sans
passerelle en ligne : à qui envoyer l'argent, par quel opérateur, et sous quelle référence. La
preuve du paiement reste un échange humain, et l'accès ne s'ouvre que lorsqu'un agent enregistre
le règlement — une capture d'écran ne prouve rien.

La **référence** est la seule pièce qui compte vraiment. Elle voyage avec l'argent et avec le
message, et c'est par elle qu'on rapproche un versement d'un dossier. Jamais par le numéro de
l'expéditeur : on paie très souvent depuis le téléphone d'un proche.
"""
from dataclasses import dataclass
from urllib.parse import quote

from openlab_academy.domain.reference_paiement import formater

# Les opérateurs que la page sait afficher. Une valeur inconnue venue des réglages est écartée
# plutôt que rendue : son nom part dans une classe CSS et dans une alternative textuelle.
OPERATEURS: dict[str, str] = {"orange": "Orange Money", "mtn": "MTN MoMo", "wave": "Wave"}


@dataclass(frozen=True)
class PaiementMobile:
    """Ce que la page montre. `numero` est affiché tel quel ; `compose` sert aux liens."""
    numero: str
    operateurs: tuple[str, ...]
    whatsapp: bool

    @property
    def compose(self) -> str:
        return chiffres(self.numero)

    @property
    def propose(self) -> bool:
        """Sans numéro ni opérateur connu, le bloc n'a rien à dire et ne paraît pas."""
        return bool(self.compose and self.operateurs)


def chiffres(numero: str) -> str:
    """Le numéro réduit à ses chiffres : la forme qu'attendent `wa.me` et `tel:`.

    Tout le reste tombe — espaces, points, tirets, parenthèses et le « + » lui-même, que `wa.me`
    refuse. Ce filtrage est aussi ce qui empêche un numéro mal saisi dans les réglages de sortir du
    lien et d'y ajouter ce qu'il veut.
    """
    return "".join(c for c in (numero or "") if c.isdigit())


def operateurs(brut: str | None) -> tuple[str, ...]:
    """Les opérateurs des réglages, filtrés sur ceux qu'on sait afficher, sans doublon, dans
    l'ordre stable de `OPERATEURS` — pour que la page ne change pas d'aspect selon la saisie."""
    demandes = {m.strip().lower() for m in (brut or "").replace(";", ",").split(",") if m.strip()}
    return tuple(cle for cle in OPERATEURS if cle in demandes)


def montant_lisible(montant: int) -> str:
    return f"{int(montant):,}".replace(",", " ")


def message(dossier: str, titre: str, montant: int) -> str:
    """Le message que l'apprenant enverra, déjà écrit. Il porte la référence : c'est tout l'objet.

    Le texte reste à la première personne et n'affirme rien que l'apprenant ne sache : il annonce
    un versement, il ne le prouve pas.
    """
    return (f"Bonjour, je viens de régler {montant_lisible(montant)} FCFA "
            f"pour « {titre} ». Référence : {formater(dossier)}. "
            "Voici la capture de mon paiement.")


def lien_whatsapp(mobile: PaiementMobile, dossier: str, titre: str, montant: int) -> str:
    """Lien d'ouverture de WhatsApp sur une conversation avec le message déjà rédigé.

    Rien n'est envoyé : WhatsApp s'ouvre, le texte est posé, la personne relit et décide. Le texte
    est encodé en entier — le titre d'un parcours contient des espaces, des guillemets et des
    accents, et un « & » non encodé couperait le message en deux.
    """
    if not (mobile.whatsapp and mobile.compose):
        return ""
    return f"https://wa.me/{mobile.compose}?text={quote(message(dossier, titre, montant), safe='')}"


def vue(mobile: PaiementMobile, dossier: str, titre: str, montant: int) -> dict:
    """Ce que l'écran reçoit. Vide quand il n'y a rien à proposer, pour que la page n'ait aucune
    règle à connaître : elle affiche le bloc si `propose` est vrai.

    **Sans référence, rien n'est proposé**, même si le numéro et les opérateurs sont réglés. Un
    versement qu'on ne saura pas rattacher à son dossier est pire que pas de versement du tout :
    l'argent est parti, personne ne sait d'où, et l'apprenant croit avoir payé.
    """
    propose = mobile.propose and bool(formater(dossier))
    return {"propose": propose,
            "numero": mobile.numero if propose else "",
            "operateurs": [{"cle": c, "nom": OPERATEURS[c]} for c in mobile.operateurs] if propose else [],
            "reference": formater(dossier) if propose else "",
            "montant": int(montant) if propose else 0,
            "lien_whatsapp": lien_whatsapp(mobile, dossier, titre, montant) if propose else ""}
