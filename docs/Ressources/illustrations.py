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

LICENCES_ADMISES = {
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "Domaine public": "https://commons.wikimedia.org/wiki/Commons:Licensing",
}

# ---------------------------------------------------------------------------
# Le catalogue. Chaque entrée est épinglée : ni recherche ni classement au moment du
# téléchargement, pour que deux exécutions rapportent la même image.
# ---------------------------------------------------------------------------
SOURCEES = (
    # --- figures d'articles, sous CC BY 4.0 (licence relevée sur la page arXiv de l'article) ---
    {
        "nom": "source-boucle-react.png",
        "auteur_court": "Yao et al.",
        "origine": "arxiv", "ref": "2210.03629", "page": 1, "zone": (95, 60, 520, 470), "zoom": 2.6,
        "auteur": "Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao",
        "oeuvre": "ReAct: Synergizing Reasoning and Acting in Language Models, figure 1",
        "licence": "CC BY 4.0", "adresse": "https://arxiv.org/abs/2210.03629",
        "sujet": "La boucle Think, Act, Observe, comparée aux trois autres façons de demander",
    },
    {
        "nom": "source-arbre-de-pensees.png",
        "auteur_court": "Yao et al.",
        "origine": "arxiv", "ref": "2305.10601", "page": 1, "zone": (100, 60, 515, 282), "zoom": 2.6,
        "auteur": "Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L. Griffiths, Yuan Cao, Karthik Narasimhan",
        "oeuvre": "Tree of Thoughts: Deliberate Problem Solving with Large Language Models, figure 1",
        "licence": "CC BY 4.0", "adresse": "https://arxiv.org/abs/2305.10601",
        "sujet": "Quatre façons de décomposer un problème, de la réponse directe à l'arbre exploré",
    },
    {
        "nom": "source-reflexion-reprise.png",
        "auteur_court": "Shinn et al.",
        "origine": "arxiv", "ref": "2303.11366", "page": 3, "zone": (100, 60, 515, 296), "zoom": 2.6,
        "auteur": "Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao",
        "oeuvre": "Reflexion: Language Agents with Verbal Reinforcement Learning, figure 2",
        "licence": "CC BY 4.0", "adresse": "https://arxiv.org/abs/2303.11366",
        "sujet": "Mémoire courte, mémoire longue et retour d'échec : l'agent qui reprend après s'être trompé",
    },
    {
        "nom": "source-chaine-de-pensee.png",
        "auteur_court": "Wei et al.",
        "origine": "arxiv", "ref": "2201.11903", "page": 0, "zone": (100, 420, 515, 672), "zoom": 2.6,
        "auteur": "Jason Wei, Xuezhi Wang, Dale Schuurmans, Maarten Bosma, Brian Ichter, Fei Xia, Ed Chi, Quoc Le, Denny Zhou",
        "oeuvre": "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models, figure 1",
        "licence": "CC BY 4.0", "adresse": "https://arxiv.org/abs/2201.11903",
        "sujet": "Le même problème, avec et sans l'exemple qui montre le raisonnement",
    },
    # --- figures de Wikimedia Commons (licence relevée par l'API, champ LicenseShortName) ---
    {
        "nom": "source-transformeur-complet.png",
        "origine": "commons", "ref": "File:Transformer, full architecture.png",
        "auteur": "dvgodoy", "oeuvre": "Transformer, full architecture",
        "licence": "CC BY 4.0",
        "adresse": "https://commons.wikimedia.org/wiki/File:Transformer,_full_architecture.png",
        "sujet": "L'architecture complète d'un transformeur, encodeur et décodeur",
    },
    {
        "nom": "source-attention-multi-tetes.png",
        "origine": "commons", "ref": "File:Multiheaded attention, block diagram.png",
        "auteur": "dvgodoy", "oeuvre": "Multiheaded attention, block diagram",
        "licence": "CC BY 4.0",
        "adresse": "https://commons.wikimedia.org/wiki/File:Multiheaded_attention,_block_diagram.png",
        "sujet": "L'attention à plusieurs têtes, vue en blocs",
    },
    {
        "nom": "source-attention-causale.png",
        "origine": "commons", "ref": "File:Decoder self-attention with causal masking, detailed diagram.png",
        "auteur": "dvgodoy", "oeuvre": "Decoder self-attention with causal masking, detailed diagram",
        "licence": "CC BY 4.0",
        "adresse": "https://commons.wikimedia.org/wiki/File:Decoder_self-attention_with_causal_masking,_detailed_diagram.png",
        "sujet": "Le masque causal : pourquoi un modèle de génération ne lit jamais la suite",
    },
    {
        "nom": "source-index-hnsw.png",
        "origine": "commons", "ref": "File:Hierarchical Navigable Small World (HNSW).png",
        "auteur": "Rose electric", "oeuvre": "Hierarchical Navigable Small World (HNSW)",
        "licence": "CC BY 4.0",
        "adresse": "https://commons.wikimedia.org/wiki/File:Hierarchical_Navigable_Small_World_(HNSW).png",
        "sujet": "L'index vectoriel en graphe de voisinage, et sa recherche par étages",
    },
    {
        "nom": "source-plongements-cbow-skipgram.png",
        "origine": "commons", "ref": "File:Word embeddings CBOW.svg",
        "auteur": "Jeran Renz", "oeuvre": "Word embeddings CBOW",
        "licence": "CC BY-SA 4.0",
        "adresse": "https://commons.wikimedia.org/wiki/File:Word_embeddings_CBOW.svg",
        "sujet": "Apprendre un plongement en devinant le mot d'après son entourage",
    },
)


