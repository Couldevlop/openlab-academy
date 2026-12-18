"""Cas d'usage : ouvrir le dossier de paiement à l'inscription, choisir ou changer de mode, payer en ligne."""
import re
from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime, timedelta

from openlab_academy.application.ports_paiement import (
    DepotDossiers, Journal, NouveauDossier, PagesPaiement, ParcoursGratuits, Passerelle, ReferenceDejaEnregistree,
    Reglages, Tarifs)
from openlab_academy.domain.dossier_paiement import Dossier, en_souffrance, reste_du, statut
from openlab_academy.domain.echeancier import Echeance, Mode, Tarif, echeancier, inscription_permise, replanifier
from openlab_academy.domain.offre_groupee import OffreGroupee
from openlab_academy.domain.paiement_mobile import OPERATEURS

LIBELLE_FRAIS = "Frais d'inscription"
_CI = re.compile(r"\+225\d{10}")
_E164 = re.compile(r"\+\d{8,15}")


class InscriptionTardive(Exception):
    pass


class TarifAbsent(Exception):
    pass


class DossierAbsent(Exception):
    pass


class TelephoneInvalide(ValueError):
    pass


def valider_telephone(brut: str) -> str:
    """`+225` et exactement 10 chiffres, ou E.164 générique ; les espaces sont ignorés."""
    numero = re.sub(r"\s+", "", brut or "")
    modele = _CI if numero.startswith("+225") else _E164
    if not modele.fullmatch(numero):
        raise TelephoneInvalide("Numéro de téléphone invalide (format international, ex. +2250700000000).")
    return numero


class _AucunGratuit:
    def gratuit(self, cours: str) -> bool:
        return False


class OuvrirDossier:
    def __init__(self, depot: DepotDossiers, tarifs: Tarifs, reglages: Reglages, aujourd_hui: Callable[[], date],
                 gratuits: ParcoursGratuits | None = None):
        self._depot = depot
        self._tarifs = tarifs
        self._reglages = reglages
        self._aujourd_hui = aujourd_hui
        self._gratuits = gratuits or _AucunGratuit()

    def verifier(self, cours: str, debut: date, offre: OffreGroupee | None = None) -> Tarif | None:
        """Refuse l'inscription tardive (MOOC compris) ou sans tarif ; renvoie le tarif (validé) du parcours, None
        pour un parcours gratuit. Un parcours payant sans tarif reste refusé : garde-fou contre l'oubli du prix."""
        if not inscription_permise(debut, self._aujourd_hui(), self._reglages.charger().inscription_tardive_mois):
            raise InscriptionTardive("Les inscriptions à cette cohorte sont closes.")
        if offre is not None:  # le prix de l'offre, validé dans la console, remplace le tarif du parcours
            offre.valider()
            return offre.tarif()
        if self._gratuits.gratuit(cours):
            return None
        tarif = self._tarifs.charger(cours)
        if tarif is None:
            raise TarifAbsent("Ce parcours n'a pas encore de tarif : inscription impossible.")
        tarif.valider()
        return tarif

    def executer(self, apprenant: str, cours: str, cohorte: str, debut: date, fin: date,
                 offre: OffreGroupee | None = None) -> str | None:
        """Dossier en `une_fois` tant que l'apprenant n'a pas choisi : prix figés, échéancier complet (frais, puis le
        reste au prochain jour d'échéance), jamais les frais seuls (ils solderaient le parcours) ; renvoie son nom.
        Parcours gratuit : aucun dossier (None). Offre groupée : le prix entier dû le jour même, et les parcours
        couverts figés sur le dossier, que la console peut ensuite changer sans délier personne."""
        existant = self._depot.charger(apprenant, cours)
        if existant:
            if offre is not None and existant.offre != offre.nom:  # le réutiliser laisserait l'offre sans dossier
                raise DossierHorsOffre(HORS_OFFRE)
            return existant.nom
        tarif = self.verifier(cours, debut, offre)
        if tarif is None:
            return None
        aujourd_hui = self._aujourd_hui()
        if offre is not None:
            return self._depot.creer(NouveauDossier(apprenant, cours, cohorte, Mode.UNE_FOIS, tarif, aujourd_hui,
                                                    offre.echeances(aujourd_hui), offre.nom, offre.parcours))
        echeances = echeancier(Mode.UNE_FOIS, tarif, aujourd_hui, debut, fin, self._reglages.charger().jour_echeance)
        return self._depot.creer(NouveauDossier(apprenant, cours, cohorte, Mode.UNE_FOIS, tarif, aujourd_hui,
                                                echeances))


