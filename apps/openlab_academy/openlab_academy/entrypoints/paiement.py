"""Points d'accroche de l'inscription (refus des inscriptions tardives ou sans tarif, ouverture du dossier ; rien
pour un parcours gratuit ; inscription directe à un parcours payant refusée hors cohorte) et de l'enregistrement d'un
parcours (dispense des dossiers d'un parcours devenu gratuit, case d'inscription autonome du LMS), assemblage du paiement en ligne CinetPay (réglages, liens de retour et de notification) et tâche quotidienne des
rappels (revérification des paiements en attente, puis rappels J-7, J-3, J-1 sur trois canaux)."""
import datetime
from urllib.parse import urlencode, urlsplit

import frappe
from frappe.email.doctype.email_account.email_account import EmailAccount
from frappe.utils import getdate, nowdate, now_datetime
from rq.timeouts import JobTimeoutException

from openlab_academy.application.gratuites import DispenserDossierOffert
from openlab_academy.application.inscriptions import (
    InscriptionDirecte, InscriptionRefusee, facturation, verifier_inscription_directe)
from openlab_academy.application.paiements import (
    MOYEN_VIREMENT, AccorderDelai, ChoisirMode, ConfirmerPaiement, DossierAbsent, DossierHorsOffre,
    EnregistrerVersement,
    InitierPaiement, InscriptionTardive, OuvrirDossier, PaiementIndisponible, ReverifierPaiements, TarifAbsent)
from openlab_academy.application.parcours_gratuits import (
    DispenseReservee, DispenserParcoursGratuit, autonomie_fermee, etat_gratuit)
from openlab_academy.application.ports_paiement import FiltresTableau
from openlab_academy.application.rappels import EnvoyerRappels
from openlab_academy.application.tableaux_paiement import Fiche, Intendance, Resume, vue_apprenant
from openlab_academy.application.visibilite import Refus
from openlab_academy.domain.paiement_mobile import PaiementMobile
from openlab_academy.domain.paiement_mobile import operateurs as operateurs_mobiles
from openlab_academy.domain.dossier_paiement import Statut
from openlab_academy.entrypoints import lms
from openlab_academy.entrypoints.lms import ROLES_NON_BLOQUES
from openlab_academy.infrastructure.canaux import CanalEmail, CanalSms, CanalWhatsApp
from openlab_academy.infrastructure.cinetpay import PasserelleCinetPay
from openlab_academy.infrastructure.depot_dossiers_frappe import (
    CHAMP_GRATUIT, DepotDossiersFrappe, InscriptionsFrappe, PagesPaiementFrappe, ParcoursGratuitsFrappe,
    ReglagesPaiementFrappe, TarifsFrappe)
from openlab_academy.infrastructure.gratuites_frappe import GratuitesFrappe
from openlab_academy.infrastructure.journal_paiement_frappe import journaliser
from openlab_academy.infrastructure.offres_frappe import OffresFrappe
from openlab_academy.infrastructure.rappels_frappe import DepotRappelsFrappe, RegistreRappelsFrappe
from openlab_academy.infrastructure.tableaux_paiement_frappe import TableauxPaiementFrappe

REGLAGES = "Reglages Paiement OpenLab"
API = "/api/method/openlab_academy.entrypoints.paiement_api"


def jour_courant() -> datetime.date:
    """Date du jour du site (Abidjan = UTC), jamais l'horloge du conteneur ; injectée dans les cas d'usage, jamais lue
    par eux."""
    return getdate(nowdate())


def _ouvrir() -> OuvrirDossier:
    return OuvrirDossier(DepotDossiersFrappe(), TarifsFrappe(), ReglagesPaiementFrappe(), jour_courant,
                         ParcoursGratuitsFrappe())


def _exempte(membre: str) -> bool:
    return bool(ROLES_NON_BLOQUES & set(frappe.get_roles(membre)))


def _cohorte(doc):
    """(parcours facturé, début, fin, offre groupée ou None) de la cohorte ; None pour un rôle exempté ou une cohorte
    sans parcours. Refuse une cohorte à plusieurs parcours payants hors offre, ou qui vendrait une offre à moitié
    (InscriptionRefusee)."""
    if _exempte(doc.member):
        return None
    cours, debut, fin = InscriptionsFrappe().cohorte(doc.batch)
    f = facturation(ParcoursGratuitsFrappe(), OffresFrappe(), cours)
    return None if f.cours is None else (f.cours, debut, fin, f.offre)


