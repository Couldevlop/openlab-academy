#!/usr/bin/env python3
"""Les dessins des explicatifs de voix off, ecrits avec la trousse des schemas de cours.

    python outils/video/dessins.py --vers D:/OPENLAB/studio-academy/dessins

Une seance filmee montre quelqu'un ; un explicatif ne montre que la voix et ce qu'elle decrit. Ces
images-la portent donc tout le poids visuel du film, et elles suivent la meme regle que les schemas
du cours : du code, pas une piece jointe. Le rendu est reproductible octet pour octet, une
correction se lit dans un diff, et rien d'exterieur n'est necessaire pour les rouvrir dans deux ans.

UNE FIGURE EST UNE SUITE DE COUCHES, PAS UNE IMAGE

Les quatre notes du script decrivent toutes un mouvement : « en deux temps », « s'empilent, nommees
a mesure », « une barriere que quelque chose franchit, puis un mur pose derriere », « se remplit
ligne a ligne ». Une image fixe perd exactement ce que la voix est en train de dire.

Chaque figure est donc une liste de couches, et `ecrire` pose une image par couche,
cumulative : l'etape 3 porte les couches 1 a 3. La composition les enchaine dans le temps du bloc,
et le dessin se construit sous l'oeil pendant que la voix l'explique. Le fichier sans numero reste
ecrit : c'est l'image complete, celle qu'on relit pour juger la figure d'un coup d'oeil.

La note d'image d'un script est une phrase en francais, pas un nom de fichier. `TABLES` fait le lien
entre les deux, une fois, et `monter_voix_off` relit exactement ce que `ecrire` pose. C'est la seule
facon de voir d'un coup d'oeil ce qui reste a dessiner.

Le format est large : la composition contient l'image dans 72 % de la hauteur, sous le titre du
bloc. Une figure plus haute que large y sort minuscule.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Callable

RACINE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(RACINE.parents[1] / "docs" / "Ressources" / "schemas"))

from trousse import Dessin  # noqa: E402

# Le cadre commun des quatre : seize neuviemes, la pleine largeur utile de la composition.
LARGEUR, HAUTEUR = 960.0, 540.0

Couche = Callable[[Dessin], None]


def _figure(titre: str, couches: list[Couche], jusqu_a: int | None = None) -> Dessin:
    """Le dessin forme des `jusqu_a` premieres couches, ou de toutes si rien n'est demande.

    Les couches s'ajoutent, elles ne se remplacent pas : une etape porte tout ce que les
    precedentes ont pose. Une image qui se vide d'un plan a l'autre se lit comme une erreur.
    """
    d = Dessin(LARGEUR, HAUTEUR, titre)
    for couche in couches[:len(couches) if jusqu_a is None else jusqu_a]:
        couche(d)
    return d


# --- Bloc 1 : ce n'est pas une conversation ---------------------------------------------------

_T1 = "Un prompt n'est pas une conversation, c'est un composant versionné"


def _b1_annonce(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 62, "Un prompt n'est pas une conversation.", taille=26, gras=True)
    d.texte(LARGEUR / 2, 92, "C'est un composant de votre logiciel.", taille=18, couleur="encre2")


def _b1_bulle(d: Dessin) -> None:
    """Ce qu'on quitte : une bulle, en pointilles et attenuee, avec sa queue."""
    d.boite(90, 150, 300, 150, teinte="attenue", tirets=True, rayon=22)
    d.ajouter('<path d="M 150 300 L 150 338 L 200 300 z" fill="var(--surface)"'
              ' stroke="var(--attenue)" stroke-width="1.5" stroke-dasharray="5 4"/>')
    d.texte(240, 196, "« tu peux me faire", taille=17, couleur="attenue")
    d.texte(240, 222, "un résumé stp ? »", taille=17, couleur="attenue")
    d.texte(240, 262, "jetable", taille=15, gras=True, couleur="attenue")
    d.texte(240, 374, "ce qu'on tape dans un chat", taille=15, couleur="encre2")
    d.texte(240, 398, "ne se relit pas, ne se teste pas", taille=15, couleur="encre2")


