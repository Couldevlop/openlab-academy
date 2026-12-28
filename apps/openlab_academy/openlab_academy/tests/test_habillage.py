import pathlib
import unittest

from werkzeug.test import EnvironBuilder
from werkzeug.wrappers import Request, Response

from openlab_academy import hooks
from openlab_academy.entrypoints import http
from openlab_academy.infrastructure.reglages_frappe import cible_du_catalogue
from openlab_academy.infrastructure.habillage import (AIDE, AVIS, FEUILLE, LIEN, SCRIPT, SCRIPT_PAIEMENT,
                                                      SCRIPT_PROGRESSION, injecter)

PAGE = "<html><head><title>x</title></head><body></body></html>"
# Les blocs posés sans condition, dans leur ordre, et collés à la fin du <head> : c'est la propriété
# que l'injection tient, et c'est ici qu'on l'écrit une fois. Un bloc de plus se déclare ici, et les
# assertions qui s'y réfèrent suivent — elles figeaient l'adjacence de deux blocs, et le script du
# catalogue puis celui de la progression les ont rendues fausses sans que personne ne les relise.
SANS_CONDITION = LIEN + SCRIPT + AVIS + AIDE
CSS = pathlib.Path(__file__).parents[1] / "public" / "css" / "openlab.css"


def requete(chemin: str) -> Request:
    return Request(EnvironBuilder(path=chemin).get_environ())


class TestInjection(unittest.TestCase):
    def test_lien_insere_avant_fin_de_head(self):
        html = injecter(PAGE)
        self.assertIn(f"{SANS_CONDITION}</head>", html)
        self.assertEqual(html.count(FEUILLE), 1)

    def test_idempotent(self):
        self.assertEqual(injecter(injecter(PAGE)), injecter(PAGE))

    def test_script_de_paiement_injecte_une_seule_fois(self):
        html = injecter(injecter(PAGE))
        self.assertEqual(SCRIPT, f'<script src="{SCRIPT_PAIEMENT}" defer></script>')
        self.assertEqual(html.count(SCRIPT_PAIEMENT), 1)
        self.assertIn(f"{SANS_CONDITION}</head>", html)

    def test_script_de_progression_injecte_une_seule_fois(self):
        """Sans lui, le refus d'ouvrir la séance suivante reste un refus : rien n'offre de noter."""
        html = injecter(injecter("<head></head>"))
        self.assertEqual(html.count(SCRIPT_PROGRESSION), 1)

    def test_script_ajoute_si_la_feuille_est_deja_la(self):
        html = injecter(PAGE.replace("</head>", f"{LIEN}</head>"))
        self.assertEqual((html.count(FEUILLE), html.count(SCRIPT_PAIEMENT)), (1, 1))

    def test_sans_head_inchange(self):
        self.assertEqual(injecter("<p>fragment</p>"), "<p>fragment</p>")


class TestHookAfterRequest(unittest.TestCase):
    def reponse(self, corps=PAGE, mimetype="text/html"):
        return Response(corps, mimetype=mimetype)

    def test_page_lms_habillee(self):
        r = self.reponse()
        http.after_request(r, requete("/lms/courses"))
        self.assertIn(FEUILLE, r.get_data(as_text=True))
        self.assertEqual(r.content_length, len(r.get_data()))

    def test_racine_lms_habillee(self):
        r = self.reponse()
        http.after_request(r, requete("/lms"))
        self.assertIn(FEUILLE, r.get_data(as_text=True))

    def test_autres_routes_intactes(self):
        for chemin, mimetype in (("/app/user", "text/html"), ("/lmsx", "text/html"),
                                 ("/api/method/ping", "application/json")):
            with self.subTest(chemin=chemin):
                r = self.reponse('{"a": 1}' if mimetype != "text/html" else PAGE, mimetype)
                avant = r.get_data()
                http.after_request(r, requete(chemin))
                self.assertEqual(r.get_data(), avant)

    def test_json_sous_lms_intact(self):
        r = self.reponse('{"head": "</head>"}', "application/json")
        http.after_request(r, requete("/lms/x"))
        self.assertNotIn(FEUILLE, r.get_data(as_text=True))

    def test_sans_reponse_ignore(self):
        """Redirection levée par before_request : Frappe appelle after_request sans réponse."""
        self.assertIsNone(http.after_request(None, requete("/lms/courses/x")))

    def test_reponse_en_flux_ignoree(self):
        r = Response(iter([PAGE]), mimetype="text/html")
        r.direct_passthrough = True
        http.after_request(r, requete("/lms"))
        self.assertTrue(r.direct_passthrough)

    def test_donnees_de_requete_jamais_reflechies(self):
        """OWASP A03 : le lien injecté est constant, la requête n'y est jamais recopiée."""
        r = self.reponse()
        http.after_request(r, requete("/lms/%3Cscript%3Ealert(1)%3C/script%3E?x=%22%3E%3Cimg"))
        corps = r.get_data(as_text=True)
        self.assertNotIn("<script>", corps)
        self.assertNotIn("<img", corps)
        # Le même catalogue que celui que le crochet lit : comparer à une injection sans catalogue
        # faisait dépendre ce test d'un réglage du site, et il tombait dès que la case était cochée.
        self.assertEqual(corps, injecter(PAGE, catalogue=cible_du_catalogue()))


