"""Adaptateur Frappe des offres groupées : saisies dans la console (Offre Groupee OpenLab), lues ici."""
import frappe

from openlab_academy.domain.offre_groupee import OffreGroupee
from openlab_academy.infrastructure.depot_dossiers_frappe import ParcoursGratuitsFrappe

OFFRE = "Offre Groupee OpenLab"
LIGNE = "Parcours Offre OpenLab"
TARIF = "Tarif Parcours OpenLab"


def _offres_actives_de(cours: str) -> list[str]:
    """Les offres actives qui contiennent ce parcours (une seule en principe : la console refuse la seconde)."""
    if not frappe.db.table_exists(LIGNE):  # site pas encore migré : aucune offre, rien ne change
        return []
    parents = frappe.get_all(LIGNE, {"cours": cours, "parenttype": OFFRE}, pluck="parent", order_by="parent")
    return [p for p in parents if frappe.db.get_value(OFFRE, p, "active")]


class OffresFrappe:
    def de_parcours(self, cours: str) -> OffreGroupee | None:
        actives = _offres_actives_de(cours)
        return self.charger(actives[0]) if actives else None

    def charger(self, nom: str) -> OffreGroupee:
        doc = frappe.get_doc(OFFRE, nom)
        return OffreGroupee(doc.name, int(doc.prix or 0), tuple(ligne.cours for ligne in doc.get("parcours")))


def refus_de_l_offre(offre: OffreGroupee) -> str | None:
    """Ce qui empêcherait l'offre de se vendre d'un bloc : un parcours gratuit (la cohorte ne facturerait plus
    l'offre), un tarif propre (le parcours se vendrait seul), un parcours déjà dans une autre offre active."""
    gratuits = ParcoursGratuitsFrappe()
    for cours in offre.parcours:
        if gratuits.gratuit(cours):
            return f"« {cours} » est coché gratuit : retirez la gratuité du parcours avant de le vendre dans l'offre."
        if frappe.db.exists(TARIF, cours):
            return f"« {cours} » a son propre tarif : supprimez-le, il vendrait le parcours seul."
        autres = [o for o in _offres_actives_de(cours) if o != offre.nom]
        if autres:
            return f"« {cours} » est déjà dans l'offre active « {autres[0]} »."
    return None
