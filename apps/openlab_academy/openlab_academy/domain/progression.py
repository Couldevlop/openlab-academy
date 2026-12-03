"""Domaine : ce qui débloque la leçon suivante, et ce qui débloque le sous-parcours suivant.

Deux verrous, qui ne portent pas sur la même chose.

**De leçon à leçon**, tout ce que la séance porte doit être fait : le quiz réussi au score exigé, le
livrable **déposé**. La note n'est pas demandée. Elle vient d'un correcteur humain, parfois des jours
plus tard ; faire attendre l'apprenant devant la leçon suivante punirait son rythme, pas son travail.

**D'un sous-parcours au suivant**, les notes comptent enfin : toutes celles des livrables doivent être
publiées. Une mauvaise note ne ferme rien non plus — elle déclenche un conseil de reprise. C'est le
seul palier où l'apprenant attend, et il attend une fois, pas à chaque séance.

Règles pures : aucune base, aucun Frappe. Ce sont elles qui décident de ce qu'un apprenant peut faire,
et elles doivent pouvoir être mises en défaut sans conteneur.
"""
from dataclasses import dataclass

from openlab_academy.domain.parcours import Evaluations

QUIZ = "quiz"
LIVRABLE = "livrable"
LECTURE = "lecture"
AVIS = "avis"

ETOILES_MIN = 1
ETOILES_MAX = 5


class SeanceVerrouillee(Exception):
    """La séance suivante n'est pas ouverte : la précédente n'est pas achevée."""


class SousParcoursVerrouille(Exception):
    """Le sous-parcours suivant n'est pas ouvert : des notes manquent encore."""


class AvisInvalide(Exception):
    """La note en étoiles n'est pas une note : hors bornes, vide, ou pas un entier."""


@dataclass(frozen=True)
class EtatSeance:
    """Ce qu'une séance déclare évaluer, et où en est l'apprenant.

    `lue` ne sert qu'aux séances qui n'évaluent rien : une révision ou un atelier n'a ni quiz ni
    livrable, et sans porte de sortie elle bloquerait tout le monde pour toujours.
    """

    evaluations: Evaluations
    quiz_reussi: bool = False
    livrable_depose: bool = False
    lue: bool = False
    avis_depose: bool = False


def manques(etat: EtatSeance) -> tuple[str, ...]:
    """Les pièces qui manquent, dans l'ordre où l'apprenant les rencontre."""
    attendus = []
    if etat.evaluations is Evaluations.AUCUNE:
        if not etat.lue:
            attendus.append(LECTURE)
    else:
        if etat.evaluations.veut_quiz and not etat.quiz_reussi:
            attendus.append(QUIZ)
        if etat.evaluations.veut_livrable and not etat.livrable_depose:
            attendus.append(LIVRABLE)
    # L'avis vient toujours en dernier : on note la leçon qu'on vient de faire. Le demander avant que
    # le travail soit fini reviendrait à recueillir une humeur, pas un avis.
    if not etat.avis_depose:
        attendus.append(AVIS)
    return tuple(attendus)


def seance_acquise(etat: EtatSeance) -> bool:
    """Tout est fait, avis compris : le serveur peut servir la leçon suivante."""
    return not manques(etat)


def travail_acheve(etat: EtatSeance) -> bool:
    """Tout est fait **sauf** l'avis : le bouton « leçon suivante » s'allume.

    Le bouton et le verrou ne répondent pas à la même question, et les confondre bloque tout :
    l'apprenant ne peut donner son avis qu'en cliquant le bouton, donc un bouton gris tant que
    l'avis manque est un bouton gris pour toujours. Le bouton ouvre le popup ; c'est le popup qui
    recueille l'avis ; et c'est seulement après que le serveur laisse passer.
    """
    return set(manques(etat)) <= {AVIS}


_LIBELLES = {QUIZ: "le quiz, réussi en entier",
             LIVRABLE: "le livrable, déposé",
             LECTURE: "la leçon, ouverte et marquée lue",
             AVIS: "votre avis sur cette leçon, en étoiles"}


def valider_etoiles(valeur) -> int:
    """La note vient du navigateur : elle est vérifiée ici, jamais prise telle quelle.

    Zéro est refusé exprès. Ce n'est pas une note basse, c'est un popup fermé sans répondre — et
    l'enregistrer laisserait passer l'apprenant sans qu'il ait donné son avis, ce qui vide la règle.
    """
    try:
        note = int(str(valeur).strip())
    except (TypeError, ValueError):
        raise AvisInvalide(f"Note en étoiles illisible : {valeur!r}.") from None
    if not ETOILES_MIN <= note <= ETOILES_MAX:
        raise AvisInvalide(f"Note en étoiles hors bornes : {note} (attendu {ETOILES_MIN} à {ETOILES_MAX}).")
    return note


def manques_de_travail(etat: EtatSeance) -> tuple[str, ...]:
    """Ce qui manque pour **terminer** la séance : son travail, sans l'avis.

    L'avis ne ferme pas la séance. L'apprenant la termine et l'envoie comme n'importe quelle autre ;
    c'est au moment de passer à la suivante qu'on lui demande sa note. Les deux portes sont donc
    distinctes, et ce sont deux listes.
    """
    return tuple(m for m in manques(etat) if m != AVIS)


def verifier_travail(etat: EtatSeance) -> None:
    """Laisse terminer la séance, ou dit ce qu'il reste à faire. L'avis n'entre pas en ligne de compte."""
    restant = manques_de_travail(etat)
    if not restant:
        return
    raise SeanceVerrouillee(
        "Séance incomplète. Il reste à faire : "
        + ", ".join(_LIBELLES[m] for m in restant) + ".")


def verifier_seance_suivante(etat: EtatSeance) -> None:
    """Laisse passer, ou dit **ce qui manque**.

    Un refus muet envoie l'apprenant chercher ce qu'il a oublié ; il nomme donc chaque pièce.
    """
    restant = manques(etat)
    if not restant:
        return
    raise SeanceVerrouillee(
        "Leçon suivante verrouillée. Il reste à terminer : "
        + ", ".join(_LIBELLES[m] for m in restant) + ".")


def verifier_sous_parcours_suivant(seances_acquises: bool, livrables_declares: int,
                                   notes_publiees: int) -> None:
    """Le palier : toutes les séances acquises, **puis** toutes les notes publiées.

    Les séances d'abord, et ce n'est pas une précaution de style : un sous-parcours qui ne déclare
    aucun livrable n'a aucune note à attendre, et sans cette condition il ouvrirait le suivant sans
    qu'un seul geste ait été fait.

    On compte les livrables **déclarés** par les séances, pas ceux qui ont été déposés : compter les
    dépôts ferait du fait de ne rien rendre un raccourci vers la suite.

    Sur les notes on compte, on ne juge pas : une note basse laisse passer. Ce qui est attendu ici,
    c'est que la correction ait eu lieu, parce que le bilan de reprise s'appuie dessus.
    """
    if not seances_acquises:
        raise SousParcoursVerrouille(
            "Sous-parcours suivant verrouillé : toutes les séances de celui-ci ne sont pas achevées.")
    manquantes = max(0, livrables_declares - notes_publiees)
    if not manquantes:
        return
    raise SousParcoursVerrouille(
        f"Sous-parcours suivant verrouillé : {manquantes} note{'s' if manquantes > 1 else ''} "
        f"de livrable {'restent' if manquantes > 1 else 'reste'} à publier.")
