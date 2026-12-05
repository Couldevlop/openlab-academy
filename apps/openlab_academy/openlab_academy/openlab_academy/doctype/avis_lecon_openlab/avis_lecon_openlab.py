"""L'avis qu'un apprenant laisse sur une séance, avant de passer à la suivante.

Un document par apprenant et par leçon : c'est la leçon qu'on évalue, pas le parcours. Le LMS a bien
un `LMS Course Review`, mais il porte sur le parcours entier et n'aurait rien dit de la séance.

Les étoiles sont un entier de 1 à 5, et non le champ `Rating` du LMS, qui range la note en fraction
entre 0 et 1 : une note relue dans un export y devient 0,8 au lieu de 4, et personne ne sait plus
si c'est une note ou un taux.
"""
import frappe
from frappe.model.document import Document

from openlab_academy.domain.progression import ETOILES_MAX, ETOILES_MIN, valider_etoiles


class AvisLeconOpenLab(Document):
    def validate(self):
        # La borne est tenue ici aussi, et pas seulement à l'entrée de l'API : un avis posé par un
        # script, un import ou la console passerait à côté de la vérification du point d'entrée.
        self.etoiles = valider_etoiles(self.etoiles)
        if frappe.db.exists("Avis Lecon OpenLab",
                            {"apprenant": self.apprenant, "lecon": self.lecon,
                             "name": ("!=", self.name or "")}):
            frappe.throw(f"Cet apprenant a déjà noté cette leçon (de {ETOILES_MIN} à {ETOILES_MAX}).")
