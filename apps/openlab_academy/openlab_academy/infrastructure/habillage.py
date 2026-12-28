"""Habillage OpenLab de l'interface LMS (SPA) : feuille de style de la charte, script du paiement des parcours,
et script du catalogue unique.

Fonction pure, sans Frappe : ce qui se décide ici — quels blocs sont posés, une seule fois chacun, et ce que
porte la destination injectée — s'éprouve sans conteneur.
"""
import html as _html

FEUILLE = "/assets/openlab_academy/css/openlab.css"
LIEN = f'<link rel="stylesheet" href="{FEUILLE}">'
SCRIPT_PAIEMENT = "/assets/openlab_academy/js/paiement.js"
SCRIPT = f'<script src="{SCRIPT_PAIEMENT}" defer></script>'
SCRIPT_CATALOGUE = "/assets/openlab_academy/js/catalogue_unique.js"
# Avis de séance : ouvre le choix des étoiles sur le refus d'ouvrir la séance suivante.
SCRIPT_PROGRESSION = "/assets/openlab_academy/js/progression.js"
AVIS = f'<script src="{SCRIPT_PROGRESSION}" defer></script>'
# Liens vers le déroulement et l'aide, sur la page d'une formation.
SCRIPT_AIDE = "/assets/openlab_academy/js/aide_cours.js"
AIDE = f'<script src="{SCRIPT_AIDE}" defer></script>'


def _script_catalogue(catalogue: str) -> str:
    """La destination traverse le serveur jusqu'à un attribut HTML : elle est échappée, sans exception.

    Elle vient d'un réglage que seul un administrateur modifie, mais une destination qui refermerait
    l'attribut ouvrirait une injection de script dans toutes les pages du LMS (OWASP A03). Le coût de
    l'échappement est nul ; celui de l'oubli ne l'est pas.
    """
    return f'<script src="{SCRIPT_CATALOGUE}" data-catalogue="{_html.escape(catalogue, quote=True)}" defer></script>'


def injecter(html: str, catalogue: str | None = None) -> str:
    """Ajoute en fin de <head>, chacun une seule fois : la feuille OpenLab (après les styles LMS, pour qu'elle
    prévale), le script qui renvoie un parcours bloqué vers sa page de paiement, celui qui demande
    l'avis de la séance précédente, celui des liens d'aide, et — seulement si une
    destination est donnée — celui qui renvoie la liste des cours au catalogue de l'académie.

    Posé sans condition, comme le script de paiement : le serveur refuse de toute façon, et sans ce
    script le refus d'ouvrir la séance suivante n'offre à l'apprenant aucun moyen de le lever.

    `catalogue` vide ou None : rien n'est posé. C'est ainsi que la case « Catalogue unique » décochée se
    traduit dans le navigateur, sans qu'aucun script n'ait à connaître le réglage.
    """
    if "</head>" not in html:
        return html
    blocs = [(LIEN, FEUILLE), (SCRIPT, SCRIPT_PAIEMENT), (AVIS, SCRIPT_PROGRESSION), (AIDE, SCRIPT_AIDE)]
    if catalogue:
        blocs.append((_script_catalogue(catalogue), SCRIPT_CATALOGUE))
    ajouts = "".join(bloc for bloc, cle in blocs if cle not in html)
    return html.replace("</head>", f"{ajouts}</head>", 1)
