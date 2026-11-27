# -*- coding: utf-8 -*-
"""Écrit les cinq couvertures du parcours Agents IA, sur le gabarit des couvertures livrées.

Le bloc du logo et la frise du bas sont repris tels quels de `couverture-docker.svg` : une couverture
qui s'écarte du gabarit se voit immédiatement dans le catalogue, à côté des autres.
"""
import io
import pathlib
import re

RACINE = pathlib.Path(__file__).resolve().parents[2]
RESSOURCES = RACINE / "apps" / "openlab_academy" / "openlab_academy" / "data" / "ressources"
GABARIT = RESSOURCES / "couverture-docker.svg"

POLICE = 'font-family="Montserrat, Helvetica, Arial, sans-serif"'
BLEU, BLEU_CLAIR, ORANGE, JAUNE, FOND, FOND2 = ("#244498", "#2890c8", "#ec7623", "#fcd80f",
                                                "#001e48", "#0a2a5c")


def _logo_et_frise(gabarit: str) -> tuple[str, str]:
    logo = gabarit[gabarit.index('  <g transform="translate(90 500)">'):gabarit.index('  <g transform="translate(819 232)">')]
    frise = gabarit[gabarit.index("  <g>\n    <rect x=\"0\" y=\"655\""):gabarit.rindex("</svg>")]
    return logo.rstrip("\n"), frise.rstrip("\n")


def _texte(x, y, contenu, taille, poids, couleur="#ffffff", espacement=None):
    espace = f' letter-spacing="{espacement}"' if espacement else ""
    return (f'  <text x="{x}" y="{y}" fill="{couleur}" {POLICE} font-size="{taille}" '
            f'font-weight="{poids}"{espace}>{contenu}</text>')


# motifs : chacun dit en trois formes ce que la partie enseigne
MOTIF_PROMPT = f"""\
  <g transform="translate(700 150)">
    <g stroke="{FOND}" stroke-width="8">
      <rect x="0" y="0" width="300" height="34" rx="17" fill="{BLEU_CLAIR}"/>
      <rect x="0" y="56" width="220" height="34" rx="17" fill="{BLEU_CLAIR}"/>
      <rect x="0" y="112" width="260" height="34" rx="17" fill="{JAUNE}"/>
      <rect x="0" y="168" width="150" height="34" rx="17" fill="{ORANGE}"/>
    </g>
    <path d="M 0 240 L 300 240" stroke="{BLEU_CLAIR}" stroke-width="14" stroke-linecap="round"/>
    <circle cx="225" cy="240" r="22" fill="{JAUNE}" stroke="{FOND}" stroke-width="8"/>
  </g>"""

MOTIF_BOUCLE = f"""\
  <g transform="translate(850 250)">
    <circle cx="0" cy="0" r="120" fill="none" stroke="{BLEU_CLAIR}" stroke-width="16"
            stroke-dasharray="150 38" stroke-linecap="round"/>
    <circle cx="0" cy="-120" r="26" fill="{JAUNE}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="120" cy="0" r="26" fill="{ORANGE}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="0" cy="120" r="26" fill="{BLEU_CLAIR}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="-120" cy="0" r="26" fill="{BLEU}" stroke="{FOND}" stroke-width="8"/>
    <rect x="-52" y="-26" width="104" height="52" rx="10" fill="{ORANGE}" stroke="{FOND}" stroke-width="8"/>
  </g>"""

MOTIF_GRAPHE = f"""\
  <g transform="translate(860 250)">
    <path d="M -110 -90 L 0 10 L 110 -90 M 0 10 L 0 130" fill="none" stroke="{BLEU_CLAIR}"
          stroke-width="14" stroke-linecap="round"/>
    <rect x="-152" y="-132" width="84" height="84" rx="12" fill="{JAUNE}" stroke="{FOND}" stroke-width="8"/>
    <rect x="68" y="-132" width="84" height="84" rx="12" fill="{ORANGE}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="0" cy="10" r="44" fill="{BLEU}" stroke="{FOND}" stroke-width="8"/>
    <rect x="-42" y="130" width="84" height="104" rx="10" fill="#ffffff" stroke="{FOND}" stroke-width="8"/>
    <path d="M -22 162 L 22 162 M -22 186 L 22 186 M -22 210 L 4 210" stroke="{BLEU}" stroke-width="9"
          stroke-linecap="round"/>
  </g>"""

