"""Hooks Frappe after_install / after_migrate : réglages, rôles, case « Parcours gratuit », publication des
parcours, passage au parcours de lancement et sa cohorte."""
import frappe

from openlab_academy.domain.reglages import TITRE_LANCEMENT, TITRES_LANCEMENT
from openlab_academy.entrypoints import cohorte, lancement, seed
from openlab_academy.infrastructure import depot_filieres_frappe
from openlab_academy.infrastructure import comptes_frappe
from openlab_academy.infrastructure import deuxieme_facteur_frappe
from openlab_academy.infrastructure.champs_frappe import champ_personnalise
from openlab_academy.infrastructure import gratuite_administree_frappe
from openlab_academy.infrastructure import vitrine_frappe
from openlab_academy.infrastructure import (domaines_frappe, parties_frappe, reglages_evaluation_frappe,
                                            reglages_frappe, reglages_source_frappe)
from openlab_academy.infrastructure.retouches_frappe import CHAMP as CHAMP_RETOUCHE
from openlab_academy.infrastructure.retouches_frappe import SUIVIS
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.depot_ouvertures_frappe import CHAMP_DELAI
from openlab_academy.infrastructure.visibilite_frappe import CHAMP_LIMITE, CHAMP_VIDEO

ROLE_INTENDANT = "Intendant OpenLab"
PARCOURS = "LMS Course"
DOCTYPE_REGLAGES = reglages_source_frappe.DOCTYPE


def preparer_roles() -> None:
    """Rôle de l'intendant (suivi des paiements), créé s'il manque, et choix du parcours d'un tarif."""
    if not frappe.db.exists("Role", ROLE_INTENDANT):
        frappe.get_doc({"doctype": "Role", "role_name": ROLE_INTENDANT, "desk_access": 1}).insert(
            ignore_permissions=True)
    _choix_des_parcours()


def _choix_des_parcours() -> None:
    """L'intendant saisit les tarifs : le champ « Parcours » cherche dans LMS Course. Droit « select » seul (liste
    des noms dans un champ lien), sans lecture des parcours ; les droits standard sont d'abord recopiés, Frappe
    n'appliquant plus que les droits personnalisés dès qu'il en existe un."""
    from frappe.permissions import setup_custom_perms

    if frappe.db.exists("Custom DocPerm", {"parent": PARCOURS, "role": ROLE_INTENDANT, "permlevel": 0}):
        return
    setup_custom_perms(PARCOURS)
    frappe.get_doc({"doctype": "Custom DocPerm", "parent": PARCOURS, "parenttype": "DocType",
                    "parentfield": "permissions", "role": ROLE_INTENDANT, "permlevel": 0, "select": 1,
                    "read": 0}).insert(ignore_permissions=True)
    frappe.clear_cache(doctype=PARCOURS)


ADMINISTRATEUR = "System Manager"
NIVEAU_GRATUIT = 1  # niveau de droits de la case : l'administrateur seul la lit et l'écrit


def preparer_parcours_gratuits() -> None:
    """Case « Parcours gratuit (MOOC) » du formulaire des parcours, en tête de la section des prix, réservée à
    l'administrateur (niveau 1) : ni le créateur du parcours, ni le modérateur, ni l'intendant ne la modifient.
    Propriétés remises à jour sur un site où la case existe déjà."""
    from frappe.permissions import setup_custom_perms

    champ_personnalise(PARCOURS, CHAMP_GRATUIT, {
        "fieldtype": "Check", "label": "Parcours gratuit (MOOC)", "default": "0",
        "insert_after": "pricing_section", "permlevel": NIVEAU_GRATUIT,
        "description": "Aucun paiement : ni tarif, ni échéancier, ni rappel, ni blocage."})
    champ_personnalise(PARCOURS, gratuite_administree_frappe.CHAMP, {
        "fieldtype": "Check", "label": "Gratuité décidée ici", "default": "0",
        "insert_after": CHAMP_GRATUIT, "permlevel": NIVEAU_GRATUIT,
        "description": "Cochée dès que la case ci-dessus change ici : la publication du fichier du parcours "
                       "ne la touche plus. Décochez-la pour que le fichier reprenne la main."})
    if not frappe.db.exists("Custom DocPerm", {"parent": PARCOURS, "role": ADMINISTRATEUR,
                                               "permlevel": NIVEAU_GRATUIT}):
        setup_custom_perms(PARCOURS)
        frappe.get_doc({"doctype": "Custom DocPerm", "parent": PARCOURS, "parenttype": "DocType",
                        "parentfield": "permissions", "role": ADMINISTRATEUR, "permlevel": NIVEAU_GRATUIT,
                        "read": 1, "write": 1}).insert(ignore_permissions=True)
    frappe.clear_cache(doctype=PARCOURS)


