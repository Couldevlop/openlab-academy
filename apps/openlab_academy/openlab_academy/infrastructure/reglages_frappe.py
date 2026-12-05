"""Réglages Frappe de la plateforme (langue, fuseau, devise, marque) tirés de l'écran de réglages."""
import os

import frappe

from openlab_academy.infrastructure import reglages_source_frappe
from openlab_academy.infrastructure.redirections import (SOURCE_CATALOGUE, cible_sure, meme_source,
                                                         redirections_du_catalogue)


def _devise(code: str) -> None:
    if not frappe.db.exists("Currency", code):
        frappe.get_doc({"doctype": "Currency", "currency_name": code, "symbol": "FCFA" if code == "XOF" else code,
                        "fraction_units": 0, "enabled": 1}).insert(ignore_permissions=True)
    frappe.db.set_value("Currency", code, "enabled", 1)
    if code == "XOF":
        frappe.db.set_value("Currency", code, {"symbol": "FCFA", "fraction_units": 0})


def _maj(doctype: str, valeurs: dict) -> None:
    doc = frappe.get_single(doctype)
    doc.update(valeurs)
    doc.save(ignore_permissions=True)


def _fichier_public(url: str) -> str:
    """URL d'une fiche File pour le logo : le LMS ne résout `banner_image` que par une fiche File, et Frappe n'en
    accepte pas sur /assets ; un logo livré par l'app y est donc recopié dans les fichiers publics (une seule fois)."""
    if not url.startswith("/assets/"):
        return url
    nom = "marque-" + os.path.basename(url)
    existant = frappe.db.get_value("File", {"file_name": nom, "is_private": 0}, "file_url")
    if existant:
        return existant
    # lu dans le dossier public de l'app : sites/assets n'existe pas encore pendant install-app
    app, chemin = url.removeprefix("/assets/").split("/", 1)
    with open(frappe.get_app_path(app, "public", *chemin.split("/")), "rb") as f:
        contenu = f.read()
    return frappe.get_doc({"doctype": "File", "file_name": nom, "is_private": 0,
                           "content": contenu}).insert(ignore_permissions=True).file_url


def appliquer() -> None:
    marque = reglages_source_frappe.plateforme()
    fuseau = reglages_source_frappe.charger().fuseau
    _devise(marque["devise"])
    _maj("System Settings", {"language": marque["langue"], "time_zone": fuseau, "currency": marque["devise"],
                             "date_format": "dd-mm-yyyy"})
    _maj("Website Settings", {"app_name": marque["nom_plateforme"], "app_logo": marque["logo"],
                              "favicon": marque["logo"], "banner_image": _fichier_public(marque["logo"])})
    appliquer_catalogue_unique()
    appliquer_progression_verrouillee()
    _maj("LMS Settings", {"default_currency": marque["devise"]})
    # langue, fuseau et devise étant réglés ici, l'assistant d'installation Frappe ne doit plus bloquer le bureau
    for app in frappe.get_all("Installed Application", pluck="name"):
        frappe.db.set_value("Installed Application", app, "is_setup_complete", 1)
    frappe.db.set_single_value("System Settings", "setup_complete", 1)
    frappe.db.set_default("desktop:home_page", "workspace")


def appliquer_progression_verrouillee() -> None:
    """Reporte la case « Progression verrouillée » sur chaque parcours.

    Le verrou est un reglage du LMS, pose parcours par parcours (`enforce_lesson_completion`). Il
    est donc ecrit sur tous, depuis un seul interrupteur : un parcours cree ou republie plus tard
    le recevra au prochain passage, et l'administrateur n'a pas vingt cases a tenir d'accord.

    Les parcours deja a la bonne valeur ne sont pas reecrits : chaque ecriture reveille les crochets
    du LMS et reindexe le parcours, pour rien.
    """
    voulu = int(reglages_source_frappe.charger().progression_verrouillee)
    for cours in frappe.get_all("LMS Course", ["name", "enforce_lesson_completion"]):
        if int(cours.enforce_lesson_completion or 0) != voulu:
            frappe.db.set_value("LMS Course", cours.name, "enforce_lesson_completion", voulu,
                                update_modified=False)


def appliquer_catalogue_unique() -> None:
    """Reporte la case « Catalogue unique » sur les redirections de Website Settings."""
    site = frappe.get_single("Website Settings")
    existantes = [{"source": l.source, "target": l.target,
                   "redirect_http_status": int(l.redirect_http_status or 301)}
                  for l in (site.get("route_redirects") or [])]
    voulues = redirections_du_catalogue(existantes, reglages_source_frappe.charger().catalogue_unique)
    if voulues == existantes:
        return
    site.set("route_redirects", voulues)
    site.save(ignore_permissions=True)
    frappe.cache.delete_key("website_redirects")  # la resolution garde chaque chemin en cache


def cible_du_catalogue() -> str | None:
    """Où renvoyer la liste des cours du LMS, ou None si le catalogue unique est éteint.

    La réponse est lue dans Website Settings, et non dans le code : c'est la ligne que l'administrateur
    voit, et qu'il peut corriger. Absente, il n'y a rien à faire — la case décochée retire la ligne.
    Frappe garde les Single en cache, si bien que cette lecture ne coûte pas une requête par page.
    """
    site = frappe.get_cached_doc("Website Settings")
    for ligne in (site.get("route_redirects") or []):
        if meme_source(ligne.source or "", SOURCE_CATALOGUE):
            return cible_sure(ligne.target)
    return None
