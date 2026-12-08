"""L'inventaire des vidéos, parcours par parcours, et le dépôt d'un fichier à sa place.

L'écran qui manquait. Jusqu'ici, savoir quelle séance avait sa vidéo demandait d'ouvrir les leçons
une à une, et déposer un film demandait un accès au disque du serveur : le formulaire de la leçon
accepte bien un fichier, mais il le range sous `/files/<nom>.mp4`, hors de la règle de nommage. Le
fichier de parcours ne peut alors plus le désigner, et le contrôle de publication le compte absent.

Ici, l'opérateur choisit une séance et rien d'autre. Le chemin est déduit par le domaine, le
fichier est écrit là, et le champ de la leçon reçoit l'adresse que `videos_frappe` en tire. Les
trois disent donc la même chose, et une republication ne défait pas un dépôt.

Le dossier des vidéos est servi publiquement, sans session : ce qui s'y écrit est lisible par
n'importe qui. D'où l'écriture par fichier temporaire puis renommage (jamais de fichier à moitié
écrit servi en flux), le refus d'un lien symbolique, et le contenu jugé sur ses octets.
"""
import os
import pathlib
import tempfile

import frappe

from openlab_academy.domain.videos import EtatVideo, chemin_de_video, nom_de_video
from openlab_academy.infrastructure import videos_frappe
from openlab_academy.infrastructure.depot_frappe import CHAMP_VIDEO_PARCOURS
from openlab_academy.infrastructure.visibilite_frappe import CHAMP_VIDEO


def _parcours_livres():
    """Les parcours livrés avec l'application, chacun avec le nom de son fichier.

    Le nom du fichier est le dossier des vidéos : c'est la règle de nommage, et c'est la seule
    chose qui relie un parcours à ses films. Le domaine ne le porte pas — il n'a pas à connaître
    l'endroit d'où il a été lu.
    """
    from openlab_academy.domain.parcours import Parcours
    from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

    for fichier, parcours in zip(sorted(PARCOURS_DIR.glob("*.yaml")), charger_dossier(PARCOURS_DIR)):
        if isinstance(parcours, Parcours):
            yield fichier.stem, parcours


def _seances(parcours):
    """Les lignes d'un parcours : son introduction, ses séances, son jalon.

    L'ordre est celui de l'écran, et c'est celui du parcours : on commence par ce qui s'ouvre.
    """
    yield "", "Introduction du parcours", ""
    lignes, jalons = [], []
    for bloc in parcours.blocs:
        for module in bloc.modules:
            titre = f"{module.num} · {module.title}"
            # Un module numéroté « J01 » est une séance de jalon, et la règle de nommage n'admet
            # qu'un `jalon-intro.mp4` par parcours : elle ne permet pas de les numéroter. Ces
            # séances n'ont donc pas de fichier à elles, et c'est la ligne du jalon qui les porte.
            (jalons if module.num.startswith("J") else lignes).append((module.num, titre, titre))
    for ligne in lignes:
        yield ligne
    if parcours.capstone:
        # Le titre de la lecon du jalon est celui que `DepotFrappe` lui donne : « Enonce — <projet> ».
        titre = f"Énoncé — {parcours.capstone.titre}"
        yield "jalon", titre, titre
    elif jalons:
        _num, titre, titre_lecon = jalons[0]
        yield "jalon", titre, titre_lecon


def _deposees(dossier: str) -> frozenset[str]:
    """Les fichiers deja sur le serveur pour ce parcours."""
    racine = videos_frappe.racine_par_defaut() / dossier
    if not racine.is_dir():
        return frozenset()
    return frozenset(c.name for c in racine.iterdir() if c.is_file() and not c.is_symlink())


def _adresses_des_lecons(titre_parcours: str) -> dict[str, str]:
    """{titre de leçon: adresse posée}, pour le parcours publié sous ce titre."""
    cours = frappe.db.get_value("LMS Course", {"title": titre_parcours}, "name")
    if not cours:
        return {}
    lecons = frappe.get_all("Course Lesson", {"course": cours}, ["title", CHAMP_VIDEO])
    return {lecon.title: lecon[CHAMP_VIDEO] or "" for lecon in lecons}