DISPENSE = "Ce dossier est dispensé de paiement : aucune opération possible."
CHANGEMENT_EN_RETARD = "Réglez d'abord l'échéance en retard, ou contactez l'intendance."
UN_SEUL_PAIEMENT = "Cette offre groupée se règle en un seul paiement."
HORS_OFFRE = ("Un dossier de paiement existe déjà pour ce parcours, hors de l'offre groupée : inscription "
              "impossible, contactez l'intendance.")


class DossierHorsOffre(ValueError):
    """L'apprenant a déjà, sur le porteur de l'offre, un dossier qui ne la vend pas."""


class ChoisirMode:
    """Même mode : téléphone seul, échéancier intact. Autre mode : refusé tant qu'une échéance passée reste impayée
    (le replanifier lèverait le blocage) ; sinon échéancier refait (replanifié si un paiement existe)."""

    def __init__(self, depot: DepotDossiers, journal: Journal, aujourd_hui: Callable[[], date], jour: int = 10):
        self._depot = depot
        self._journal = journal
        self._aujourd_hui = aujourd_hui
        self._jour = jour

    def executer(self, apprenant: str, cours: str, mode: str, telephone: str) -> tuple[Echeance, ...]:
        nouveau = Mode(mode)
        numero = valider_telephone(telephone)
        d = self._depot.charger(apprenant, cours)
        if d is None:
            raise DossierAbsent("Aucun dossier de paiement pour ce parcours.")
        if d.dossier.dispense:  # dispensé, ou parcours devenu gratuit : plus rien à régler
            raise OperationRefusee(DISPENSE)
        if d.offre and nouveau is not Mode.UNE_FOIS:  # le serveur tranche, pas l'écran qui cache les boutons
            raise OperationRefusee(UN_SEUL_PAIEMENT)
        if nouveau is d.mode:  # téléphone seul : l'échéancier, et donc tout retard, reste tel quel
            self._depot.fixer_telephone(d.nom, numero)
            return d.dossier.echeances
        if en_souffrance(d.dossier, self._aujourd_hui()):  # replanifier effacerait l'échéance passée impayée
            raise OperationRefusee(CHANGEMENT_EN_RETARD)
        if d.dossier.paye:
            echeances = replanifier(nouveau, d.tarif, d.dossier.paye, self._aujourd_hui(), d.debut, d.fin, self._jour)
        else:
            echeances = echeancier(nouveau, d.tarif, d.inscription, d.debut, d.fin, self._jour)
        self._depot.remplacer_echeances(d.nom, nouveau, echeances)
        self._depot.fixer_telephone(d.nom, numero)
        self._journal(d.nom, apprenant, "mode", {"mode": d.mode.value, "echeances": _resume(d.dossier.echeances)},
                      {"mode": nouveau.value, "echeances": _resume(echeances)})
        return echeances


def _resume(echeances) -> list[list]:
    return [[e.date_limite.isoformat(), e.montant, e.libelle] for e in echeances]


MOYEN_EN_LIGNE = "cinetpay"
RECONCILIATION_MAX = 5  # contrôles au plus par retour, même si des paiements abandonnés s'accumulent
ACTEUR_PASSERELLE = "CinetPay"


class PaiementIndisponible(Exception):
    """Paiement en ligne non configuré, injoignable ou réponse inexploitable ; message sans secret."""


class RienADu(Exception):
    pass


# Un double clic (ou un retour sur la page) ne crée pas une seconde transaction : la page CinetPay d'un paiement en
# attente du même dossier et du même montant, créé depuis moins de 15 minutes, est rendue telle que CinetPay l'a fournie
# (durée de vie réelle d'un lien CinetPay à mesurer en bac à sable). Un paiement constaté échoué oublie sa page.
REUTILISATION = timedelta(minutes=15)


