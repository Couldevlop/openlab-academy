"""Illustrations sourcées : images réelles rapportées du web, sous licence vérifiée.

Troisième origine des illustrations de l'Academy, à côté des schémas construits par
`construire_schemas.py` et des photographies d'Unsplash. Celle-ci rapporte de **vraies images**,
celles que le domaine utilise déjà pour se décrire : la figure de l'article qui a nommé la boucle
« Think, Act, Observe », le schéma d'architecture d'un transformeur, le graphe de voisinage d'un
index vectoriel. Un schéma redessiné dit ce que nous en comprenons ; ces figures disent ce que le
domaine a publié, et l'apprenant les retrouvera telles quelles dans la littérature.

**La licence n'est pas un détail de forme.** Une image prise sur un moteur de recherche sans en
vérifier la licence est le seul élément de ce dépôt qui puisse valoir une réclamation une fois le
parcours vendu. Chaque entrée ci-dessous porte donc sa licence, relevée sur la page d'origine, et
le tableau ne contient que des licences qui autorisent la réutilisation commerciale :
CC BY, CC BY-SA, CC0 et domaine public. Les articles sous la licence de distribution non exclusive
d'arXiv, qui ne permet pas la republication des figures, sont nommés dans la prose des séances au
lieu d'être recopiés, et leur schéma est redessiné à la trousse quand il le faut.

**Deux pièges que la licence seule ne dit pas**, et qu'aucun test ne peut relever :

1. **Une figure libre peut incorporer une marque déposée.** La figure 2 du panorama des agents
   (arXiv 2308.11432) est sous CC BY 4.0, mais son bandeau supérieur porte un logo OpenAI : la
   licence des auteurs ne s'étend pas à ce qu'ils y ont incorporé, et une marque dans un produit
   de formation vendu est un risque distinct du droit d'auteur. La figure n'est pas perdue pour
   autant : `zone` **recadre sous le bandeau**, et les quatre colonnes, qui sont ce qu'elle
   apporte, restent entières. Même traitement pour la figure 2 de Flow (2501.07834), dont la
   bande « Agents » porte trois logos. **Regarder la figure avant de la verser, pas seulement sa
   fiche** — et préférer un recadrage à un abandon.
2. **Une licence dont l'attribution ne tient pas dans une légende ne convient pas ici.** Deux
   diagrammes du protocole MCP existent sur Commons sous licence **MIT**, qui demande que sa
   notice accompagne toute copie ; le seul endroit qui atteigne l'apprenant est la fin de la
   légende, où elle ne tient pas. Ils restent dehors, et la séance 13 porte à la place la figure 3
   de 2602.18764, CC BY-SA 4.0, qui dit la même chose. La liste n'accepte donc que des licences
   dont l'attribution se résume en une phrase.

**Le crédit est visible par l'apprenant**, pas seulement ici : CC BY et CC BY-SA l'exigent là où
l'image est vue. Une section de cours n'accepte que les clés `titre`, `texte`, `figures`,
`tableaux` et `code`, et une figure n'a que `nom` et `legende` : le crédit se pose donc à la fin de
la légende, et `test_illustrations_sourcees` échoue si une figure sourcée perd le sien.

Usage, depuis la racine du dépôt :

    python docs/Ressources/illustrations.py --verifier   # la CI : rien n'a dérivé
    python docs/Ressources/illustrations.py              # retélécharge et réécrit les crédits

Le téléchargement sort du réseau : il n'est pas lancé par la chaîne d'intégration, qui se contente
de vérifier que les fichiers livrés sont là, complets, et tous crédités.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parents[2]
RESSOURCES = RACINE / "apps" / "openlab_academy" / "openlab_academy" / "data" / "ressources"
CREDITS = RESSOURCES / "CREDITS-ILLUSTRATIONS.md"
MARQUE_DEBUT = "<!-- illustrations-sourcees:debut -->"
MARQUE_FIN = "<!-- illustrations-sourcees:fin -->"

# En-tête volontairement générique : il ne nomme ni le projet ni son auteur à des serveurs tiers.
AGENT = "course-figure-fetcher/1.0"
LARGEUR_MAX = 1600  # au delà, le LMS réduit à l'affichage et l'octet est perdu

# ---------------------------------------------------------------------------
# Le catalogue vit dans l'application, pas ici. Le banc Frappe ne reçoit que
# `apps/openlab_academy` : un catalogue resté dans `docs/` rendait son test introuvable dans le
# conteneur, donc rouge là où il compte le plus. Ce script le lit, le vérifie et le complète ;
# il n'en est pas la source.
# ---------------------------------------------------------------------------
CATALOGUE = RESSOURCES / "illustrations.json"


def _catalogue() -> dict:
    return json.loads(CATALOGUE.read_text(encoding="utf-8"))


_DONNEES = _catalogue()
LICENCES_ADMISES = _DONNEES["licences_admises"]
SOURCEES = tuple(_DONNEES["figures"])


# Le catalogue est rapporte en entier a chaque execution, et une rafale de quarante requetes
# vaut un 429 de Commons. Une pause entre les appels evite la rafale ; la reprise a delai
# croissant traite le refus quand il arrive quand meme, au lieu de faire echouer tout le lot.
PAUSE_ENTRE_APPELS_S = 1.5
REPRISES = 4
_dernier_appel = 0.0


def _lire(url: str, timeout: int = 90) -> bytes:
    global _dernier_appel
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    for essai in range(REPRISES):
        attente = PAUSE_ENTRE_APPELS_S - (time.monotonic() - _dernier_appel)
        if attente > 0:
            time.sleep(attente)
        _dernier_appel = time.monotonic()
        try:
            with urllib.request.urlopen(requete, timeout=timeout) as reponse:
                return reponse.read()
        except urllib.error.HTTPError as refus:
            if refus.code not in (429, 503) or essai == REPRISES - 1:
                raise
            repos = refus.headers.get("Retry-After")
            delai = int(repos) if (repos or "").isdigit() else 15 * (2 ** essai)
            print(f"  {refus.code} sur {url[:70]} : reprise dans {delai} s", flush=True)
            time.sleep(delai)
    raise RuntimeError("inatteignable")


# Où va chercher le PDF, selon l'origine déclarée. L'ACL Anthology est là parce que certains
# articles ne sont libres que dans leur version publiée : « Lost in the Middle » est sous licence
# arXiv non exclusive, qui n'autorise pas la reprise d'une figure, et sous CC BY 4.0 chez TACL.
# Se fier au dépôt le plus connu aurait fait perdre la figure, ou pire, l'aurait fait reprendre
# sans droit.
PDF = {"arxiv": "https://arxiv.org/pdf/{ref}",
       "acl": "https://aclanthology.org/{ref}.pdf"}


def _rendre_pdf(entree: dict) -> bytes:
    """Découpe une figure de l'article, à la position épinglée, et la rend en PNG.

    Le PDF est lu, jamais exécuté, et il ne reste pas dans le dépôt : seule l'image sort.
    """
    import fitz  # PyMuPDF, seulement nécessaire au téléchargement

    pdf = _lire(PDF[entree["origine"]].format(ref=entree["ref"]))
    document = fitz.open(stream=pdf, filetype="pdf")
    try:
        page = document[entree["page"]]
        zoom = entree.get("zoom", 2.6)
        pixels = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=fitz.Rect(*entree["zone"]))
        return pixels.tobytes("png")
    finally:
        document.close()


def _rendre_commons(entree: dict) -> bytes:
    """Rapporte la vignette matricielle du fichier, jamais le SVG d'origine.

    Un SVG est du contenu actif : il peut porter un script ou aller chercher une ressource
    extérieure. Les figures du dépôt sont servies en fichier privé à des apprenants connectés ;
    rien de tiers n'entre ici sous une forme qui s'exécute. L'API rend donc le fichier en PNG.
    """
    params = {"action": "query", "format": "json", "titles": entree["ref"],
              "prop": "imageinfo", "iiprop": "url|extmetadata",
              "iiurlwidth": str(LARGEUR_MAX)}
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    donnees = json.loads(_lire(url, timeout=60).decode("utf-8"))
    pages = (donnees.get("query", {}).get("pages") or {})
    if not pages:
        raise SystemExit(f"{entree['nom']} : Commons ne connaît pas « {entree['ref']} »")
    infos = next(iter(pages.values()))["imageinfo"][0]

    relevee = (infos.get("extmetadata", {}).get("LicenseShortName", {}).get("value") or "").strip()
    if relevee != entree["licence"]:
        raise SystemExit(f"{entree['nom']} : licence annoncée « {entree['licence']} », "
                         f"relevée « {relevee} » sur Commons. Le catalogue a vieilli : "
                         "relire la page du fichier avant de republier.")
    if entree.get("cadre"):
        # Le recadrage ne lit pas la vignette servie : découper dans une image déjà réduite rendrait
        # illisible la part qu'on garde, ce qui est précisément ce qu'on cherche à éviter. Il ne lit
        # pas non plus l'original, qui est souvent un SVG : PIL ne sait pas l'ouvrir, et la figure
        # échouait au téléchargement sans que la licence ni le cadre soient en cause.
        #
        # On demande donc un rendu assez large pour que la part gardée arrive à pleine taille : un
        # quart d'image voulu en 1600 px se fait rendre en 6400, puis se découpe. Pour un fichier
        # matriciel, le serveur plafonne de lui-même à la taille de l'original, rien n'est inventé.
        gauche, _, droite, _ = entree["cadre"]
        params["iiurlwidth"] = str(max(1, min(8000, round(LARGEUR_MAX / max(droite - gauche, 0.01)))))
        large = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
        rendu = next(iter(json.loads(_lire(large, timeout=120).decode("utf-8"))
                          ["query"]["pages"].values()))["imageinfo"][0]
        return _recadrer(_lire(rendu.get("thumburl") or rendu["url"], timeout=180), entree["cadre"])
    return _lire(infos.get("thumburl") or infos["url"])


def _recadrer(octets: bytes, cadre: list) -> bytes:
    """Garde la part utile d'une image, en fractions de sa largeur et de sa hauteur.

    En fractions et non en pixels : la même entrée vaut encore si la source republie son fichier
    dans une autre définition, ce qui arrive pour une capture d'écran. Le cas qui l'a imposé est
    un tableau de bord de 4478 pixels de large, réduit à 450 à l'affichage d'une leçon : entier,
    il ne se lisait plus ; recadré sur ses trois mesures, il se lit.
    """
    from PIL import Image

    image = Image.open(io.BytesIO(octets))
    x0, y0, x1, y1 = cadre
    boite = (round(x0 * image.width), round(y0 * image.height),
             round(x1 * image.width), round(y1 * image.height))
    sortie = io.BytesIO()
    image.crop(boite).save(sortie, format="PNG")
    return sortie.getvalue()


def _reduire(octets: bytes, largeur: int = LARGEUR_MAX) -> bytes:
    """Ramène la largeur sous la limite et aplatit la transparence sur blanc.

    Une figure transparente devient illisible sur le fond sombre du LMS : le fond est posé ici,
    une fois, plutôt que laissé au thème.

    Une photographie se ramène plus bas, par la clé `largeur` de son entrée : en PNG, une photo
    de 1600 pixels pèse trois à quatre mégaoctets, ce qu'un apprenant sur données mobiles paie
    à chaque ouverture de la leçon, pour un détail que l'écran n'affiche pas.
    """
    from PIL import Image

    image = Image.open(io.BytesIO(octets))
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        fond = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(fond, image).convert("RGB")
    else:
        image = image.convert("RGB")
    if image.width > largeur:
        hauteur = round(image.height * largeur / image.width)
        image = image.resize((largeur, hauteur), Image.LANCZOS)
    sortie = io.BytesIO()
    image.save(sortie, format="PNG", optimize=True)
    return sortie.getvalue()


def credit(entree: dict) -> str:
    """La phrase de crédit, telle qu'elle finit la légende de la figure dans le YAML.

    Elle est écrite dans le catalogue au moment du téléchargement, et relue telle quelle par le
    test : la règle n'existe qu'ici, et personne n'a à la réécrire ailleurs pour la vérifier.

    Un article à neuf auteurs ferait une légende plus longue que la phrase qu'elle explique : le
    crédit visible nomme le premier auteur suivi de « et al. », l'usage des articles eux mêmes, et
    le tableau des crédits porte la liste entière. L'œuvre et la licence sont toujours nommées en
    entier, parce que ce sont elles qui permettent de remonter à la source.
    """
    return f"{entree['oeuvre']}, {entree.get('auteur_court') or entree['auteur']}, {entree['licence']}"


def tableau_credits() -> str:
    lignes = [MARQUE_DEBUT,
              "",
              "## Figures rapportées du web, sous licence vérifiée",
              "",
              "Rapportées et vérifiées par `docs/Ressources/illustrations.py`, qui refuse toute",
              "licence absente de sa liste. Les figures d'articles sont découpées de l'article",
              "publié, sans retouche ; les fichiers de Commons sont rendus en PNG, jamais servis",
              "en SVG. Le crédit est repris à la fin de la légende, là où l'apprenant le lit.",
              "",
              "| Fichier | Œuvre | Auteur | Licence | Origine |",
              "|---|---|---|---|---|"]
    for entree in SOURCEES:
        lignes.append("| `{nom}` | {oeuvre} | {auteur} | [{licence}]({url}) | {adresse} |".format(
            url=LICENCES_ADMISES[entree["licence"]], **entree))
    lignes += ["", MARQUE_FIN]
    return "\n".join(lignes)


def _ecrire_credits() -> None:
    texte = CREDITS.read_text(encoding="utf-8")
    bloc = tableau_credits()
    if MARQUE_DEBUT in texte:
        avant = texte[:texte.index(MARQUE_DEBUT)]
        apres = texte[texte.index(MARQUE_FIN) + len(MARQUE_FIN):]
        texte = avant + bloc + apres
    else:
        texte = texte.rstrip("\n") + "\n\n" + bloc + "\n"
    CREDITS.write_text(texte, encoding="utf-8", newline="\n")


def verifier() -> int:
    """Ce que lance la chaîne d'intégration : les fichiers sont là, et tous crédités."""
    fautes = []
    texte = CREDITS.read_text(encoding="utf-8") if CREDITS.exists() else ""
    for entree in SOURCEES:
        if entree["licence"] not in LICENCES_ADMISES:
            fautes.append(f"{entree['nom']} : licence « {entree['licence']} » hors liste admise")
        fichier = RESSOURCES / entree["nom"]
        if not fichier.exists():
            fautes.append(f"{entree['nom']} : absent de {RESSOURCES.name}/")
            continue
        if fichier.stat().st_size < 4096:
            fautes.append(f"{entree['nom']} : {fichier.stat().st_size} octets, téléchargement tronqué")
        attendue = entree.get("empreinte")
        if attendue:
            relevee = hashlib.sha256(fichier.read_bytes()).hexdigest()
            if relevee != attendue:
                fautes.append(f"{entree['nom']} : empreinte {relevee[:12]}, "
                              f"catalogue {attendue[:12]}. Le fichier livré n'est plus celui qui a "
                              "été vérifié : le retélécharger plutôt que le remplacer à la main.")
        if f"`{entree['nom']}`" not in texte:
            fautes.append(f"{entree['nom']} : aucune ligne dans CREDITS-ILLUSTRATIONS.md")
    for faute in fautes:
        print("  " + faute, file=sys.stderr)
    if fautes:
        print(f"{len(fautes)} illustration(s) sourcée(s) en défaut.", file=sys.stderr)
        return 1
    print(f"{len(SOURCEES)} illustrations sourcées, toutes présentes et créditées.")
    return 0


