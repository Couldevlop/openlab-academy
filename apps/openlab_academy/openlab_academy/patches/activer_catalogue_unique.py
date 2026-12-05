"""Sites existants : la case « Catalogue unique » naît cochée, comme sur un site neuf.

Le défaut d'un champ ne vaut que pour un document créé après lui. L'écran de réglages est un *single*
déjà créé sur tout site en service : la case y arrive à zéro, c'est-à-dire décochée, alors que le
domaine, la description du champ et un site neuf disent tous « cochée ». Les treize sous-parcours des
deux filières continueraient de remonter à plat dans la liste du LMS sans que rien ne l'explique.

Le réglage est posé **sans condition**, et c'est voulu : un correctif ne s'exécute qu'une fois par
site, et avant lui la case n'existait pas. Il n'y a donc aucune intention d'administrateur à préserver
— un zéro trouvé en base est celui que la plateforme écrit en créant la colonne, pas un choix. Après
ce passage, la case est à l'administrateur seul : rien ne la reprend.
"""
import frappe

from openlab_academy.infrastructure import reglages_frappe

DOCTYPE = "Reglages OpenLab Academy"
CHAMP = "catalogue_unique"


def execute():
    if not frappe.db.exists("DocField", {"parent": DOCTYPE, "fieldname": CHAMP}):
        return
    frappe.db.set_single_value(DOCTYPE, CHAMP, 1)
    frappe.clear_cache(doctype=DOCTYPE)
    reglages_frappe.appliquer_catalogue_unique()
