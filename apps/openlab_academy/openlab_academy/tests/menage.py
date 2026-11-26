"""Les parcours d'essai ne survivent pas à leur test.

Un test qui traverse un point d'entrée qui valide (le journal d'audit, un versement constaté, le jeton
CSRF posé par une page) valide du même coup les fixtures posées avant lui : le `frappe.db.rollback()`
du `tearDown` n'a plus rien à défaire, et le parcours d'essai reste dans le catalogue du banc, visible
par l'utilisateur. Un module de test qui traverse un tel point d'entrée déclare donc ses parcours ici,
et appelle `effacer_jetables()` depuis son `tearDownModule`.
"""
import frappe

_jetables: list[str] = []


def jetable(cours: str) -> str:
    """Déclare un parcours d'essai à effacer à la fin du module. Renvoie son nom, pour s'enchaîner."""
    if cours not in _jetables:
        _jetables.append(cours)
    return cours


def effacer_jetables() -> None:
    """Efface ce qui a survécu au rollback. Sans effet sur un parcours déjà disparu."""
    while _jetables:
        _effacer(_jetables.pop())
    frappe.db.commit()


def _effacer(cours: str) -> None:
    if not frappe.db.exists("LMS Course", cours):
        return
    lecons = _noms("Course Lesson", {"course": cours})
    for lot in _noms("Batch Course", {"course": cours, "parenttype": "LMS Batch"}, champ="parent"):
        _supprimer_tous("LMS Batch Enrollment", {"batch": lot})
        _supprimer("LMS Batch", lot)
    for doctype in ("LMS Enrollment", "LMS Quiz", "LMS Assignment", "Cohorte Parcours OpenLab",
                    "Tarif Parcours OpenLab", "Dossier Paiement OpenLab"):
        if frappe.db.exists("DocType", doctype):
            champ = "cours" if doctype.endswith("OpenLab") else "course"
            _supprimer_tous(doctype, {champ: cours})
    for lecon in lecons:
        _supprimer("Course Lesson", lecon)
    _supprimer_tous("Course Chapter", {"course": cours})
    _supprimer("LMS Course", cours)


def _noms(doctype: str, filtres: dict, champ: str = "name") -> list[str]:
    return [d[champ] for d in frappe.get_all(doctype, filters=filtres, fields=[champ], limit_page_length=0)]


def _supprimer_tous(doctype: str, filtres: dict) -> None:
    for nom in _noms(doctype, filtres):
        _supprimer(doctype, nom)


def _supprimer(doctype: str, nom: str) -> None:
    if frappe.db.exists(doctype, nom):
        frappe.delete_doc(doctype, nom, force=True, ignore_permissions=True)