def _b1_bascule(d: Dessin) -> None:
    d.fleche(420, 225, 530, 225, teinte="s1")
    d.texte(475, 206, "devient", taille=14, couleur="encre2")


def _b1_fichier(d: Dessin) -> None:
    """Ce qu'on garde : un fichier, trait plein, avec son numero de version."""
    d.boite(570, 150, 300, 150, teinte="s1", rayon=10)
    d.ajouter('<line x1="570" y1="188" x2="870" y2="188" stroke="var(--s1)" stroke-width="1.5"/>')
    d.texte(590, 177, "resume.prompt.md", taille=16, gras=True, ancre="start", couleur="s1")
    d.texte(590, 220, "rôle, contraintes, format", taille=15, ancre="start", couleur="encre2")
    d.texte(590, 246, "exemples, critères de fin", taille=15, ancre="start", couleur="encre2")
    d.boite(590, 262, 96, 26, teinte="s3", rayon=13)
    d.texte(638, 280, "v1.4.0", taille=14, gras=True, couleur="s3")
    d.texte(720, 374, "il se versionne, il se teste,", taille=15, couleur="encre2")
    d.texte(720, 398, "et il se relit trois mois plus tard", taille=15, couleur="encre2")


def _b1_chute(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 470, "Ce qui n'a pas de version n'a pas d'histoire.",
            taille=18, gras=True, couleur="s1")


def prompt_n_est_pas_une_conversation(jusqu_a: int | None = None) -> Dessin:
    """Bloc 1 : la bulle de discussion s'efface, le fichier versionne reste."""
    return _figure(_T1, [_b1_annonce, _b1_bulle, _b1_bascule, _b1_fichier, _b1_chute], jusqu_a)


# --- Bloc 2 : les cinq couches ------------------------------------------------------------------

_T2 = "Les cinq couches d'un prompt, et ce qu'on écrit dans chacune"
_COUCHES_PROMPT = [
    ("1 · Rôle et mission", "ce que l'agent produit, et quand il a terminé", "s1"),
    ("2 · Contraintes dures", "les interdits, en toutes lettres, le moins possible", "critique"),
    ("3 · Outils", "décrits par leur schéma, jamais racontés en prose", "s2"),
    ("4 · Format de sortie", "un exemple complet vaut dix lignes d'explication", "s3"),
    ("5 · Exemples", "deux : un cas courant, un cas limite", "attenue"),
]


def _b2_annonce(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 54, "Cinq couches, et ce qu'on écrit dans chacune", taille=25, gras=True)


def _b2_bande(rang: int) -> Couche:
    """Une bande de la pile. Une couche par bande : elles se nomment a mesure, comme le dit la voix."""
    nom, quoi, teinte = _COUCHES_PROMPT[rang]

    def poser(d: Dessin) -> None:
        y = 92 + rang * 54
        d.boite(70, y, 440, 44, teinte=teinte, rayon=8)
        d.texte(86, y + 20, nom, taille=16, gras=True, ancre="start", couleur=teinte)
        d.texte(86, y + 37, quoi, taille=13, ancre="start", couleur="encre2")

    return poser


def _b2_verifiable(d: Dessin) -> None:
    d.texte(735, 108, "La couche 1 se vérifie, ou ne vaut rien", taille=16, gras=True)
    d.boite(560, 128, 350, 92, teinte="bon", rayon=8)
    d.texte(580, 154, "« Tu as terminé quand chaque facture", taille=14, ancre="start")
    d.texte(580, 174, "éligible à un brouillon. »", taille=14, ancre="start")
    d.texte(580, 204, "se vérifie", taille=14, gras=True, ancre="start", couleur="bon")
    d.ajouter('<path d="M 862 188 L 874 202 L 896 166" fill="none" stroke="var(--bon)"'
              ' stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')


