"""Parcours limité à ses dates : inscription rattachée à sa cohorte-fenêtre, pour que l'apprenant la retrouve comme
les autres, et retrait quotidien du catalogue une fois la fenêtre terminée."""
import frappe
from frappe.utils import getdate

from openlab_academy.application.redater_fenetre import RedaterFenetre
from openlab_academy.domain.fenetre import Fenetre, fin_de_fenetre
from openlab_academy.application.visibilite import Visibilite
from openlab_academy.domain.promotion import revient_au_catalogue
from openlab_academy.entrypoints import lms
from openlab_academy.entrypoints.lms import _exempte, issue_de_cohorte
from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.depot_cohortes_frappe import DepotCohortesFrappe
from openlab_academy.infrastructure.visibilite_frappe import SourceVisibiliteFrappe

INSCRIPTION_COHORTE = "LMS Batch Enrollment"
ADMINISTRATEUR = "System Manager"


def rejoindre_cohorte(doc, method=None) -> None:
    """`after_insert` de LMS Enrollment : parcours limité, membre non agent, inscription qui ne vient pas déjà d'une
    cohorte -> inscription à la cohorte-fenêtre, si elle n'existe pas. Sans effet sinon (rejouable, sans boucle :
    l'inscription que la cohorte crée porte `enrollment_from_batch` ou le drapeau du LMS)."""
    if doc.enrollment_from_batch or issue_de_cohorte(doc) or _exempte(doc.member):
        return
    if not SourceVisibiliteFrappe().limite(doc.course):
        return
    lot = DepotCohortesFrappe().fenetre_de(doc.course)
    if lot is None or frappe.db.exists(INSCRIPTION_COHORTE, {"batch": lot, "member": doc.member}):
        return
    # Le rattachement découle de l'inscription de l'apprenant : il est écrit en son nom, même quand l'intendant a
    # inscrit une bourse. Le LMS refuse sinon d'inscrire un tiers à une cohorte dont on n'est pas formateur, et
    # applique ici les contrôles d'une auto-inscription (cohorte ouverte, places), sans droit de plus.
    session = frappe.session.user
    if session != doc.member:
        frappe.set_user(doc.member)
    try:
        frappe.get_doc({"doctype": INSCRIPTION_COHORTE, "batch": lot, "member": doc.member}).insert(
            ignore_permissions=True)
    finally:
        if frappe.session.user != session:
            frappe.set_user(session)


def appliquer_ouverture_reglee(commit: bool = True) -> tuple[str, ...]:
    """Enregistrement de l'écran de réglages : la fenêtre des parcours de lancement suit les dates
    d'ouverture et de fin réglées, et un parcours déplacé revient au catalogue si sa fenêtre n'est pas terminée.

    C'est ce qui rend la date réglable *après* la première ouverture. `OuvrirCohorte`, lui, ne déplace
    jamais une cohorte existante : une tâche qui repasse ne doit pas bouger les dates sous les pieds
    des inscrits, alors qu'une personne qui change la date dans l'écran le demande expressément.

    La republication est le pendant exact du retrait quotidien : celui-ci retire un parcours limité
    dont la fenêtre est terminée, celle-là rend au catalogue celui dont la fenêtre ne l'est plus.
    Sans elle, une nouvelle date ne ramenait pas le parcours, et il fallait cocher la case à la main.
    """
    reglages = reglages_source_frappe.charger()
    if reglages.ouverture_lancement is None:
        return ()
    debut, fermeture = reglages.ouverture_lancement, reglages.fermeture_lancement
    source = SourceVisibiliteFrappe()
    cas = RedaterFenetre(DepotCohortesFrappe(reglages.formateur),
                         lambda message: frappe.logger("openlab_academy").info(message))
    # Les parcours que l'écran désigne comme visibles pendant le lancement : les seuls dont la date
    # d'ouverture réglée décrit la fenêtre.
    deplaces = tuple(c for c in sorted(reglages_source_frappe.phase_lancement().visibles)
                     if cas.executer(c, debut, fermeture))
    for cours in deplaces:
        if not Fenetre(debut, fin_de_fenetre(debut, fermeture)).terminee(lms.aujourd_hui()):
            source.republier(cours)
    if deplaces and commit:
        frappe.db.commit()
    return deplaces


def promotion_enregistree(doc, method=None) -> None:
    """`on_update` de LMS Batch : prolonger une promotion finie rend au catalogue les parcours limités qu'elle
    portait, comme le fait la date d'ouverture des réglages. Réservé à l'administrateur, comme cet écran : le LMS
    laisse d'autres rôles modifier une cohorte, et aucun d'eux ne doit pouvoir publier un parcours par ce détour."""
    if ADMINISTRATEUR not in frappe.get_roles():
        return
    avant = doc.get_doc_before_save()
    if avant is None or not doc.published or not (avant.end_date and doc.end_date):
        return
    if not revient_au_catalogue(getdate(avant.end_date), getdate(doc.end_date), lms.aujourd_hui()):
        return
    source, depot = SourceVisibiliteFrappe(), DepotCohortesFrappe()
    for ligne in doc.courses:
        if source.limite(ligne.course) and depot.fenetre_de(ligne.course) == doc.name:
            source.republier(ligne.course)


def retirer_parcours_echus(commit: bool = True) -> tuple[str, ...]:
    """Tâche quotidienne (00:05, heure du site) : les parcours limités dont la fenêtre est terminée quittent le
    catalogue (`published = 0`). Rien d'autre n'est touché ; rejouable (un parcours déjà retiré n'est plus
    publié). Appelée aussi en dernier par `after_migrate`, qui republie les parcours juste avant."""
    source = SourceVisibiliteFrappe()
    echus = Visibilite(source, lambda: lms.aujourd_hui()).echus()
    for cours in echus:
        source.depublier(cours)
        frappe.logger("openlab_academy").info("Parcours retiré du catalogue après sa fermeture : %s", cours)
    if echus and commit:
        frappe.db.commit()
    return echus
