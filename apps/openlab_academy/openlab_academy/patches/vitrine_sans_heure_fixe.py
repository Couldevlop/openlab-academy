"""Sites existants : la FAQ promettait des séances à heure fixe, alors qu'aucune n'est programmée.

La FAQ n'est préremplie qu'une fois, puis la console fait foi : seule notre ancienne réponse, au mot
près, est remplacée. L'adresse de l'assistance n'est posée que si elle est vide.
"""
import frappe

from openlab_academy.domain.vitrine import ASSISTANCE_INITIALE, FAQ_INITIALE
from openlab_academy.infrastructure import vitrine_frappe

QUESTION = "Comment se passent les séances ?"
ANCIENNE_REPONSE = ("En ligne, à heure fixe, avec votre promotion. Un mini-parcours compte environ 80 heures. "
                    "Les parcours en accès libre se suivent à votre rythme.")


def execute():
    doc = frappe.get_single(vitrine_frappe.DOCTYPE)
    nouvelle = next(q.reponse for q in FAQ_INITIALE if q.question == QUESTION)
    for ligne in doc.get(vitrine_frappe.CHAMP_QUESTIONS):
        if (ligne.reponse or "").strip() == ANCIENNE_REPONSE:
            ligne.reponse = nouvelle
    if not doc.get(vitrine_frappe.CHAMP_ASSISTANCE):
        doc.set(vitrine_frappe.CHAMP_ASSISTANCE, ASSISTANCE_INITIALE)
    doc.save(ignore_permissions=True)
