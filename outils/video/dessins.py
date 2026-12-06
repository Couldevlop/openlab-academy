#!/usr/bin/env python3
"""Les dessins des explicatifs de voix off, ecrits avec la trousse des schemas de cours.

    python outils/video/dessins.py --vers D:/OPENLAB/studio-academy/dessins

Une seance filmee montre quelqu'un ; un explicatif ne montre que la voix et ce qu'elle decrit. Ces
images-la portent donc tout le poids visuel du film, et elles suivent la meme regle que les schemas
du cours : du code, pas une piece jointe. Le rendu est reproductible octet pour octet, une
correction se lit dans un diff, et rien d'exterieur n'est necessaire pour les rouvrir dans deux ans.

UNE COUCHE DE DESSIN EST UNE LIGNE DU SCRIPT

C'est la regle de ce module, et tout le reste en decoule. Chaque figure est une suite de couches,
chacune portant la ligne du script qu'elle dessine ; `ecrire` en tire une image par couche,
cumulative, et le montage pose cette image a l'instant ou la ligne est prononcee sur la prise.

Deux defauts disparaissent d'un coup. Le texte affiche ne peut plus diverger de ce qui est dit,
puisqu'il est ecrit a partir de la meme ligne, et `test_dessins.py` refuse une figure dont les
amorces ne sont pas, mot pour mot et dans l'ordre, les lignes de son bloc. Et le rythme ne derive
plus : des etapes reparties a intervalle egal donnaient, sur cette prise, neuf secondes d'ecart
entre « ne se verifie pas » et le trait qui le barre, c'est a dire un dessin qui illustrait la
phrase precedente.

L'ordre des couches est donc celui de la parole, et non celui qui serait joli. Au bloc des cinq
couches, la voix nomme la premiere bande, s'arrete sur le critere verifiable, compare les deux
phrases, et revient seulement ensuite aux bandes 2 a 5 : le dessin fait de meme.

Les couches s'ajoutent et ne se remplacent pas. Une image qui se vide d'un plan a l'autre se lit
comme une erreur, pas comme un propos.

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

# Le cadre commun : seize neuviemes, la pleine largeur utile de la composition.
LARGEUR, HAUTEUR = 960.0, 540.0

Poser = Callable[[Dessin], None]
Couche = tuple[str, Poser]


def _figure(titre: str, couches: list[Couche], jusqu_a: int | None = None) -> Dessin:
    """Le dessin forme des `jusqu_a` premieres couches, ou de toutes si rien n'est demande."""
    d = Dessin(LARGEUR, HAUTEUR, titre)
    for _amorce, poser in couches[:len(couches) if jusqu_a is None else jusqu_a]:
        poser(d)
    return d


# --- Bloc 1 : ce n'est pas une conversation ---------------------------------------------------

_T1 = "Un prompt n'est pas une conversation, c'est un composant versionné"


def _b1_conversation(d: Dessin) -> None:
    """Ce qu'on quitte : une bulle de discussion, en pointilles et attenuee."""
    d.texte(LARGEUR / 2, 64, "Un prompt n'est pas une conversation.", taille=27, gras=True)
    d.boite(90, 160, 300, 150, teinte="attenue", tirets=True, rayon=22)
    d.ajouter('<path d="M 150 310 L 150 348 L 200 310 z" fill="var(--surface)"'
              ' stroke="var(--attenue)" stroke-width="1.5" stroke-dasharray="5 4"/>')
    d.texte(240, 210, "« tu peux me faire", taille=17, couleur="attenue")
    d.texte(240, 236, "un résumé stp ? »", taille=17, couleur="attenue")
    d.texte(240, 276, "une conversation", taille=15, gras=True, couleur="attenue")


def _b1_composant(d: Dessin) -> None:
    """Ce qu'on garde : un composant du logiciel, trait plein, avec son nom de fichier."""
    d.texte(LARGEUR / 2, 98, "C'est un composant de votre logiciel.", taille=21, couleur="encre2")
    d.fleche(420, 235, 530, 235, teinte="s1")
    d.boite(570, 160, 300, 150, teinte="s1", rayon=10)
    d.ajouter('<line x1="570" y1="198" x2="870" y2="198" stroke="var(--s1)" stroke-width="1.5"/>')
    d.texte(590, 187, "resume.prompt.md", taille=16, gras=True, ancre="start", couleur="s1")
    d.texte(720, 250, "un fichier du dépôt,", taille=16, couleur="encre2")
    d.texte(720, 276, "au même titre que le code", taille=16, couleur="encre2")


