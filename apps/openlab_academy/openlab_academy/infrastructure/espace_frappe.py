"""Lectures de l'accueil de l'espace et de l'écran d'administration : parcours suivis, tâches planifiées.

Les adresses des leçons sont celles du LMS (`get_lms_route`, `get_lesson_index`) : construites ici à la
main, elles divergeraient dès que le LMS change son préfixe.
"""
import frappe
from frappe.utils.scheduler import is_scheduler_disabled
from lms.lms.utils import get_lesson_index, get_lesson_url, get_lms_route

from openlab_academy.domain.taches import Tache, statut


def lien_de_reprise(cours: str, lecon: str | None) -> str:
    """La leçon en cours, ou la page du parcours quand l'apprenant n'en a ouvert aucune."""
    if lecon and frappe.db.exists("Lesson Reference", {"lesson": lecon}):
        return get_lesson_url(cours, get_lesson_index(lecon))
    return get_lms_route(f"courses/{cours}")


def parcours_suivis(membre: str) -> list[dict]:
    """Les parcours où `membre` est inscrit, les plus récents d'abord, avec leur progression."""
    inscriptions = frappe.get_all("LMS Enrollment", {"member": membre},
                                  ["course", "progress", "current_lesson"], order_by="creation desc")
    vus = []
    for i in inscriptions:
        titre = frappe.db.get_value("LMS Course", i.course, "title")
        if not titre:
            continue
        vus.append({"cours": i.course, "titre": titre, "progression": round(float(i.progress or 0)),
                    "lien": lien_de_reprise(i.course, i.current_lesson)})
    return vus


def etat_tache(t: Tache) -> dict:
    """Ce que le planificateur sait de la tâche : active ou arrêtée, dernier et prochain passage, issue."""
    job = frappe.db.get_value("Scheduled Job Type", {"method": t.methode},
                              ["name", "stopped", "last_execution"], as_dict=True)
    journal, prochain = None, ""
    if job:
        dernier = frappe.get_all("Scheduled Job Log", {"scheduled_job_type": job.name}, ["status"],
                                 order_by="creation desc", limit=1)
        journal = dernier[0].status if dernier else None
        if not job.stopped:
            prochain = str(frappe.get_doc("Scheduled Job Type", job.name).next_execution or "")
    return {"methode": t.methode, "libelle": t.libelle, "role": t.role, "frequence": t.frequence,
            "active": bool(job and not job.stopped),
            "dernier_passage": str(job.last_execution or "") if job else "",
            "prochain_passage": prochain, "statut": statut(journal)}


def planificateur_actif() -> bool:
    """Faux quand le planificateur est arrêté pour le site (`bench scheduler disable`, mode maintenance)."""
    return not is_scheduler_disabled(verbose=False)


class TacheNonInscrite(LookupError):
    """La tâche est au catalogue, mais le planificateur ne la connaît pas encore (migration à faire)."""


def mettre_en_file(t: Tache) -> bool:
    """Met la tâche en file sans attendre son heure. Faux si elle y est déjà."""
    nom = frappe.db.get_value("Scheduled Job Type", {"method": t.methode})
    if not nom:
        raise TacheNonInscrite(t.methode)
    return bool(frappe.get_doc("Scheduled Job Type", nom).enqueue(force=True))
