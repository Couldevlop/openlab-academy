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

from trousse import Dessin, largeur_estimee  # noqa: E402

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


# --- Seance 04, bloc 1 : une boucle, et qui decide dedans ---------------------------------------

_S4T1 = "La boucle d'un agent : le modèle choisit, le code exécute"

_TOUR = [
    (420, 118, "le contexte"),
    (700, 118, "le modèle choisit une action"),
    (700, 298, "le code l'exécute"),
    (420, 298, "le résultat revient"),
]


def _c1_parle_mieux(d: Dessin) -> None:
    """Ce qu'un agent n'est pas : un modèle seul, une question, une réponse."""
    d.texte(LARGEUR / 2, 46, "Un agent n'est pas un modèle qui parle mieux.", taille=25, gras=True)
    d.boite(60, 160, 250, 170, teinte="attenue", tirets=True, rayon=14)
    d.texte(185, 205, "une question", taille=16, couleur="attenue")
    d.fleche(185, 222, 185, 262, teinte="attenue")
    d.texte(185, 292, "une réponse", taille=16, couleur="attenue")
    d.texte(185, 360, "un modèle qui parle", taille=15, gras=True, couleur="attenue")


def _c1_boucle(d: Dessin) -> None:
    """Les quatre temps du tour, et la flèche qui revient au point de départ."""
    for x, y, quoi in _TOUR:
        d.boite(x, y, 220, 58, teinte="s1", rayon=10)
        d.texte(x + 110, y + 34, quoi, taille=14, gras=True, couleur="s1")
    d.fleche(640, 147, 696, 147, teinte="s1")
    d.fleche(810, 180, 810, 294, teinte="s1")
    d.fleche(700, 327, 644, 327, teinte="s1")
    d.fleche(530, 294, 530, 180, teinte="s1")
    d.texte(615, 240, "un tour", taille=15, gras=True, couleur="encre2")


def _c1_appartient_au_modele(d: Dessin) -> None:
    """Le seul temps du tour que le développeur n'écrit pas."""
    d.ajouter('<rect x="694" y="112" width="232" height="70" rx="14" fill="none"'
              ' stroke="var(--critique)" stroke-width="3"/>')
    d.texte(670, 412, "l'étape suivante appartient au modèle,", taille=18, gras=True,
            couleur="critique")
    d.texte(670, 438, "pas au développeur", taille=18, gras=True, couleur="critique")


# --- Seance 04, bloc 2 : qui choisit l'etape suivante -------------------------------------------

_S4T2 = "Chatbot, recherche documentaire, workflow, agent : qui choisit l'étape suivante"

_FAMILLES = [
    (25, "Chatbot", "attenue", ["personne :", "il répond"], "un par message"),
    (260, "Recherche documentaire", "s2", ["le code, toujours", "le même ordre"], "un seul"),
    (495, "Workflow", "s3", ["le développeur,", "écrit à l'avance"], "un nombre connu"),
    (730, "Agent", "s1", ["le modèle,", "à chaque tour"], "un nombre variable"),
]


def _c2_familles(d: Dessin) -> None:
    """Les quatre noms, posés en colonnes, avant qu'on sache ce qui les sépare."""
    for x, nom, teinte, _qui, _passages in _FAMILLES:
        d.boite(x, 100, 205, 52, teinte=teinte, rayon=10)
        d.texte(x + 102, 131, nom, taille=13, gras=True, couleur=teinte)


def _c2_la_question(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 54, "Qui choisit l'étape suivante ?", taille=27, gras=True)


def _c2_qui_decide(rang: int) -> Poser:
    """Ce qu'une famille répond à la question, à sa colonne."""
    x, _nom, teinte, qui, _passages = _FAMILLES[rang]

    def poser(d: Dessin) -> None:
        d.boite(x, 172, 205, 86, teinte=teinte, rayon=10)
        for i, ligne in enumerate(qui):
            d.texte(x + 102, 206 + i * 24, ligne, taille=14, couleur="encre2")

    return poser


def _c2_passages(d: Dessin) -> None:
    """Le second départage : combien de fois on passe, et celui qu'il faut borner."""
    d.texte(LARGEUR / 2, 318, "Combien de passages", taille=20, gras=True)
    for x, _nom, teinte, _qui, passages in _FAMILLES:
        d.boite(x, 340, 205, 50, teinte=teinte, rayon=10)
        d.texte(x + 102, 370, passages, taille=14, gras=True, couleur=teinte)
    d.texte(832, 440, "qu'il faut donc borner", taille=15, gras=True, couleur="critique")
    d.fleche(832, 420, 832, 396, teinte="critique")


# --- Seance 04, bloc 3 : le plafond est du code -------------------------------------------------

_S4T3 = "Le plafond d'étapes est un argument de la fonction, pas une consigne"


def _c3_rien_n_oblige(d: Dessin) -> None:
    """La boucle qui tourne, et rien au bout."""
    d.texte(LARGEUR / 2, 44, "Rien n'oblige cette boucle à s'arrêter.", taille=25, gras=True)
    d.ajouter('<circle cx="170" cy="186" r="68" fill="none" stroke="var(--critique)"'
              ' stroke-width="2.5" stroke-dasharray="7 5"/>')
    d.ajouter('<path d="M 158 120 L 176 112 L 180 132 z" fill="var(--critique)"/>')
    d.texte(170, 182, "le même tour", taille=15, gras=True, couleur="critique")
    d.texte(170, 204, "se répète", taille=15, couleur="encre2")


