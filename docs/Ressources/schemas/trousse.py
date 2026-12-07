"""Trousse de dessin des schémas de cours : primitives SVG, palette et mise en page.

Un schéma de l'Academy est du code, pas une pièce jointe. La conséquence pratique tient en trois points :
le rendu est reproductible octet pour octet, une correction se lit dans un diff, et aucun outil extérieur
ni aucun compte n'est nécessaire pour rouvrir une figure dans deux ans.

Déterminisme : aucune date, aucun identifiant aléatoire, coordonnées arrondies au centième, attributs écrits
dans un ordre fixe. Deux exécutions produisent le même octet.

Couleurs : palette validée pour la vision des couleurs (écarts OKLab contrôlés en clair et en sombre), avec
les deux modes déclarés dans la feuille de style embarquée. Une figure ouverte dans un thème sombre se
relit sans être retournée.
"""
from __future__ import annotations

import html
from dataclasses import dataclass, field

# Palette : trois teintes catégorielles, encre et surfaces, en clair puis en sombre.
CLAIR = {
    "surface": "#fcfcfb", "encre": "#0b0b0b", "encre2": "#52514e", "attenue": "#898781",
    "trait": "#c3c2b7", "grille": "#e1e0d9",
    "s1": "#2a78d6", "s2": "#eb6834", "s3": "#1baf7a",
    "bon": "#0ca30c", "attention": "#fab219", "serieux": "#ec835a", "critique": "#d03b3b",
}
SOMBRE = {
    "surface": "#1a1a19", "encre": "#f0efec", "encre2": "#c3c2b7", "attenue": "#898781",
    "trait": "#383835", "grille": "#2c2c2a",
    "s1": "#3987e5", "s2": "#d95926", "s3": "#199e70",
    "bon": "#0ca30c", "attention": "#fab219", "serieux": "#ec835a", "critique": "#d03b3b",
}
POLICE = 'system-ui, -apple-system, "Segoe UI", sans-serif'


def _n(valeur: float) -> str:
    """Nombre écrit sans flottement : deux décimales au plus, sans zéro inutile."""
    texte = f"{valeur:.2f}".rstrip("0").rstrip(".")
    return "0" if texte in ("", "-0") else texte


def _t(texte: str) -> str:
    return html.escape(texte, quote=True)


def _nombre_lisible(valeur: float, decimales: int | None = None) -> str:
    """Un nombre de graphique, écrit comme on l'écrit en français.

    Au delà de dix mille, les chiffres se groupent par trois avec une espace fine insécable
    (U+202F) : « 393 000 » se lit d'un coup d'œil, « 393000 » se compte. L'espace est insécable
    pour qu'un rendu n'aille jamais passer la ligne au milieu d'un nombre.
    """
    if decimales is not None:
        entier, _, fraction = f"{valeur:,.{decimales}f}".partition(".")
        groupe = entier.replace(",", " ") if abs(valeur) >= 10_000 else entier.replace(",", "")
        return groupe + ("," + fraction if fraction else "")
    if float(valeur).is_integer() and abs(valeur) >= 10_000:
        return f"{int(valeur):,}".replace(",", " ")
    return f"{valeur:g}".replace(".", ",")  # la virgule décimale, en français


def _largeur_estimee(texte: str, taille: float) -> float:
    """Largeur approchée d'une chaîne, pour refuser un texte qui sortirait du dessin.

    Approchée, et volontairement : mesurer vraiment demanderait la police, donc une dépendance et
    un rendu. Le facteur 0,55 em est l'ordre de grandeur d'une sans-serif courante, et il suffit
    pour attraper un débordement franc, le seul qui compte ici.
    """
    return 0.55 * taille * len(texte)


# Publique sous ce nom : la trousse refuse un texte qui sort du dessin, jamais un texte qui sort de
# la boite ou on a voulu le mettre. Un appelant qui place lui-meme doit donc pouvoir mesurer avant.
largeur_estimee = _largeur_estimee