def _b2_ambition(d: Dessin) -> None:
    d.boite(560, 238, 350, 80, teinte="critique", rayon=8)
    d.texte(580, 266, "« Tu es un assistant efficace. »", taille=14, ancre="start")
    d.texte(580, 300, "ne se vérifie pas", taille=14, gras=True, ancre="start", couleur="critique")
    # La barre reste dans la boite : debordante, elle se lisait comme un trait egare.
    # Horizontale, et sur la ligne de base de la phrase : en biais elle survolait le texte sans le
    # toucher a droite, et se lisait comme un trait egare plutot que comme une rature.
    d.ajouter('<line x1="574" y1="261" x2="800" y2="261" stroke="var(--critique)"'
              ' stroke-width="2.5" stroke-linecap="round"/>')
    d.texte(735, 360, "Un critère vérifiable, pas une ambition.", taille=17, gras=True,
            couleur="encre2")


def _b2_chute(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 468, "Chaque phrase inutile est relue, et payée, à chaque tour.",
            taille=18, gras=True, couleur="s1")


def cinq_couches_du_prompt(jusqu_a: int | None = None) -> Dessin:
    """Bloc 2 : les cinq bandes s'empilent une a une, puis le critere s'oppose a l'ambition."""
    couches = [_b2_annonce] + [_b2_bande(r) for r in range(len(_COUCHES_PROMPT))]
    couches += [_b2_verifiable, _b2_ambition, _b2_chute]
    return _figure(_T2, couches, jusqu_a)


# --- Bloc 3 : la barriere et le mur -------------------------------------------------------------

_T3 = "La contrainte du prompt réduit les erreurs, le code les empêche"


def _b3_annonce(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 58, "Une contrainte écrite dans le prompt réduit la fréquence des erreurs.",
            taille=22, gras=True)
    d.texte(LARGEUR / 2, 88, "Elle ne les empêche pas.", taille=20, gras=True, couleur="critique")


def _b3_modele(d: Dessin) -> None:
    d.boite(60, 220, 150, 70, teinte="s1", rayon=10)
    d.texte(135, 250, "Le modèle", taille=17, gras=True, couleur="s1")
    d.texte(135, 272, "décide", taille=14, couleur="encre2")


def _b3_barriere(d: Dessin) -> None:
    """La barriere en pointilles, posee avant qu'on la franchisse."""
    d.ajouter('<line x1="330" y1="150" x2="330" y2="400" stroke="var(--attention)"'
              ' stroke-width="4" stroke-dasharray="10 9" stroke-linecap="round"/>')
    d.texte(330, 136, "le prompt", taille=16, gras=True, couleur="attention")
    d.texte(330, 424, "« ne relance jamais", taille=13, couleur="encre2")
    d.texte(330, 442, "une facture en litige »", taille=13, couleur="encre2")


def _b3_franchie(d: Dessin) -> None:
    d.fleche(220, 255, 516, 255, teinte="critique")
    d.texte(412, 236, "passe quand même", taille=14, gras=True, couleur="critique")


def _b3_mur(d: Dessin) -> None:
    """Le mur plein, pose derriere : c'est lui qui arrete."""
    d.ajouter('<rect x="520" y="140" width="34" height="270" rx="4" fill="var(--encre)"/>')
    for rang in range(5):
        y = 150 + rang * 52
        d.ajouter(f'<line x1="520" y1="{y}" x2="554" y2="{y}" stroke="var(--surface)"'
                  ' stroke-width="1.5"/>')
    d.texte(537, 126, "le code", taille=16, gras=True)
    d.texte(537, 436, "le filtre du domaine", taille=13, couleur="encre2")
    d.texte(640, 236, "et s'arrête ici", taille=16, gras=True, ancre="start", couleur="bon")


