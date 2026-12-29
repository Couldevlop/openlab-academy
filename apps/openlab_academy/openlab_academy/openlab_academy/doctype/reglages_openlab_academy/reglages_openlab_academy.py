import frappe
from frappe.model.document import Document

from openlab_academy.domain.reglages import ReglagesInvalides
from openlab_academy.entrypoints import lancement
from openlab_academy.infrastructure.reglages_frappe import (appliquer_catalogue_unique,
                                                            appliquer_progression_verrouillee)
from openlab_academy.infrastructure.reglages_source_frappe import vers_domaine


class ReglagesOpenLabAcademy(Document):
    def validate(self):
        """Les invariants du domaine s'appliquent à toute modification faite dans l'écran."""
        try:
            vers_domaine(self)
        except ReglagesInvalides as e:
            frappe.throw(str(e), title="Réglages incohérents")

    def on_update(self):
        """Ce que l'écran change doit prendre effet en le quittant, pas à la migration suivante.

        La date d'ouverture, et la fenêtre du parcours de lancement qui la suit.

        Le crochet ne fait rien de plus que composer : la décision est dans le cas d'usage, et
        l'écriture dans l'adaptateur. Sans lui, la date n'était réglable qu'avant la première
        ouverture, puisque l'ouverture d'une cohorte existante est volontairement sans effet.
        """
        # Catalogue unique : la case commande une redirection de Website Settings. Sans ce report, elle
        # n'aurait d'effet qu'à la migration suivante — un réglage qui ne règle rien au moment où on le coche.
        if self.has_value_changed("catalogue_unique"):
            appliquer_catalogue_unique()
        if self.has_value_changed("progression_verrouillee"):
            appliquer_progression_verrouillee()
        if not (self.has_value_changed("ouverture_lancement") or self.has_value_changed("fermeture_lancement")):
            return
        lancement.appliquer_ouverture_reglee(commit=False)