def _b1_versionne(d: Dessin) -> None:
    """Les trois verbes, dits dans cet ordre, et qui séparent les deux colonnes."""
    d.texte(240, 396, "ne se relit pas", taille=16, couleur="attenue")
    d.texte(240, 422, "ne se teste pas", taille=16, couleur="attenue")
    d.texte(720, 396, "il se versionne, il se teste,", taille=16, gras=True, couleur="s1")
    d.texte(720, 422, "et il se relit trois mois plus tard", taille=16, couleur="encre2")


# --- Bloc 2 : les cinq couches ------------------------------------------------------------------

_T2 = "Les cinq couches d'un prompt, et ce qu'on écrit dans chacune"
_BANDES = [
    ("1 · Rôle et mission", "ce que l'agent produit, et à quelle condition il a terminé", "s1"),
    ("2 · Contraintes dures", "les interdits, en toutes lettres, et le moins nombreux possible",
     "critique"),
    ("3 · Outils", "décrits par leur schéma, jamais racontés en prose", "s2"),
    ("4 · Format de sortie", "un exemple complet vaut dix lignes d'explication", "s3"),
    ("5 · Exemples", "deux, un cas courant et un cas limite", "attenue"),
]


def _b2_bande(rang: int, avec_titre: bool = False) -> Poser:
    """Une bande de la pile, a sa place fixe. Elles n'apparaissent pas dans l'ordre des rangs :
    la voix nomme la premiere, s'arrete sur le critere, puis revient aux quatre autres."""
    nom, quoi, teinte = _BANDES[rang]

    def poser(d: Dessin) -> None:
        if avec_titre:
            d.texte(275, 54, "Les cinq couches", taille=23, gras=True)
        y = 84 + rang * 56
        d.boite(50, y, 450, 46, teinte=teinte, rayon=8)
        d.texte(66, y + 20, nom, taille=16, gras=True, ancre="start", couleur=teinte)
        d.texte(66, y + 38, quoi, taille=12, ancre="start", couleur="encre2")

    return poser


def _b2_critere(d: Dessin) -> None:
    d.texte(730, 54, "Un critère vérifiable,", taille=21, gras=True)
    d.texte(730, 82, "pas une ambition.", taille=21, gras=True, couleur="encre2")


def _b2_se_verifie(d: Dessin) -> None:
    d.boite(545, 110, 370, 104, teinte="bon", rayon=8)
    d.texte(565, 140, "« Tu as terminé quand chaque", taille=15, ancre="start")
    d.texte(565, 162, "facture éligible a un brouillon »", taille=15, ancre="start")
    d.texte(565, 194, "se vérifie", taille=15, gras=True, ancre="start", couleur="bon")
    d.ajouter('<path d="M 856 180 L 868 194 L 892 158" fill="none" stroke="var(--bon)"'
              ' stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')


def _b2_ne_se_verifie_pas(d: Dessin) -> None:
    d.boite(545, 236, 370, 92, teinte="critique", rayon=8)
    d.texte(565, 268, "« Tu es un assistant efficace »", taille=15, ancre="start")
    # Horizontale et sur la ligne de base : en biais, elle survolait la phrase sans la toucher.
    d.ajouter('<line x1="560" y1="263" x2="800" y2="263" stroke="var(--critique)"'
              ' stroke-width="2.5" stroke-linecap="round"/>')
    d.texte(565, 302, "ne se vérifie pas", taille=15, gras=True, ancre="start", couleur="critique")


# --- Bloc 3 : la barriere et le mur -------------------------------------------------------------

_T3 = "La contrainte du prompt réduit les erreurs, le code les empêche"


def _b3_reduit(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 58, "Une contrainte écrite dans le prompt", taille=22, gras=True)
    d.texte(LARGEUR / 2, 86, "réduit la fréquence des erreurs.", taille=22, gras=True)
    d.boite(50, 232, 150, 70, teinte="s1", rayon=10)
    d.texte(125, 262, "Le modèle", taille=17, gras=True, couleur="s1")
    d.texte(125, 284, "décide", taille=14, couleur="encre2")


def _b3_n_empeche_pas(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 118, "Elle ne les empêche pas.", taille=21, gras=True, couleur="critique")


def _b3_regle(d: Dessin) -> None:
    d.boite(610, 300, 310, 104, teinte="bon", rayon=8)
    d.texte(630, 328, "Toute contrainte qui porte une", taille=14, ancre="start")
    d.texte(630, 350, "conséquence réelle doit exister", taille=14, ancre="start")
    d.texte(630, 376, "aussi dans le code.", taille=14, gras=True, ancre="start", couleur="bon")


