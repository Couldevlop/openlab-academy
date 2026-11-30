"""Donne une référence de versement aux dossiers nés avant qu'elle existe.

Sans référence, la page de paiement ne propose aucun versement mobile : un virement qu'on ne saurait
pas rattacher vaut moins que pas de virement du tout. Ce correctif rattrape donc tous les dossiers
d'avant, une fois.

Les références sont attribuées en une passe, en tenant le registre de celles déjà posées : interroger
la base à chaque tirage coûterait une requête par dossier, et ne protégerait pas mieux — c'est
l'index unique qui tranche, et un conflit se solde par un nouveau tirage.
"""
import frappe

from openlab_academy.domain.reference_paiement import engendrer

DOCTYPE = "Dossier Paiement OpenLab"
ESSAIS = 20


def execute():
    if not frappe.db.has_column(DOCTYPE, "reference"):
        return
    prises = set(frappe.get_all(DOCTYPE, {"reference": ["is", "set"]}, pluck="reference"))
    sans = frappe.get_all(DOCTYPE, {"reference": ["in", ["", None]]}, pluck="name")
    for nom in sans:
        for _ in range(ESSAIS):
            candidate = engendrer()
            if candidate not in prises:
                prises.add(candidate)
                frappe.db.set_value(DOCTYPE, nom, "reference", candidate, update_modified=False)
                break
        else:
            frappe.log_error(f"Dossier {nom} : aucune référence libre trouvée", "openlab_academy")
    if sans:
        frappe.db.commit()