def _lire(url: str, timeout: int = 90) -> bytes:
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(requete, timeout=timeout) as reponse:
        return reponse.read()


def _rendre_arxiv(entree: dict) -> bytes:
    """Découpe une figure de l'article, à la position épinglée, et la rend en PNG.

    Le PDF est lu, jamais exécuté, et il ne reste pas dans le dépôt : seule l'image sort.
    """
    import fitz  # PyMuPDF, seulement nécessaire au téléchargement

    pdf = _lire(f"https://arxiv.org/pdf/{entree['ref']}")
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
    return _lire(infos.get("thumburl") or infos["url"])


def _reduire(octets: bytes) -> bytes:
    """Ramène la largeur sous la limite et aplatit la transparence sur blanc.

    Une figure transparente devient illisible sur le fond sombre du LMS : le fond est posé ici,
    une fois, plutôt que laissé au thème.
    """
    from PIL import Image

    image = Image.open(io.BytesIO(octets))
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        fond = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(fond, image).convert("RGB")
    else:
        image = image.convert("RGB")
    if image.width > LARGEUR_MAX:
        hauteur = round(image.height * LARGEUR_MAX / image.width)
        image = image.resize((LARGEUR_MAX, hauteur), Image.LANCZOS)
    sortie = io.BytesIO()
    image.save(sortie, format="PNG", optimize=True)
    return sortie.getvalue()


def credit(entree: dict) -> str:
    """La phrase de crédit, telle qu'elle doit finir la légende de la figure dans le YAML.

    Un article à neuf auteurs ferait une légende plus longue que la phrase qu'elle explique :
    le crédit visible nomme le premier auteur suivi de « et al. », l'usage des articles eux mêmes,
    et le tableau des crédits porte la liste entière. L'œuvre et la licence, elles, sont toujours
    nommées en entier, parce que ce sont elles qui permettent de remonter à la source.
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
        brut = _rendre_arxiv(entree) if entree["origine"] == "arxiv" else _rendre_commons(entree)
        image = _reduire(brut)
        (RESSOURCES / entree["nom"]).write_bytes(image)
        empreinte = hashlib.sha256(image).hexdigest()[:12]
        print(f"{entree['nom']:42s} {len(image):>8d} octets  {empreinte}  {entree['licence']}")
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
