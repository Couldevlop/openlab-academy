"""Archives livrées avec l'application, jointes à une leçon en fichier privé.

Un fichier privé de leçon n'est servi que par le contrôle des médias (`entrypoints/lms.py: serve_resource`) : le
parcours doit être ouvert, visible et non bloqué pour le membre, et la leçon accessible. L'archive hérite donc de la
visibilité du parcours sans nouveau point d'entrée.
"""
import hashlib
import pathlib

import frappe

DOSSIER = pathlib.Path(__file__).resolve().parents[1] / "data" / "ressources"
# champ cité : le LMS réserve un fichier à l'équipe quand le champ est vide ou réservé aux instructeurs
CHAMP = "content"
# suffixe que la plateforme ajoute à un nom de fichier déjà pris : des chiffres hexadécimaux
HEXA = "0123456789abcdef"


class RessourceInconnue(FileNotFoundError):
    """L'archive demandée n'est pas livrée avec l'application."""


def chemin(nom: str) -> pathlib.Path:
    """Chemin de l'archive livrée. Le nom vient du fichier de parcours, déjà refusé s'il n'est pas un nom de fichier
    seul ; la sortie du dossier est vérifiée ici aussi (OWASP A01, deux barrières)."""
    dossier = DOSSIER.resolve()
    fichier = (dossier / nom).resolve()
    if fichier.parent != dossier or not fichier.is_file():
        raise RessourceInconnue(f"archive absente des ressources de l'application : {nom}")
    return fichier


def nom_livre(nom_stocke: str) -> str:
    """Nom de la ressource livrée qui correspond au fichier joint, suffixe de la plateforme retiré.

    Le LMS écrit un fichier privé sous un nom suffixé dès qu'un autre fichier porte déjà ce nom :
    « depot-python-j01.zip » devient « depot-python-j01ab12cd34.zip ». Chercher ce nom là dans les
    ressources de l'application rendait une erreur, et l'atelier restait fermé après la moindre
    correction d'une archive. Le suffixe est donc retiré, puis le nom obtenu vérifié comme les
    autres : une archive qui n'est pas livrée avec l'application reste refusée.
    """
    dossier = DOSSIER.resolve()
    if (dossier / nom_stocke).is_file():
        return nom_stocke
    tige, point, extension = nom_stocke.rpartition(".")
    for longueur in range(4, 13):
        suffixe = tige[-longueur:]
        candidat = f"{tige[:-longueur]}{point}{extension}"
        if all(c in HEXA for c in suffixe) and (dossier / candidat).is_file():
            return candidat
    raise RessourceInconnue(f"archive absente des ressources de l'application : {nom_stocke}")


def joindre_couverture(cours: str, nom: str, doctype: str = "LMS Course") -> str:
    """Joint l'image de couverture au parcours en fichier public et renvoie son adresse.

    Publique, à l'inverse des archives et des figures : la vignette s'affiche au catalogue, donc avant
    toute inscription. Un parcours n'a qu'une couverture : celle déjà jointe est réutilisée si elle a le
    même contenu, sinon elle est retirée et remplacée. L'appariement se fait sur l'empreinte du contenu,
    jamais sur le nom du fichier — deux parcours peuvent porter le même nom de fichier, et le LMS suffixe
    alors celui qu'il écrit sur disque.

    Le nom du fichier livré porte l'empreinte du contenu : une couverture redessinée garde son nom de
    ressource, et sans ce marqueur les navigateurs continueraient d'afficher l'ancienne image, gardée en
    cache. Le marqueur est dans le nom, et non derrière un « ? » : la plateforme revérifie à chaque
    enregistrement du document que la valeur du champ image désigne un fichier joint, et une adresse
    suivie d'une chaîne de requête n'en désignait aucun. Elle tentait alors d'attacher un fichier de plus,
    échouait sur un chemin inexistant et laissait une erreur au journal à chaque sauvegarde.

    L'adresse rendue est toujours celle que la plateforme a retenue pour le fichier, jamais une adresse
    recomposée : c'est elle, et elle seule, qui désigne la pièce jointe.

    `doctype` existe pour la filière, qui porte elle aussi une couverture de catalogue et la range de la
    même façon. Le paramètre garde sa valeur par défaut, de sorte que les appels existants ne changent pas.
    """
    contenu = chemin(nom).read_bytes()
    empreinte = hashlib.md5(contenu, usedforsecurity=False).hexdigest()
    for deja in frappe.get_all("File", {"attached_to_doctype": doctype, "attached_to_name": cours,
                                        "attached_to_field": "image"}, ["name", "content_hash", "file_url"]):
        if deja.content_hash == empreinte:
            return deja.file_url
        frappe.delete_doc("File", deja.name, ignore_permissions=True, delete_permanently=True)
    return frappe.get_doc({
        "doctype": "File", "file_name": _datee(nom, empreinte), "is_private": 0, "decode": False,
        "attached_to_doctype": doctype, "attached_to_name": cours, "attached_to_field": "image",
        "content": contenu,
    }).insert(ignore_permissions=True).file_url


def _datee(nom: str, empreinte: str) -> str:
    """Nom de fichier portant l'empreinte de son contenu, devant l'extension.

    Deux contenus différents ne peuvent donc pas se disputer un nom, et un même contenu livré à deux
    parcours tombe sur le même : la plateforme reconnaît alors les octets qu'elle détient déjà et rend
    le chemin du fichier existant, au lieu d'en écrire un second sous un nom suffixé. L'adresse rendue
    ne porte donc pas toujours l'empreinte ; ce qui est garanti, et ce que le test fige, c'est que deux
    contenus ne partagent jamais une adresse.
    """
    tige, point, extension = nom.rpartition(".")
    return f"{tige}-{empreinte[:12]}{point}{extension}"


def joindre(lecon: str, nom: str) -> str:
    """Joint l'archive à la leçon en fichier privé et renvoie son adresse.

    L'appariement se fait sur l'empreinte du contenu, jamais sur le nom : le LMS suffixe le nom du
    fichier privé qu'il écrit dès que ce nom est déjà pris, de sorte qu'une correction d'archive
    laissait l'ancienne jointe à la leçon et en empilait une nouvelle à chaque republication. Une
    archive au même contenu est réutilisée, une archive périmée du même dépôt est retirée.
    """
    contenu = chemin(nom).read_bytes()
    empreinte = hashlib.md5(contenu, usedforsecurity=False).hexdigest()
    for deja in frappe.get_all("File", {"attached_to_doctype": "Course Lesson",
                                        "attached_to_name": lecon, "is_private": 1},
                               ["name", "file_name", "content_hash", "file_url"]):
        try:
            if nom_livre(deja.file_name) != nom:
                continue
        except RessourceInconnue:
            continue
        if deja.content_hash == empreinte:
            return deja.file_url
        frappe.delete_doc("File", deja.name, ignore_permissions=True, delete_permanently=True)
    return frappe.get_doc({
        "doctype": "File", "file_name": nom, "is_private": 1, "decode": False,
        "attached_to_doctype": "Course Lesson", "attached_to_name": lecon, "attached_to_field": CHAMP,
        "content": contenu,
    }).insert(ignore_permissions=True).file_url