def _c3_jusqu_au_budget(d: Dessin) -> None:
    """Ce qui fait tourner la boucle pour rien, et ce que cela consomme."""
    d.fleche(242, 150, 300, 136, teinte="critique")
    d.boite(310, 112, 270, 44, teinte="attenue", rayon=8)
    d.texte(445, 139, "l'outil renvoie une erreur", taille=14, couleur="encre2")
    d.fleche(445, 158, 445, 180, teinte="attenue")
    d.boite(310, 184, 270, 44, teinte="attenue", rayon=8)
    d.texte(445, 211, "le modèle réessaie", taille=14, couleur="encre2")
    d.fleche(445, 230, 445, 252, teinte="critique")
    d.boite(310, 256, 270, 44, teinte="critique", rayon=8)
    d.texte(445, 283, "jusqu'au budget", taille=14, gras=True, couleur="critique")


def _c3_argument_de_la_fonction(d: Dessin) -> None:
    """Le plafond, à l'endroit où il tient : dans la signature."""
    d.boite(40, 328, 560, 96, teinte="s1", rayon=10)
    d.texte(60, 358, "def executer(objectif, outils, etapes_max=8):", taille=16, gras=True,
            ancre="start", couleur="s1")
    d.texte(92, 386, "for tour in range(etapes_max):", taille=16, ancre="start",
            couleur="encre2")
    d.texte(60, 412, "un argument de la fonction, donc du code", taille=13, gras=True,
            ancre="start", couleur="s1")


def _c3_huit_tours(d: Dessin) -> None:
    """La même borne demandée au modèle, et ce qu'elle vaut."""
    d.boite(630, 328, 300, 96, teinte="attenue", tirets=True, rayon=14)
    d.texte(780, 368, "« ne dépasse pas huit tours »", taille=15, couleur="attenue")
    d.ajouter('<line x1="648" y1="363" x2="912" y2="363" stroke="var(--critique)"'
              ' stroke-width="2.5" stroke-linecap="round"/>')
    d.texte(780, 400, "il en dépassera huit un jour", taille=14, gras=True, couleur="critique")


def _c3_erreur_explicite(d: Dessin) -> None:
    """Ce que fait le plafond atteint, plutôt que de se taire."""
    d.boite(40, 444, 890, 72, teinte="critique", rayon=10)
    d.texte(60, 476, 'raise PlafondAtteint("8 étapes sans conclure")', taille=16, gras=True,
            ancre="start", couleur="critique")
    d.texte(60, 502, "une erreur explicite, plutôt qu'une réponse incomplète en silence",
            taille=14, ancre="start", couleur="encre2")


# --- Seance 04, bloc 4 : ce que la seance ouvre -------------------------------------------------

_S4T4 = "Le cadrage écrit de votre agent, et ce qui le justifie"

_CONDITIONS = ["chemin imprévisible", "valeur réelle", "erreurs réparables", "outils existants"]
_RUBRIQUES = ["mission", "actions autorisées", "actions interdites", "critères de réussite"]


def _c4_faut_il_un_agent(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 46, "Avant d'écrire une ligne, demandez-vous s'il faut un agent.",
            taille=23, gras=True)


def _c4_quatre_conditions(d: Dessin) -> None:
    """Les quatre conditions, côte à côte : c'est leur conjonction qui compte."""
    for i, quoi in enumerate(_CONDITIONS):
        x = 25 + i * 235
        d.boite(x, 84, 205, 46, teinte="s1", rayon=10)
        d.texte(x + 102, 112, quoi, taille=14, gras=True, couleur="s1")
    d.texte(LARGEUR / 2, 152, "elles doivent tenir ensemble", taille=15, couleur="encre2")


def _c4_va_plus_loin(d: Dessin) -> None:
    """Ce que la séance ajoute, dit dans l'ordre où elle le fait."""
    d.texte(40, 196, "La séance 04 va plus loin :", taille=17, gras=True, ancre="start")
    for i, quoi in enumerate(["les quatre composants", "les cinq niveaux d'autonomie",
                              "la frontière de validation"]):
        y = 210 + i * 40
        d.boite(40, y, 380, 34, teinte="s2", rayon=8)
        d.texte(60, y + 23, quoi, taille=14, ancre="start", couleur="s2")


def _c4_cout_d_une_annulation(d: Dessin) -> None:
    """Là où passe la frontière, et sur quoi elle se décide."""
    d.texte(700, 200, "la frontière se trace sur le coût d'une annulation", taille=14, gras=True)
    d.ajouter('<line x1="490" y1="262" x2="910" y2="262" stroke="var(--trait)"'
              ' stroke-width="2"/>')
    d.texte(548, 246, "lire une facture", taille=13, couleur="encre2")
    d.texte(860, 246, "envoyer", taille=13, couleur="encre2")
    d.ajouter('<line x1="800" y1="222" x2="800" y2="302" stroke="var(--critique)"'
              ' stroke-width="2.5" stroke-dasharray="6 4"/>')
    d.texte(800, 320, "accord humain", taille=14, gras=True, couleur="critique")
    d.texte(612, 290, "pas sur la difficulté technique", taille=13, couleur="attenue")


def _c4_le_cadrage(d: Dessin) -> None:
    """La page rendue en fin de séance, montrée par ses rubriques et non par un contenu inventé."""
    d.boite(300, 350, 360, 150, teinte="s1", rayon=10)
    d.texte(480, 378, "Cadrage de l'agent", taille=16, gras=True, couleur="s1")
    d.ajouter('<line x1="300" y1="390" x2="660" y2="390" stroke="var(--s1)" stroke-width="1.5"/>')
    for i, quoi in enumerate(_RUBRIQUES):
        y = 414 + i * 24
        d.texte(318, y, quoi, taille=13, ancre="start", couleur="encre2")
        d.ajouter(f'<line x1="470" y1="{y - 4}" x2="642" y2="{y - 4}" stroke="var(--attenue)"'
                  ' stroke-width="1.5" stroke-dasharray="4 4"/>')


