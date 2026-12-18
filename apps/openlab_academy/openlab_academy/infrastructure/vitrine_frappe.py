"""La fiche « Vitrine OpenLab » : les questions fréquentes de l'accueil, éditées dans la console.

Préremplie une seule fois, à la migration, avec les faits donnés par le porteur ; ensuite, la
console fait foi. Une migration qui réécrirait la FAQ effacerait sans un mot ce qu'on y a corrigé,
et une qui regarnirait une FAQ vidée défairait un choix : la case `faq_preremplie` s'en souvient.
"""
import frappe

from openlab_academy.domain.vitrine import FAQ_INITIALE, Question

DOCTYPE = "Vitrine OpenLab"
CHAMP_QUESTIONS = "questions"
CHAMP_PREREMPLIE = "faq_preremplie"
TABLE_QUESTIONS = "Question Frequente OpenLab"


def questions() -> list[Question]:
    """Toutes les lignes de la FAQ, publiées ou non, lisibles par un visiteur anonyme.

    Un site pas encore migré n'a pas la table : son accueil se sert sans FAQ plutôt qu'en erreur."""
    if not frappe.db.table_exists(TABLE_QUESTIONS):
        return []
    lignes = frappe.get_all(TABLE_QUESTIONS,
                            {"parent": DOCTYPE, "parenttype": DOCTYPE,
                             "parentfield": CHAMP_QUESTIONS},
                            ["question", "reponse", "ordre", "publiee"], order_by="idx asc",
                            ignore_permissions=True)
    return [Question(question=ligne.question or "", reponse=ligne.reponse or "",
                     ordre=ligne.ordre or 0, publiee=bool(ligne.publiee)) for ligne in lignes]


def preparer() -> None:
    """Remplit la FAQ initiale une seule fois dans la vie du site. Idempotent.

    Une FAQ déjà saisie n'est pas touchée ; la case se coche dans tous les cas, si bien qu'une FAQ
    vidée ensuite dans la console reste vide."""
    if not frappe.db.exists("DocType", DOCTYPE):
        return
    doc = frappe.get_single(DOCTYPE)
    if doc.get(CHAMP_PREREMPLIE):
        return
    if not doc.get(CHAMP_QUESTIONS):
        for q in FAQ_INITIALE:
            doc.append(CHAMP_QUESTIONS, {"question": q.question, "reponse": q.reponse,
                                         "ordre": q.ordre, "publiee": int(q.publiee)})
    doc.set(CHAMP_PREREMPLIE, 1)
    doc.save(ignore_permissions=True)
