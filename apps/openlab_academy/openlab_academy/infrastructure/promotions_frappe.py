"""Adaptateur : les promotions publiées (LMS Batch), lues et redatées pour l'administration."""
import datetime

import frappe
from frappe.utils import cint, getdate

from openlab_academy.domain.cohorte import PLACES_FENETRE
from openlab_academy.domain.promotion import Promotion
from openlab_academy.infrastructure.depot_cohortes_frappe import details_fenetre

LOT = "LMS Batch"
CHAMPS = ["name", "title", "start_date", "end_date", "seat_count"]


def _promotion(ligne) -> Promotion:
    return Promotion(ligne.name, ligne.title, getdate(ligne.start_date), getdate(ligne.end_date),
                     cint(ligne.seat_count) == PLACES_FENETRE,
                     frappe.db.count("LMS Batch Enrollment", {"batch": ligne.name}))


class PromotionsFrappe:
    def _lire(self, filtres: dict) -> list[Promotion]:
        lignes = frappe.get_all(LOT, {"published": 1, **filtres}, CHAMPS, order_by="start_date asc, title asc")
        return [_promotion(ligne) for ligne in lignes if ligne.start_date and ligne.end_date]

    def toutes(self) -> list[Promotion]:
        return self._lire({})

    def trouver(self, nom: str) -> Promotion | None:
        return next(iter(self._lire({"name": nom})), None)

    def enregistrer_dates(self, nom: str, debut: datetime.date, fin: datetime.date) -> None:
        """Par le document, et non par une écriture directe : les contrôles du LMS et les droits de la personne
        s'appliquent, et les crochets de la cohorte passent comme depuis le bureau du site."""
        lot = frappe.get_doc(LOT, nom)
        lot.start_date, lot.end_date = debut, fin
        lot.save()


def accorder_la_phrase(doc, method=None) -> None:
    """`validate` de LMS Batch : la phrase « Ouvert du… au… » suit les dates, d'où qu'elles soient changées. Un
    détail réécrit par l'administration n'est jamais touché."""
    avant = doc.get_doc_before_save()
    if avant is None or not (avant.start_date and avant.end_date and doc.start_date and doc.end_date):
        return
    if doc.batch_details == details_fenetre(getdate(avant.start_date), getdate(avant.end_date)):
        doc.batch_details = details_fenetre(getdate(doc.start_date), getdate(doc.end_date))