def preparer_champs_lancement() -> None:
    """Case « Accès limité aux dates de la cohorte » des parcours (niveau administrateur, comme la case gratuite)
    et emplacement vidéo des leçons, hors du contenu republié. Aucune validation du lien ici : le filtrage se fait
    à l'affichage."""
    champ_personnalise(PARCOURS, CHAMP_LIMITE, {
        "fieldtype": "Check", "label": "Accès limité aux dates de la cohorte", "default": "0",
        "insert_after": gratuite_administree_frappe.CHAMP, "permlevel": NIVEAU_GRATUIT})
    champ_personnalise(PARCOURS, CHAMP_DELAI, {
        "fieldtype": "Int", "label": "Délai avant les exercices (minutes)", "default": "-1",
        "insert_after": CHAMP_LIMITE, "permlevel": NIVEAU_GRATUIT,
        "description": "Temps d'étude exigé entre l'ouverture d'une leçon de ce parcours et l'accès à ses "
                       "exercices. 0 : exercices ouverts avec la leçon. -1 : appliquer le délai réglé pour "
                       "la plateforme entière."})
    for doctype in SUIVIS:
        champ_personnalise(doctype, CHAMP_RETOUCHE, {
            "fieldtype": "Check", "label": "Retouché dans l'application", "default": "0",
            "insert_after": "title",
            "description": "Cochée automatiquement dès qu'une retouche est enregistrée ici : la republication "
                           "du fichier de parcours laisse alors cette pièce telle quelle. Décochez-la pour que "
                           "le fichier reprenne la main à la prochaine publication."})
        frappe.clear_cache(doctype=doctype)
    champ_personnalise("Course Lesson", CHAMP_VIDEO, {
        "fieldtype": "Attach", "label": "Vidéo de la leçon", "insert_after": "title",
        "description": "Lien YouTube, Vimeo ou fichier vidéo ; affichée en tête de la leçon."})
    frappe.clear_cache(doctype=PARCOURS)
    frappe.clear_cache(doctype="Course Lesson")


def preparer_lancement(commit: bool = True) -> None:
    """Passe le site au parcours de lancement, une seule fois : l'écran de réglages en garde la trace
    (« lancement_initialise ») et le choix de l'administrateur survit ensuite aux migrations."""
    doc = frappe.get_single(DOCTYPE_REGLAGES)
    if doc.lancement_initialise:
        return
    doc.update({"parcours_pilote": TITRE_LANCEMENT, "phase_lancement": 1, "lancement_initialise": 1})
    # Les quatre parties de la filière, et non le seul pilote : la phase de lancement cache tout ce
    # qu'elle n'énumère pas, et un apprenant qui finit la partie I doit voir la suivante.
    noms = [n for n in (frappe.db.get_value("LMS Course", {"title": t}) for t in TITRES_LANCEMENT)
            if n]
    doc.set("parcours_lancement", [{"cours": n} for n in noms])
    doc.save(ignore_permissions=True)
    cohorte.ouvrir_pilote(commit=commit)


LECON = "Course Lesson"


