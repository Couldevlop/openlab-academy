"""Adaptateur : le certificat est réservé aux parcours payants.

Le LMS annonce et délivre un certificat dès que sa case est cochée sur le parcours. Elle suit donc la
gratuité, d'où que celle-ci vienne : du fichier du parcours ou de la console. Un parcours payant garde
le choix de l'administrateur.
"""
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT

CHAMP = "enable_certification"


def accorder(doc, methode=None) -> None:
    """Hook validate d'un parcours : gratuit, il perd le certificat ; redevenu payant, il le retrouve."""
    if doc.get(CHAMP_GRATUIT):
        doc.set(CHAMP, 0)
        return
    avant = doc.get_doc_before_save()
    if avant and avant.get(CHAMP_GRATUIT) and not doc.get("paid_certificate"):
        doc.set(CHAMP, 1)
