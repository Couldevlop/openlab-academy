"""Page publique /parcours/<nom>/aide : la foire aux questions d'abord, l'assistance ensuite.

L'adresse de l'assistance se règle dans la fiche « Vitrine OpenLab ». Tant qu'elle est vide, la page
n'annonce aucune assistance : promettre une réponse que personne ne lira serait pire que se taire.
"""
from frappe import _

from openlab_academy.domain.vitrine import questions_publiees
from openlab_academy.infrastructure import vitrine_frappe
from openlab_academy.www.guide_formation import formation_ouverte

no_cache = 1


def get_context(context) -> None:
    formation_ouverte(context)
    context.questions = questions_publiees(vitrine_frappe.questions())
    context.assistance = vitrine_frappe.courriel_assistance()
    context.metatags = {"title": context.titre,
                        "description": _("Les réponses aux questions fréquentes et l'assistance.")}
