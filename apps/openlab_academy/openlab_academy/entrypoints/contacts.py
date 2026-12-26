"""Téléphone d'un contact : remplace la méthode de Frappe 15, qui le donnait à tout compte connecté.

Avis GHSA-r8gf-89pc-pmv3, corrigé en version 16 seulement. À retirer au passage à cette version.
"""
import frappe


@frappe.whitelist()
def get_contact_number(contact_name: str, ref_doctype: str, ref_name: str) -> str:
    """Numéro du contact, si l'on peut lire ce contact et s'il est bien lié au document cité."""
    frappe.has_permission("Contact", "read", str(contact_name), throw=True)
    lien = {"parenttype": "Contact", "parent": str(contact_name),
            "link_doctype": str(ref_doctype), "link_name": str(ref_name)}
    if not frappe.db.exists("Dynamic Link", lien):
        return ""
    mobile, fixe = frappe.db.get_value("Contact", str(contact_name), ["mobile_no", "phone"])
    return mobile or fixe or ""
