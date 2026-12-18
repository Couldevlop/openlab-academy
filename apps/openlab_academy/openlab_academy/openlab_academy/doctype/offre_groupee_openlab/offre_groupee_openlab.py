import frappe
from frappe.model.document import Document

from openlab_academy.domain.offre_groupee import OffreGroupee, OffreInvalide
from openlab_academy.infrastructure.offres_frappe import refus_de_l_offre


class OffreGroupeeOpenLab(Document):
    def validate(self):
        """Le domaine juge le prix et la liste ; l'adaptateur refuse ce qui vendrait l'offre à moitié (un parcours
        gratuit, un tarif propre, un parcours déjà dans une autre offre active)."""
        offre = OffreGroupee(self.name or self.titre, int(self.prix or 0), tuple(ligne.cours for ligne in self.parcours))
        try:
            offre.valider()
        except OffreInvalide as e:
            frappe.throw(str(e), title="Offre invalide")
        if self.active and (refus := refus_de_l_offre(offre)):
            frappe.throw(refus, title="Offre invalide")