def _c4_une_page(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 524, "une page, votre référence jusqu'au projet final", taille=15,
            gras=True, couleur="encre2")


# --- Le registre des figures --------------------------------------------------------------------
#
# Chaque couche porte la ligne du script qu'elle dessine. `test_dessins.py` refuse une figure dont
# ces amorces ne sont pas, mot pour mot et dans l'ordre, les lignes du bloc qui la montre : c'est
# ce qui empeche le texte affiche de deriver de ce qui est dit.

# --- Seance 02, bloc 1 : une question, et ce qu'il en fait --------------------------------------

_S2T1 = "Une question posée à un modèle, et ce qu'il en fait"


def _d1_phrase(d: Dessin) -> None:
    """La phrase inachevee, en grand, et le curseur au bout : rien n'a encore ete repondu."""
    d.texte(LARGEUR / 2, 108, "« La capitale politique de la Côte d'Ivoire est", taille=25,
            gras=True)
    d.ajouter('<rect x="760" y="88" width="4" height="28" fill="var(--encre)"/>')


def _d1_vous_attendez(d: Dessin) -> None:
    """Ce que l'humain croit demander : une reponse, en bulle de discussion."""
    d.boite(70, 200, 330, 130, teinte="attenue", tirets=True, rayon=22)
    d.ajouter('<path d="M 130 330 L 130 368 L 180 330 z" fill="var(--surface)"'
              ' stroke="var(--attenue)" stroke-width="1.5" stroke-dasharray="5 4"/>')
    d.texte(235, 250, "vous attendez", taille=18, couleur="attenue")
    d.texte(235, 280, "une réponse", taille=20, gras=True, couleur="attenue")


def _d1_ne_repond_pas(d: Dessin) -> None:
    """La barre qui raye l'attente : ce n'est pas ce qui se passe dans la machine."""
    d.ajouter('<line x1="96" y1="272" x2="374" y2="272" stroke="var(--critique)"'
              ' stroke-width="3" stroke-linecap="round"/>')
    d.texte(235, 400, "lui ne répond pas", taille=17, gras=True, couleur="critique")


MARGE_D_ETIQUETTE = 16.0


def _etiquette_de_barre(d: Dessin, x: float, y: float, largeur: float, mot: str, *,
                        taille: float, gras: bool, couleur: str) -> None:
    """Le mot dans sa barre, ou juste apres elle quand la barre est trop courte pour le tenir.

    « … le reste du vocabulaire » debordait de sa barre dans le film de la seance 02, et personne ne
    l'a vu avant que le film soit en ligne : la trousse refuse un texte qui sort du dessin, jamais
    un texte qui sort de la boite ou on a voulu le mettre.

    La longueur d'une barre dit un rang ; elle n'est donc pas negociable, et c'est l'etiquette qui
    sort. Le choix se fait sur la mesure, et non a l'oeil : un mot rallonge d'une syllabe se
    deplacera tout seul la prochaine fois.
    """
    tient = largeur_estimee(mot, taille) * (1.04 if gras else 1.0) + 2 * MARGE_D_ETIQUETTE <= largeur
    depart = x + MARGE_D_ETIQUETTE if tient else x + largeur + MARGE_D_ETIQUETTE
    d.texte(depart, y, mot, taille=taille, gras=gras, ancre="start", couleur=couleur)


# La seance met en garde contre le pourcentage : « le but n'est pas de deviner un pourcentage, qui
# depend du modele et de son entrainement ». Le dessin montre donc un rang, jamais un chiffre, et
# ne nomme que les deux villes dont la seance parle. Le reste du vocabulaire reste le reste.
_CLASSEMENT = [("Yamoussoukro", 320.0), ("Abidjan", 230.0), ("… le reste du vocabulaire", 160.0)]


def _d1_il_classe(d: Dessin) -> None:
    """Ce qu'il fait reellement : un classement de mots, du plus probable au moins probable."""
    d.fleche(420, 265, 520, 265, teinte="s1")
    d.texte(700, 196, "il classe", taille=22, gras=True, couleur="s1")
    for rang, (mot, longueur) in enumerate(_CLASSEMENT):
        y = 230 + rang * 52
        teinte = "s1" if rang == 0 else "attenue"
        d.boite(545, y, longueur, 38, teinte=teinte, rayon=6)
        _etiquette_de_barre(d, 545, y + 25, longueur, mot, taille=15, gras=(rang == 0),
                            couleur=teinte)
    d.texte(730, 400, "un score pour chaque mot de son vocabulaire", taille=14, couleur="encre2")


# --- Seance 02, bloc 2 : il ne fait qu'une chose ------------------------------------------------

_S2T2 = "La seule opération : classer les mots possibles, en tirer un, recommencer"
_MOTS = _CLASSEMENT


def _d2_une_probabilite(d: Dessin) -> None:
    """Le vocabulaire entier recoit un score, a chaque tour."""
    d.texte(240, 58, "Pour chaque mot du vocabulaire,", taille=19, gras=True)
    d.texte(240, 84, "une probabilité.", taille=19, gras=True, couleur="encre2")
    for rang, (mot, longueur) in enumerate(_MOTS):
        y = 140 + rang * 62
        d.boite(50, y, longueur, 40, teinte="attenue", rayon=6)
        _etiquette_de_barre(d, 50, y + 26, longueur, mot, taille=15, gras=False,
                            couleur="attenue")


