"""Adaptateur : les filières persistées en `LMS Program`.

Le doctype vient de l'amont et modélise déjà ce qu'une filière demande : un titre, une publication,
une table ordonnée de cours et une table de membres inscrits. L'écrire à nouveau aurait doublé un
modèle maintenu ailleurs, et privé la vente d'un bloc de la table d'inscriptions qu'elle utilisera.

Ce que `LMS Program` ne porte pas — la clé d'URL, l'introduction, la famille, la teinte — tient
dans des champs personnalisés, posés comme le dépôt pose déjà `ol_domaine` sur un parcours.

**Le programme reste `published = 0` en amont, et c'est délibéré.** `lms.lms.utils.enroll_in_program`
est exposé au web et ne vérifie qu'une chose : que le programme soit publié. N'importe quel
utilisateur connecté pourrait donc se déclarer membre de la filière sans passer par la facturation.
L'adhésion ne donne pas accès aux cours — elle ne crée pas de `LMS Enrollment` — mais elle
accumulerait des adhésions non payées que la vente d'un bloc, le jour où elle arrivera, prendrait
pour des achats. La visibilité de notre page se lit donc sur `ol_publiee`, un champ à nous, et le
drapeau de l'amont reste baissé jusqu'à ce qu'une inscription payante existe.
"""
import frappe

from openlab_academy.domain.filiere import Filiere
from openlab_academy.infrastructure import ressources_frappe
from openlab_academy.infrastructure.champs_frappe import champ_personnalise

DOCTYPE = "LMS Program"
CLE = "ol_cle"
INTRODUCTION = "ol_introduction"
DOMAINE = "ol_domaine"
TEINTE = "ol_teinte"
COUVERTURE = "ol_couverture"
IMAGE = "ol_image"  # adresse publique du fichier joint
PUBLIEE = "ol_publiee"  # visibilité de *notre* page ; voir la note du module

CHAMPS = (
    (CLE, {"fieldtype": "Data", "label": "Clé d'URL", "unique": 1,
           "description": "Identifiant de la filière dans son adresse publique, /filiere/<clé>."}),
    (INTRODUCTION, {"fieldtype": "Small Text", "label": "Introduction", "insert_after": CLE}),
    (DOMAINE, {"fieldtype": "Link", "label": "Domaine", "options": "Domaine OpenLab",
               "insert_after": INTRODUCTION}),
    (TEINTE, {"fieldtype": "Data", "label": "Teinte de carte", "insert_after": DOMAINE}),
    (COUVERTURE, {"fieldtype": "Data", "label": "Couverture", "insert_after": TEINTE}),
    (IMAGE, {"fieldtype": "Data", "label": "Adresse de la couverture", "read_only": 1,
             "insert_after": COUVERTURE,
             "description": "Renseignée par la publication. `LMS Program` n'a pas de champ "
                            "image, et l'adresse porte l'empreinte du contenu."}),
    (PUBLIEE, {"fieldtype": "Check", "label": "Filière visible au catalogue", "default": "0",
               "insert_after": IMAGE,
               "description": "Visibilité de la page /filiere/<clé>. Distincte de « published », "
                              "que le LMS ouvrirait à l'adhésion directe sans facturation."}),
)


def preparer() -> None:
    """Pose les champs personnalisés de la filière. Idempotent, comme toute migration."""
    for nom, proprietes in CHAMPS:
        champ_personnalise(DOCTYPE, nom, proprietes)


class DepotFilieresFrappe:
    """Persistance d'une filière. Les écritures passent toutes par `ignore_permissions` :
    le seed tourne en tâche d'administration, hors de toute session utilisateur."""

    def trouver(self, cle: str) -> str | None:
        return frappe.db.get_value(DOCTYPE, {CLE: cle}, "name")

    def cours_de(self, cles) -> dict:
        """Les parcours publiés correspondant à ces clés de fichier.

        L'appariement se fait sur le titre, parce que c'est la seule chose qu'un parcours livré et
        son cours en base partagent : le nom du cours est un identifiant slugué par le LMS, et la
        clé de fichier n'existe pas en base. Le titre, lui, est écrit dans le YAML et recopié tel
        quel à la création.
        """
        from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

        titres = {}
        for fichier, parcours in zip(sorted(PARCOURS_DIR.glob("*.yaml")),
                                     charger_dossier(PARCOURS_DIR)):
            titres[fichier.stem] = parcours.title

        trouves = {}
        for cle in cles:
            titre = titres.get(cle)
            if not titre:
                continue
            nom = frappe.db.get_value("LMS Course", {"title": titre, "published": 1}, "name")
            if nom:
                trouves[cle] = nom
        return trouves

    def _champs(self, filiere: Filiere) -> dict:
        return {CLE: filiere.cle, INTRODUCTION: filiere.introduction,
                DOMAINE: filiere.domaine, TEINTE: filiere.teinte,
                COUVERTURE: filiere.couverture, PUBLIEE: 1}

    def creer(self, filiere: Filiere, cours: list) -> str:
        doc = frappe.get_doc({
            "doctype": DOCTYPE, "title": filiere.titre,
            "published": 0,  # voir la note du module : l'adhésion directe contournerait le paiement
            "enforce_course_order": 0,  # chaque sous-parcours se suit seul : c'est le principe
            "program_courses": [{"course": c} for c in cours],
            **self._champs(filiere),
        })
        doc.insert(ignore_permissions=True)
        return doc.name

    def remplacer(self, identifiant: str, filiere: Filiere, cours: list) -> str:
        """Met la filière à jour, et rend son identifiant, qui a pu changer.

        `LMS Program` se nomme d'après son titre (`autoname: field:title`), et Frappe réaligne le
        titre sur le nom à chaque enregistrement : écrire `doc.title` ne suffit donc pas, le titre
        revient à sa valeur d'origine au `save` suivant. Seul un renommage fait suivre un
        changement de titre, et c'est pour cela que cette méthode rend l'identifiant à jour plutôt
        que rien : l'appelant en a besoin pour la suite, notamment pour joindre la couverture.
        """
        if identifiant != filiere.titre:
            # La fonction du modèle, et non le raccourci `frappe.rename_doc` : seule la première
            # accepte `ignore_permissions`, dont le semis a besoin puisqu'il tourne hors session.
            from frappe.model.rename_doc import rename_doc

            rename_doc(DOCTYPE, identifiant, filiere.titre,
                       force=True, ignore_permissions=True, show_alert=False)
            identifiant = filiere.titre

        doc = frappe.get_doc(DOCTYPE, identifiant)
        doc.title = filiere.titre
        doc.published = 0
        for champ, valeur in self._champs(filiere).items():
            doc.set(champ, valeur)
        doc.set("program_courses", [{"course": c} for c in cours])
        doc.save(ignore_permissions=True)
        return doc.name

    def joindre_couverture(self, identifiant: str, nom: str) -> None:
        """Joint le fichier et retient son adresse.

        `LMS Program` n'a pas de champ `image` : l'adresse est donc gardée dans un champ à nous.
        Elle porte l'empreinte du contenu, de sorte qu'une couverture redessinée ne reste pas en
        cache dans les navigateurs.
        """
        adresse = ressources_frappe.joindre_couverture(identifiant, nom, doctype=DOCTYPE)
        frappe.db.set_value(DOCTYPE, identifiant, IMAGE, adresse, update_modified=False)
