"""La fiche « Vitrine OpenLab » : les questions fréquentes de l'accueil, éditées dans la console.

Préremplie une seule fois, à la migration, avec les faits donnés par le porteur ; ensuite, la
console fait foi. Une migration qui réécrirait la FAQ effacerait sans un mot ce qu'on y a corrigé.
"""
import frappe

from openlab_academy.domain.vitrine import FAQ_INITIALE, Question

DOCTYPE = "Vitrine OpenLab"
CHAMP_QUESTIONS = "questions"


def questions() -> list[Question]:
    """Toutes les lignes de la FAQ, publiées ou non, lisibles par un visiteur anonyme."""
    lignes = frappe.get_all("Question Frequente OpenLab",
                            {"parent": DOCTYPE, "parenttype": DOCTYPE,
                             "parentfield": CHAMP_QUESTIONS},
                            ["question", "reponse", "ordre", "publiee"], order_by="idx asc",
                            ignore_permissions=True)
    return [Question(question=ligne.question or "", reponse=ligne.reponse or "",
                     ordre=ligne.ordre or 0, publiee=bool(ligne.publiee)) for ligne in lignes]


def preparer() -> None:
    """Remplit la FAQ initiale si la fiche n'a encore aucune question. Idempotent."""
    if not frappe.db.exists("DocType", DOCTYPE):
        return
    doc = frappe.get_single(DOCTYPE)
    if doc.get(CHAMP_QUESTIONS):
        return
    for q in FAQ_INITIALE:
        doc.append(CHAMP_QUESTIONS, {"question": q.question, "reponse": q.reponse,
                                     "ordre": q.ordre, "publiee": int(q.publiee)})
    doc.save(ignore_permissions=True)
