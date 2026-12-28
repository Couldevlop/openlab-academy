"""Sites existants : les parcours gratuits annonçaient un certificat que la FAQ dit réservé aux payants.

Les certificats déjà délivrés restent à leurs titulaires. Une cohorte perd l'annonce seulement si tous
ses parcours sont gratuits.
"""
import frappe

from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT


def execute():
    if not frappe.db.has_column("LMS Course", CHAMP_GRATUIT):
        return
    gratuits = set(frappe.get_all("LMS Course", {CHAMP_GRATUIT: 1}, pluck="name"))
    for cours in gratuits:
        frappe.db.set_value("LMS Course", cours, "enable_certification", 0, update_modified=False)
    portes = {}
    for ligne in frappe.get_all("Batch Course", {"parenttype": "LMS Batch"}, ["parent", "course"]):
        portes.setdefault(ligne.parent, set()).add(ligne.course)
    for cohorte, cours in portes.items():
        if cours <= gratuits:
            frappe.db.set_value("LMS Batch", cohorte, "certification", 0, update_modified=False)
