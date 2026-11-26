import frappe
from frappe.model.document import Document

from openlab_academy.domain.reglages import ReglagesInvalides
from openlab_academy.entrypoints import lancement
from openlab_academy.infrastructure.reglages_source_frappe import vers_domaine


class ReglagesOpenLabAcademy(Document):
    def validate(self):
        """Les invariants du domaine s'appliquent à toute modification faite dans l'écran."""
        try:
            vers_domaine(self)
        except ReglagesInvalides as e:
            frappe.throw(str(e), title="Réglages incohérents")

    def on_update(self):
        """La date d'ouverture change ici, et la fenêtre du parcours de lancement la suit.

        Le crochet ne fait rien de plus que composer : la décision est dans le cas d'usage, et
        l'écriture dans l'adaptateur. Sans lui, la date n'était réglable qu'avant la première
        ouverture, puisque l'ouverture d'une cohorte existante est volontairement sans effet.
        """
        if not self.has_value_changed("ouverture_lancement"):
            return
        lancement.appliquer_ouverture_reglee(commit=False)
