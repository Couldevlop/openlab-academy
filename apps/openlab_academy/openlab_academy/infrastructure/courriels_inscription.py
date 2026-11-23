"""Les deux courriels de l'inscription : celui qui demande confirmation, celui qui accueille.

**Aucun secret n'y passe.** Ni mot de passe, ni secret de second facteur. Un courriel traverse des
serveurs qu'on ne possède pas et reste des années dans une boîte ; le seul secret qu'il porte est
un lien à usage unique et daté, qui s'invalide dès qu'il a servi.

**L'envoi passe par la file** (`delayed=True`), jamais en ligne. Une route publique qui attend un
serveur SMTP est une route dont le temps de réponse dit si l'adresse existe — et qui tombe quand le
serveur tombe. Déposer dans la file rend la réponse constante, ce que la route promet par ailleurs.

**Chaque valeur est échappée avant le rendu.** Le rendu Jinja de Frappe n'échappe rien : un titre
de parcours est une valeur, pas du balisage. C'est la même précaution que `canaux.CanalEmail`.

**Le lien est vérifié**, et seul `http(s)` passe : un `javascript:` glissé dans un courriel est un
piège à clic, et un lien relatif n'arrive nulle part depuis une boîte aux lettres.
"""
import html

import frappe
from frappe import _
from urllib3.exceptions import LocationParseError
from urllib3.util import parse_url

from openlab_academy.infrastructure.canaux import LOGO_EMAIL

GABARIT_CONFIRMATION = "inscription_confirmation"  # templates/emails/…html et .txt
GABARIT_BIENVENUE = "inscription_bienvenue"
SUJET_CONFIRMATION = "Confirmez votre inscription à {0}"
SUJET_BIENVENUE = "Bienvenue à OpenLab Academy : {0}"


def _lien_valide(lien: str) -> str:
    try:
        analyse = parse_url((lien or "").strip())
    except LocationParseError:
        analyse = None
    if analyse is None or analyse.scheme not in ("http", "https") or not analyse.host:
        frappe.throw(_("Le lien du courriel n'est pas une adresse web."), frappe.ValidationError)
    return (lien or "").strip()


def _envoyer(adresse: str, sujet: str, gabarit: str, valeurs: dict,
             drapeaux: dict | None = None) -> None:
    """Les valeurs sont échappées ; les drapeaux ne le sont pas, parce qu'ils ne s'affichent pas.

    Un booléen échappé deviendrait la chaîne « False », que Jinja tient pour vraie : la branche
    « compte existant » s'afficherait alors toujours.
    """
    echappees = {cle: html.escape(str(valeur), quote=True) for cle, valeur in valeurs.items()}
    frappe.sendmail(recipients=[adresse], subject=sujet, template=gabarit,
                    args={**echappees, **(drapeaux or {}), "texte_lien": valeurs["lien"],
                          "texte_titre": valeurs["parcours_titre"]},
                    inline_images=[{"filename": LOGO_EMAIL.name,
                                    "filecontent": LOGO_EMAIL.read_bytes()}],
                    delayed=True)


def envoyer_confirmation(adresse: str, parcours_titre: str, lien: str) -> None:
    """Demande à la personne de confirmer qu'elle possède bien cette boîte.

    C'est le seul garde-fou qui empêche d'inscrire quelqu'un d'autre : tant que ce lien n'est pas
    suivi, aucun compte n'existe.
    """
    propre = _lien_valide(lien)
    _envoyer(adresse, SUJET_CONFIRMATION.format(parcours_titre), GABARIT_CONFIRMATION,
             {"parcours_titre": parcours_titre, "lien": propre})


def envoyer_bienvenue(adresse: str, parcours_titre: str, lien: str,
                      compte_existant: bool) -> None:
    """Annonce que l'inscription est faite, et dit comment entrer.

    Deux branches, et la seconde compte : un compte qui existait déjà ne reçoit **pas** de lien de
    création, mais une invitation à se connecter. Sans cela, demander une inscription au nom de
    quelqu'un lui enverrait de quoi reprendre son propre compte.
    """
    propre = _lien_valide(lien)
    _envoyer(adresse, SUJET_BIENVENUE.format(parcours_titre), GABARIT_BIENVENUE,
             {"parcours_titre": parcours_titre, "lien": propre},
             {"compte_existant": bool(compte_existant)})
