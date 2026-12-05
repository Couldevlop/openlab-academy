"""Cas d'usage : autoriser, ou refuser, le clic qui déclare une séance achevée.

Le LMS enchaîne déjà les leçons : son réglage `enforce_lesson_completion` ferme la suivante tant que
la précédente n'est pas « Complete », et il le tient côté serveur, y compris quand l'adresse est
tapée à la main. Il ne sait pas **exiger** : il écrit « Complete » au clic, quel que soit le travail.

C'est donc le clic qu'on intercepte, et non le verrou qu'on réécrit. Si le travail n'est pas fait, la
progression ne s'écrit pas ; le verrou natif, qui ne lit que cette progression, garde la suite fermée
de lui-même. Un verrou de plus, posé à côté du sien, aurait eu deux vérités à tenir d'accord.

Aucun appel à Frappe ici : le dépôt est un port.
"""
from collections.abc import Container, Sequence
from typing import Protocol

from openlab_academy.domain.parcours import Evaluations
from openlab_academy.domain.progression import (AVIS, EtatSeance, manques, manques_de_travail,
                                                verifier_seance_suivante, verifier_travail)


def seance_suivante(ordre: Sequence[tuple[str, str]], demandee: str) -> str | None:
    """L'adresse de la séance qui suit `demandee`, ou None s'il n'y en a pas.

    `ordre` donne les séances du parcours dans l'ordre où l'apprenant les suit, chacune sous la
    forme (adresse, nom) — l'adresse telle que le LMS la met dans l'URL, « 2-1 » pour la première
    leçon du deuxième chapitre.

    Rendue par le serveur, jamais devinée dans la page : le navigateur ne connaît ni l'ordre des
    chapitres, ni les leçons qu'on lui cache. Lui faire calculer l'adresse suivante, ce serait le
    laisser décider de ce qui vient après.
    """
    noms = [nom for _, nom in ordre]
    try:
        rang = noms.index(demandee)
    except ValueError:
        return None
    return ordre[rang + 1][0] if rang + 1 < len(ordre) else None


def seance_a_noter(ordre: Sequence[str], achevees: Container[str], demandee: str) -> str | None:
    """La séance dont l'avis conditionne l'ouverture de `demandee`, ou None s'il n'y en a pas.

    C'est celle qui précède immédiatement, et seulement si elle est achevée. Deux abstentions, et
    chacune a sa raison :

    - la toute première séance n'a personne avant elle, et on ne note pas une leçon qu'on n'a pas vue ;
    - une précédente inachevée est déjà tenue fermée par le verrou natif. Refuser une seconde fois,
      pour un autre motif, donnerait à l'apprenant deux messages qui se contredisent.

    Fonction pure : l'ordre et la liste des séances achevées viennent du LMS, qui en est la seule
    source, mais la décision se raisonne et s'éprouve sans lui.
    """
    try:
        rang = list(ordre).index(demandee)
    except ValueError:
        return None
    if rang == 0:
        return None
    precedente = ordre[rang - 1]
    return precedente if precedente in achevees else None


class DepotProgression(Protocol):
    def evaluations_de(self, lecon: str) -> Evaluations:
        """Ce que la séance publiée déclare évaluer, lu sur la leçon en base.

        En base, et pas dans le YAML : une séance retouchée dans la console ne porte plus ce que le
        fichier annonce, et c'est ce que l'apprenant a sous les yeux qui fait foi.
        """

    def meilleur_score(self, apprenant: str, lecon: str) -> int | None:
        """Meilleur pourcentage obtenu au quiz de la séance ; None si jamais tenté."""

    def livrable_depose(self, apprenant: str, lecon: str) -> bool:
        """Un rendu existe. Sa note n'est pas regardée : elle vient d'un correcteur humain."""

    def avis_depose(self, apprenant: str, lecon: str) -> bool:
        """L'apprenant a noté cette séance."""


class AutoriserAchevement:
    def __init__(self, depot: DepotProgression, score_min: int):
        self._depot = depot
        self._score_min = score_min

    def _etat(self, apprenant: str, lecon: str) -> EtatSeance:
        score = self._depot.meilleur_score(apprenant, lecon)
        return EtatSeance(
            evaluations=self._depot.evaluations_de(lecon),
            quiz_reussi=score is not None and score >= self._score_min,
            livrable_depose=self._depot.livrable_depose(apprenant, lecon),
            # Le clic *est* la lecture : une séance qui n'évalue rien se valide en étant lue, et c'est
            # précisément ce que l'apprenant vient de déclarer en cliquant.
            lue=True,
            avis_depose=self._depot.avis_depose(apprenant, lecon),
        )

    def executer(self, apprenant: str, lecon: str) -> None:
        """Laisse terminer la séance, ou refuse en nommant le travail qui manque.

        L'avis n'est pas regardé ici : il ne ferme pas la séance, il ferme la suivante."""
        verifier_travail(self._etat(apprenant, lecon))

    def exiger_avis(self, apprenant: str, lecon: str) -> None:
        """Porte de la séance **suivante** : refuse tant que celle-ci n'est pas notée."""
        verifier_seance_suivante(self._etat(apprenant, lecon))

    def avis_manquant(self, apprenant: str, lecon: str) -> bool:
        return not self._depot.avis_depose(apprenant, lecon)

    def travail_manquant(self, apprenant: str, lecon: str) -> tuple[str, ...]:
        """Ce qu'il reste à faire pour terminer, sans l'avis : ce que le refus de « terminé » nomme."""
        return manques_de_travail(self._etat(apprenant, lecon))

    def manques(self, apprenant: str, lecon: str) -> tuple[str, ...]:
        """Tout ce qui reste, avis compris, pour le bouton et le popup."""
        return manques(self._etat(apprenant, lecon))