def _b3_le_prompt_dit(d: Dessin) -> None:
    """La barriere en pointilles, et la fleche qui la franchit : le prompt dit, sans garantir."""
    d.ajouter('<line x1="320" y1="168" x2="320" y2="400" stroke="var(--attention)"'
              ' stroke-width="4" stroke-dasharray="10 9" stroke-linecap="round"/>')
    d.texte(320, 156, "le prompt", taille=16, gras=True, couleur="attention")
    d.texte(320, 424, "« ne relance jamais", taille=13, couleur="encre2")
    d.texte(320, 444, "une facture en litige »", taille=13, couleur="encre2")
    d.fleche(210, 267, 506, 267, teinte="critique")
    d.texte(402, 248, "passe quand même", taille=14, gras=True, couleur="critique")


def _b3_le_filtre_garantit(d: Dessin) -> None:
    """Le mur plein, pose derriere : lui seul arrete."""
    d.ajouter('<rect x="510" y="168" width="34" height="232" rx="4" fill="var(--encre)"/>')
    for rang in range(4):
        y = 178 + rang * 54
        d.ajouter(f'<line x1="510" y1="{y}" x2="544" y2="{y}" stroke="var(--surface)"'
                  ' stroke-width="1.5"/>')
    d.texte(527, 156, "le code", taille=16, gras=True)
    d.texte(527, 424, "le filtre du domaine", taille=13, couleur="encre2")
    d.texte(630, 248, "et s'arrête ici", taille=17, gras=True, ancre="start", couleur="bon")


# --- Bloc 4 : ce que la seance ouvre ------------------------------------------------------------

_T4 = "Ce que la séance 03 ouvre, et le registre que vous rendez"
_PLUS_LOIN = [
    ("la trame C.L.A.I.R.", "s1"),
    ("les sorties structurées", "s2"),
    ("la frontière entre consigne et donnée", "s3"),
]


def _b4_court(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 58, "Gardez ce prompt court.", taille=26, gras=True)


def _b4_payee(d: Dessin) -> None:
    d.boite(230, 80, 500, 52, teinte="attention", rayon=8)
    d.texte(480, 112, "Chaque phrase inutile est relue, et payée, à chaque tour.",
            taille=17, gras=True, couleur="attention")


def _b4_va_plus_loin(d: Dessin) -> None:
    d.texte(250, 182, "La séance 03 va plus loin", taille=19, gras=True)
    for rang, (quoi, teinte) in enumerate(_PLUS_LOIN):
        y = 204 + rang * 46
        d.boite(60, y, 380, 36, teinte=teinte, rayon=6)
        d.texte(76, y + 24, quoi, taille=14, ancre="start", couleur=teinte)


def _b4_grille(d: Dessin) -> None:
    d.boite(60, 342, 380, 36, teinte="bon", rayon=6)
    d.texte(76, 366, "la grille de contrôle, à passer avant d'envoyer", taille=14,
            ancre="start", couleur="bon")


def _b4_registre(d: Dessin) -> None:
    """Le registre, montre par sa structure et non par des chiffres : il n'en existe pas encore."""
    d.texte(710, 182, "Un registre de prompts", taille=19, gras=True)
    d.texte(710, 208, "versionnés et mesurés", taille=19, gras=True)
    d.ajouter('<line x1="500" y1="236" x2="920" y2="236" stroke="var(--trait)"'
              ' stroke-width="1.5"/>')
    for x, ancre, nom in [(512, "start", "version"), (700, "middle", "réussite"),
                          (850, "middle", "coût / tour")]:
        d.texte(x, 228, nom, taille=13, gras=True, ancre=ancre, couleur="encre2")
    for rang in range(3):
        y = 248 + rang * 36
        d.boite(500, y, 420, 28, teinte="attenue", tirets=True, rayon=5)
    d.texte(710, 374, "une ligne par version, deux chiffres à chaque fois",
            taille=13, couleur="attenue")


def _b4_jalon(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 456, "La première pièce de votre jalon.",
            taille=20, gras=True, couleur="s1")


# --- Le registre des figures --------------------------------------------------------------------
#
# Chaque couche porte la ligne du script qu'elle dessine. `test_dessins.py` refuse une figure dont
# ces amorces ne sont pas, mot pour mot et dans l'ordre, les lignes du bloc qui la montre : c'est
# ce qui empeche le texte affiche de deriver de ce qui est dit.