def _refuser_cohorte(doc) -> None:
    """Cohorte refusée si tous ses parcours le sont (fermés ou cachés) ; un seul parcours ouvert suffit."""
    cours = frappe.get_all("Batch Course", {"parent": doc.batch, "parenttype": "LMS Batch"}, pluck="course",
                           order_by="idx")
    refus = [lms.refus_pour(doc.member, c) for c in cours]
    if refus and all(r is not None for r in refus):
        lms.refuser_inscription(doc.member, cours[refus.index(Refus.FERME)] if Refus.FERME in refus else cours[0])


def avant_inscription(doc, method=None) -> None:
    _refuser_cohorte(doc)
    lms.annoncer_cohorte(doc.member, doc.batch)
    try:
        lot = _cohorte(doc)
        if lot is not None:
            _ouvrir().verifier(lot[0], lot[1], lot[3])
    except (InscriptionTardive, TarifAbsent, InscriptionRefusee) as e:
        frappe.throw(str(e), exc=frappe.ValidationError)


def apres_inscription(doc, method=None) -> None:
    lot = _cohorte(doc)
    if lot is not None:
        try:
            _ouvrir().executer(doc.member, lot[0], doc.batch, lot[1], lot[2], offre=lot[3])
        except DossierHorsOffre as e:  # l'inscription est annulée avec la transaction
            frappe.throw(str(e), exc=frappe.ValidationError)
        _dispenser_si_offert(doc.member, lot[0])


def _gratuites() -> GratuitesFrappe:
    return GratuitesFrappe()


def _dispenser_si_offert(apprenant: str, cours: str) -> None:
    DispenserDossierOffert(_gratuites(), DepotDossiersFrappe(), journaliser, jour_courant).executer(
        frappe.session.user, apprenant, cours)


def apres_inscription_parcours(doc, method=None) -> None:
    """Inscription à un parcours offert : le dossier naît comme pour tout inscrit, tarif du jour figé, puis se
    dispense. La donnée de l'inscription est donc complète dans l'intendance, et rien ne bloque. Sans tarif,
    rien à facturer : aucun dossier."""
    if not _gratuites().accordee(doc.member, doc.course):
        return
    aujourd_hui = jour_courant()
    try:
        _ouvrir().executer(doc.member, doc.course, doc.enrollment_from_batch or "", aujourd_hui, aujourd_hui)
    except (TarifAbsent, InscriptionTardive, InscriptionRefusee):
        return
    _dispenser_si_offert(doc.member, doc.course)


ADMINISTRATEUR = "System Manager"


def avant_inscription_parcours(doc, method=None) -> None:
    """Inscription directe au parcours (LMS Enrollment : « Enroll Now », formulaire, API) : un parcours payant se
    suit par une cohorte, sauf pour l'équipe, l'administrateur qui inscrit lui-même, ou l'inscription que la cohorte
    crée. Sans ce refus, l'apprenant suivrait le parcours sans dossier, donc sans jamais être bloqué. Un parcours
    fermé ou caché (lancement) refuse d'abord l'inscription, sauf celle que crée une cohorte, déjà jugée dans son
    ensemble (drapeau posé par le LMS côté serveur)."""
    par_cohorte = lms.issue_de_cohorte(doc)
    if not par_cohorte:
        lms.refuser_inscription(doc.member, doc.course)
    demande = InscriptionDirecte(
        doc.course, _exempte(doc.member), ADMINISTRATEUR in frappe.get_roles(frappe.session.user),
        InscriptionsFrappe().via_cohorte(doc.member, doc.course, doc.enrollment_from_batch,
                                         par_cohorte),
        gratuite_accordee=_gratuites().accordee(doc.member, doc.course))
    try:
        verifier_inscription_directe(ParcoursGratuitsFrappe(), demande)
    except InscriptionRefusee as e:
        frappe.throw(str(e), exc=frappe.ValidationError)


def parcours_enregistre(doc, method=None) -> None:
    """Parcours enregistré : s'il est gratuit, ses dossiers qui ont encore quelque chose à payer sont dispensés
    (journal, auteur = la session), par l'administrateur seulement (sinon l'enregistrement entier est refusé), et
    l'auteur en est informé."""
    utilisateur = frappe.session.user
    try:
        bilan = DispenserParcoursGratuit(DepotDossiersFrappe(), journaliser, ParcoursGratuitsFrappe(), TarifsFrappe(),
                                         jour_courant).executer(utilisateur, doc.name,
                                                                ADMINISTRATEUR in frappe.get_roles(utilisateur))
    except DispenseReservee as e:
        frappe.throw(str(e), frappe.PermissionError)
    _tenir_autonomie(doc)
    messages = []
    if bilan.dispenses:
        messages.append(f"Parcours devenu gratuit : {bilan.dispenses} dossier(s) de paiement dispensé(s), visibles "
                        "dans l'historique de l'intendance.")
    if bilan.tarif_ignore:
        messages.append("Le tarif de ce parcours est conservé mais ne s'applique plus tant qu'il est gratuit.")
    if messages:
        frappe.msgprint(" ".join(messages), alert=True)