def _d2_passe_devant(d: Dessin) -> None:
    """Le classement a un gagnant, et c'est tout ce qui le distingue."""
    d.boite(50, 140, _MOTS[0][1], 40, teinte="s1", rayon=6)
    _etiquette_de_barre(d, 50, 166, _MOTS[0][1], _MOTS[0][0], taille=15, gras=True, couleur="s1")
    d.texte(240, 350, "Yamoussoukro passe devant Abidjan", taille=16, gras=True, couleur="s1")


def _d2_il_en_tire_un(d: Dessin) -> None:
    """Le mot tire rejoint la phrase, et le tour recommence : la boucle est la, entiere."""
    d.fleche(400, 160, 560, 185, teinte="s1", courbe=0.3)
    d.boite(560, 160, 350, 70, teinte="s1", rayon=10)
    d.texte(580, 192, "… est Yamoussoukro", taille=17, gras=True, ancre="start", couleur="s1")
    d.texte(735, 250, "la phrase s'allonge d'un mot", taille=14, couleur="encre2")
    d.fleche(880, 280, 480, 280, teinte="s2", courbe=0.35)
    d.texte(680, 318, "et tout recommence", taille=15, gras=True, couleur="s2")


def _d2_tient_la(d: Dessin) -> None:
    d.texte(735, 392, "Tout ce qu'un modèle sait faire tient là.", taille=18, gras=True)


def _d2_le_dialogue(d: Dessin) -> None:
    """Les trois usages qu'on prend pour des facultes distinctes, et qui sont la meme boucle."""
    for rang, nom in enumerate(["le dialogue", "le raisonnement apparent", "l'appel d'outil"]):
        d.texte(575 + rang * 155, 432, nom, taille=13, couleur="encre2")
    d.texte(735, 468, "la même opération, répétée", taille=16, gras=True, couleur="encre2")


# --- Seance 02, bloc 3 : les cinq etapes, toujours les memes ------------------------------------

_S2T3 = "Les cinq étapes d'un passage, et la boucle qui les reprend"
_ETAPES_LLM = [
    ("1 · Jetons", "le texte est découpé", "s1"),
    ("2 · Plongements", "chaque jeton, un point", "s2"),
    ("3 · Attention", "regarder ce qui précède", "s3"),
    ("4 · Dernière couche", "un score par mot", "critique"),
    ("5 · Échantillonnage", "un mot est tiré", "bon"),
]


def _d3_etape(rang: int) -> Poser:
    """Une etape de la chaine, a sa place fixe, avec la fleche qui mene a la suivante."""
    nom, quoi, teinte = _ETAPES_LLM[rang]

    def poser(d: Dessin) -> None:
        x = 36 + rang * 184
        d.boite(x, 150, 160, 110, teinte=teinte, rayon=10)
        d.texte(x + 80, 186, nom, taille=15, gras=True, couleur=teinte)
        d.texte(x + 80, 216, quoi, taille=12, couleur="encre2")
        if rang:
            d.fleche(x - 22, 205, x - 4, 205, teinte="attenue")

    return poser


def _d3_la_boucle_repart(d: Dessin) -> None:
    """La fleche de retour : c'est elle qui fait une phrase, et non un mot."""
    d.fleche(876, 300, 116, 300, teinte="s1", courbe=0.3)
    d.texte(496, 380, "et la boucle repart, un mot à la fois", taille=17, gras=True,
            couleur="s1")
    d.texte(496, 412, "rien d'autre ne se passe entre deux mots", taille=13, couleur="encre2")


# --- Seance 02, bloc 4 : trois consequences -----------------------------------------------------

_S2T4 = "Trois conséquences, et presque tous les échecs qu'on lui reproche"


def _d4_aucune_source(d: Dessin) -> None:
    """Rien n'est consulte : la bibliotheque est fermee pendant la reponse."""
    d.texte(LARGEUR / 2, 56, "Il ne consulte aucune source au moment de répondre.", taille=20,
            gras=True)
    d.boite(50, 110, 270, 150, teinte="attenue", tirets=True, rayon=10)
    for rang in range(4):
        x = 76 + rang * 58
        d.ajouter(f'<rect x="{x}" y="140" width="34" height="90" rx="3" fill="none"'
                  ' stroke="var(--attenue)" stroke-width="1.5" stroke-dasharray="5 4"/>')
    d.texte(185, 286, "fermée pendant la réponse", taille=13, couleur="attenue")
    d.texte(185, 312, "il produit le plus probable", taille=15, gras=True, couleur="critique")


def _d4_souvenir_et_invention(d: Dessin) -> None:
    """Les deux etiquettes sont identiques de l'interieur : c'est tout le probleme."""
    d.boite(360, 110, 240, 92, teinte="s1", rayon=8)
    d.texte(480, 162, "souvenir", taille=17, gras=True, couleur="s1")
    d.boite(360, 222, 240, 92, teinte="s1", rayon=8)
    d.texte(480, 274, "invention", taille=17, gras=True, couleur="s1")
    d.texte(480, 348, "rien en lui ne les distingue", taille=14, couleur="encre2")
    d.texte(480, 374, "il ne sait pas qu'il ignore", taille=15, gras=True, couleur="critique")


def _d4_aucune_memoire(d: Dessin) -> None:
    """Deux appels, et rien entre les deux : pas un oubli, une absence."""
    d.boite(640, 110, 130, 80, teinte="s2", rayon=8)
    d.texte(705, 156, "appel 1", taille=15, gras=True, couleur="s2")
    d.boite(790, 110, 130, 80, teinte="s2", rayon=8)
    d.texte(855, 156, "appel 2", taille=15, gras=True, couleur="s2")
    d.ajouter('<line x1="772" y1="150" x2="788" y2="150" stroke="var(--attenue)"'
              ' stroke-width="2" stroke-dasharray="4 4"/>')
    d.texte(780, 216, "aucune mémoire entre les deux", taille=13, couleur="encre2")