class TestCacheNavigateurVideAuChangementDUtilisateur(unittest.TestCase):
    """Le LMS garde ses documents dans le stockage du navigateur : sur un poste partagé, l'apprenant suivant verrait
    (et croirait modifier) le rendu du précédent. Connexion et déconnexion vident ce stockage."""

    def test_connexion_et_deconnexion_vident_le_stockage(self):
        for chemin in ("/api/method/login", "/api/method/logout", "/?cmd=web_logout"):
            with self.subTest(chemin=chemin):
                r = Response("{}", mimetype="application/json")
                http.after_request(r, requete(chemin))
                self.assertEqual(r.headers.get("Clear-Site-Data"), '"storage"')

    def test_la_deconnexion_pose_la_marque_de_retour_a_la_connexion(self):
        """Une marque de courte vie, relue au chargement suivant pour ramener a /login."""
        for chemin in ("/api/method/logout", "/?cmd=web_logout"):
            with self.subTest(chemin=chemin):
                r = Response("{}", mimetype="application/json")
                http.after_request(r, requete(chemin))
                pose = r.headers.get("Set-Cookie") or ""
                self.assertIn(http.MARQUE_DECONNEXION, pose)
                self.assertIn("HttpOnly", pose)
                self.assertIn("SameSite=Lax", pose)

    def test_la_connexion_retire_la_marque(self):
        """Sinon une marque oubliee renverrait a /login juste apres s'etre connecte."""
        r = Response("{}", mimetype="application/json")
        http.after_request(r, requete("/api/method/login"))
        pose = r.headers.get("Set-Cookie") or ""
        self.assertIn(http.MARQUE_DECONNEXION, pose)
        self.assertIn("Max-Age=0", pose)

    def test_la_page_de_fin_de_session_mene_a_la_connexion(self):
        """`/?cmd=web_logout` rend sa propre page « Logged Out » : aucun chargement ne suit.

        La marque ne servirait donc a rien ici, et c'est cette reponse meme qu'il faut tourner.
        """
        r = Response("<html>Logged Out</html>", mimetype="text/html")
        http.after_request(r, requete("/?cmd=web_logout"))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.headers.get("Location"), http.PAGE_DE_CONNEXION)
        self.assertEqual(r.headers.get("Clear-Site-Data"), '"storage"')

    def test_autres_requetes_intactes(self):
        for chemin in ("/api/method/frappe.auth.get_logged_user", "/lms", "/?cmd=autre", "/login"):
            with self.subTest(chemin=chemin):
                r = Response("{}", mimetype="application/json")
                http.after_request(r, requete(chemin))
                self.assertNotIn("Clear-Site-Data", r.headers)


class TestHooksDeclares(unittest.TestCase):
    def test_hooks(self):
        self.assertEqual(hooks.after_request, ["openlab_academy.entrypoints.http.after_request"])
        self.assertEqual(hooks.before_request, ["openlab_academy.entrypoints.http.before_request"])
        self.assertEqual(hooks.after_install, "openlab_academy.entrypoints.install.after_install")
        self.assertIn(FEUILLE, hooks.web_include_css)
        self.assertIn(FEUILLE, hooks.app_include_css)


class TestScriptDePaiement(unittest.TestCase):
    def test_present_et_sans_dependance(self):
        js = (pathlib.Path(__file__).parents[1] / "public" / "js" / "paiement.js").read_text(encoding="utf-8")
        for jeton in ("ParcoursBloque", "/espace/paiement/", "clone()", "location.assign",
                      "ParcoursFerme", "/parcours-ferme/", "ParcoursCache", "/lms/courses"):
            self.assertIn(jeton, js)
        self.assertNotIn("import ", js)
        self.assertNotIn("innerHTML", js)


class TestFeuilleDeStyle(unittest.TestCase):
    def test_charte_openlab_academy(self):
        css = CSS.read_text(encoding="utf-8")
        for jeton in ("--ol-orange: #ec7623", "--ol-orange-dark: #c25a12", "--ol-orange-light: #f39a5b",
                      "--ol-navy: #001e48", "--ol-navy-soft: #244498", "--ol-sky: #2890c8", "--ol-sun: #fcd80f",
                      "--ol-ivory: #faf8f5", "--ol-mist: #eef1f6", "--ol-orange-deep: #b35210", "family=Montserrat", "family=Nunito+Sans", "JetBrains Mono"):
            self.assertIn(jeton, css)
        for ancien in ("Geist", "Bricolage", "#ff5a00", "#0b1b3d"):
            self.assertNotIn(ancien, css)

    def test_mode_sombre_prevu(self):
        css = CSS.read_text(encoding="utf-8")
        sombre = css[css.index('[data-theme="dark"] {'):]
        sombre = sombre[:sombre.index("}")]
        for jeton in ("--surface-base: var(--ol-night)", "--surface-gray-7:", "--ol-lien-survol:", "--ol-focus:"):
            self.assertIn(jeton, sombre)

    def test_logos_presents(self):
        images = CSS.parents[1] / "images"
        for nom in ("logo-email.png",):
            self.assertTrue((images / nom).read_bytes()[1:4] == b"PNG", nom)
        # logos vectoriels (redessin du logo officiel, docs/charte) : aucune image matricielle embarquée
        for nom in ("logo.svg", "logo-horizontal.svg"):
            svg = (images / nom).read_text(encoding="utf-8")
            self.assertIn("<path", svg)
            self.assertNotIn("data:image", svg)