MOTIF_BOUCLIER = f"""\
  <g transform="translate(860 240)">
    <path d="M 0 -130 L 110 -92 L 110 30 Q 110 122 0 160 Q -110 122 -110 30 L -110 -92 Z"
          fill="{BLEU}" stroke="#ffffff" stroke-width="12"/>
    <path d="M -46 14 L -8 56 L 54 -34" fill="none" stroke="{JAUNE}" stroke-width="18"
          stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M -150 206 L 150 206" stroke="{ORANGE}" stroke-width="16" stroke-linecap="round"/>
    <circle cx="-150" cy="206" r="20" fill="{BLEU_CLAIR}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="0" cy="206" r="20" fill="{BLEU_CLAIR}" stroke="{FOND}" stroke-width="8"/>
    <circle cx="150" cy="206" r="20" fill="{JAUNE}" stroke="{FOND}" stroke-width="8"/>
  </g>"""

MOTIF_QUATRE = f"""\
  <g transform="translate(700 186)">
    <g stroke="{FOND}" stroke-width="9">
      <rect x="0" y="0" width="112" height="112" rx="14" fill="{BLEU_CLAIR}"/>
      <rect x="128" y="0" width="112" height="112" rx="14" fill="{BLEU}"/>
      <rect x="0" y="128" width="112" height="112" rx="14" fill="{ORANGE}"/>
      <rect x="128" y="128" width="112" height="112" rx="14" fill="{JAUNE}"/>
    </g>
    <path d="M -24 272 L 264 272" stroke="{BLEU_CLAIR}" stroke-width="16" stroke-linecap="round"/>
  </g>"""

COUVERTURES = [
    ("couverture-agents-ia-i.svg", "Agents IA I, comprendre et piloter un modèle de langage",
     "PARCOURS AGENTS IA 1 / 4", ("Comprendre", "le modèle"), MOTIF_PROMPT),
    ("couverture-agents-ia-ii.svg", "Agents IA II, construire un agent sans framework",
     "PARCOURS AGENTS IA 2 / 4", ("Construire", "l'agent"), MOTIF_BOUCLE),
    ("couverture-agents-ia-iii.svg", "Agents IA III, mémoire, cadres et interopérabilité",
     "PARCOURS AGENTS IA 3 / 4", ("Mémoire,", "cadres, MCP"), MOTIF_GRAPHE),
    ("couverture-agents-ia-iv.svg", "Agents IA IV, sécuriser, déployer et exploiter un agent",
     "PARCOURS AGENTS IA 4 / 4", ("Sécuriser,", "exploiter"), MOTIF_BOUCLIER),
    ("couverture-filiere-agents-ia.svg", "Parcours Agents IA, Openlab Academy",
     "QUATRE SOUS-PARCOURS", ("Parcours", "Agents IA"), MOTIF_QUATRE),
]


def main():
    gabarit = io.open(GABARIT, encoding="utf-8", newline="").read().replace("\r\n", "\n")
    logo, frise = _logo_et_frise(gabarit)
    for nom, etiquette, surtitre, (ligne1, ligne2), motif in COUVERTURES:
        espacement = 7.5 if len(surtitre) < 26 else 5.5
        svg = "\n".join([
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 675" width="1200" height="675" '
            f'role="img" aria-label="{etiquette}">',
            f"  <title>{etiquette}</title>",
            f'  <rect width="1200" height="675" fill="{FOND}"/>',
            f'  <path d="M 660 0 L 1200 0 L 1200 675 L 480 675 Z" fill="{FOND2}"/>',
            _texte(90, 186, surtitre, 27, 600, ORANGE, espacement),
            _texte(90, 330, ligne1, 64, 800),
            _texte(90, 412, ligne2, 64, 800),
            logo,
            motif,
            frise,
            "</svg>",
            "",
        ])
        io.open(RESSOURCES / nom, "w", encoding="utf-8", newline="\n").write(svg)
        print(nom, len(svg), "octets")
    reste = [n for n, *_ in COUVERTURES if not re.match(r"[a-z0-9][a-z0-9-]{0,79}\.svg\Z", n)]
    assert not reste, reste


if __name__ == "__main__":
    main()
