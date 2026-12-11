"""Figures du bloc 2 de Vibecoding III : écrans, états, accessibilité, maquettes.

Suite de `figures_vibecoding_produit`, qui porte le bloc 1. Séparées parce que les deux blocs
n'ont pas la même durée de vie : les faits du bloc 1 viennent de la littérature produit, ceux du
bloc 2 d'une norme datée, la WCAG, qui bouge.

Quatre fonctions portent des faits relevés le 8 décembre 2026 dans leurs sources, et sont les
premières à relire si ces sources changent :

- `vce_trois_limites_de_temps` : 0,1 s / 1 s / 10 s, Nielsen Norman Group, « Response Time
  Limits », d'après Miller 1968 et Card et al. 1991 ; l'article précise que ces seuils sont
  les mêmes depuis trente ans.
- `vce_contraste_et_cible`     : WCAG 2.2, w3.org/TR/WCAG22 — 1.4.3 Contrast (Minimum) AA
  4,5:1, texte large 3:1, « large » valant 18 points ou 14 points en gras ;
  1.4.11 Non-text Contrast AA 3:1 ; 2.5.8 Target Size (Minimum) AA 24 par 24 pixels CSS.
- `vce_wcag_quatre_principes`  : WCAG 2.2, publiée le 5 octobre 2023, neuf critères ajoutés et
  4.1.1 Parsing devenu obsolète et retiré.
- `vce_navigation_clavier`     : ordre de tabulation et indicateur de focus ; 2.4.11 Focus Not
  Obscured est l'un des neuf critères ajoutés par la 2.2.
"""
from trousse import Dessin


# ---------------------------------------------------------------------------
# Séance 04 — Parcours, navigation, états d'écran
# ---------------------------------------------------------------------------

def vce_cinq_etats_d_un_ecran() -> Dessin:
    d = Dessin(900, 440, "Un écran, cinq états, et celui qu'on oublie toujours")
    d.texte(450, 30, "Un écran, cinq états, et celui qu'on oublie toujours", taille=16, gras=True)
    d.texte(450, 52, "Un écran n'est pas une image : c'est cinq images, et le succès est la plus rare.",
            taille=12, couleur="encre2")
    etats = [
        ("Chargement", "La donnée arrive", "Dire que ça travaille, pas une page blanche", "s1"),
        ("Vide", "Il n'y a rien à montrer", "Nommer la situation, proposer l'action suivante", "s2"),
        ("Erreur", "Le serveur a refusé", "Dire quoi, et comment reprendre", "critique"),
        ("Succès", "Tout va bien", "Le seul qu'on dessine d'ordinaire", "bon"),
        ("Droits manquants", "Ce n'est pas pour vous", "Jamais « introuvable » pour cacher un refus", "attention"),
    ]
    y = 80
    for nom, quand, quoi, teinte in etats:
        d.boite(30, y, 170, 58, teinte=teinte, rayon=6)
        d.texte(115, y + 33, nom, taille=13, gras=True)
        d.boite(212, y, 220, 58, teinte="trait", rayon=6)
        d.texte(322, y + 33, quand, taille=12, couleur="encre")
        d.boite(444, y, 426, 58, teinte="attenue", rayon=6, tirets=True)
        d.texte(657, y + 33, quoi, taille=12, couleur="encre2")
        y += 70
    d.texte(450, 428, "L'agent ne dessine que le succès si vous ne lui demandez que le succès.",
            taille=12, couleur="encre2")
    return d