def telecharger() -> int:
    for entree in SOURCEES:
        if entree["licence"] not in LICENCES_ADMISES:
            raise SystemExit(f"{entree['nom']} : licence « {entree['licence']} » hors liste admise")
        brut = _rendre_pdf(entree) if entree["origine"] in PDF else _rendre_commons(entree)
        image = _reduire(brut, entree.get("largeur", LARGEUR_MAX))
        (RESSOURCES / entree["nom"]).write_bytes(image)
        entree["empreinte"] = hashlib.sha256(image).hexdigest()
        entree["credit"] = credit(entree)
        print(f"{entree['nom']:42s} {len(image):>8d} octets  "
              f"{entree['empreinte'][:12]}  {entree['licence']}")
    donnees = _catalogue()
    donnees["figures"] = [dict(e) for e in SOURCEES]
    CATALOGUE.write_text(json.dumps(donnees, ensure_ascii=False, indent=2) + chr(10),
                         encoding="utf-8", newline=chr(10))
    _ecrire_credits()
    print(f"\nCrédits réécrits dans {CREDITS.relative_to(RACINE)}")
    return 0


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    analyseur.add_argument("--verifier", action="store_true",
                           help="vérifie les fichiers livrés sans rien télécharger")
    arguments = analyseur.parse_args()
    return verifier() if arguments.verifier else telecharger()


if __name__ == "__main__":
    raise SystemExit(main())