def _b3_regle(d: Dessin) -> None:
    d.boite(620, 268, 290, 96, teinte="bon", rayon=8)
    d.texte(640, 296, "Toute contrainte qui porte une", taille=14, ancre="start")
    d.texte(640, 316, "conséquence réelle doit exister", taille=14, ancre="start")
    d.texte(640, 336, "aussi dans le code.", taille=14, gras=True, ancre="start", couleur="bon")
    d.texte(LARGEUR / 2, 492, "Le prompt le dit. Le code le garantit.",
            taille=18, gras=True, couleur="s1")


def contrainte_et_mur_de_code(jusqu_a: int | None = None) -> Dessin:
    """Bloc 3 : la barriere se pose, elle est franchie, puis le mur arrive derriere."""
    return _figure(_T3, [_b3_annonce, _b3_modele, _b3_barriere, _b3_franchie, _b3_mur, _b3_regle],
                   jusqu_a)


# --- Bloc 4 : le registre ------------------------------------------------------------------------

_T4 = "Le registre de prompts : une version par ligne, et ses mesures"
_LIGNES_REGISTRE = [
    ("v1.0.0", "première trame, rôle et mission", "62 %", "0,8 c", "attenue"),
    ("v1.1.0", "contraintes dures en toutes lettres", "71 %", "0,9 c", "attenue"),
    ("v1.2.0", "format de sortie donné par l'exemple", "84 %", "1,1 c", "s1"),
    ("v1.3.0", "deux exemples : courant et cas limite", "91 %", "1,3 c", "s3"),
]


def _b4_entete(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 56, "Le prompting, pratiques qui tiennent à la mesure",
            taille=25, gras=True)
    d.texte(LARGEUR / 2, 86, "Ce que vous rendez à la fin de la partie I", taille=16,
            couleur="encre2")
    d.ajouter('<line x1="70" y1="150" x2="890" y2="150" stroke="var(--trait)" stroke-width="1.5"/>')
    for x, ancre, nom in [(90, "start", "version"), (250, "start", "ce qui change"),
                          (620, "middle", "réussite"), (780, "middle", "coût / tour")]:
        d.texte(x, 140, nom, taille=14, gras=True, ancre=ancre, couleur="encre2")


def _b4_ligne(rang: int) -> Couche:
    """Une ligne du registre. Une couche par ligne : il se remplit ligne a ligne, comme dit la voix."""
    version, change, reussite, cout, teinte = _LIGNES_REGISTRE[rang]

    def poser(d: Dessin) -> None:
        y = 182 + rang * 52
        d.boite(70, y, 820, 42, teinte=teinte, rayon=6)
        d.texte(90, y + 27, version, taille=15, gras=True, ancre="start", couleur=teinte)
        d.texte(250, y + 27, change, taille=14, ancre="start", couleur="encre2")
        d.texte(620, y + 27, reussite, taille=15, gras=True)
        d.texte(780, y + 27, cout, taille=15, gras=True)

    return poser


def _b4_suite(d: Dessin) -> None:
    d.ajouter('<line x1="70" y1="400" x2="890" y2="400" stroke="var(--trait)" stroke-width="1.5"'
              ' stroke-dasharray="5 4"/>')
    d.texte(480, 422, "la ligne suivante s'écrit à la prochaine mesure", taille=14,
            couleur="attenue")
    d.texte(LARGEUR / 2, 478, "Un agent se juge sur deux chiffres : ce qu'il réussit, "
                              "et ce qu'il coûte.", taille=18, gras=True, couleur="s1")


def registre_de_prompts(jusqu_a: int | None = None) -> Dessin:
    """Bloc 4 : le registre se remplit ligne a ligne, avec sa colonne de mesures."""
    couches = [_b4_entete] + [_b4_ligne(r) for r in range(len(_LIGNES_REGISTRE))] + [_b4_suite]
    return _figure(_T4, couches, jusqu_a)


