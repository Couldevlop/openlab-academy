"""Hooks HTTP Frappe : habillage des pages HTML de l'interface /lms et stockage du navigateur vidé à la connexion et
à la déconnexion (after_request) ; redirection d'un parcours en retard de paiement vers sa page de paiement
(before_request, chargement complet d'une page), comme un parcours fermé ou caché (vers sa page ou le catalogue) ; langue de la requête restreinte à fr/en (before_request)."""
import re

import frappe
from werkzeug.exceptions import abort
from werkzeug.utils import redirect

from openlab_academy.application.acces_parcours import redirection_paiement
from openlab_academy.application.visibilite import CATALOGUE, redirection
from openlab_academy.domain.langues import resoudre
from openlab_academy.entrypoints import lms
from openlab_academy.infrastructure.habillage import injecter
from openlab_academy.infrastructure.reglages_frappe import cible_du_catalogue

# pages d'un parcours dans l'interface LMS : /lms/courses/<cours>[/learn/…|/chapter/…|/certification|…]
PAGE_DE_PARCOURS = re.compile(r"^/lms/courses/([^/]+)(?:/|$)")
PAS_UN_PARCOURS = {"new", "import"}  # écrans de création du LMS sous le même préfixe
PAGE_DE_COHORTE = re.compile(r"^/lms/batches/([^/]+)(?:/|$)")
PAS_UNE_COHORTE = {"new"}
# le LMS garde ses documents dans le stockage du navigateur (IndexedDB), sans distinguer les utilisateurs : sur un poste
# partagé, l'apprenant suivant verrait le rendu du précédent
CHANGEMENT_D_UTILISATEUR = {"/api/method/login", "/api/method/logout"}
DECONNEXION = {"/api/method/logout"}
CONNEXION = {"/api/method/login"}
PAGE_DE_CONNEXION = "/login"
# Marque de courte vie posée à la déconnexion et relue au chargement suivant. Les trois sorties de
# session ne se ressemblent pas : le bureau va de lui-même à /login, le LMS se contente de recharger
# la page où l'on était, et la vitrine affiche une page « Logged Out ». Aucune ne peut être corrigée
# depuis le JavaScript des deux autres, et ni le bureau ni le LMS ne nous appartiennent. Une marque
# posée par le serveur, elle, vaut pour les trois.
MARQUE_DECONNEXION = "ol_deconnexion"
VIE_DE_LA_MARQUE = 60  # secondes : de quoi couvrir le chargement qui suit, et pas davantage


def _est_page_lms(chemin: str) -> bool:
    return chemin == "/lms" or chemin.startswith("/lms/")


def after_request(response, request) -> None:
    if response is None:  # before_request a répondu (redirection) : rien à habiller
        return
    deconnexion = request.path in DECONNEXION or request.args.get("cmd") == "web_logout"
    if request.path in CHANGEMENT_D_UTILISATEUR or request.args.get("cmd") == "web_logout":
        response.headers["Clear-Site-Data"] = '"storage"'
    if deconnexion:
        response.set_cookie(MARQUE_DECONNEXION, "1", max_age=VIE_DE_LA_MARQUE, path="/",
                            httponly=True, samesite="Lax")
    elif request.path in CONNEXION or request.path == PAGE_DE_CONNEXION:
        # une marque oubliee renverrait a /login juste apres s'y etre connecte
        response.delete_cookie(MARQUE_DECONNEXION, path="/")
    if request.args.get("cmd") == "web_logout":
        # cette reponse est la page « Logged Out » elle-meme : aucun chargement ne la suit, donc
        # aucune marque ne sera jamais relue. C'est la reponse qu'on tourne.
        response.status_code = 302
        response.headers["Location"] = PAGE_DE_CONNEXION
    if response.direct_passthrough or response.mimetype != "text/html" or not _est_page_lms(request.path):
        return
    # Le catalogue unique est aussi affaire de navigateur : le menu du LMS change d'adresse sans
    # requête, et la redirection du serveur ne le voit pas. La destination vient du réglage, et le
    # script n'est posé que si elle existe.
    response.set_data(injecter(response.get_data(as_text=True), catalogue=cible_du_catalogue()))


def _page_demandee(request, motif: re.Pattern, exclus: set[str]) -> str | None:
    """Élément (parcours, cohorte) d'une page HTML demandée en GET ; None pour tout le reste (API, fichiers, /espace,
    /login…)."""
    if request.method != "GET" or "text/html" not in (request.headers.get("Accept") or ""):
        return None
    trouve = motif.match(request.path)
    if not trouve or trouve.group(1) in exclus:
        return None
    return trouve.group(1)


def _parcours_demande(request) -> str | None:
    return _page_demandee(request, PAGE_DE_PARCOURS, PAS_UN_PARCOURS)


def _fixer_langue(request) -> None:
    """Frappe a déjà résolu frappe.local.lang (HTTPRequest.set_lang, avant les hooks before_request) en suivant _lang,
    le compte, le cookie puis Accept-Language : on ramène le résultat à fr/en, sans jamais suivre Accept-Language."""
    connecte = frappe.session.user != "Guest"
    frappe.local.lang = resoudre(
        frappe.form_dict.get("_lang"), request.cookies.get("preferred_language"),
        frappe.get_cached_value("User", frappe.session.user, "language") if connecte else None,
        connecte, frappe.local.lang)


def _revient_d_une_deconnexion(request) -> bool:
    """Premier chargement de page apres une deconnexion, d'ou qu'elle vienne.

    Restreint aux pages HTML demandees en GET : une marque qui ferait devier un appel d'API ou un
    fichier casserait la page qu'on est en train de quitter. `/login` est exclu — le bureau y va
    deja de lui-meme, et s'y rediriger en boucle serait un piege ; la marque y est retiree par
    `after_request`.
    """
    if request.method != "GET" or "text/html" not in (request.headers.get("Accept") or ""):
        return False
    if request.path == PAGE_DE_CONNEXION:
        return False
    return request.cookies.get(MARQUE_DECONNEXION) == "1"


def before_request() -> None:
    """Langue ramenée à fr/en ; page d'un parcours fermé → 302 vers /parcours-ferme/<cours>, caché → vers le
    catalogue (idem pour la cohorte dont tous les parcours sont cachés), bloqué pour paiement → vers
    /espace/paiement/<cours>. Aucune lecture en base hors de ces pages. Destinations toujours calculées ici, jamais
    fournies par le client. Frappe renvoie telle quelle une HTTPException levée ici (frappe.Redirect n'y est pas
    géré)."""
    requete = frappe.local.request
    _fixer_langue(requete)
    if _revient_d_une_deconnexion(requete):
        sortie = redirect(PAGE_DE_CONNEXION, 302)
        sortie.delete_cookie(MARQUE_DECONNEXION, path="/")
        abort(sortie)
    utilisateur = frappe.session.user
    cours = _parcours_demande(requete)
    if cours:
        if refus := lms.refus_pour(utilisateur, cours):
            abort(redirect(redirection(refus, cours), 302))
        if lms.bloque_pour(utilisateur, cours):
            abort(redirect(redirection_paiement(cours), 302))
        return
    lot = _page_demandee(requete, PAGE_DE_COHORTE, PAS_UNE_COHORTE)
    if lot and lms.lot_cache_pour(utilisateur, lot):
        abort(redirect(CATALOGUE, 302))