def inventaire() -> list[dict]:
    """Tous les parcours, chacun avec l'état de chacune de ses vidéos."""
    vu = []
    for dossier, parcours in _parcours_livres():
        posees = _adresses_des_lecons(parcours.title)
        deposees = _deposees(dossier)
        lignes = []
        for seance, titre, titre_lecon in _seances(parcours):
            adresse = posees.get(titre_lecon, "") if titre_lecon else (
                parcours.video and videos_frappe.PREFIXE + parcours.video or "")
            lignes.append(EtatVideo(seance=seance, titre=titre,
                                    chemin=chemin_de_video(dossier, seance),
                                    deposee=nom_de_video(seance) in deposees,
                                    adresse=adresse))
        vu.append({"dossier": dossier, "titre": parcours.title,
                   "publie": bool(frappe.db.exists("LMS Course", {"title": parcours.title})),
                   "videos": [{"seance": e.seance, "titre": e.titre, "chemin": e.chemin,
                               "etat": e.etat, "adresse": e.adresse} for e in lignes]})
    return vu


def deposer(dossier: str, seance: str, contenu: bytes) -> str:
    """Écrit le fichier à sa place et rend l'adresse servie. Le chemin ne vient jamais du client."""
    chemin = chemin_de_video(dossier, seance)
    racine = videos_frappe.racine_par_defaut()
    cible = racine / chemin
    # Le lien est jugé avant toute résolution, et c'est l'ordre qui compte : `resolve()` suit le
    # lien, si bien qu'un lien posé là et pointant ailleurs *dans* le dossier aurait passé le
    # contrôle suivant sans être vu, et l'écriture serait partie sur sa cible.
    if cible.is_symlink():
        raise videos_frappe.VideoAbsente(f"un lien symbolique occupe {chemin}")
    if not cible.resolve().is_relative_to(racine.resolve()):  # deuxième barrière, après le domaine
        raise videos_frappe.VideoAbsente(f"chemin hors du dossier des vidéos : {chemin}")
    cible = cible.resolve()
    cible.parent.mkdir(parents=True, exist_ok=True)
    # Écriture puis renommage : un fichier à moitié écrit ne doit jamais être servi en flux.
    poignee, provisoire = tempfile.mkstemp(dir=cible.parent, suffix=".partiel")
    try:
        with os.fdopen(poignee, "wb") as flux:
            flux.write(contenu)
        # `mkstemp` cree en 0600, pour que personne ne lise un fichier en cours d'ecriture. Un
        # fichier servi doit l'etre : la ou nginx tourne sous un autre compte que l'application,
        # un 0600 donne un 404 muet, et la lecon jouerait un film que le disque porte pourtant.
        os.chmod(provisoire, 0o644)
        os.replace(provisoire, cible)
    except BaseException:
        pathlib.Path(provisoire).unlink(missing_ok=True)
        raise
    return videos_frappe.adresse(chemin)


def poser_sur_la_lecon(titre_parcours: str, titre_lecon: str, adresse: str) -> None:
    """Fait jouer l'adresse par la leçon. Sans leçon correspondante, le fichier reste déposé."""
    cours = frappe.db.get_value("LMS Course", {"title": titre_parcours}, "name")
    if not cours:
        return
    lecon = frappe.db.get_value("Course Lesson", {"course": cours, "title": titre_lecon}, "name")
    if not lecon:
        return
    frappe.db.set_value("Course Lesson", lecon, CHAMP_VIDEO, adresse)


def _parcours_du_dossier(dossier: str):
    for connu, parcours in _parcours_livres():
        if connu == dossier:
            return parcours
    raise videos_frappe.VideoAbsente(f"aucun parcours livré ne porte le dossier {dossier!r}")


def deposer_et_poser(dossier: str, seance: str, contenu: bytes) -> dict:
    """Dépose le fichier, puis le fait jouer là où il doit l'être.

    L'introduction d'un parcours ne se pose pas sur une leçon mais sur la carte du parcours : c'est
    le même fichier, ce n'est pas le même endroit, et c'est la seule exception de l'écran.
    """
    parcours = _parcours_du_dossier(dossier)
    adresse = deposer(dossier, seance, contenu)
    if seance == "":
        cours = frappe.db.get_value("LMS Course", {"title": parcours.title}, "name")
        if cours:
            frappe.db.set_value("LMS Course", cours, CHAMP_VIDEO_PARCOURS, adresse)
    else:
        titre_lecon = next((t for s, _titre, t in _seances(parcours) if s == seance), "")
        if titre_lecon:
            poser_sur_la_lecon(parcours.title, titre_lecon, adresse)
    frappe.db.commit()
    return {"chemin": chemin_de_video(dossier, seance), "adresse": adresse}