def preparer_contenu_long() -> None:
    """Élargit la colonne du contenu des leçons, que l'application LMS déclare en Text, donc 65 535 octets.

    Une séance de ce parcours, avec ses tableaux, ses figures et ses extraits de code, dépasse cette limite :
    MariaDB refuse l'insertion (« Data too long for column 'content' ») et c'est tout le parcours qui échoue
    à la publication, sans que rien ne le laisse prévoir au moment de la rédaction. Le type est changé par un
    « Property Setter », le mécanisme prévu par Frappe pour personnaliser le champ d'une application tierce :
    la migration le respecte, là où un ALTER TABLE à la main serait défait au prochain `bench migrate`.
    """
    from frappe.custom.doctype.property_setter.property_setter import make_property_setter

    champ = frappe.get_meta(LECON).get_field("content")
    if champ is None or champ.fieldtype == "Long Text":
        return
    make_property_setter(LECON, "content", "fieldtype", "Long Text", "Select",
                         for_doctype=False, validate_fields_for_doctype=False)
    frappe.clear_cache(doctype=LECON)
    frappe.db.updatedb(LECON)


def after_install(commit: bool = True) -> None:
    reglages_source_frappe.initialiser()
    reglages_evaluation_frappe.preparer()
    preparer_roles()
    deuxieme_facteur_frappe.preparer()
    comptes_frappe.preparer()
    preparer_parcours_gratuits()
    domaines_frappe.preparer()
    domaines_frappe.preparer_champ()
    preparer_champs_lancement()
    preparer_contenu_long()
    # Les champs de la filière avant le seed, qui les écrit : un site non migré répondrait sinon
    # 500 sur /parcours, faute de colonne `ol_cle`, au lieu de se passer de filière.
    depot_filieres_frappe.preparer()
    reglages_frappe.appliquer()
    # la FAQ de l'accueil, préremplie une fois puis laissée à la console
    vitrine_frappe.preparer()
    seed.run(commit=commit)
    # Le verrou de progression se pose APRES le semis : `enforce_lesson_completion` vit sur le
    # parcours, et republier un parcours le remet a zero. Pose avant, il etait efface par la
    # republication sans un mot — la case restait cochee dans la console pendant que les parcours,
    # eux, ne verrouillaient plus rien.
    reglages_frappe.appliquer_progression_verrouillee()
    # leçons publiées avant les parties, ou qu'une cohorte en cours interdit de republier : leurs rubriques sont
    # découpées depuis le contenu en base, pour qu'elles s'éditent une par une sans rien changer à l'affichage
    parties_frappe.rattraper()
    if commit:
        frappe.db.commit()
    preparer_lancement(commit=commit)


def after_migrate(commit: bool = True) -> None:
    """Republie les parcours à chaque migration : un YAML modifié arrive en base sans commande manuelle. Le retrait
    des parcours dont la fenêtre est close vient en dernier : la republication les remettait au catalogue."""
    reglages_source_frappe.initialiser()
    reglages_evaluation_frappe.preparer()
    preparer_roles()
    deuxieme_facteur_frappe.preparer()
    comptes_frappe.preparer()
    preparer_parcours_gratuits()
    domaines_frappe.preparer()
    domaines_frappe.preparer_champ()
    preparer_champs_lancement()
    preparer_contenu_long()
    # Les champs de la filière avant le seed, qui les écrit : un site non migré répondrait sinon
    # 500 sur /parcours, faute de colonne `ol_cle`, au lieu de se passer de filière.
    depot_filieres_frappe.preparer()
    reglages_frappe.appliquer()
    # la FAQ de l'accueil, préremplie une fois puis laissée à la console
    vitrine_frappe.preparer()
    seed.run(commit=commit)
    # Le verrou de progression se pose APRES le semis : `enforce_lesson_completion` vit sur le
    # parcours, et republier un parcours le remet a zero. Pose avant, il etait efface par la
    # republication sans un mot — la case restait cochee dans la console pendant que les parcours,
    # eux, ne verrouillaient plus rien.
    reglages_frappe.appliquer_progression_verrouillee()
    # leçons publiées avant les parties, ou qu'une cohorte en cours interdit de republier : leurs rubriques sont
    # découpées depuis le contenu en base, pour qu'elles s'éditent une par une sans rien changer à l'affichage
    parties_frappe.rattraper()
    if commit:
        frappe.db.commit()
    preparer_lancement(commit=commit)
    lancement.retirer_parcours_echus(commit=commit)