def _d4_un_texte_que_vous_payez(d: Dessin) -> None:
    """Ce qu'on appelle memoire : l'historique renvoye en entier, et facture en entier."""
    d.boite(640, 250, 280, 104, teinte="attention", rayon=8)
    d.texte(780, 282, "tout l'historique, renvoyé", taille=15, gras=True, couleur="attention")
    d.texte(780, 310, "à chaque appel", taille=14, couleur="encre2")
    d.texte(780, 340, "et facturé à chaque appel", taille=14, gras=True, couleur="critique")
    d.fleche(900, 200, 900, 244, teinte="critique")


# --- Seance 02, bloc 5 : ce que la seance ouvre -------------------------------------------------

_S2T5 = "Ce que la séance 02 ouvre, et ce que vous saurez faire à la fin"
_DANS_LA_BOITE = [
    ("les jetons", "et ce qu'ils coûtent", "s1"),
    ("les plongements", "le sens par la proximité", "s2"),
    ("l'attention", "et son masque causal", "s3"),
    ("l'échantillonnage", "le hasard, réglé", "bon"),
]


def _d5_la_boite_en_entier(d: Dessin) -> None:
    d.texte(LARGEUR / 2, 70, "La séance 02 ouvre la boîte en entier.", taille=26, gras=True)


def _d5_ce_qu_elle_contient(d: Dessin) -> None:
    """Les quatre pieces nommees dans la phrase, dans l'ordre ou elle les nomme."""
    for rang, (nom, quoi, teinte) in enumerate(_DANS_LA_BOITE):
        x = 36 + rang * 228
        d.boite(x, 118, 204, 96, teinte=teinte, rayon=10)
        d.texte(x + 102, 152, nom, taille=16, gras=True, couleur=teinte)
        d.texte(x + 102, 182, quoi, taille=12, couleur="encre2")


def _d5_fonction_workflow_agent(d: Dessin) -> None:
    """Le premier acquis : savoir nommer ce que le besoin demande, avant d'ecrire du code."""
    d.texte(LARGEUR / 2, 276, "À la fin, vous saurez dire ce que votre besoin demande.",
            taille=17, couleur="encre2")
    for rang, mot in enumerate(["une fonction", "un workflow", "un agent"]):
        x = 180 + rang * 230
        d.boite(x, 300, 190, 54, teinte="s1", rayon=27)
        d.texte(x + 95, 333, mot, taille=17, gras=True, couleur="s1")


def _d5_choisir_et_chiffrer(d: Dessin) -> None:
    """Le second acquis : trois gestes, et le dernier est une facture."""
    for rang, geste in enumerate(
            ["choisir un modèle", "le faire tourner chez vous", "estimer sa facture"]):
        x = 180 + rang * 230
        d.ajouter(f'<circle cx="{x + 95}" cy="386" r="5" fill="var(--s2)"/>')
        d.texte(x + 95, 418, geste, taille=14, couleur="encre2")
    d.texte(LARGEUR / 2, 486, "02 · Les modèles de langage, de l'intérieur", taille=18, gras=True)


