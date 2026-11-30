"""Sites existants : l'adresse de couverture perd le marqueur de cache qu'elle portait en suffixe.

L'adresse était suivie de « ?v=<empreinte> », pour qu'une couverture redessinée ne reste pas en cache
dans les navigateurs. Mais la plateforme vérifie, à chaque enregistrement du document, que la valeur
d'un champ image désigne un fichier joint : une adresse suivie d'une chaîne de requête n'en désignait
aucun, et chaque sauvegarde tentait d'attacher un fichier introuvable, puis journalisait l'échec. Le
marqueur est désormais dans le nom du fichier livré, et ce patch retire celui des adresses déjà écrites.

Une fiche retouchée dans l'application n'est plus republiée : sans ce patch, elle garderait son
ancienne adresse indéfiniment.
"""
import frappe

from openlab_academy.infrastructure.depot_filieres_frappe import DOCTYPE as FILIERE, IMAGE


def execute():
    for doctype, champ in (("LMS Course", "image"), (FILIERE, IMAGE)):
        if not frappe.db.exists("DocType", doctype):
            continue
        for fiche in frappe.get_all(doctype, {champ: ["like", "%?v=%"]}, ["name", champ]):
            adresse = fiche[champ].split("?", 1)[0]
            frappe.db.set_value(doctype, fiche["name"], champ, adresse, update_modified=False)