FIGURES = {
    "prompt-n-est-pas-une-conversation.svg": prompt_n_est_pas_une_conversation,
    "cinq-couches-du-prompt.svg": cinq_couches_du_prompt,
    "contrainte-et-mur-de-code.svg": contrainte_et_mur_de_code,
    "registre-de-prompts.svg": registre_de_prompts,
}

# Le nombre de couches de chaque figure, donc le nombre d'etapes a l'ecran. Ecrit ici plutot que
# devine : une figure dont on retire une couche sans corriger ce nombre poserait une etape vide.
ETAPES = {
    "prompt-n-est-pas-une-conversation.svg": 5,
    "cinq-couches-du-prompt.svg": 9,
    "contrainte-et-mur-de-code.svg": 6,
    "registre-de-prompts.svg": 6,
}

# Les cles sont les notes d'image des scripts, mot pour mot : `reperes.caler` les porte telles
# quelles jusqu'a `monter_voix_off`, qui cherche chacune ici. Une note retouchee dans `voix_off.py`
# et pas ici fait echouer le montage, et `test_dessins.py` le dit avant.
TABLES = {
    "I.3.voix": {
        "Dessin en deux temps : une bulle de discussion qui s'efface, remplacée par un fichier "
        "versionné avec son numéro de version.": "prompt-n-est-pas-une-conversation.svg",

        "Cinq bandes qui s'empilent, nommées à mesure ; les deux phrases comparées s'affichent "
        "côte à côte, l'une cochée en vert, l'autre barrée.": "cinq-couches-du-prompt.svg",

        "Dessin : une barrière en pointillés que quelque chose franchit, puis un mur plein, posé "
        "derrière, étiqueté « code ».": "contrainte-et-mur-de-code.svg",

        "Carton de fin : le titre de la séance, puis le registre de prompts qui se remplit ligne "
        "à ligne, avec sa colonne de mesures.": "registre-de-prompts.svg",
    },
}


def nom_d_etape(nom: str, rang: int) -> str:
    """`cinq-couches-du-prompt.3.svg` : le numero est insere avant l'extension, jamais apres.

    Un fichier qui ne finit pas par `.svg` n'est pas servi comme une image par le serveur de
    developpement de Remotion, et l'etape sort blanche sans qu'une erreur soit levee.
    """
    tige, _, extension = nom.rpartition(".")
    return f"{tige}.{rang}.{extension}"


def etapes_d_une_figure(nom: str) -> list[str]:
    """Les noms des etapes d'une figure, dans l'ordre d'apparition."""
    return [nom_d_etape(nom, rang) for rang in range(1, ETAPES[nom] + 1)]


def ecrire(dossier: pathlib.Path) -> list[pathlib.Path]:
    """Pose les etapes, l'image complete et les tables, et rend la liste de ce qui a ete ecrit.

    L'image sans numero n'est pas montee : elle sert a juger la figure d'un coup d'oeil, en
    relecture, sans ouvrir neuf fichiers.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    ecrits = []
    for nom, faire in sorted(FIGURES.items()):
        for rang in range(1, ETAPES[nom] + 1):
            chemin = dossier / nom_d_etape(nom, rang)
            chemin.write_text(faire(rang).rendre(), encoding="utf-8", newline="\n")
            ecrits.append(chemin)
        chemin = dossier / nom
        chemin.write_text(faire().rendre(), encoding="utf-8", newline="\n")
        ecrits.append(chemin)
    for cle, table in sorted(TABLES.items()):
        chemin = dossier / f"{cle}.json"
        chemin.write_text(json.dumps(table, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8", newline="\n")
        ecrits.append(chemin)
    return ecrits


def main(argv=None) -> int:
    parse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parse.add_argument("--vers", required=True, type=pathlib.Path,
                       help="le dossier des dessins, servi comme dossier public du rendu")
    args = parse.parse_args(argv)
    for chemin in ecrire(args.vers):
        print(f"ecrit : {chemin}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
