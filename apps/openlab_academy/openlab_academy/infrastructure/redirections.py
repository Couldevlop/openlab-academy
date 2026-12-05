"""Les redirections que Website Settings doit porter : décision pure, sans base ni Frappe.

Même raison d'être que `www/regroupement.py` : c'est ici que se joue la seule chose qui compte —
laquelle des lignes de redirection est la nôtre, et ce qu'on a le droit d'y toucher. Un administrateur
les relit et les corrige depuis la console ; une synchronisation qui écraserait son travail serait un
réglage en trompe-l'œil. La règle doit donc pouvoir être mise en défaut sans conteneur.
"""

# Catalogue unique : la liste d'origine du LMS renvoie au catalogue de l'académie, qui range les
# sous-parcours sous une carte de filière au lieu de les lister à plat.
SOURCE_CATALOGUE = "/lms/courses"
CIBLE_CATALOGUE = "/parcours"
# 302 et non 301 : un 301 est gardé par le navigateur et survivrait au décochage de la case.
STATUT_CATALOGUE = 302


def meme_source(source_posee: str, source: str) -> bool:
    """Deux sources désignent la même route : Frappe dépouille les barres avant de comparer."""
    return (source_posee or "").strip("/ ") == source.strip("/ ")


def redirections_du_catalogue(existantes: list[dict], actif: bool) -> list[dict]:
    """Les lignes voulues, à partir de celles déjà posées.

    Deux règles, et elles tiennent le réglage :

    - on ne touche jamais à une ligne dont la source n'est pas la nôtre ;
    - on ne réécrit pas la nôtre si elle existe déjà, fût-elle corrigée à la main. L'administrateur a
      le dernier mot, et une migration ne le lui reprend pas.

    `actif` faux retire la nôtre, et elle seule.
    """
    gardees = [l for l in existantes if not meme_source(l.get("source") or "", SOURCE_CATALOGUE)]
    if not actif:
        return gardees
    if len(gardees) != len(existantes):  # la nôtre est déjà là
        return existantes
    return existantes + [{"source": SOURCE_CATALOGUE, "target": CIBLE_CATALOGUE,
                          "redirect_http_status": STATUT_CATALOGUE}]


def cible_sure(cible: str | None) -> str | None:
    """La destination à poser dans la page, ou None si elle n'est pas défendable.

    Elle vient d'un réglage et finit dans `location.replace` : c'est une redirection fournie par la
    configuration, donc exactement l'endroit où naît une redirection ouverte (OWASP A01). Trois refus :

    - ce qui n'est pas un chemin de ce site — une adresse absolue, un `//` qui garde le protocole et
      change d'hôte, un `javascript:`, un chemin relatif qui dépendrait de la page courante ;
    - la liste elle-même, qui se renverrait sur elle-même sans fin ;
    - le vide, qui ne veut rien dire.

    Un refus n'est pas une erreur : le script n'est alors pas injecté, et la liste du LMS reste celle
    du LMS. Mieux vaut un regroupement perdu qu'un apprenant envoyé ailleurs.
    """
    texte = (cible or "").strip()
    if not texte.startswith("/") or texte.startswith("//") or texte.startswith("/\\"):
        return None
    if meme_source(texte.split("?")[0].split("#")[0], SOURCE_CATALOGUE):
        return None
    return texte
