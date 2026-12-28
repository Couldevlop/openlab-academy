"""Inventaire des supports d'une formation publiée, compté dans ses leçons.

Ne rend que des nombres et des règles : aucun texte de séance, aucune question ni aucun nom de fichier ne
sort d'ici, puisque la page qui s'en sert est publique.
"""
import json

import frappe

from openlab_academy.domain.presentation import Inventaire
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.depot_frappe import CHAMP_SEQUENTIEL, CHAMP_VIDEO_PARCOURS
from openlab_academy.infrastructure.visibilite_frappe import CHAMP_LIMITE, CHAMP_VIDEO

PREFIXE_PROJET = "Énoncé — "  # titre donné aux leçons de projet par depot_frappe


def _lecons(cours: str) -> list:
    chapitres = frappe.get_all("Chapter Reference", {"parent": cours, "parenttype": "LMS Course"},
                               pluck="chapter", ignore_permissions=True)
    noms = frappe.get_all("Lesson Reference", {"parent": ("in", chapitres)}, pluck="lesson",
                          ignore_permissions=True) if chapitres else []
    return frappe.get_all("Course Lesson", {"name": ("in", noms)}, ["title", "content", CHAMP_VIDEO],
                          ignore_permissions=True) if noms else []


def _blocs(contenu: str | None) -> list:
    """Les blocs d'une leçon ; une leçon retouchée en un format illisible ne casse pas la page."""
    try:
        return [b for b in json.loads(contenu or "{}").get("blocks", []) if isinstance(b, dict)]
    except (ValueError, AttributeError):
        return []


def _directs(cours: str) -> int:
    lots = frappe.get_all("Batch Course", {"course": cours, "parenttype": "LMS Batch"}, pluck="parent",
                          ignore_permissions=True)
    return frappe.db.count("LMS Live Class", {"batch_name": ("in", lots),
                                              "date": (">=", frappe.utils.nowdate())}) if lots else 0


def inventaire(cours: str) -> Inventaire:
    fiche = frappe.db.get_value("LMS Course", cours, [CHAMP_GRATUIT, CHAMP_LIMITE, CHAMP_SEQUENTIEL,
                                                      CHAMP_VIDEO_PARCOURS], as_dict=True)
    lecons = _lecons(cours)
    blocs = [bloc for lecon in lecons for bloc in _blocs(lecon.content)]
    types = [bloc.get("type") for bloc in blocs]
    quiz = [(bloc.get("data") or {}).get("quiz") for bloc in blocs if bloc.get("type") == "quiz"]
    regles = frappe.get_all("LMS Quiz", {"name": ("in", quiz)}, ["passing_percentage", "max_attempts"],
                            ignore_permissions=True) if quiz else []
    projets = sum((lecon.title or "").startswith(PREFIXE_PROJET) for lecon in lecons)
    return Inventaire(
        seances=len(lecons) - projets, projets=projets, figures=types.count("image"),
        videos=sum(bool(lecon.get(CHAMP_VIDEO)) for lecon in lecons) + bool(fiche.get(CHAMP_VIDEO_PARCOURS)),
        archives=sum(".zip" in (lecon.content or "") for lecon in lecons),
        quiz=len(quiz), travaux=types.count("assignment"),
        # la règle la plus exigeante des quiz : annoncer trop peu surprendrait au mauvais moment
        score_min=max((int(r.passing_percentage or 0) for r in regles), default=0),
        tentatives=min((int(r.max_attempts or 0) for r in regles), default=0),
        directs=_directs(cours), sequentiel=bool(fiche.get(CHAMP_SEQUENTIEL)),
        gratuit=bool(fiche.get(CHAMP_GRATUIT)), en_promotion=bool(fiche.get(CHAMP_LIMITE)))