_COUCHES: dict[str, tuple[str, list[Couche]]] = {
    "une-question-et-ce-qu-il-en-fait.svg": (_S2T1, [
        ("« La capitale politique de la Côte d'Ivoire est… »", _d1_phrase),
        ("Vous attendez une réponse.", _d1_vous_attendez),
        ("Lui ne répond pas.", _d1_ne_repond_pas),
        ("Il classe.", _d1_il_classe),
    ]),
    "il-ne-fait-qu-une-chose.svg": (_S2T2, [
        ("Pour chaque mot de son vocabulaire, il calcule une probabilité.", _d2_une_probabilite),
        ("Yamoussoukro passe devant Abidjan.", _d2_passe_devant),
        ("Il en tire un, l'ajoute à la phrase, et recommence.", _d2_il_en_tire_un),
        ("Tout ce qu'un modèle de langage sait faire tient là.", _d2_tient_la),
        ("Le dialogue, le raisonnement apparent, l'appel d'outil : cette opération, répétée.",
         _d2_le_dialogue),
    ]),
    "les-cinq-etapes-d-un-passage.svg": (_S2T3, [
        ("Le texte est découpé en jetons.", _d3_etape(0)),
        ("Chaque jeton devient un point, dans un espace où la proximité dit la parenté de sens.",
         _d3_etape(1)),
        ("Les couches d'attention laissent chaque jeton regarder ceux qui le précèdent.",
         _d3_etape(2)),
        ("La dernière couche donne un score à chaque mot possible.", _d3_etape(3)),
        ("L'échantillonnage en tire un.", _d3_etape(4)),
        ("Et la boucle repart.", _d3_la_boucle_repart),
    ]),
    "trois-consequences.svg": (_S2T4, [
        ("Il ne consulte aucune source au moment de répondre : il produit le plus probable.",
         _d4_aucune_source),
        ("Il ne sait pas qu'il ignore, parce que rien en lui ne distingue le souvenir de "
         "l'invention.",
         _d4_souvenir_et_invention),
        ("Il n'a aucune mémoire entre deux appels.", _d4_aucune_memoire),
        ("Ce que vous appelez mémoire est un texte que vous renvoyez, et que vous payez.",
         _d4_un_texte_que_vous_payez),
    ]),
    "la-boite-ouverte-en-entier.svg": (_S2T5, [
        ("La séance 02 ouvre la boîte en entier.", _d5_la_boite_en_entier),
        ("Les jetons et ce qu'ils coûtent, les plongements, l'attention et son masque causal, "
         "l'échantillonnage.",
         _d5_ce_qu_elle_contient),
        ("À la fin, vous saurez dire si votre besoin demande une fonction, un workflow ou un "
         "agent.",
         _d5_fonction_workflow_agent),
        ("Et vous saurez choisir un modèle, le faire tourner chez vous, et estimer sa facture.",
         _d5_choisir_et_chiffrer),
    ]),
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
    "la-boucle-d-un-agent.svg": (_S4T1, [
        ("Un agent n'est pas un modèle qui parle mieux.", _c1_parle_mieux),
        ("C'est une boucle : le modèle choisit une action, le code l'exécute, le résultat "
         "revient.", _c1_boucle),
        ("Et l'étape suivante appartient au modèle, pas au développeur.",
         _c1_appartient_au_modele),
    ]),
    "qui-choisit-l-etape-suivante.svg": (_S4T2, [
        ("Chatbot, recherche documentaire, workflow, agent.",
         _c2_familles),
        ("Qui choisit l'étape suivante.", _c2_la_question),
        ("Le chatbot répond, et ne décide de rien.", _c2_qui_decide(0)),
        ("La recherche documentaire suit toujours le même ordre.", _c2_qui_decide(1)),
        ("Le workflow suit l'enchaînement écrit à l'avance.", _c2_qui_decide(2)),
        ("L'agent, lui, décide à chaque tour.", _c2_qui_decide(3)),
        ("Un seul passage, puis un nombre connu, puis un nombre variable qu'il faut borner.",
         _c2_passages),
    ]),
    "le-plafond-est-du-code.svg": (_S4T3, [
        ("Rien n'oblige cette boucle à s'arrêter.", _c3_rien_n_oblige),
        ("Un outil en erreur, un modèle qui réessaie, et le tour se répète jusqu'au budget.",
         _c3_jusqu_au_budget),
        ("Le plafond d'étapes est un argument de la fonction, pas une consigne au modèle.",
         _c3_argument_de_la_fonction),
        ("Un modèle à qui l'on demande huit tours en dépassera huit un jour.", _c3_huit_tours),
        ("Et le plafond atteint lève une erreur, plutôt qu'une réponse incomplète en silence.",
         _c3_erreur_explicite),
    ]),
    "le-cadrage-de-votre-agent.svg": (_S4T4, [
        ("Avant d'écrire une ligne, demandez-vous s'il faut un agent.", _c4_faut_il_un_agent),
        ("Quatre conditions ensemble : chemin imprévisible, valeur réelle, erreurs réparables, "
         "outils existants.", _c4_quatre_conditions),
        ("La séance 04 va plus loin : les quatre composants, les cinq niveaux d'autonomie, la "
         "frontière de validation.", _c4_va_plus_loin),
        ("Elle se trace sur le coût d'une annulation, pas sur la difficulté technique.",
         _c4_cout_d_une_annulation),
        ("À la fin, vous aurez le cadrage écrit de votre agent : mission, actions autorisées, "
         "interdites, critères de réussite.", _c4_le_cadrage),
        ("Une page, votre référence jusqu'au projet final.", _c4_une_page),
    ]),
}


# --- Videos de presentation : l'ouverture de chaque sous-parcours d'Agents IA ----------------------
#
# Trois temps, toujours les memes : les objectifs, ce qu'on attend de vous, ce que vous obtiendrez.
# Chaque ligne dite pose une ligne a l'ecran, sous une forme courte. Les amorces sont lues dans
# `presentations.py` et non recopiees : la garde de `test_dessins.py` compare quand meme, ligne par
# ligne, et une phrase retouchee la-bas sans l'etre ici n'a donc nulle part ou se perdre.

import presentations  # noqa: E402

_HAUTEURS = {"titre": 80, "groupe": 34, "point": 50, "suite": 34, "coche": 46, "note": 40,
             "bandeau": 60}
_MARGE = 70.0


def _pose_rang(spec: tuple, y: float, teinte: str) -> Poser:
    """Un rang de la liste, a sa place fixe. `groupe` ajoute l'intertitre au-dessus de lui."""
    genre, gras_, texte_, groupe = (*spec, None)[:4]

    def poser(d: Dessin) -> None:
        h = y
        if groupe:
            d.texte(_MARGE, h + 22, groupe, taille=14, gras=True, ancre="start", couleur="attenue")
            d.ajouter(f'<line x1="{_MARGE}" y1="{h + 30}" x2="{LARGEUR - _MARGE}" y2="{h + 30}"'
                      ' stroke="var(--grille)" stroke-width="1.5"/>')
            h += _HAUTEURS["groupe"]
        if genre == "titre":
            d.texte(_MARGE, h + 32, gras_, taille=32, gras=True, ancre="start", couleur=teinte)
            d.texte(_MARGE, h + 66, texte_, taille=21, ancre="start")
            return
        if genre == "note":
            d.texte(_MARGE, h + 26, texte_, taille=16, ancre="start", couleur="encre2")
            return
        if genre == "suite":
            d.texte(_MARGE + 52, h + 22, texte_, taille=15, ancre="start", couleur="encre2")
            return
        if genre == "bandeau":
            d.boite(_MARGE, h + 8, LARGEUR - 2 * _MARGE, 44, teinte=teinte, rayon=22)
            d.texte(LARGEUR / 2, h + 36, texte_, taille=17, gras=True, couleur=teinte)
            return
        x, libelle = _MARGE + 52, gras_
        if genre == "point":
            d.ajouter(f'<circle cx="{_MARGE + 18}" cy="{h + 24}" r="17" fill="var(--{teinte})"/>')
            d.texte(_MARGE + 18, h + 30, gras_[0], taille=17, gras=True, couleur="surface")
            libelle = gras_[1]
            taille_ = 18
        else:  # coche
            d.boite(_MARGE + 6, h + 12, 22, 22, teinte="bon", rayon=5)
            d.ajouter(f'<path d="M {_MARGE + 11} {h + 23} l 5 6 l 9 -12" fill="none"'
                      ' stroke="var(--bon)" stroke-width="2.6" stroke-linecap="round"'
                      ' stroke-linejoin="round"/>')
            taille_ = 17
        d.texte(x, h + 29, libelle, taille=taille_, gras=True, ancre="start")
        if texte_:
            # L'estimation est prudente, faite pour refuser un debordement : la police du rendu
            # est plus etroite d'environ un dixieme, et un ecart entier laissait un trou au film.
            d.texte(x + largeur_estimee(libelle, taille_) * 0.92 + 12, h + 29, texte_, taille=15,
                    ancre="start", couleur="encre2")

    return poser


