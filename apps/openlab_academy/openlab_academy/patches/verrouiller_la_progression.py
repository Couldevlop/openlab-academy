"""Sites existants : la case « Progression verrouillée » naît cochée, et se reporte sur les parcours.

Le défaut d'un champ ne vaut que pour un document créé après lui : sur un site en service, l'écran
de réglages existe déjà, et la case y arriverait à zéro quand le domaine et un site neuf disent
cochée. Le verrou est posé **sans condition** parce qu'un correctif ne passe qu'une fois et qu'avant
lui la case n'existait pas : un zéro trouvé en base est celui que la plateforme écrit en créant la
colonne, pas un choix d'administrateur.

Rien n'est retiré à personne. Le verrou natif du LMS laisse ouvertes les leçons déjà terminées, donc
un apprenant en cours de parcours ne perd aucun accès ; seule la prochaine lui demande désormais son
quiz, son livrable et son avis.
"""
import frappe

from openlab_academy.infrastructure import reglages_frappe

DOCTYPE = "Reglages OpenLab Academy"
CHAMP = "progression_verrouillee"


def execute():
    if not frappe.db.exists("DocField", {"parent": DOCTYPE, "fieldname": CHAMP}):
        return
    frappe.db.set_single_value(DOCTYPE, CHAMP, 1)
    frappe.clear_cache(doctype=DOCTYPE)
    reglages_frappe.appliquer_progression_verrouillee()