def vce_trois_limites_de_temps() -> Dessin:
    d = Dessin(900, 390, "Trois seuils de temps, et ce que l'écran doit faire à chacun")
    d.texte(450, 30, "Trois seuils de temps, et ce que l'écran doit faire à chacun", taille=16, gras=True)
    d.texte(450, 52, "Nielsen Norman Group, « Response Time Limits », d'après Miller 1968 et Card 1991",
            taille=11, couleur="encre2")
    seuils = [
        ("0,1 s", "Perçu comme instantané", "Rien à afficher : la réponse est déjà là", "bon"),
        ("1 s", "Le fil de la pensée tient", "Pas d'indicateur, mais plus de marge", "s2"),
        ("10 s", "Limite de l'attention", "Au-delà, l'esprit part ailleurs : montrez où ça en est", "attention"),
    ]
    y = 86
    for seuil, effet, consigne, teinte in seuils:
        d.boite(30, y, 130, 72, teinte=teinte, rayon=8)
        d.texte(95, y + 42, seuil, taille=20, gras=True)
        d.boite(174, y, 250, 72, teinte="trait", rayon=6)
        d.texte(299, y + 42, effet, taille=12, couleur="encre")
        d.boite(436, y, 434, 72, teinte="attenue", rayon=6, tirets=True)
        d.texte(653, y + 42, consigne, taille=12, couleur="encre2")
        y += 88
    d.texte(450, 358, "Ces seuils tiennent depuis trente ans : ils dépendent de la perception",
            taille=12, couleur="encre2")
    d.texte(450, 376, "humaine, pas de la vitesse des machines.", taille=12, couleur="encre2")
    return d


