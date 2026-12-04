"""Point d'entrée : l'apprenant note la séance qu'il vient de finir, avant de passer à la suivante.

Un avis par apprenant et par leçon, de une à cinq étoiles. Le popup qui l'appelle s'ouvre quand le
travail est fait et que lui seul manque ; cette règle est rejouée ici, parce qu'un point d'entrée qui
croit son navigateur n'est pas un point d'entrée.
"""
import frappe
from frappe import _

from openlab_academy.application.achevement import AutoriserAchevement, seance_suivante
from openlab_academy.domain.progression import (AVIS, POINTS, AvisInvalide, valider_etoiles,
                                                valider_points)
from openlab_academy.entrypoints import lms
from openlab_academy.infrastructure import contenus_parcours_frappe as contenus
from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.progression_frappe import DOCTYPE_AVIS, DepotProgressionFrappe


@frappe.whitelist()
def noter_lecon(lecon: str, etoiles, points=None) -> dict:
    """Enregistre l'avis, ou dit pourquoi il est refusé.

    L'apprenant vient de la session, jamais du corps de la requête : sans cela, n'importe quel
    inscrit noterait à la place d'un autre, et le bouton de sa leçon s'allumerait tout seul.
    """
    apprenant = frappe.session.user
    if apprenant == "Guest":
        raise frappe.PermissionError(_("Connectez-vous pour laisser un avis."))
    if not isinstance(lecon, str) or not frappe.db.exists("Course Lesson", lecon):
        frappe.throw(_("Leçon inconnue."))

    cours = contenus.cours_de_la_lecon(lecon)
    # Les refus que l'apprenant subit déjà ailleurs valent ici : un parcours fermé, caché ou impayé
    # ne reçoit pas davantage d'avis qu'il ne livre de leçons.
    lms._refuser(cours)
    if not frappe.db.exists("LMS Enrollment", {"course": cours, "member": apprenant}):
        raise frappe.PermissionError(_("Inscrivez-vous au parcours pour laisser un avis."))

    try:
        note = valider_etoiles(etoiles)
        # Le corps arrive en JSON, donc la liste arrive en liste ; un envoi en formulaire la
        # porterait en texte. On accepte les deux plutôt que de perdre l'avis sur une forme.
        coches = valider_points(frappe.parse_json(points) if isinstance(points, str) else points)
    except AvisInvalide as refus:
        frappe.throw(str(refus))

    # L'avis vient après la séance, jamais avant : demandé trop tôt, il recueille une humeur —
    # l'apprenant note l'énervement d'un quiz raté, pas la leçon.
    #
    # La preuve demandée est « Complete », et elle seule. Terminer exige déjà le travail fait
    # (`_exiger_achevement`), si bien que la progression écrite vaut travail accompli. Redemander ici
    # le détail du travail rouvrirait un piège : une leçon terminée avant que cette règle existe
    # serait « Complete » sans que son quiz l'ait été, son avis deviendrait impossible à déposer, et
    # la leçon suivante resterait fermée à jamais. On s'en tient donc au fait, pas à sa reconstitution.
    if not frappe.db.exists("LMS Course Progress",
                            {"lesson": lecon, "member": apprenant, "status": "Complete"}):
        frappe.throw(_("Terminez d'abord cette leçon."))

    if frappe.db.exists(DOCTYPE_AVIS, {"apprenant": apprenant, "lecon": lecon}):
        return {"etoiles": frappe.db.get_value(DOCTYPE_AVIS,
                                               {"apprenant": apprenant, "lecon": lecon}, "etoiles"),
                "deja": True}
    frappe.get_doc({"doctype": DOCTYPE_AVIS, "apprenant": apprenant, "lecon": lecon,
                    "cours": cours, "etoiles": note,
                    "donne_le": frappe.utils.now_datetime(),
                    # Une case par proposition : l'équipe les compte et les croise depuis la console,
                    # sans rien écrire. Ce qui reste à zéro est ce qui est à reprendre.
                    **{"point_" + code: int(code in coches) for code, _ in POINTS},
                    }).insert(ignore_permissions=True)
    return {"etoiles": note, "deja": False}


@frappe.whitelist()
def etat_de_la_seance(cours: str, chapitre, numero) -> dict:
    """Ce que la page doit afficher sous la séance : l'état de son travail, et où mène la suite.

    Le navigateur n'a que les numéros de l'adresse. C'est au serveur de dire de quelle séance il
    s'agit, ce qu'il lui manque, et quelle adresse vient après : lui faire deviner l'ordre des
    chapitres reviendrait à le laisser décider de ce qui s'ouvre.

    Rendu muet plutôt qu'en erreur quand la séance n'existe pas ou que le visiteur n'a rien à y
    voir : cet appel ne sert qu'à dessiner un bouton, et un bouton absent vaut mieux qu'une page
    en échec.
    """
    vide = {"manques": [], "travail_acheve": False, "suivante": "", "titre_suivante": ""}
    apprenant = frappe.session.user
    if apprenant == "Guest" or not isinstance(cours, str) or not cours:
        return vide
    try:
        rang_chapitre, rang_lecon = int(chapitre), int(numero)
    except (TypeError, ValueError):
        return vide
    # Le refus vient **avant** toute lecture du parcours. Un parcours ferme, cache ou impaye ne
    # dit pas davantage ici qu'ailleurs : sans cela, cet appel repondait a qui devinait un nom de
    # parcours, et rendait a la fois les titres de ses lecons et l'etat d'avancement d'autrui.
    lms._refuser(cours)
    if not frappe.db.exists("LMS Enrollment", {"course": cours, "member": apprenant}):
        return vide

    lecon = contenus.lecon_numerotee(cours, rang_chapitre, rang_lecon)
    if not lecon:
        return vide

    restant = AutoriserAchevement(DepotProgressionFrappe(),
                                  reglages_source_frappe.charger().score_min).manques(apprenant, lecon)
    travail = [m for m in restant if m != AVIS]
    suivante = seance_suivante(contenus.seances_ordonnees(cours), lecon) or ""
    titre = ""
    if suivante:
        nom = dict((adresse, nom) for adresse, nom in contenus.seances_ordonnees(cours)).get(suivante)
        titre = (frappe.db.get_value("Course Lesson", nom, "title") or "") if nom else ""
    return {"manques": list(travail), "travail_acheve": not travail,
            "suivante": suivante, "titre_suivante": titre}


@frappe.whitelist()
def etat_de_la_lecon(lecon: str) -> dict:
    """Ce qui reste à faire sur cette leçon : le navigateur en déduit le bouton et le popup.

    Rendu par le serveur, et non calculé dans la page : le navigateur ne sait pas ce qu'une séance
    exige, et le lui faire deviner reviendrait à le laisser décider.
    """
    apprenant = frappe.session.user
    if apprenant == "Guest" or not isinstance(lecon, str) or not frappe.db.exists("Course Lesson", lecon):
        return {"manques": [], "travail_acheve": False, "avis_requis": False}
    cours = contenus.cours_de_la_lecon(lecon)
    lms.refuser_visibilite(cours)
    restant = AutoriserAchevement(DepotProgressionFrappe(),
                                  reglages_source_frappe.charger().score_min).manques(apprenant, lecon)
    return {"manques": list(restant),
            "travail_acheve": not [m for m in restant if m != AVIS],
            "avis_requis": AVIS in restant}
