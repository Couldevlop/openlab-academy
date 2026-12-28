"""Adaptateur de sortie : cohortes du domaine -> doctype LMS Batch."""
import datetime

import frappe
from frappe.utils import getdate

from openlab_academy.domain.cohorte import PLACES_FENETRE, Cohorte
from openlab_academy.infrastructure.depot_dossiers_frappe import ParcoursGratuitsFrappe


def _details_fenetre(debut: datetime.date, fin: datetime.date) -> str:
    """La phrase que l'apprenant lit sur la cohorte-fenêtre ; écrite à la création et à chaque déplacement."""
    return f"<p>Ouvert du {debut:%d/%m/%Y} au {fin:%d/%m/%Y} inclus, à toute heure.</p>"


def cohorte_fenetre(cours: str, champs: tuple[str, ...] = ("name",)):
    """Cohorte-fenêtre d'un parcours : la cohorte publiée à accès libre (places de la fenêtre, jamais celles d'une
    cohorte pilote) qui le porte, la plus récente si plusieurs. Seule sélection, partagée par le rattachement des
    inscrits et les dates de visibilité."""
    lots = frappe.get_all("Batch Course", {"course": cours, "parenttype": "LMS Batch"}, pluck="parent")
    if not lots:
        return None
    trouvees = frappe.get_all("LMS Batch", {"name": ["in", lots], "published": 1, "seat_count": PLACES_FENETRE},
                              list(champs), order_by="start_date desc", limit=1)
    return trouvees[0] if trouvees else None


class DepotCohortesFrappe:
    def __init__(self, formateur: str = "Administrator"):
        self._formateur = formateur

    def trouver(self, titre: str) -> str | None:
        return frappe.db.get_value("LMS Batch", {"title": titre})

    def fenetre_de(self, cours: str) -> str | None:
        """Cohorte-fenêtre du parcours (voir `cohorte_fenetre`)."""
        trouvee = cohorte_fenetre(cours)
        return trouvee.name if trouvee else None

    def dates(self, cohorte: str) -> tuple[datetime.date, datetime.date] | None:
        """Fenêtre actuelle de la cohorte, pour n'écrire que si elle doit bouger."""
        trouvee = frappe.db.get_value("LMS Batch", cohorte, ["start_date", "end_date"], as_dict=True)
        if not trouvee or not trouvee.start_date or not trouvee.end_date:
            return None
        return (getdate(trouvee.start_date), getdate(trouvee.end_date))

    def redater(self, cohorte: str, debut: datetime.date, fin: datetime.date) -> None:
        """Déplace la fenêtre, et la phrase qui l'annonce avec elle.

        Les dates sont écrites deux fois dans une cohorte-fenêtre : dans les champs, et en toutes
        lettres dans le détail que l'apprenant lit. Déplacer les unes sans l'autre laisserait la
        page annoncer des dates que la plateforme n'applique plus.
        """
        frappe.db.set_value("LMS Batch", cohorte, {"start_date": debut, "end_date": fin,
                                                   "batch_details": _details_fenetre(debut, fin)})
        frappe.clear_document_cache("LMS Batch", cohorte)

    def creer(self, cohorte: Cohorte) -> str:
        cours = frappe.db.get_value("LMS Course", {"title": cohorte.cours})
        if not cours:
            raise ValueError(f"cours « {cohorte.cours} » introuvable : publiez les parcours d'abord")
        if cohorte.rythme is None:
            description = "Parcours en vidéo, à votre rythme : quiz, exercices et projet final corrigé sur la plateforme."
            details = _details_fenetre(cohorte.debut, cohorte.fin)
        else:
            description = "Cohorte pilote en soirée : modules hebdomadaires, semaines projet, capstone devant jury."
            details = (f"<p><b>Format {cohorte.rythme.libelle.lower()}</b> — {cohorte.rythme.descriptif}.</p>"
                       f"<p>{cohorte.seances}</p>")
        return frappe.get_doc({
            "doctype": "LMS Batch", "title": cohorte.titre, "published": 1, "medium": "Online",
            "start_date": cohorte.debut, "end_date": cohorte.fin,
            "start_time": cohorte.heure_debut, "end_time": cohorte.heure_fin, "timezone": cohorte.fuseau,
            "description": description, "batch_details": details,
            "instructors": [{"instructor": self._formateur}], "courses": [{"course": cours}],
            "allow_self_enrollment": 1, "seat_count": cohorte.places,
            "certification": int(not ParcoursGratuitsFrappe().gratuit(cours)), "evaluation": 1,
        }).insert(ignore_permissions=True).name