def vce_carte_des_ecrans() -> Dessin:
    d = Dessin(900, 420, "La carte des écrans se dessine avant le premier écran")
    d.texte(450, 30, "La carte des écrans se dessine avant le premier écran", taille=16, gras=True)
    d.texte(450, 52, "Ce que l'agent ne peut pas deviner : d'où l'on vient, et où l'on repart.",
            taille=12, couleur="encre2")
    d.boite(40, 86, 180, 70, teinte="s1", rayon=8)
    d.texte(130, 112, "Liste", taille=14, gras=True)
    d.texte(130, 134, "ce qui existe déjà", taille=11, couleur="encre2")
    d.boite(360, 86, 180, 70, teinte="s2", rayon=8)
    d.texte(450, 112, "Détail", taille=14, gras=True)
    d.texte(450, 134, "une ligne, en entier", taille=11, couleur="encre2")
    d.boite(680, 86, 180, 70, teinte="s3", rayon=8)
    d.texte(770, 112, "Édition", taille=14, gras=True)
    d.texte(770, 134, "ce qu'on peut changer", taille=11, couleur="encre2")
    d.fleche(220, 121, 360, 121, teinte="s1")
    d.fleche(540, 121, 680, 121, teinte="s2")
    d.fleche(770, 160, 130, 160, teinte="attenue", courbe=0.35, tirets=True)
    d.texte(450, 212, "retour à la liste après enregistrement", taille=11, couleur="encre2")
    d.boite(40, 240, 820, 64, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 262, "Chaque flèche porte une question que l'agent tranchera sinon tout seul",
            taille=13, gras=True)
    d.texte(450, 286, "Où revient-on après avoir enregistré ? Que voit-on si la liste est vide ?",
            taille=12, couleur="encre2")
    d.boite(40, 322, 820, 68, teinte="critique", rayon=8)
    d.texte(450, 346, "Sans carte, chaque écran est juste et l'ensemble est faux", taille=13, gras=True)
    d.texte(450, 370, "Trois écrans impeccables qui ne se parlent pas ne font pas une application.",
            taille=12, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 05 — Accessibilité, et la maquette comme référence
# ---------------------------------------------------------------------------

def vce_wcag_quatre_principes() -> Dessin:
    d = Dessin(900, 400, "Les quatre principes de la WCAG, et ce qu'ils demandent")
    d.texte(450, 30, "Les quatre principes de la WCAG, et ce qu'ils demandent", taille=16, gras=True)
    d.texte(450, 52, "WCAG 2.2, publiée le 5 octobre 2023 : neuf critères ajoutés, 4.1.1 retiré",
            taille=11, couleur="encre2")
    principes = [
        ("Perceptible", "Se voit, s'entend", ["contraste", "texte alternatif"], "s1"),
        ("Utilisable", "Se manœuvre", ["clavier", "cible assez grande"], "s2"),
        ("Compréhensible", "Se devine", ["libellés clairs", "erreurs expliquées"], "s3"),
        ("Robuste", "Tient dans les outils", ["balisage lisible", "par l'assistance"], "bon"),
    ]
    x = 30
    for nom, quoi, exemples, teinte in principes:
        d.boite(x, 84, 200, 150, teinte=teinte, rayon=8)
        d.texte(x + 100, 112, nom, taille=14, gras=True)
        d.texte(x + 100, 140, quoi, taille=12, couleur="encre")
        d.lignes_de_texte(x + 100, 172, exemples, taille=11, couleur="encre2")
        x += 215
    d.boite(30, 254, 840, 60, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 276, "Trois niveaux : A, AA, AAA. La cible usuelle d'un projet est AA.",
            taille=13, gras=True)
    d.texte(450, 300, "AAA n'est pas « mieux partout » : la norme ne le pose pas en objectif général.",
            taille=11, couleur="encre2")
    d.boite(30, 330, 840, 60, teinte="critique", rayon=8)
    d.texte(450, 352, "Un agent ne vérifie rien de cela si on ne le lui demande pas",
            taille=13, gras=True)
    d.texte(450, 376, "Il écrira du HTML plausible, et plausible n'est pas accessible.",
            taille=12, couleur="encre2")
    return d


def vce_contraste_et_cible() -> Dessin:
    d = Dessin(900, 400, "Deux chiffres qui se vérifient, et une taille qui se mesure")
    d.texte(450, 30, "Deux chiffres qui se vérifient, et une taille qui se mesure", taille=16, gras=True)
    d.texte(450, 52, "WCAG 2.2, critères 1.4.3, 1.4.11 et 2.5.8, niveau AA", taille=11, couleur="encre2")
    mesures = [
        ("4,5 : 1", "Texte courant", "1.4.3 Contrast (Minimum)", "s1"),
        ("3 : 1", "Texte large", "18 points, ou 14 points en gras", "s2"),
        ("3 : 1", "Éléments non textuels", "1.4.11 : bordures, icônes, états", "s3"),
        ("24 × 24", "Cible, en pixels CSS", "2.5.8 Target Size (Minimum)", "bon"),
    ]
    y = 82
    for chiffre, quoi, ou, teinte in mesures:
        d.boite(30, y, 150, 64, teinte=teinte, rayon=8)
        d.texte(105, y + 38, chiffre, taille=18, gras=True)
        d.boite(194, y, 270, 64, teinte="trait", rayon=6)
        d.texte(329, y + 38, quoi, taille=12, couleur="encre")
        d.boite(476, y, 394, 64, teinte="attenue", rayon=6, tirets=True)
        d.texte(673, y + 38, ou, taille=12, couleur="encre2")
        y += 76
    d.texte(450, 390, "Ces quatre lignes se vérifient sur une maquette, avant la première ligne de code.",
            taille=12, couleur="encre2")
    return d


def vce_navigation_clavier() -> Dessin:
    d = Dessin(900, 380, "Ce qui se fait à la souris doit se faire au clavier")
    d.texte(450, 30, "Ce qui se fait à la souris doit se faire au clavier", taille=16, gras=True)
    d.texte(450, 52, "Et l'on doit voir, à tout instant, où l'on se trouve.", taille=12, couleur="encre2")
    etapes = [
        ("Ordre", ["la tabulation suit", "l'ordre de lecture"], "s1"),
        ("Visible", ["l'élément actif se voit", "sans le chercher"], "s2"),
        ("Dégagé", ["rien ne vient", "le recouvrir"], "s3"),
        ("Sortie", ["on ne reste jamais", "pris dans un piège"], "bon"),
    ]
    x = 30
    for i, (nom, quoi, teinte) in enumerate(etapes):
        d.boite(x, 84, 200, 110, teinte=teinte, rayon=8)
        d.texte(x + 100, 114, nom, taille=14, gras=True)
        d.lignes_de_texte(x + 100, 146, quoi, taille=11, couleur="encre2")
        if i < 3:
            d.fleche(x + 200, 139, x + 215, 139, teinte="attenue")
        x += 215
    d.boite(30, 214, 840, 66, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 238, "« Dégagé » est le plus récent : la WCAG 2.2 l'a ajouté en 2023",
            taille=13, gras=True)
    d.texte(450, 262, "2.4.11 Focus Not Obscured : une barre fixe en bas de page cachait l'élément actif.",
            taille=11, couleur="encre2")
    d.boite(30, 296, 840, 70, teinte="critique", rayon=8)
    d.texte(450, 320, "L'essai tient en une minute, sans aucun outil", taille=13, gras=True)
    d.texte(450, 344, "Posez la souris. Faites le parcours entier à la tabulation. "
                      "Ce qui bloque est un défaut.", taille=12, couleur="encre2")
    return d


def vce_design_system_minimal() -> Dessin:
    d = Dessin(900, 400, "Le plus petit système de design qui évite l'écran bricolé")
    d.texte(450, 30, "Le plus petit système de design qui évite l'écran bricolé", taille=16, gras=True)
    d.texte(450, 52, "Six décisions écrites une fois, et l'agent cesse d'en inventer à chaque écran.",
            taille=12, couleur="encre2")
    decisions = [
        ("Couleurs", "une principale, une d'alerte, des gris", "s1"),
        ("Texte", "trois tailles, deux graisses", "s2"),
        ("Espaces", "une échelle : 4, 8, 16, 24, 32", "s3"),
        ("Boutons", "principal, secondaire, danger", "bon"),
        ("Champs", "normal, en erreur, désactivé", "attention"),
        ("Messages", "info, succès, alerte, erreur", "serieux"),
    ]
    y = 82
    for i, (nom, quoi, teinte) in enumerate(decisions):
        x = 30 if i % 2 == 0 else 460
        if i % 2 == 0 and i:
            y += 66
        d.boite(x, y, 410, 56, teinte=teinte, rayon=6)
        d.texte(x + 80, y + 30, nom, taille=13, gras=True)
        d.texte(x + 265, y + 30, quoi, taille=11, couleur="encre2")
    d.boite(30, 318, 840, 70, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 342, "Sans ces six lignes, chaque écran est le premier écran", taille=13, gras=True)
    d.texte(450, 366, "L'agent choisit à nouveau, et dix écrans donnent dix applications.",
            taille=12, couleur="encre2")
    return d


def vce_maquette_comme_reference() -> Dessin:
    d = Dessin(900, 400, "Une maquette donnée à l'agent est une donnée, pas une consigne")
    d.texte(450, 30, "Une maquette donnée à l'agent est une donnée, pas une consigne", taille=16, gras=True)
    d.texte(450, 52, "Elle montre une intention ; elle ne décide pas ce que le code doit faire.",
            taille=12, couleur="encre2")
    d.boite(30, 82, 400, 190, teinte="s2", rayon=8)
    d.texte(230, 108, "Ce que la maquette dit bien", taille=13, gras=True)
    d.lignes_de_texte(230, 142, [
        "la disposition et les proportions",
        "la hiérarchie : ce qu'on lit d'abord",
        "le ton, les couleurs, les espaces",
        "les cinq états, s'ils y sont dessinés",
    ], taille=11, couleur="encre2")
    d.boite(470, 82, 400, 190, teinte="attention", rayon=8, tirets=True)
    d.texte(670, 108, "Ce qu'elle ne dit pas", taille=13, gras=True)
    d.lignes_de_texte(670, 142, [
        "les règles métier derrière un bouton",
        "ce qui se passe si l'appel échoue",
        "qui a le droit de voir cet écran",
        "ce que vaut un champ laissé vide",
    ], taille=11, couleur="encre2")
    d.boite(30, 292, 840, 96, teinte="critique", rayon=8)
    d.texte(450, 316, "Le piège : l'agent comble les silences sans le dire", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "Une maquette muette sur les droits donne un écran ouvert à tous, et personne ne l'a décidé.",
        "Ce qui n'est pas dessiné s'écrit à côté, en toutes lettres.",
    ], taille=11, couleur="encre2")
    return d


FIGURES_VIBECODING_ECRANS = {
    "vce-cinq-etats-d-un-ecran.svg": vce_cinq_etats_d_un_ecran,
    "vce-trois-limites-de-temps.svg": vce_trois_limites_de_temps,
    "vce-carte-des-ecrans.svg": vce_carte_des_ecrans,
    "vce-wcag-quatre-principes.svg": vce_wcag_quatre_principes,
    "vce-contraste-et-cible.svg": vce_contraste_et_cible,
    "vce-navigation-clavier.svg": vce_navigation_clavier,
    "vce-design-system-minimal.svg": vce_design_system_minimal,
    "vce-maquette-comme-reference.svg": vce_maquette_comme_reference,
}
