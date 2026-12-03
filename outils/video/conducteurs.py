"""Les conducteurs des vidéos d'ouverture : un par parcours, lus face caméra.

Les capsules face caméra du plan de tournage, et elles seules : `docs/Ressources/plan-tournage-ia-agentique.md`
en compte douze sur cent seize, trois par sous-parcours — ouverture de la partie, mise en garde,
remise du jalon. Tout le reste se tourne en capture d'écran avec voix, et n'a donc pas de
conducteur à lire face caméra.

Ce fichier porte pour l'instant les quatre **ouvertures de partie**. Les huit autres, mises en
garde et jalons, restent à écrire ; elles se posent ici, avec la même clé que dans le plan.

Le texte vit ici, en un seul endroit, et le script rend les deux fichiers dont la prise a besoin :

* le **conducteur** (`.docx`), à relire et à annoter avant de filmer ;
* le **prompteur** (`.html`), blanc sur noir, à poser sous la webcam (`F11`, puis `+` pour grossir).

Les deux ne peuvent donc pas diverger, ce qui arrivait quand ils étaient écrits à la main.

Usage : python outils/video/conducteurs.py [dossier de sortie]
"""
import pathlib
import sys
from html import escape

from docx import Document
from docx.shared import Inches, Pt, RGBColor

VERS = pathlib.Path("D:/OPENLAB/studio-academy/brut")
MARINE = RGBColor(0x00, 0x1E, 0x48)
ORANGE = RGBColor(0xEC, 0x76, 0x23)
ARDOISE = RGBColor(0x4A, 0x55, 0x68)

SILENCE = "«  silence, 2 secondes comptées  »"
GENERIQUE = "[ne rien dire, le carton prend la suite]"
MOTS_PAR_SECONDE = 2.6  # débit de lecture face caméra, mesuré sur la prise du 22 novembre