@dataclass
class Dessin:
    """Accumulateur d'éléments SVG. L'ordre d'ajout est l'ordre de rendu."""

    largeur: float
    hauteur: float
    titre: str
    elements: list[str] = field(default_factory=list)

    def ajouter(self, element: str) -> None:
        self.elements.append(element)

    # ---- primitives -------------------------------------------------------
    def boite(self, x: float, y: float, l: float, h: float, *, teinte: str = "trait",
              remplissage: str | None = None, rayon: float = 8, tirets: bool = False) -> None:
        style = [f'x="{_n(x)}"', f'y="{_n(y)}"', f'width="{_n(l)}"', f'height="{_n(h)}"',
                 f'rx="{_n(rayon)}"', f'class="b-{teinte}"']
        if remplissage:
            style.append(f'fill="var(--{remplissage})"')
        else:
            style.append('fill="var(--surface)"')
        if tirets:
            style.append('stroke-dasharray="5 4"')
        self.ajouter(f"<rect {' '.join(style)}/>")

    def texte(self, x: float, y: float, contenu: str, *, taille: float = 13, gras: bool = False,
              ancre: str = "middle", couleur: str = "encre") -> None:
        """Une ligne de texte, refusée si elle sort du dessin.

        Un titre trop long ne se voit pas sur un aperçu : les rasteriseurs disponibles ici rendent
        dans une police de repli plus étroite que le `system-ui` livré, si bien qu'une ligne qui
        tient à l'aperçu peut déborder chez l'apprenant. Le contrôle est donc fait sur l'estimation,
        à la construction. Le texte pivoté passe par `ajouter` et n'est pas concerné : il s'étend
        en hauteur.
        """
        largeur = _largeur_estimee(contenu, taille) * (1.04 if gras else 1.0)
        gauche = {"middle": x - largeur / 2, "start": x, "end": x - largeur}[ancre]
        if gauche < -1 or gauche + largeur > self.largeur + 1:
            raise ValueError(
                f"texte : « {contenu[:48]} » déborde du dessin ({_n(gauche)} à "
                f"{_n(gauche + largeur)} pour une largeur de {_n(self.largeur)}). "
                f"Couper la ligne en deux, ou élargir le dessin.")
        poids = ' font-weight="600"' if gras else ""
        self.ajouter(f'<text x="{_n(x)}" y="{_n(y)}" text-anchor="{ancre}" font-size="{_n(taille)}"'
                     f'{poids} fill="var(--{couleur})">{_t(contenu)}</text>')

    def lignes_de_texte(self, x: float, y: float, lignes: list[str], *, taille: float = 12,
                        interligne: float = 15, ancre: str = "middle", couleur: str = "encre2") -> None:
        for i, ligne in enumerate(lignes):
            self.texte(x, y + i * interligne, ligne, taille=taille, ancre=ancre, couleur=couleur)

    # les teintes pour lesquelles une pointe de flèche est déclarée dans le rendu. Une flèche d'une
    # autre teinte partirait sans pointe, et rien ne le dirait : le SVG reste valide, le trait
    # s'affiche, et seul un œil attentif remarque qu'il ne pointe nulle part.
    TEINTES_FLECHE = ("attenue", "s1", "s2", "s3", "critique", "bon")

    def fleche(self, x1: float, y1: float, x2: float, y2: float, *, teinte: str = "attenue",
               courbe: float = 0, tirets: bool = False) -> None:
        if teinte not in self.TEINTES_FLECHE:
            raise ValueError(f"fleche : aucune pointe n'est déclarée pour la teinte « {teinte} ». "
                             f"Teintes possibles : {', '.join(self.TEINTES_FLECHE)}.")
        if courbe:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            chemin = f"M {_n(x1)} {_n(y1)} Q {_n(mx + courbe)} {_n(my)} {_n(x2)} {_n(y2)}"
        else:
            chemin = f"M {_n(x1)} {_n(y1)} L {_n(x2)} {_n(y2)}"
        style = f' stroke-dasharray="5 4"' if tirets else ""
        self.ajouter(f'<path d="{chemin}" fill="none" stroke="var(--{teinte})" stroke-width="2"'
                     f'{style} marker-end="url(#pointe-{teinte})"/>')

    def barre(self, x: float, y: float, l: float, h: float, teinte: str) -> None:
        """Barre à bout arrondi côté donnée, ancrée sur la ligne de base."""
        self.ajouter(f'<rect x="{_n(x)}" y="{_n(y)}" width="{_n(l)}" height="{_n(h)}" rx="4" ry="4"'
                     f' fill="var(--{teinte})"/>')
        self.ajouter(f'<rect x="{_n(x)}" y="{_n(y + h - 6)}" width="{_n(l)}" height="6"'
                     f' fill="var(--{teinte})"/>')

    # ---- graphiques -------------------------------------------------------
    #
    # Un chiffre de cours se dessine ici, jamais dans un tableur : il suit alors la même règle que
    # les schémas, reproductible octet pour octet et corrigé dans un diff. Les deux primitives
    # ci-dessous n'acceptent que des séries étiquetées, parce qu'un graphique sans unité ni source
    # n'apprend rien et ne se vérifie pas.

    TEINTES_SERIE = ("s1", "s2", "s3", "attenue")

    def _teintes(self, nombre: int, quoi: str) -> tuple[str, ...]:
        """Les teintes catégorielles, dans l'ordre, et le refus au delà de quatre.

        La palette n'a que trois teintes catégorielles dont les écarts ont été contrôlés pour la
        vision des couleurs, plus un gris. Une cinquième inventée ici passerait la relecture et
        serait illisible pour une partie des apprenants : mieux vaut regrouper la queue de
        distribution sous « autres », ce qui se lit de toute façon mieux.
        """
        if not 1 <= nombre <= len(self.TEINTES_SERIE):
            raise ValueError(f"{quoi} : {nombre} parts demandées, la palette en porte "
                             f"{len(self.TEINTES_SERIE)} distinguables. Regrouper le reste.")
        return self.TEINTES_SERIE[:nombre]

    def camembert(self, cx: float, cy: float, rayon: float, parts: list[tuple[str, float]], *,
                  decimales: int = 0) -> None:
        """Camembert à quatre parts au plus, avec sa légende et ses pourcentages calculés.

        Les pourcentages ne sont pas saisis à la main : ils se déduisent des valeurs, pour qu'un
        total qui ne fait pas 100 soit impossible à livrer.
        """
        import math

        teintes = self._teintes(len(parts), "camembert")
        total = sum(valeur for _, valeur in parts)
        if total <= 0:
            raise ValueError("camembert : le total des parts doit être positif")

        angle = -90.0
        for (libelle, valeur), teinte in zip(parts, teintes):
            balaye = 360.0 * valeur / total
            fin = angle + balaye
            if balaye >= 359.999:  # une part unique : le cercle entier, qu'un arc ne sait pas tracer
                self.ajouter(f'<circle cx="{_n(cx)}" cy="{_n(cy)}" r="{_n(rayon)}"'
                             f' fill="var(--{teinte})"/>')
            else:
                x1 = cx + rayon * math.cos(math.radians(angle))
                y1 = cy + rayon * math.sin(math.radians(angle))
                x2 = cx + rayon * math.cos(math.radians(fin))
                y2 = cy + rayon * math.sin(math.radians(fin))
                grand = 1 if balaye > 180 else 0
                self.ajouter(f'<path d="M {_n(cx)} {_n(cy)} L {_n(x1)} {_n(y1)}'
                             f' A {_n(rayon)} {_n(rayon)} 0 {grand} 1 {_n(x2)} {_n(y2)} Z"'
                             f' fill="var(--{teinte})" stroke="var(--surface)" stroke-width="2"/>')
            milieu = math.radians(angle + balaye / 2)
            if balaye >= 18:  # sous ce seuil l'étiquette chevauche sa voisine : elle reste en légende
                self.texte(cx + rayon * 0.62 * math.cos(milieu),
                           cy + rayon * 0.62 * math.sin(milieu) + 4,
                           f"{100 * valeur / total:.{decimales}f} %",
                           taille=12, gras=True, couleur="surface")
            angle = fin

        haut = cy - rayon + 6
        for i, ((libelle, valeur), teinte) in enumerate(zip(parts, teintes)):
            y = haut + i * 22
            self.ajouter(f'<rect x="{_n(cx + rayon + 24)}" y="{_n(y - 10)}" width="13" height="13"'
                         f' rx="3" fill="var(--{teinte})"/>')
            self.texte(cx + rayon + 44, y, libelle, taille=12.5, ancre="start", couleur="encre")

    def histogramme(self, x: float, y: float, largeur: float, hauteur: float,
                    parts: list[tuple[str, float]], *, unite: str = "",
                    maximum: float | None = None, colonne_libelle: float = 190,
                    decimales: int | None = None) -> None:
        """Diagramme en bâtons horizontaux : une barre par part, l'échelle déduite des valeurs.

        Horizontal et non vertical, parce qu'un libellé de cours tient rarement sous une barre
        verticale sans être tourné, et qu'un texte tourné ne se lit pas sur un téléphone.

        `decimales` force le nombre de décimales : un prix s'écrit « 0,60 $ » et non « 0,6 $ »,
        et c'est la seule façon d'obtenir le zéro final, qu'un formatage automatique supprime.
        """
        teintes = self._teintes(min(len(parts), len(self.TEINTES_SERIE)), "histogramme")             if len(parts) <= len(self.TEINTES_SERIE) else None
        plafond = maximum if maximum is not None else max(valeur for _, valeur in parts)
        if plafond <= 0:
            raise ValueError("histogramme : il faut au moins une valeur positive")

        piste = x + colonne_libelle
        utile = largeur - colonne_libelle - 70
        pas = hauteur / len(parts)
        epaisseur = min(26.0, pas * 0.56)
        for i, (libelle, valeur) in enumerate(parts):
            centre = y + pas * (i + 0.5)
            self.texte(piste - 12, centre + 4, libelle, taille=12.5, ancre="end", couleur="encre")
            teinte = teintes[i] if teintes else "s1"
            longueur = max(2.0, utile * valeur / plafond)
            self.ajouter(f'<rect x="{_n(piste)}" y="{_n(centre - epaisseur / 2)}"'
                         f' width="{_n(longueur)}" height="{_n(epaisseur)}" rx="3"'
                         f' fill="var(--{teinte})"/>')
            valeur_lue = (f"{_nombre_lisible(valeur, decimales)}"
                          f"{(' ' + unite) if unite else ''}")
            depart_valeur = piste + longueur + 10
            # la valeur s'écrit à droite de la barre : si elle sort du dessin, personne ne la lit,
            # et le défaut ne se voit que sur un aperçu. On le refuse ici plutôt qu'à l'œil.
            if depart_valeur + _largeur_estimee(valeur_lue, 12.5) > self.largeur - 8:
                raise ValueError(
                    f"histogramme : « {valeur_lue} » déborde du dessin. Raccourcir l'unité (la "
                    f"porter en sous-titre), réduire colonne_libelle, ou élargir le dessin.")
            self.texte(depart_valeur, centre + 4, valeur_lue,
                       taille=12.5, gras=True, ancre="start", couleur="encre")
        self.ajouter(f'<path d="M {_n(piste)} {_n(y)} L {_n(piste)} {_n(y + hauteur)}"'
                     f' stroke="var(--trait)" stroke-width="1.5"/>')

    # ---- rendu ------------------------------------------------------------
    def _variables(self, valeurs: dict[str, str]) -> str:
        return "".join(f"  --{cle}: {val};\n" for cle, val in valeurs.items())

    def rendre(self) -> str:
        pointes = "".join(
            f'<marker id="pointe-{t}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6"'
            f' markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M 0 0 L 10 5 L 0 10 z" fill="var(--{t})"/></marker>'
            for t in self.TEINTES_FLECHE)
        style = (
            "svg{font-family:" + POLICE + ";background:var(--surface)}\n"
            ":root{\n" + self._variables(CLAIR) + "}\n"
            "@media (prefers-color-scheme: dark){:root{\n" + self._variables(SOMBRE) + "}}\n"
            "rect[class^='b-']{stroke-width:1.5}\n"
            + "".join(f".b-{t}{{stroke:var(--{t})}}\n" for t in CLAIR)
        )
        corps = "\n".join(self.elements)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {_n(self.largeur)} {_n(self.hauteur)}"'
            f' width="{_n(self.largeur)}" height="{_n(self.hauteur)}" role="img"'
            f' aria-label="{_t(self.titre)}">\n'
            f"<title>{_t(self.titre)}</title>\n"
            f"<defs>{pointes}</defs>\n"
            f"<style>\n{style}</style>\n"
            f'<rect width="{_n(self.largeur)}" height="{_n(self.hauteur)}" fill="var(--surface)"/>\n'
            f"{corps}\n</svg>\n")
