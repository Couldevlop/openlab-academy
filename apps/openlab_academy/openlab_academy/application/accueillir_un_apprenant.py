"""Cas d'usage : accueillir un apprenant qui vient de confirmer sa demande.

C'est le **seul** endroit de la plateforme où une confirmation par courriel fait naître un compte.
La route publique de demande, elle, n'en crée aucun : elle enregistre une demande inerte. Cette
asymétrie est la protection principale du lot — qui ne possède pas la boîte ne franchit rien.

**L'ordre du corps est la règle**, et il se lit ainsi :

1. **consommer le jeton** — la lecture et la prise ne font qu'une opération,
2. **valider**, pour que la prise survive à ce qui suit,
3. revérifier que le parcours est encore au catalogue,
4. revérifier la recevabilité de la demande,
5. créer le compte, ou rattacher celui qui existe,
6. inscrire au parcours.

Le jeton est consommé **avant** toute création, et non après. Si la création échoue ensuite, le
lien est mort quand même : un jeton qui survivrait à un échec serait un lien rejouable, et le
deuxième essai ferait naître un second compte. Mieux vaut une personne qui redemande son
inscription qu'un lien de création de compte qui traîne, valide, dans une boîte aux lettres.

Et la prise est **une seule opération**, pas une lecture suivie d'une écriture : deux clics
simultanés passeraient tous les deux dans la fenêtre qui les sépare, et deux comptes naîtraient.
C'est le port `Demandes.consommer` qui porte cette garantie, et c'est pourquoi ce cas d'usage ne
dispose d'aucun moyen de lire une demande sans la prendre.

**Et la prise est validée aussitôt**, par le port `valider`. Sans cela, elle ne survivrait pas :
l'appelant annule sa transaction quand le cas d'usage refuse, et le jeton consommé reviendrait à la
vie avec elle. Un lien refusé serait alors rejouable autant de fois qu'on veut — jusqu'à ce que la
fenêtre se réouvre ou que le parcours revienne au catalogue. Le refus lui-même est validé de la
même façon.

**Trente jours séparent la demande du clic**, et la recevabilité se revérifie donc au clic : le
parcours a pu quitter le catalogue, la fenêtre d'inscription a pu se refermer. Vérifier à la
réception seulement laisserait un vieux lien rouvrir une porte fermée depuis.

**L'inscription ne passe pas par un raccourci.** Le port `Inscripteur` reçoit le parcours et rend
la destination, et l'adaptateur le remplit avec le cas d'usage d'inscription déjà en place : un
parcours payant ouvre sa cohorte et son dossier de paiement, un parcours gratuit s'ouvre seul.
Inscrire directement au parcours aurait donné un accès payant sans dossier — un contournement de
paiement par la porte de l'inscription publique.

Aucun `import frappe` : les cinq ports sont décrits par des `Protocol`, et l'infrastructure les
remplit.
"""
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from openlab_academy.domain.demande_inscription import (Demande, DemandeInvalide,
                                                        adresse_normalisee, recevable)

JOURS_DE_VALIDITE = 30


class AccueilImpossible(Exception):
    """La confirmation n'aboutit pas. Le message est destiné à la personne, et reste avare.

    Il ne dit jamais *pourquoi* un jeton ne vaut rien — expiré, déjà servi, inconnu : un message qui
    distingue ces cas transforme la route de confirmation en oracle, où l'on apprend quelles
    demandes existent.
    """


class Demandes(Protocol):
    def consommer(self, empreinte: str) -> tuple[str, Demande] | None:
        """Prend le jeton et rend la demande, à un seul appelant. Rien si le jeton ne vaut plus."""

    def refuser(self, nom: str, motif: str) -> None:
        """Note le refus et son motif sur une demande déjà prise."""


class Comptes(Protocol):
    """L'atelier de comptes. `creer` ne réinitialise jamais un compte qui existe."""

    def creer(self, adresse: str, nom: str, prenom: str = "",
              mot_de_passe: str = "") -> tuple[str, bool]:
        """Rend `(identifiant du compte, créé ou non)`."""


class Inscripteur(Protocol):
    def inscrire(self, apprenant: str, cours: str) -> str:
        """Inscrit, et rend où aller ensuite. Un parcours payant y ouvre son dossier."""


class Catalogue(Protocol):
    def existe(self, cours: str) -> bool: ...

    def inscriptions_ouvertes(self, cours: str) -> bool:
        """Vrai si ce parcours prend encore des inscriptions aujourd'hui."""


@dataclass(frozen=True)
class Accueil:
    """Ce que la confirmation a produit. Aucun secret : ni mot de passe, ni jeton."""

    apprenant: str
    parcours: str
    compte_cree: bool
    destination: str = ""


class AccueillirUnApprenant:
    def __init__(self, demandes: Demandes, comptes: Comptes, inscripteur: Inscripteur,
                 catalogue: Catalogue, empreinte: Callable[[str], str],
                 aujourd_hui: Callable[[], date], valider: Callable[[], None],
                 jours_de_validite: int = JOURS_DE_VALIDITE):
        self._demandes = demandes
        self._comptes = comptes
        self._inscripteur = inscripteur
        self._catalogue = catalogue
        self._empreinte = empreinte
        self._aujourd_hui = aujourd_hui
        self._valider = valider
        self._jours = jours_de_validite

    def confirmer(self, jeton: str) -> Accueil:
        """Fait naître ou rattache le compte, et inscrit au parcours. Lève `AccueilImpossible`."""
        trouve = self._demandes.consommer(self._empreinte(jeton)) if jeton else None
        if trouve is None:
            raise AccueilImpossible("Ce lien de confirmation n'est plus valable.")
        # Le jeton est pris, et validé sur-le-champ : tout ce qui suit peut échouer, et l'appelant
        # annulera sa transaction en refusant. Sans cette validation, le jeton consommé revivrait
        # avec elle, et le lien redeviendrait rejouable.
        nom, demande = trouve
        self._valider()

        if not self._catalogue.existe(demande.parcours):
            self._refuser(nom, "parcours retire du catalogue")
        try:
            recevable(demande, self._catalogue.inscriptions_ouvertes(demande.parcours),
                      self._aujourd_hui(), self._jours)
        except DemandeInvalide as motif:
            self._refuser(nom, str(motif))

        adresse = adresse_normalisee(demande.courriel)
        try:
            apprenant, cree = self._comptes.creer(adresse, demande.nom)
        except Exception as echec:
            # Le jeton est déjà consommé : la personne redemandera son inscription. Dire pourquoi
            # l'atelier est tombé ne l'aiderait pas, et exposerait l'intérieur du site.
            raise AccueilImpossible("Votre compte n'a pas pu être ouvert. Reprenez votre "
                                    "inscription depuis la fiche du parcours.") from echec
        try:
            destination = self._inscripteur.inscrire(apprenant, demande.parcours)
        except Exception as echec:
            raise AccueilImpossible("Votre inscription n'a pas pu être enregistrée. Reprenez-la "
                                    "depuis la fiche du parcours.") from echec
        return Accueil(apprenant=apprenant, parcours=demande.parcours, compte_cree=cree,
                       destination=destination)

    def _refuser(self, nom: str, motif: str) -> None:
        """Garde le motif sur la demande — l'intendance le lira — et n'en dit rien à la personne."""
        self._demandes.refuser(nom, motif)
        self._valider()
        raise AccueilImpossible("Ce lien de confirmation n'est plus valable.")