def _tenir_autonomie(doc) -> None:
    """Case « inscription autonome désactivée » du LMS : cochée sur un parcours payant, décochée quand il devient
    gratuit (application.parcours_gratuits.autonomie_fermee)."""
    gratuit = bool(doc.get(CHAMP_GRATUIT))
    avant = doc.get_doc_before_save()
    voulue = int(autonomie_fermee(gratuit, gratuit and avant is not None and not avant.get(CHAMP_GRATUIT),
                                  bool(doc.get("disable_self_learning"))))
    if voulue != int(doc.get("disable_self_learning") or 0):
        doc.db_set("disable_self_learning", voulue, update_modified=False)


# --- paiement en ligne -----------------------------------------------------------------------------------
def passerelle() -> PasserelleCinetPay:
    """Passerelle CinetPay des réglages ; les clés sont lues déchiffrées, sans jamais quitter l'adaptateur."""
    r = frappe.get_single(REGLAGES)
    return PasserelleCinetPay(r.cinetpay_site_id or "", r.get_password("cinetpay_api_key", raise_exception=False) or "",
                              r.get_password("cinetpay_secret", raise_exception=False) or "")


def liens(cours: str) -> tuple[str, str]:
    """(URL de retour, URL de notification) sur l'adresse publique réglée ; indisponible si elle est invalide."""
    base = (frappe.db.get_single_value(REGLAGES, "cinetpay_url_notification_base") or "").strip().rstrip("/")
    parties = urlsplit(base)
    if (parties.scheme not in ("http", "https") or not parties.hostname or "@" in parties.netloc
            or parties.query or parties.fragment):
        raise PaiementIndisponible("Le paiement en ligne n'est pas disponible pour le moment.")
    return (f"{base}{API}.retour_cinetpay?{urlencode({'cours': cours})}", f"{base}{API}.notification_cinetpay")


def initier_paiement(apprenant: str, cours: str) -> str:
    """URL de la page de paiement CinetPay de la part due de la prochaine échéance (celle d'un paiement en attente
    récent au même montant si elle est encore retenue)."""
    return InitierPaiement(DepotDossiersFrappe(), passerelle(), now_datetime, liens,
                           PagesPaiementFrappe()).executer(apprenant, cours)


def paiement_en_ligne(cours: str) -> bool:
    """Vrai si CinetPay est configuré (clés et adresse publique valides)."""
    try:
        liens(cours)
    except PaiementIndisponible:
        return False
    return passerelle().disponible()


def confirmer_paiement(transaction: str, p: PasserelleCinetPay | None = None) -> None:
    ConfirmerPaiement(DepotDossiersFrappe(), p or passerelle(), journaliser,
                      PagesPaiementFrappe()).executer(transaction)


def reconcilier_paiements(apprenant: str, cours: str) -> None:
    ConfirmerPaiement(DepotDossiersFrappe(), passerelle(), journaliser,
                      PagesPaiementFrappe()).reconcilier(apprenant, cours)


# --- virements et délais (intendant, administrateur) -----------------------------------------------------
def enregistrer_versement(acteur: str, dossier: str, montant: int, reference: str, date_paiement: datetime.date,
                          motif: str = "", moyen: str = MOYEN_VIREMENT) -> None:
    EnregistrerVersement(DepotDossiersFrappe(), journaliser, jour_courant).executer(
        acteur, dossier, montant, reference, date_paiement, motif, moyen)


def accorder_delai(acteur: str, dossier: str, jusqu_au: datetime.date, motif: str) -> None:
    AccorderDelai(DepotDossiersFrappe(), journaliser, jour_courant).executer(acteur, dossier, jusqu_au, motif)


# --- lectures et choix de l'apprenant (toujours son propre dossier) ; tableaux de l'intendance -------------
def _titre(cours: str) -> str:
    return frappe.db.get_value("LMS Course", cours, "title") or cours


