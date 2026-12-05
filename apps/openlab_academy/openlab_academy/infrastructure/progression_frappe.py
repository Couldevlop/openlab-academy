"""Adaptateur : ce qu'une séance publiée exige, et où en est l'apprenant, lus en base.

Tout est lu sur les documents publiés, jamais dans le YAML : une séance retouchée dans la console
ne porte plus ce que le fichier annonce, et c'est ce que l'apprenant a sous les yeux qui fait foi.
"""
import frappe

from openlab_academy.domain.parcours import Evaluations

DOCTYPE_AVIS = "Avis Lecon OpenLab"
QUIZ = "LMS Quiz"
DEVOIR = "LMS Assignment"
# Le LMS range la mise en situation dans le même doctype que le livrable : les deux sont des rendus
# corrigés à la main. Leur titre les distingue, et c'est tout ce qui les distingue.
PREFIXE_LIVRABLE = "Livrable "


def _pieces(lecon: str, sorte: str | None = None) -> list[str]:
    """Les évaluations que la séance publiée demande **à l'apprenant**.

    `instructor_only` est écarté : une pièce réservée au formateur n'est pas visible de l'apprenant,
    et l'exiger de lui fermerait la leçon sans qu'aucun écran ne lui dise quoi faire.
    """
    filtres = {"parent": lecon, "parenttype": "Course Lesson", "instructor_only": 0}
    if sorte:
        filtres["assessment_type"] = sorte
    return [l.assessment_name for l in
            frappe.get_all("LMS Lesson Assessment", filtres, ["assessment_name"])]


class DepotProgressionFrappe:
    def evaluations_de(self, lecon: str) -> Evaluations:
        quiz, rendu = bool(_pieces(lecon, QUIZ)), bool(_pieces(lecon, DEVOIR))
        if quiz and rendu:
            return Evaluations.COMPLETES
        if quiz:
            return Evaluations.QUIZ
        if rendu:
            return Evaluations.LIVRABLE
        return Evaluations.AUCUNE

    def meilleur_score(self, apprenant: str, lecon: str) -> int | None:
        """Le **meilleur** des essais, pas le dernier.

        Un apprenant qui réussit à 100 % puis rejoue le quiz pour réviser et le rate ne doit pas
        perdre une leçon déjà acquise.
        """
        quiz = _pieces(lecon, QUIZ)
        if not quiz:
            return None
        scores = frappe.get_all("LMS Quiz Submission",
                                {"quiz": ("in", quiz), "member": apprenant}, pluck="percentage")
        return max((int(s or 0) for s in scores), default=None)

    def livrable_depose(self, apprenant: str, lecon: str) -> bool:
        """Un rendu existe pour chacun des devoirs de la séance.

        « Chacun » et pas « au moins un » : une séance complète porte le livrable et la mise en
        situation, et n'en rendre qu'un laisserait l'autre indéfiniment en souffrance.
        """
        devoirs = _pieces(lecon, DEVOIR)
        if not devoirs:
            return True
        rendus = set(frappe.get_all("LMS Assignment Submission",
                                    {"assignment": ("in", devoirs), "member": apprenant},
                                    pluck="assignment"))
        return all(d in rendus for d in devoirs)

    def avis_depose(self, apprenant: str, lecon: str) -> bool:
        return bool(frappe.db.exists(DOCTYPE_AVIS, {"apprenant": apprenant, "lecon": lecon}))


def notes_du_parcours(apprenant: str, cours: str) -> tuple[int, int]:
    """(livrables déclarés, notes publiées) pour le palier entre sous-parcours.

    Les livrables **déclarés** par le parcours, pas ceux qui ont été déposés : compter les dépôts
    ferait du fait de ne rien rendre un raccourci vers le sous-parcours suivant.

    « Not Applicable » compte comme publiée : c'est une décision de correcteur, pas une attente.
    """
    declares = frappe.db.count(DEVOIR, {"course": cours})
    publiees = frappe.db.count("LMS Assignment Submission",
                               {"course": cours, "member": apprenant,
                                "status": ("in", ("Pass", "Fail", "Not Applicable"))})
    return declares, publiees
