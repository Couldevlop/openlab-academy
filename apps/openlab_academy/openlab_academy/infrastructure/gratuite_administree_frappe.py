"""Adaptateur : la gratuité d'un parcours, décidée dans l'administration et non dans son fichier.

La case « Parcours gratuit (MOOC) » arrive du fichier du parcours, qui la repose à chaque
publication. C'est le bon défaut pour un parcours qui naît gratuit, mais pas une règle tenable :
la gratuité est une décision commerciale, révisable, et c'est l'administration qui la prend.

D'où cette marque, posée dès que la case change hors publication. Tant qu'elle est là, la
publication n'écrit plus la gratuité : elle laisse la décision de l'administration en place. Un
administrateur qui la décoche rend la main au fichier, exactement comme pour une séance retouchée
dans l'application (`retouches_frappe`). Rien n'est deviné : sans marque, la règle d'avant
s'applique telle quelle.
"""
import frappe

from openlab_academy.infrastructure import retouches_frappe
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT

PARCOURS = "LMS Course"
CHAMP = "gratuite_decidee_ici"  # Check : la publication ne touche plus à la case de gratuité


def decidee(cours_id: str) -> bool:
    """Vrai si l'administration a décidé de la gratuité de ce parcours."""
    return bool(frappe.db.get_value(PARCOURS, cours_id, CHAMP))


def marquer(doc, methode=None) -> None:
    """Hook on_update d'un parcours : marque celui dont la case de gratuité vient de changer.

    La publication est muette ici (elle travaille sous le drapeau de `retouches_frappe`), et une
    création ne décide rien : un parcours qui naît gratuit le doit à son fichier.
    """
    if frappe.flags.get(retouches_frappe.DRAPEAU) or doc.get(CHAMP):
        return
    avant = doc.get_doc_before_save()
    if avant is None or int(avant.get(CHAMP_GRATUIT) or 0) == int(doc.get(CHAMP_GRATUIT) or 0):
        return
    doc.db_set(CHAMP, 1, update_modified=False)