def mon_dossier(apprenant: str, cours: str) -> dict:
    """Parcours gratuit suivi par l'apprenant : un état calme, même si un dossier (dispensé) existe d'avant la
    gratuité. Sinon son dossier, ou DossierAbsent."""
    if gratuit := etat_gratuit(ParcoursGratuitsFrappe(), InscriptionsFrappe(), apprenant, cours, lambda: _titre(cours)):
        return gratuit
    d = DepotDossiersFrappe().charger(apprenant, cours)
    if d is None:
        raise DossierAbsent("Aucun dossier de paiement pour ce parcours.")
    titre = d.offre or _titre(cours)  # une offre groupée se paie sous son nom, quel que soit le parcours ouvert
    reglages = frappe.get_cached_doc("Reglages Paiement OpenLab")
    mobile = PaiementMobile(numero=reglages.get("mobile_numero") or "",
                            operateurs=operateurs_mobiles(reglages.get("mobile_operateurs")),
                            whatsapp=bool(reglages.get("mobile_whatsapp")))
    return vue_apprenant(d, titre, jour_courant(), paiement_en_ligne(cours),
                         reglages.get("instructions_virement"), mobile)


def choisir_mode(apprenant: str, cours: str, mode: str, telephone: str) -> None:
    """Le jour d'échéance vient des réglages (10 par défaut)."""
    ChoisirMode(DepotDossiersFrappe(), journaliser, jour_courant,
                ReglagesPaiementFrappe().charger().jour_echeance).executer(apprenant, cours, mode, telephone)


def intendance(filtres: FiltresTableau, statut: Statut | None) -> dict:
    return Intendance(TableauxPaiementFrappe(), jour_courant).executer(filtres, statut)


def fiche(dossier: str) -> dict:
    return Fiche(DepotDossiersFrappe(), TableauxPaiementFrappe(), jour_courant).executer(dossier)


def resume() -> dict:
    return Resume(TableauxPaiementFrappe(), jour_courant).executer()


# --- tâche quotidienne : revérification des paiements en attente, rappels ----------------------------------
POINT_RAPPEL = "openlab_rappel"


def _alerte(titre: str, detail: str) -> None:
    frappe.log_error(titre, detail)


FATALES = (JobTimeoutException,)  # délai de la tâche dépassé : jamais avalé, RQ doit l'arrêter


def _transaction(action):
    """Une étape par transaction, validée aussitôt (planification d'un dossier, réservation d'un envoi, envoi et
    statut, contrôle d'un paiement) : une erreur n'annule que ses écritures (toute la transaction en cours si le
    point de sauvegarde est perdu, après un interblocage) puis remonte."""
    frappe.db.savepoint(POINT_RAPPEL)
    try:
        resultat = action()
    except Exception:
        try:
            frappe.db.rollback(save_point=POINT_RAPPEL)
        except Exception:
            frappe.db.rollback()
        raise
    frappe.db.commit()
    return resultat


def canaux() -> tuple:
    """E-mail, SMS, WhatsApp ; les secrets sont lus déchiffrés et ne quittent que l'adaptateur."""
    r = frappe.get_single(REGLAGES)

    def secret(champ: str) -> str:
        return r.get_password(champ, raise_exception=False) or ""
    return (CanalEmail(frappe.sendmail, lambda: bool(EmailAccount.find_default_outgoing())),
            CanalSms(r.sms_url_jeton or "", r.sms_client_id or "", secret("sms_client_secret"), r.sms_expediteur or ""),
            CanalWhatsApp(r.whatsapp_phone_id or "", secret("whatsapp_jeton"), r.whatsapp_modele or ""))


def reverifier_paiements() -> int:
    """Paiements CinetPay en attente depuis moins de 7 jours, revérifiés via /v2/payment/check (notification perdue)."""
    p = passerelle()
    if not p.disponible():
        return 0
    depot = DepotDossiersFrappe()
    confirmer = ConfirmerPaiement(depot, p, journaliser, PagesPaiementFrappe())
    return ReverifierPaiements(depot, confirmer, now_datetime, alerte=_alerte,
                               unite=_transaction, fatales=FATALES).executer()


def envoyer_rappels() -> None:
    """Échéancier (08:00, Abidjan = UTC) : la file par défaut coupe à 300 s ; le travail part dans la file longue,
    une seule fois même si l'échéancier le redemande pendant qu'il tourne."""
    frappe.enqueue(f"{__name__}._executer_rappels", queue="long", timeout=3600, job_id="openlab_rappels",
                   deduplicate=True)


def _executer_rappels() -> int:
    """Revérifie les paiements en attente puis envoie les rappels dus ; renvoie le nombre de rappels envoyés."""
    try:
        reverifier_paiements()  # un paiement arrivé sans notification ne doit pas valoir de rappel
    except FATALES:
        raise
    except Exception as e:
        frappe.log_error("Paiements en ligne non revérifiés", type(e).__name__)
    return EnvoyerRappels(DepotRappelsFrappe(), canaux(), RegistreRappelsFrappe(), jour_courant,
                          delais=ReglagesPaiementFrappe().charger().delais_rappel, alerte=_alerte,
                          unite=_transaction, fatales=FATALES).executer()
