"""Ce qu'une formation met réellement entre les mains de l'apprenant.

La page « Comment se déroule la formation » s'écrit d'après un inventaire compté sur le site, jamais d'après
une liste tenue à la main : un support absent n'est pas annoncé, et le jour où une vidéo ou un direct
s'ajoute, la page le dit sans qu'on y touche.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Inventaire:
    seances: int
    figures: int = 0
    videos: int = 0
    archives: int = 0
    quiz: int = 0
    score_min: int = 0
    tentatives: int = 0
    travaux: int = 0
    projets: int = 0
    directs: int = 0
    sequentiel: bool = False
    gratuit: bool = False
    en_promotion: bool = False


@dataclass(frozen=True)
class Support:
    titre: str
    texte: str


def _nombre(n: int, singulier: str, pluriel: str) -> str:
    return f"{n} {singulier if n == 1 else pluriel}"


def _seances(inv: Inventaire) -> str:
    texte = (f"{_nombre(inv.seances, 'séance écrite', 'séances écrites')}, à lire en ligne et à relire autant "
             "de fois que nécessaire.")
    if inv.figures:
        texte += f" {_nombre(inv.figures, 'illustration accompagne', 'illustrations accompagnent')} les explications."
    return texte


def _quiz(inv: Inventaire) -> str:
    texte = f"{_nombre(inv.quiz, 'quiz vérifie', 'quiz vérifient')} que l'essentiel est compris."
    if inv.score_min:
        texte += f" Il faut {inv.score_min} % de bonnes réponses pour réussir."
    if inv.tentatives:
        texte += f" Vous disposez de {_nombre(inv.tentatives, 'tentative', 'tentatives')} par quiz."
    return texte + " Relisez la séance avant de recommencer."


def supports(inv: Inventaire) -> tuple[Support, ...]:
    """Les supports présents, dans l'ordre où l'apprenant les rencontre."""
    candidats = (
        (inv.directs, "Séances en direct",
         f"{_nombre(inv.directs, 'séance en direct est programmée', 'séances en direct sont programmées')} avec "
         "votre promotion. Lisez la séance écrite avant, et venez avec vos questions."),
        (inv.seances, "Séances", _seances(inv)),
        (inv.videos, "Vidéos",
         f"{_nombre(inv.videos, 'vidéo présente', 'vidéos présentent')} la formation ou une séance. À regarder "
         "avant de lire, pour avoir le fil."),
        (inv.archives, "Fichiers à télécharger",
         f"{_nombre(inv.archives, 'séance fournit', 'séances fournissent')} un dossier de départ, pour pratiquer "
         "sur votre ordinateur sans partir de zéro."),
        (inv.quiz, "Quiz", _quiz(inv)),
        (inv.travaux, "Travaux à rendre",
         f"{_nombre(inv.travaux, 'travail est à rendre', 'travaux sont à rendre')} : des mises en situation et "
         "des réalisations. Chacun est corrigé sur une grille."),
        (inv.projets, "Projets",
         f"{_nombre(inv.projets, 'projet réunit', 'projets réunissent')} ce que vous avez appris. L'énoncé dit ce "
         "qu'il faut livrer et comment c'est évalué."),
    )
    return tuple(Support(titre, texte) for nombre, titre, texte in candidats if nombre)


def conseils(inv: Inventaire) -> tuple[str, ...]:
    """La marche à suivre, selon les règles réellement appliquées à cette formation."""
    lignes = ["Lisez la séance en entier, puis faites le travail guidé avant d'ouvrir le quiz."]
    if inv.sequentiel:
        lignes.append("Les séances s'ouvrent dans l'ordre : terminez une séance et donnez votre avis pour ouvrir "
                      "la suivante.")
    if inv.en_promotion:
        lignes.append("Cette formation se suit avec une promotion : elle est accessible entre les dates de début "
                      "et de fin de la session.")
    if inv.travaux or inv.projets:
        lignes.append("Rendez vos travaux au fur et à mesure : la correction d'une séance aide à réussir la "
                      "suivante.")
    if not inv.gratuit:
        lignes.append("Le certificat atteste de projets livrés et corrigés : gardez chaque version de votre "
                      "travail.")
    return tuple(lignes)