# Chaque conducteur : (clé de fichier, titre, sous-titre, [(repère, [lignes])]).
# Une ligne = une phrase = une respiration. Jamais deux idées sur la même ligne : au prompteur,
# l'œil saute à la ligne suivante, et la phrase coupée s'entend à l'enregistrement.
CONDUCTEURS = [
    ("I.1.1-ouverture",
     "I.1.1 — Ce que vous allez construire, et ce qu'on attend de vous",
     "Ouverture du parcours et de la partie I, face caméra, plein cadre",
     [
         ("0:00 – 0:11   Qui parle", [
             "Bonjour.",
             "Je suis Waopron Coulibaly, passionné d'intelligence artificielle, comme vous.",
             "Le parcours que je m'apprête à entamer avec vous s'intitule « Agent IA ».",
             SILENCE,
         ]),
         ("0:11 – 0:26   Ce que promet le parcours", [
             "Il va de ce que sait faire un modèle de langage,",
             "jusqu'à l'agent tenu en production, branché sur un vrai système d'information.",
             "Pas seulement une démonstration.",
             "Un agent qui tourne, qui se mesure, et qui se reprend quand il tombe.",
         ]),
         ("0:26 – 0:47   Comment il est fait", [
             "Ce parcours est organisé en quatre parties, composées de vingt-deux séances.",
             "Chaque partie se suit et se certifie seule.",
             "Prises dans l'ordre, elles forment une progression complète.",
             "Un projet final commun les traverse :",
             "les trois premières parties en déposent une base,",
             "la quatrième la rend et la défend.",
             SILENCE,
         ]),
         ("0:47 – 1:12   Ce qu'on vous demande", [
             "Tout le code s'écrit dans le cours, fichier après fichier, avec ses tests.",
             "Vous n'avez donc besoin d'aucun compte chez un fournisseur de modèle pour commencer.",
             "Ce qu'on vous demande, c'est de taper ce que vous voyez,",
             "et de tenir votre fichier de décisions dès la première séance.",
             "Je serai heureux de faire ce chemin avec vous.",
             "Alors, sans tarder, on commence par la partie I.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("I.1.1-suite",
     "I.1.1 (suite) — Ce que fait la partie I, et ce qu'elle ne fait pas",
     "Enchaîne sur l'ouverture, sans coupure de plan",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Première partie : comprendre et piloter un modèle de langage.",
             "Avant d'écrire le moindre agent.",
             SILENCE,
         ]),
         ("0:12 – 0:25   Ce que vous saurez faire", [
             "À la fin, vous saurez expliquer ce qu'un modèle calcule,",
             "ce qu'il ignore, et ce qu'il invente.",
             "Vous saurez lire une facture de jetons,",
             "et poser un plafond de dépense avant d'écrire une ligne de code.",
         ]),
         ("0:25 – 0:35   Ce qu'elle ne fait pas", [
             "Aucun agent ici, aucune boucle, aucun outil appelé par le modèle.",
             "Tout cela vient en partie II,",
             "et se comprend mieux une fois le modèle connu de l'intérieur.",
             "Cette partie se ferme sur votre registre de prompts mesurés,",
             "première des quatre pièces que la revue technique relira.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("II.4.1",
     "II.4.1 — Ce que vous allez écrire en cinq séances",
     "Ouverture de la partie II, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Deuxième partie : construire un agent, sans aucun framework.",
             "La boucle, les outils, les garde-fous, l'état, la reprise sur erreur.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Pourquoi sans framework", [
             "Parce qu'un framework cache exactement ce qu'il faut comprendre.",
             "Vous écrirez la boucle à la main,",
             "puis vous y brancherez un vrai modèle.",
             "Le jour où vous prendrez un cadre tout fait,",
             "vous saurez ce qu'il fait à votre place, et ce qu'il vous coûte.",
         ]),
         ("0:26 – 0:35   Ce qu'elle laisse derrière", [
             "Cette partie se ferme sur l'agent qui s'exécute de bout en bout,",
             "avec son fichier d'état et sa reprise.",
             "Deuxième pièce de la revue technique.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("III.9.1",
     "III.9.1 — Ce que votre agent ne sait pas encore faire",
     "Ouverture de la partie III, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Troisième partie : mémoire, documents, cadres et interopérabilité.",
             "L'agent de la partie II ne se souvient de rien.",
             "On va lui donner une mémoire longue.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Ce que vous saurez faire", [
             "Une recherche documentaire qui cite ses sources,",
             "et non qui les invente.",
             "Puis le même agent refait avec les cadres du marché,",
             "publié en MCP, et découpé en plusieurs agents qui se parlent.",
         ]),
         ("0:26 – 0:35   Ce qu'elle laisse derrière", [
             "Cette partie se ferme sur la recherche documentaire citée,",
             "et sur un choix de cadre argumenté sur des mesures, pas sur une impression.",
             "Troisième pièce de la revue technique.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("IV.15.1",
     "IV.15.1 — Ici, un projet d'agent se gagne ou se perd",
     "Ouverture de la partie IV, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Quatrième et dernière partie : sécuriser, déployer et exploiter un agent.",
             "C'est ici qu'un projet d'agent se gagne ou se perd.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Ce que vous saurez faire", [
             "Sécuriser l'agent, l'évaluer, tracer ce qu'il fait.",
             "L'empaqueter, le déployer par pipeline, l'exploiter en production.",
             "Et le brancher sur un système d'information réel.",
         ]),
         ("0:26 – 0:35   La soutenance", [
             "Vous rendrez ici le projet final,",
             "avec les trois pièces des parties précédentes.",
             "Et vous le défendrez devant la revue technique.",
             "C'est ce que vous montrerez à un recruteur.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),
]


def _aparte(ligne: str) -> bool:
    """Une indication de jeu, et non du texte à dire : elle ne se lit pas, et ne se compte pas."""
    return ligne.startswith(("«", "["))


def mots_dits(blocs) -> int:
    return sum(len(l.split()) for _, lignes in blocs for l in lignes if not _aparte(l))


def _docx(dossier: pathlib.Path, cle: str, titre: str, sous_titre: str, blocs) -> pathlib.Path:
    doc = Document()
    for section in doc.sections:
        section.top_margin = section.bottom_margin = Inches(0.8)
        section.left_margin = section.right_margin = Inches(1.0)

    p = doc.add_paragraph()
    r = p.add_run(titre)
    r.font.size, r.font.color.rgb, r.font.name = Pt(20), MARINE, "Segoe UI Semibold"

    p = doc.add_paragraph()
    r = p.add_run(sous_titre)
    r.font.size, r.font.color.rgb, r.font.name, r.italic = Pt(10), ORANGE, "Segoe UI", True

    for repere, lignes in blocs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        r = p.add_run(repere)
        r.font.size, r.font.color.rgb, r.font.name = Pt(11), ARDOISE, "Consolas"
        for ligne in lignes:
            q = doc.add_paragraph()
            q.paragraph_format.space_after = Pt(4)
            q.paragraph_format.left_indent = Inches(0.2)
            s = q.add_run(ligne)
            s.font.size, s.font.name = Pt(14), "Segoe UI"
            if _aparte(ligne):
                s.font.color.rgb, s.italic, s.font.size = ARDOISE, True, Pt(11)

    vers = dossier / (cle + ".conducteur.docx")
    doc.save(str(vers))
    return vers


def _html(dossier: pathlib.Path, cle: str, titre: str, sous_titre: str, blocs) -> pathlib.Path:
    """Le prompteur : blanc sur noir, très gros, et rien d'autre à l'écran.

    Pas de défilement automatique : l'orateur avance au rythme de sa phrase, pas à celui d'un
    minuteur. C'est la molette qui fait défiler, et elle s'arrête quand on s'arrête. Le texte est
    borné à vingt-quatre caractères de large : au-delà, l'œil balaie la ligne, et le balayage se
    voit à l'image.
    """
    corps = []
    for repere, lignes in blocs:
        corps.append("<h2>" + escape(repere) + "</h2>")
        for ligne in lignes:
            classe = ' class="aparte"' if _aparte(ligne) else ""
            corps.append("<p" + classe + ">" + escape(ligne) + "</p>")

    style = (
        "  html, body { background: #000; }\n"
        '  body { color: #fff; font-family: "Segoe UI", system-ui, sans-serif; font-size: 42px;\n'
        "         line-height: 1.5; margin: 0; padding: 12vh 8vw 60vh; max-width: 24ch; }\n"
        "  h1 { font-size: 28px; color: #EC7623; font-weight: 600; }\n"
        "  h1 small { display: block; color: #8aa3b5; font-size: 20px; font-weight: 400;\n"
        "             margin-top: 6px; }\n"
        "  h2 { font-size: 22px; color: #8aa3b5; font-weight: 400; margin: 1.6em 0 0.4em;\n"
        "       font-family: Consolas, monospace; }\n"
        "  p { margin: 0 0 0.55em; }\n"
        "  p.aparte { color: #8aa3b5; font-size: 26px; font-style: italic; }\n"
    )
    page = (
        "<!DOCTYPE html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<title>" + escape(titre) + "</title>\n<style>\n" + style + "</style>\n</head>\n<body>\n"
        "<h1>" + escape(titre) + "<small>" + escape(sous_titre) + "</small></h1>\n"
        + "\n".join(corps) + "\n</body>\n</html>\n"
    )
    vers = dossier / (cle + ".prompteur.html")
    vers.write_text(page, encoding="utf-8", newline="\n")
    return vers


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    dossier = pathlib.Path(argv[0]) if argv else VERS
    dossier.mkdir(parents=True, exist_ok=True)
    for cle, titre, sous_titre, blocs in CONDUCTEURS:
        _docx(dossier, cle, titre, sous_titre, blocs)
        _html(dossier, cle, titre, sous_titre, blocs)
        mots = mots_dits(blocs)
        print(cle + " : " + str(mots) + " mots dits, soit environ "
              + str(round(mots / MOTS_PAR_SECONDE)) + " secondes")
    print("Ecrits dans " + str(dossier))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