def _multiple_de_5(montant: int) -> int:
    return -(-montant // 5) * 5


def montant_a_payer(dossier: Dossier) -> int:
    """Part due de la prochaine échéance (au moins les frais restants), au multiple de 5 supérieur ; 0 si rien."""
    if dossier.dispense:
        return 0
    part = max(dossier.part_prochaine(), dossier.frais_inscription - dossier.paye)
    return _multiple_de_5(part) if part > 0 else 0


class InitierPaiement:
    """Ouvre un paiement en ligne de la part due de la prochaine échéance (au moins les frais restants)."""

    def __init__(self, depot: DepotDossiers, passerelle: Passerelle, maintenant: Callable[[], datetime],
                 liens: Callable[[str], tuple[str, str]], pages: PagesPaiement | None = None):
        self._depot = depot
        self._passerelle = passerelle
        self._maintenant = maintenant
        self._liens = liens  # cours -> (URL de retour, URL de notification)
        self._pages = pages  # sans mémoire des pages : une transaction à chaque appel

    def _page_recente(self, dossier: str, montant: int) -> str | None:
        if self._pages is None:
            return None
        reference = self._depot.paiement_en_attente_recent(dossier, MOYEN_EN_LIGNE, montant,
                                                           self._maintenant() - REUTILISATION)
        return self._pages.lire(reference) if reference else None

    def executer(self, apprenant: str, cours: str) -> str:
        if not self._passerelle.disponible():
            raise PaiementIndisponible("Le paiement en ligne n'est pas disponible pour le moment.")
        d = self._depot.charger(apprenant, cours)
        if d is None:
            raise DossierAbsent("Aucun dossier de paiement pour ce parcours.")
        dossier = d.dossier
        montant = montant_a_payer(dossier)
        if montant <= 0:
            raise RienADu("Aucun montant n'est dû sur ce parcours.")
        if url := self._page_recente(d.nom, montant):
            return url
        echeance = dossier.prochaine(self._maintenant().date())
        libelle = echeance.libelle if echeance else LIBELLE_FRAIS
        retour, notification = self._liens(cours)
        client = self._depot.client(apprenant)
        if d.telephone:
            client = replace(client, telephone=d.telephone)
        reference = f"OLA-{d.nom}-{self._maintenant():%Y%m%d%H%M%S%f}"
        self._depot.creer_paiement(d.nom, montant, MOYEN_EN_LIGNE, reference, "en_attente")
        try:
            url = self._passerelle.initier(reference, montant, f"{cours} - {libelle}", client, retour, notification)
        except PaiementIndisponible:
            self._depot.marquer_echoue(MOYEN_EN_LIGNE, reference)
            raise
        if self._pages is not None:
            self._pages.retenir(reference, url, int(REUTILISATION.total_seconds()))
        return url


class ConfirmerPaiement:
    """Confirme un paiement en ligne après contrôle auprès de la passerelle, au montant vérifié ; idempotent."""

    def __init__(self, depot: DepotDossiers, passerelle: Passerelle, journal: Journal,
                 pages: PagesPaiement | None = None):
        self._depot = depot
        self._passerelle = passerelle
        self._journal = journal
        self._pages = pages

    def executer(self, transaction: str) -> None:
        p = self._depot.paiement(MOYEN_EN_LIGNE, transaction)
        if p is None or p.statut == "confirme":
            return
        v = self._passerelle.verifier(transaction)
        if v.statut == "echoue":
            self._depot.marquer_echoue(MOYEN_EN_LIGNE, transaction)
            if self._pages is not None:
                self._pages.oublier(transaction)  # refusé ou annulé : ne plus jamais rendre ce lien
            return
        if v.statut != "confirme" or v.montant <= 0:
            return
        if not self._depot.confirmer_paiement(MOYEN_EN_LIGNE, transaction, v.montant):
            return  # une notification concurrente l'a confirmé
        apres = self._depot.paye(p.dossier)
        self._journal(p.dossier, ACTEUR_PASSERELLE, "paiement_confirme",
                      {"statut": p.statut, "paye": apres - v.montant, "montant": p.montant},
                      {"statut": "confirme", "paye": apres, "montant": v.montant})

    def reconcilier(self, apprenant: str, cours: str, limite: int = RECONCILIATION_MAX) -> None:
        """Notification perdue : revérifie les paiements en ligne en attente de l'apprenant sur ce parcours.
        Une passerelle injoignable interrompt (PaiementIndisponible) ; les confirmations déjà faites restent."""
        d = self._depot.charger(apprenant, cours)
        if d is None:
            return
        for reference in self._depot.paiements_en_attente(d.nom, MOYEN_EN_LIGNE, limite):
            self.executer(reference)


REVERIFICATION_JOURS = 7


class ReverifierPaiements:
    """Tâche quotidienne : revérifie auprès de la passerelle les paiements en ligne encore en attente et créés il y a
    moins de 7 jours (notification perdue). Chaque paiement est indépendant : une erreur est consignée sans secret
    et les suivants sont traités ; une passerelle injoignable arrête le passage (inutile d'insister). `fatales`
    (ex. délai de la tâche dépassé) ne sont jamais avalées."""

    def __init__(self, depot: DepotDossiers, confirmer: ConfirmerPaiement, maintenant: Callable[[], datetime], *,
                 alerte: Callable[[str, str], None] = lambda titre, detail: None,
                 unite: Callable[[Callable[[], None]], None] = lambda action: action(),
                 fatales: tuple[type[BaseException], ...] = ()):
        self._depot = depot
        self._confirmer = confirmer
        self._maintenant = maintenant
        self._alerte = alerte
        self._unite = unite
        self._fatales = tuple(fatales)

    def executer(self) -> int:
        """Nombre de paiements contrôlés."""
        depuis = self._maintenant() - timedelta(days=REVERIFICATION_JOURS)
        controles = 0
        for reference in self._depot.paiements_en_attente_depuis(MOYEN_EN_LIGNE, depuis):
            controles += 1
            try:
                self._unite(lambda reference=reference: self._confirmer.executer(reference))
            except self._fatales:
                raise
            except PaiementIndisponible as e:
                self._alerte("Paiement en ligne non revérifié",
                             f"transaction {reference[:64]!r} : {e} ; passage interrompu")
                break
            except Exception as e:
                self._alerte("Paiement en ligne non revérifié", f"transaction {reference[:64]!r} : {type(e).__name__}")
        return controles


REFERENCE_MAX = 140
MOTIF_MAX = 500
MOYEN_VIREMENT = "virement"
# Les moyens qu un agent peut constater a la main. `cinetpay` n y est pas : il est ecrit par la
# passerelle apres verification aupres d elle, et l accepter ici permettrait de fabriquer de faux
# paiements en ligne. Les operateurs sont exactement ceux que la page de l apprenant annonce.
MOYENS_CONSTATES = (MOYEN_VIREMENT, *OPERATEURS)


class OperationRefusee(ValueError):
    """Saisie refusée (virement, délai, changement de mode) ; le message est destiné à son auteur."""


def _motif(motif) -> str:
    """Motif obligatoire d'une saisie d'agent (virement, délai), sans blancs autour et borné."""
    if motif is None:
        motif = ""
    if not isinstance(motif, str):
        raise OperationRefusee("Le motif est invalide.")
    motif = motif.strip()
    if not motif:
        raise OperationRefusee("Le motif est obligatoire.")
    if len(motif) > MOTIF_MAX:
        raise OperationRefusee(f"Le motif est trop long ({MOTIF_MAX} caractères au plus).")
    return motif


DELAI_APRES_FIN = 90  # un délai au-delà reviendrait à débloquer à vie


def _fcfa(montant: int) -> str:
    return f"{montant:,}".replace(",", " ")


def _jour(valeur) -> bool:
    return type(valeur) is date


def _charger_actif(depot: DepotDossiers, nom: str):
    d = depot.par_nom(nom)
    if d is None:
        raise DossierAbsent("Aucun dossier de paiement pour ce parcours.")
    if d.dossier.dispense:
        raise OperationRefusee(DISPENSE)
    return d


class EnregistrerVersement:
    """Constate un versement reçu — virement bancaire ou mobile money (confirmé d'office, auteur = l'agent), au plus
    le reste dû ; référence unique pour ce moyen, motif obligatoire, journalisé.

    C'est ce geste, et lui seul, qui ouvre l'accès quand il n'y a pas de passerelle en ligne : la capture d'écran
    d'un apprenant ne prouve rien, et le versement n'existe pour l'application qu'une fois constaté ici.

    La référence attendue est celle **de l'opérateur** (le numéro de la transaction), pas celle du dossier : un
    dossier mensuel reçoit plusieurs versements, et la référence du dossier, unique par moyen, ne pourrait servir
    qu'une fois.
    """

    def __init__(self, depot: DepotDossiers, journal: Journal, aujourd_hui: Callable[[], date]):
        self._depot = depot
        self._journal = journal
        self._aujourd_hui = aujourd_hui

    def executer(self, acteur: str, dossier: str, montant: int, reference: str, date_paiement: date,
                 motif: str = "", moyen: str = MOYEN_VIREMENT) -> None:
        if moyen not in MOYENS_CONSTATES:
            raise OperationRefusee("Ce moyen de versement ne se constate pas à la main.")
        if type(montant) is not int or montant <= 0:
            raise OperationRefusee("Le montant doit être un nombre entier positif de francs CFA.")
        if not isinstance(reference, str) or not 1 <= len(reference := reference.strip()) <= REFERENCE_MAX:
            raise OperationRefusee(f"La référence du versement est obligatoire ({REFERENCE_MAX} caractères au plus).")
        aujourd_hui = self._aujourd_hui()
        if not _jour(date_paiement) or date_paiement > aujourd_hui:
            raise OperationRefusee("La date du versement est invalide ou dans le futur.")
        motif = _motif(motif)
        d = _charger_actif(self._depot, dossier)
        if montant > (reste := reste_du(d.dossier)):  # aucun geste d'annulation : une saisie en trop serait définitive
            raise OperationRefusee(f"Le montant est supérieur au reste dû ({_fcfa(reste)} FCFA).")
        avant = {"paye": d.dossier.paye, "statut": statut(d.dossier, aujourd_hui).value}
        try:
            self._depot.enregistrer_versement(d.nom, montant, moyen, reference, date_paiement, acteur)
        except ReferenceDejaEnregistree:
            raise OperationRefusee("Cette référence de versement est déjà enregistrée.") from None
        apres = self._depot.par_nom(d.nom).dossier
        self._journal(d.nom, acteur, "versement_enregistre", avant,
                      {"paye": apres.paye, "statut": statut(apres, aujourd_hui).value, "montant": montant,
                       "reference": reference, "moyen": moyen,
                       "date_paiement": date_paiement.isoformat()}, motif)


class AccorderDelai:
    """Accorde un délai de paiement (et débloque ainsi l'apprenant jusqu'à cette date), au plus 90 jours après la fin
    de la cohorte ; motif obligatoire."""

    def __init__(self, depot: DepotDossiers, journal: Journal, aujourd_hui: Callable[[], date]):
        self._depot = depot
        self._journal = journal
        self._aujourd_hui = aujourd_hui

    def executer(self, acteur: str, dossier: str, jusqu_au: date, motif: str) -> None:
        aujourd_hui = self._aujourd_hui()
        if not _jour(jusqu_au) or jusqu_au <= aujourd_hui:
            raise OperationRefusee("Le délai doit se terminer après aujourd'hui.")
        motif = _motif(motif)
        d = _charger_actif(self._depot, dossier)
        if jusqu_au > (borne := d.fin + timedelta(days=DELAI_APRES_FIN)):
            raise OperationRefusee(f"Le délai ne peut dépasser le {borne:%d/%m/%Y} (fin de la cohorte + "
                                   f"{DELAI_APRES_FIN} jours).")
        ancien = d.dossier.delai_jusqu_au
        avant = {"delai_jusqu_au": ancien.isoformat() if ancien else None,
                 "statut": statut(d.dossier, aujourd_hui).value}
        self._depot.fixer_delai(d.nom, jusqu_au)
        apres = self._depot.par_nom(d.nom).dossier
        self._journal(d.nom, acteur, "delai_accorde", avant,
                      {"delai_jusqu_au": jusqu_au.isoformat(), "statut": statut(apres, aujourd_hui).value}, motif)