_COUCHES: dict[str, tuple[str, list[Couche]]] = {
    "prompt-n-est-pas-une-conversation.svg": (_T1, [
        ("Un prompt n'est pas une conversation.", _b1_conversation),
        ("C'est un composant de votre logiciel.", _b1_composant),
        ("Il se versionne, il se teste, et il se relit trois mois plus tard.", _b1_versionne),
    ]),
    "cinq-couches-du-prompt.svg": (_T2, [
        ("Le rôle et la mission : ce que l'agent produit, et à quelle condition il a terminé.",
         _b2_bande(0, avec_titre=True)),
        ("Un critère vérifiable, pas une ambition.", _b2_critere),
        ("« Tu as terminé quand chaque facture éligible a un brouillon » se vérifie.",
         _b2_se_verifie),
        ("« Tu es un assistant efficace » ne se vérifie pas.", _b2_ne_se_verifie_pas),
        ("Les contraintes dures : les interdits, en toutes lettres, et le moins nombreux possible.",
         _b2_bande(1)),
        ("Les outils : décrits par leur schéma, jamais racontés en prose.", _b2_bande(2)),
        ("Le format de sortie : un exemple complet vaut dix lignes d'explication.", _b2_bande(3)),
        ("Les exemples : deux, un cas courant et un cas limite.", _b2_bande(4)),
    ]),
    "contrainte-et-mur-de-code.svg": (_T3, [
        ("Une contrainte écrite dans le prompt réduit la fréquence des erreurs.", _b3_reduit),
        ("Elle ne les empêche pas.", _b3_n_empeche_pas),
        ("Toute contrainte qui porte une conséquence réelle doit exister aussi dans le code.",
         _b3_regle),
        ("Le prompt dit « ne relance jamais une facture en litige ».", _b3_le_prompt_dit),
        ("Le filtre du domaine, lui, le garantit.", _b3_le_filtre_garantit),
    ]),
    "ce-que-la-seance-ouvre.svg": (_T4, [
        ("Gardez ce prompt court.", _b4_court),
        ("Chaque phrase inutile est relue, et payée, à chaque tour.", _b4_payee),
        ("La séance 03 va plus loin : la trame C.L.A.I.R., les sorties structurées, "
         "la frontière entre consigne et donnée.", _b4_va_plus_loin),
        ("Et la grille de contrôle à passer avant d'envoyer.", _b4_grille),
        ("À la fin, vous aurez un registre de prompts versionnés et mesurés.", _b4_registre),
        ("La première pièce de votre jalon.", _b4_jalon),
    ]),
}


def _faire(nom: str) -> Callable[..., Dessin]:
    titre, couches = _COUCHES[nom]
    return lambda jusqu_a=None: _figure(titre, couches, jusqu_a)


FIGURES: dict[str, Callable[..., Dessin]] = {nom: _faire(nom) for nom in _COUCHES}
ETAPES = {nom: len(couches) for nom, (_titre, couches) in _COUCHES.items()}
AMORCES = {nom: [amorce for amorce, _poser in couches]
           for nom, (_titre, couches) in _COUCHES.items()}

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
        "à ligne, avec sa colonne de mesures.": "ce-que-la-seance-ouvre.svg",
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


def table_des_etapes(cle: str) -> dict[str, list[dict[str, str]]]:
    """Pour chaque figure du script : ses etapes, chacune avec la ligne qui la declenche."""
    return {fichier: [{"fichier": etape, "amorce": amorce}
                      for etape, amorce in zip(etapes_d_une_figure(fichier), AMORCES[fichier])]
            for fichier in dict.fromkeys(TABLES[cle].values())}


def ecrire(dossier: pathlib.Path) -> list[pathlib.Path]:
    """Pose les etapes, l'image complete, la table des dessins et celle des etapes.

    L'image sans numero n'est pas montee : elle sert a juger la figure d'un coup d'oeil, en
    relecture, sans ouvrir huit fichiers.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    ecrits = []

    def poser(chemin: pathlib.Path, contenu: str) -> None:
        chemin.write_text(contenu, encoding="utf-8", newline="\n")
        ecrits.append(chemin)

    for nom, faire in sorted(FIGURES.items()):
        for rang in range(1, ETAPES[nom] + 1):
            poser(dossier / nom_d_etape(nom, rang), faire(rang).rendre())
        poser(dossier / nom, faire().rendre())
    for cle, table in sorted(TABLES.items()):
        poser(dossier / f"{cle}.json", json.dumps(table, ensure_ascii=False, indent=2) + "\n")
        poser(dossier / f"{cle}.etapes.json",
              json.dumps(table_des_etapes(cle), ensure_ascii=False, indent=2) + "\n")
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
