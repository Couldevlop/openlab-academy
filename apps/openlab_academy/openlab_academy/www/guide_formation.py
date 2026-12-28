"""Page publique /parcours/<nom>/deroulement : les supports de la formation et la marche à suivre.

Même règle que la fiche : le nom vient de l'URL, il est relu par nom exact, et une formation hors catalogue
ou pas encore écrite est traitée comme inexistante. La page ne montre que des nombres et des règles.
"""
import frappe
from frappe import _

from openlab_academy.domain.presentation import conseils, supports
from openlab_academy.entrypoints import site_api
from openlab_academy.infrastructure.presentation_frappe import inventaire
from openlab_academy.www import catalogue_public

no_cache = 1


def formation_ouverte(context) -> str:
    """Pose le titre et les liens communs aux deux pages d'une formation ; refuse celle qui n'est pas écrite."""
    cours = site_api.parcours_du_catalogue(frappe.form_dict.get("parcours"))
    fiche = frappe.db.get_value("LMS Course", cours, ["title", "upcoming"], as_dict=True) if cours else None
    if not fiche or fiche.upcoming:
        raise frappe.DoesNotExistError
    context.no_cache = 1
    context.titre = fiche.title or cours
    context.lien_fiche = catalogue_public.lien_de(cours)
    context.lien_deroulement = f"{context.lien_fiche}/deroulement"
    context.lien_aide = f"{context.lien_fiche}/aide"
    context.lien_cours = f"/lms/courses/{cours}"
    return cours


def get_context(context) -> None:
    inv = inventaire(formation_ouverte(context))
    context.supports = supports(inv)
    context.conseils = conseils(inv)
    context.metatags = {"title": context.titre,
                        "description": _("Les supports de la formation et la façon de la suivre.")}