def _liste(titre: str, lignes, specs: list[tuple], teinte: str) -> tuple[str, list[Couche]]:
    """Une figure en liste, centree en hauteur : une couche par ligne du bloc."""
    if len(specs) != len(lignes):
        raise ValueError(f"{titre} : {len(specs)} rangs pour {len(lignes)} lignes dites")
    hauteurs = [_HAUTEURS[s[0]] + (_HAUTEURS["groupe"] if len(s) > 3 and s[3] else 0)
                for s in specs]
    y = (HAUTEUR - sum(hauteurs)) / 2
    if y < 16:
        raise ValueError(f"{titre} : la liste depasse la hauteur du cadre")
    couches = []
    for ligne, spec, h in zip(lignes, specs, hauteurs):
        couches.append((ligne, _pose_rang(spec, y, teinte)))
        y += h
    return titre, couches


def _seances_dites(lignes) -> str:
    """Le nombre de seances tel que la voix le dit, lu dans la ligne : il vient des YAML."""
    # « La partie compte » et non le premier « compte » venu : « aucun compte n'est necessaire »
    # le precede dans la partie II, et la figure affichait « N'est seances de trois heures ».
    for ligne in lignes:
        if ligne.startswith("La partie compte "):
            mot = ligne.split()[3]
            return mot[:1].upper() + mot[1:]
    raise ValueError("aucune ligne ne dit le nombre de seances")


_AVANT, _PENDANT = "AVANT DE COMMENCER", "PENDANT LA PARTIE"
_SAUREZ, _OBTIENDREZ = "VOUS SAUREZ", "VOUS OBTIENDREZ"

_RANGS_IA = {
    "IA.II.explicatif": ("ia-ii", "s1", (
        [("titre", "Partie II", "Construire un agent, sans aucun framework"),
         ("note", None, "Le cœur du parcours : la mécanique, avant les outils tout faits."),
         ("point", ("1", "Les six briques"), "les nommer, et trouver celle qui manque"),
         ("point", ("2", "Les outils"), "déclarés, chaque argument validé avant l'exécution"),
         ("point", ("3", "La boucle"), "écrite à la main, avec un budget d'étapes et un arrêt"),
         ("point", ("4", "Un vrai modèle"), "distant ou local, et son coût tenu"),
         ("point", ("+", "Un état durable"), "et une reprise qui ne crée pas de doublon")],
        [("coche", "La partie I", "ou savoir ce qu'est un jeton", _AVANT),
         ("coche", "Du Python simple", "le lire, et ouvrir un terminal"),
         ("coche", "Le dépôt de départ", "fourni à l'état où la partie I le laisse"),
         ("note", None, "Personne n'est bloqué par la partie précédente."),
         ("coche", "Jusqu'à la séance 06", "boucle déterministe, aucun compte", _PENDANT),
         ("coche", "Dès la séance 07", "une clé d'API, ou un modèle local"),
         ("coche", "{seances} séances de trois heures", "puis un jalon"),
         ("coche", "Les tests", "lancés à chaque étape, et gardés verts")],
        [("coche", "Écrire une boucle d'agent", "en Python, et dire pourquoi elle s'arrête",
          _SAUREZ),
         ("coche", "Refuser une action", "tant qu'une personne ne l'a pas validée"),
         ("coche", "Interrompre, puis reprendre", "sans refaire deux fois la même action"),
         ("coche", "Un agent complet", "installable sur une machine vierge", _OBTIENDREZ),
         ("coche", "Ses preuves", "les tests, le journal d'une exécution, le fichier d'état"),
         ("note", None, "La deuxième pièce du projet final."),
         ("bandeau", None, "La partie se certifie seule, comme les trois autres.")])),
    "IA.III.explicatif": ("ia-iii", "s2", (
        [("titre", "Partie III", "Mémoire, documents, frameworks, interopérabilité"),
         ("point", ("1", "Une mémoire longue"), "pour l'agent"),
         ("suite", None, "et une recherche dans les documents qui cite toujours ses sources"),
         ("point", ("2", "LangChain, puis LangGraph"), "le même agent, refait"),
         ("suite", None, "ce que le cadre apporte, et ce qu'il cache"),
         ("point", ("3", "CrewAI, PydanticAI, GenAI"), "comparés sur des mesures"),
         ("point", ("4", "Vos outils en MCP"), "qu'un autre programme peut utiliser"),
         ("point", ("+", "Plusieurs agents"), "le travail découpé, et son coût mesuré")],
        [("coche", "La partie II", "", _AVANT),
         ("suite", None, "ou un agent qui a déjà sa boucle, son état et sa reprise"),
         ("coche", "Le dépôt de départ", "fourni à l'état où la partie II le laisse"),
         ("coche", "Une clé d'API, ou un modèle local", "dès la première séance", _PENDANT),
         ("suite", None, "le modèle simulé reste utilisable pour tous les tests"),
         ("coche", "{seances} séances de trois heures", "puis un jalon"),
         ("coche", "Mesurer avant de choisir", ""),
         ("suite", None, "chaque framework passe les mêmes douze critères, notés par vous")],
        [("coche", "Une recherche documentaire", "qui cite ses sources", _SAUREZ),
         ("coche", "Un agent, plusieurs frameworks", "et un choix que vous défendez"),
         ("coche", "Publier des outils en MCP", "sans exposer ceux qui écrivent"),
         ("coche", "La recherche citée", "avec son jeu de questions et ses mesures", _OBTIENDREZ),
         ("coche", "Une note de deux pages", "qui choisit un framework, chiffres à l'appui"),
         ("note", None, "La troisième pièce du projet final."),
         ("bandeau", None, "La partie se certifie seule.")])),
    "IA.IV.explicatif": ("ia-iv", "s3", (
        [("titre", "Partie IV", "Sécuriser, déployer et exploiter un agent"),
         ("note", None, "La dernière partie : elle porte le projet final."),
         ("point", ("1", "Les risques propres aux agents"), "et leurs garde-fous"),
         ("suite", None, "une consigne malveillante peut se cacher dans un document lu"),
         ("point", ("2", "Évaluer en continu"), "et tracer chaque décision"),
         ("point", ("3", "Empaqueter et déployer"), "par un pipeline, sans geste à la main"),
         ("point", ("4", "Exploiter"), "mesures, alertes et plafond de dépense"),
         ("point", ("+", "Odoo, Dolibarr ou ERPNext"), "en lecture seule d'abord")],
        [("coche", "La partie III", "ou un agent avec sa mémoire et sa recherche", _AVANT),
         ("coche", "Lancer une image de conteneur", ""),
         ("coche", "Le dépôt de départ", "fourni à l'état où la partie III le laisse"),
         ("coche", "Une clé d'API, ou un modèle local", ""),
         ("coche", "{seances} séances de trois heures", "puis le projet final", _PENDANT),
         ("coche", "Un dépôt installable", "par quelqu'un d'autre, en suivant une page"),
         ("coche", "La revue technique", "votre agent présenté, preuves à l'appui")],
        [("coche", "Tenir un agent en production", "et conduire un incident", _SAUREZ),
         ("coche", "Expliquer une décision", "un mois plus tard, grâce à ses traces"),
         ("coche", "Le projet final", "un dépôt exécutable et documenté", _OBTIENDREZ),
         ("suite", None, "avec ses diagrammes, ses tests, ses traces et ses mesures"),
         ("note", None, "La revue technique relit aussi les pièces des parties I à III."),
         ("bandeau", None, "Cette partie se certifie seule, et elle ferme le parcours.")])),
}

