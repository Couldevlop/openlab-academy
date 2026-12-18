"""Inscriptions : un parcours payant se suit par une cohorte, dont l'inscription ouvre le dossier de paiement.

L'inscription directe au parcours (autonomie du LMS) n'est permise que pour un parcours gratuit (MOOC), un membre de
l'équipe (rôle jamais bloqué), l'administrateur qui inscrit lui-même un apprenant, ou l'inscription que la cohorte crée
pour ses parcours. Une cohorte ne facture qu'un parcours : deux parcours payants dans une même cohorte sont refusés
(le second n'aurait pas de dossier)."""
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol

from openlab_academy.application.ports_paiement import ParcoursGratuits
from openlab_academy.domain.offre_groupee import OffreGroupee

HORS_COHORTE = "Inscrivez-vous à une cohorte de ce parcours."
PLUSIEURS_PAYANTS = ("Cette cohorte regroupe plusieurs parcours payants : inscription impossible, contactez "
                     "l'intendance.")


BLOC_SEULEMENT = ("Ce parcours fait partie d'une offre groupée : il ne se vend qu'avec elle, par une cohorte qui "
                  "en réunit tous les parcours.")


class InscriptionRefusee(Exception):
    pass


class Offres(Protocol):
    def de_parcours(self, cours: str) -> OffreGroupee | None:
        """L'offre groupée active qui contient ce parcours, s'il y en a une."""


class _AucuneOffre:
    def de_parcours(self, cours: str) -> None:
        return None


@dataclass(frozen=True)
class Facturation:
    cours: str | None  # le parcours qui porte le dossier ; None pour une cohorte sans parcours
    offre: OffreGroupee | None = None


@dataclass(frozen=True)
class InscriptionDirecte:
    cours: str
    membre_exempte: bool  # rôle jamais bloqué (équipe)
    par_administrateur: bool  # l'administrateur en session inscrit lui-même l'apprenant
    via_cohorte: bool  # créée par l'inscription à une cohorte qui porte ce parcours
    gratuite_accordee: bool = False  # parcours offert à cet apprenant : il s'inscrit seul, et ne paie pas


def verifier_inscription_directe(gratuits: ParcoursGratuits, demande: InscriptionDirecte) -> None:
    if (demande.membre_exempte or demande.par_administrateur or demande.via_cohorte
            or demande.gratuite_accordee):
        return
    if not gratuits.gratuit(demande.cours):
        raise InscriptionRefusee(HORS_COHORTE)


def facturation(gratuits: ParcoursGratuits, offres: Offres, cours: Sequence[str]) -> Facturation:
    """Ce que la cohorte facture : son seul parcours payant, ou l'offre groupée dont elle porte exactement les
    parcours payants (le dossier va alors au porteur de l'offre) ; sinon le premier parcours (gratuit : aucun
    dossier). Un parcours d'offre ne se vend jamais seul ni avec une partie de l'offre : refusé, plutôt que vendu
    à moitié ou sans dossier."""
    payants = [c for c in cours if not gratuits.gratuit(c)]
    offre = next((o for o in map(offres.de_parcours, payants) if o is not None), None)
    if offre is not None:
        if set(payants) != set(offre.parcours):
            raise InscriptionRefusee(BLOC_SEULEMENT)
        return Facturation(offre.porteur, offre)
    if len(payants) > 1:
        raise InscriptionRefusee(PLUSIEURS_PAYANTS)
    return Facturation(payants[0] if payants else (cours[0] if cours else None))


def parcours_facture(gratuits: ParcoursGratuits, cours: Sequence[str], offres: Offres | None = None) -> str | None:
    """Le parcours qui porte le dossier de la cohorte (voir `facturation`)."""
    return facturation(gratuits, offres or _AucuneOffre(), cours).cours
