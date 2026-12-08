"""Les vidéos d'un parcours : quel nom chacune doit porter, et où en est chaque séance.

La règle de nommage de `docs/produire-une-video.md` décide de toute la chaîne. Elle vit déjà deux
fois dans le code — `valider_video` la fait respecter à un fichier de parcours, `videos_frappe` la
traduit en adresse servie — et il manquait le sens inverse : **à partir d'une séance, le nom que sa
vidéo doit porter**. Sans lui, poser une vidéo depuis l'espace d'administration revient à demander
à l'opérateur de retaper un chemin à la main, donc à ouvrir la porte à la faute de frappe que le
contrôle de publication refusera trois écrans plus loin.

Le nom n'est donc jamais pris du client. L'opérateur choisit une séance ; le serveur en déduit le
chemin, et c'est celui-là, et aucun autre, qu'il écrit. Le fichier de parcours et l'écran disent
alors la même adresse, et une republication ne défait pas un dépôt.

Rien ici ne connaît ni le serveur ni la base : ce module décide des noms et des états, et on
l'éprouve sans site.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

SEANCE_INTRO = ""  # l'introduction du parcours n'appartient à aucune séance
SEANCE_JALON = "jalon"
NOM_INTRO = "intro.mp4"
NOM_JALON = "jalon-intro.mp4"

# Deux chiffres, comme la clé `num` d'un module. « 3 » n'est pas « 03 », et le fichier déposé sous
# un nom à un chiffre ne serait jamais retrouvé par le fichier de parcours.
_NUM = re.compile(r"[0-9]{2}")
# Le dossier d'un parcours : son numéro, puis son nom en minuscules. C'est le nom du fichier YAML.
_DOSSIER = re.compile(r"[0-9]{2}-[a-z0-9-]+")

# Au-delà, le dépôt par le navigateur n'est plus le bon outil : `client_max_body_size` du serveur
# web est à 50 Mo, et une vidéo plus lourde se dépose par le disque, comme avant.
TAILLE_MAX_O = 50 * 1024 * 1024
# Un MP4 commence par la taille de sa première boîte, puis « ftyp ». On lit les octets, pas
# l'extension : le nom d'un fichier n'est pas une preuve de son contenu (OWASP A03).
_ENTETE_MP4 = b"ftyp"


class VideoRefusee(ValueError):
    """Le dépôt demandé ne respecte pas la règle de nommage, ou le fichier n'est pas une vidéo."""


def nom_de_video(seance: str) -> str:
    """Le nom du fichier d'une séance, du jalon, ou de l'introduction du parcours."""
    if seance == SEANCE_INTRO:
        return NOM_INTRO
    if seance == SEANCE_JALON:
        return NOM_JALON
    if _NUM.fullmatch(seance):
        return f"s{seance}-intro.mp4"
    raise VideoRefusee(f"séance inconnue : {seance!r} (attendu « 03 », « jalon », ou vide)")


def chemin_de_video(dossier: str, seance: str) -> str:
    """Le chemin que le fichier de parcours écrit, et que le serveur sert.

    Le dossier est contraint autant que le nom : c'est lui qui désigne un endroit du disque, et une
    valeur libre y ferait remonter l'arborescence.
    """
    if not _DOSSIER.fullmatch(dossier or ""):
        raise VideoRefusee(f"dossier de parcours invalide : {dossier!r}")
    return f"{dossier}/{nom_de_video(seance)}"


def refuser_si_ce_n_est_pas_une_video(contenu: bytes) -> None:
    """Un MP4, et rien d'autre, jugé sur les octets.

    Le dossier des vidéos est servi publiquement : ce qu'on y dépose est lisible par n'importe qui,
    sans session. Accepter sur l'extension reviendrait à y laisser poser du HTML, qui s'exécuterait
    sur notre domaine.
    """
    if len(contenu) > TAILLE_MAX_O:
        raise VideoRefusee(
            f"fichier trop lourd : {len(contenu) // (1024 * 1024)} Mo pour un maximum de "
            f"{TAILLE_MAX_O // (1024 * 1024)} Mo. Déposez-le par le disque.")
    if _ENTETE_MP4 not in contenu[:16]:
        raise VideoRefusee("ce fichier n'est pas un MP4 : son en-tête ne porte pas « ftyp ».")


@dataclass(frozen=True)
class EtatVideo:
    """Une séance, et où en est sa vidéo. C'est une ligne de l'écran d'administration."""

    seance: str  # « 03 », « jalon », ou vide pour l'introduction du parcours
    titre: str  # le titre tel qu'il s'affiche, pour que l'opérateur reconnaisse la séance
    chemin: str  # le chemin attendu, celui que le serveur écrira
    deposee: bool  # le fichier est sur le serveur
    adresse: str  # ce que la leçon porte aujourd'hui, vide si elle ne porte rien

    @property
    def etat(self) -> str:
        """Trois états, et un seul demande une action.

        « posée » : le fichier est là et la leçon le joue. « déposée » : le fichier est là mais la
        leçon ne le joue pas, ce qui arrive après une republication qui a repris la main.
        « manquante » : il n'y a rien, et c'est la seule ligne sur laquelle on a quelque chose à
        faire.
        """
        if self.deposee and self.adresse:
            return "posee"
        if self.deposee:
            return "deposee"
        return "manquante"