_NOMS_DE_TEMPS = ("objectifs", "attentes", "resultat")


def _scripts_ia() -> dict:
    return {cle: blocs for cle, _n, _t, blocs in presentations.scripts_de_voix()
            if cle in _RANGS_IA}


def _couches_ia() -> tuple[dict, dict]:
    """Les figures des trois explicatifs, et la table qui relie chaque note d'image a la sienne."""
    couches, tables = {}, {}
    for cle, blocs in _scripts_ia().items():
        prefixe, teinte, rangs = _RANGS_IA[cle]
        tables[cle] = {}
        for (titre, lignes, note), temps, specs in zip(blocs, _NOMS_DE_TEMPS, rangs):
            seances = _seances_dites(lignes) if temps == "attentes" else ""
            specs = [tuple(s.replace("{seances}", seances) if isinstance(s, str) else s
                           for s in spec) for spec in specs]
            nom = f"{prefixe}-{temps}.svg"
            couches[nom] = _liste(titre.split(" · ")[-1], lignes, specs, teinte)
            tables[cle][note] = nom
    return couches, tables


_COUCHES_IA, _TABLES_IA = _couches_ia()

_COUCHES.update(_COUCHES_IA)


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
    "I.2.voix": {
        "Dessin : la phrase inachevée avec son curseur, la réponse attendue rayée, et le "
        "classement de mots qui la remplace.":
            "une-question-et-ce-qu-il-en-fait.svg",

        "Dessin : le vocabulaire classé par probabilité, le mot tiré qui rejoint la phrase, et la "
        "flèche qui ramène au début.":
            "il-ne-fait-qu-une-chose.svg",

        "Dessin : les cinq étapes d'un passage posées l'une après l'autre, et la flèche de retour "
        "qui les reprend.":
            "les-cinq-etapes-d-un-passage.svg",

        "Dessin : la source fermée pendant la réponse, le souvenir et l'invention indiscernables, "
        "et l'historique renvoyé puis facturé à chaque appel.":
            "trois-consequences.svg",

        "Carton de fin : les quatre pièces de la boîte, puis les trois mots « fonction · workflow "
        "· agent », et les trois gestes qui restent.":
            "la-boite-ouverte-en-entier.svg",
    },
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
    "II.4.voix": {
        "Dessin : la boucle en quatre temps, contexte, décision, exécution, observation, et la "
        "flèche qui revient au point de départ.": "la-boucle-d-un-agent.svg",

        "Dessin : quatre familles en colonnes, avec sous chacune qui décide et combien de "
        "passages ; la dernière colonne porte un compteur ouvert.":
            "qui-choisit-l-etape-suivante.svg",

        "Dessin : la boucle qui tourne sans fin, puis le compteur posé dans le code qui l'arrête, "
        "et l'erreur nommée qu'il lève.": "le-plafond-est-du-code.svg",

        "Carton de fin : la page de cadrage, ses quatre rubriques nommées, et la frontière de "
        "validation tracée au travers.": "le-cadrage-de-votre-agent.svg",
    },
}

TABLES.update(_TABLES_IA)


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
