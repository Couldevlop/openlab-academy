from frappe.model.document import Document

from openlab_academy.domain.reference_paiement import engendrer

ESSAIS = 5


class DossierPaiementOpenLab(Document):
    def validate(self):
        """Clé portée par un index unique : un seul dossier par apprenant et par parcours, même en concurrence."""
        self.cle = f"{self.apprenant}|{self.cours}"

    def before_insert(self):
        """La référence est posée une seule fois, à la naissance du dossier, et ne change plus.

        Elle voyage avec l'argent : la changer casserait tout versement déjà annoncé sous
        l'ancienne. Le champ est en lecture seule pour la même raison.

        La collision est invraisemblable — trente-deux caractères sur huit places — et c'est l'index
        unique de la base qui en décide, pas ce tirage. Quelques essais suffisent donc à couvrir le
        cas où elle surviendrait tout de même.
        """
        import frappe

        if self.reference:
            return
        for _ in range(ESSAIS):
            candidate = engendrer()
            if not frappe.db.exists(self.doctype, {"reference": candidate}):
                self.reference = candidate
                return
        frappe.throw("Impossible d'attribuer une référence de versement. Réessayez.")
