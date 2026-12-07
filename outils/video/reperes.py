"""Caler les blocs d'un script de voix off sur la prise réelle.

Les repères écrits dans un script sont une prévision, faite à un débit supposé. La prise a son
propre tempo : sur la séance 02, l'écart va jusqu'à sept secondes. Un dessin posé sur le repère
écrit arriverait donc après la phrase qu'il illustre — pire que pas de dessin du tout.

On les prend sur la bande. Le transcripteur se trompe beaucoup : « Yamsukro » pour
« Yamoussoukro », « un test » pour « un texte », « séfère » pour « sait faire ». La correspondance
est donc approchée, et c'est le seul endroit de ce module qui ait le droit de l'être.

Deux refus plutôt qu'un calage muet. Un bloc introuvable arrête tout — poser ses images au hasard
coûte un remontage, s'arrêter coûte une minute. Et une bande dont la durée ne vient pas de la même
prise arrête tout aussi, parce que le dernier bloc y durerait moins que rien.

Un script dans un autre ordre que la prise se refuse par le premier de ces deux chemins, et non
par le second : la recherche étant linéaire, un bloc dont la phrase n'est dite qu'avant le point où
l'on cherche n'est pas trouvé du tout, au lieu d'être calé à rebours.

Rien ici n'appelle whisper ni ffmpeg : ce qui décide est pur, et s'éprouve sans bande son.
"""
from __future__ import annotations

import difflib
import re
import unicodedata
from dataclasses import dataclass

# Ce seuil ne détecte que l'absence, et il faut le dire : mesuré sur les deux prises du
# sous-parcours I, la pire correspondance juste vaut 0,63 et la meilleure fausse 0,77. Il ne sépare
# donc pas le juste du faux — c'est le rang qui le fait, l'écart au second valant partout 0,23 au
# moins. Monter le seuil vers 0,77 rejetterait une correspondance juste ; le baisser ne coûte rien.
# Il ne sert qu'à refuser un bloc dont la phrase n'est dite nulle part.
RESSEMBLANCE_MINIMALE = 0.55


class CalageImpossible(RuntimeError):
    """La bande et le script ne se recouvrent pas comme ils le devraient."""


class BlocIntrouvable(CalageImpossible):
    """La première ligne d'un bloc ne se retrouve nulle part dans la bande."""


class ReperesDesordonnes(CalageImpossible):
    """Les repères débordent la fin de la bande — en pratique, une durée d'une autre prise."""


@dataclass(frozen=True)
class Repere:
    """Un bloc posé sur la bande : de quand à quand, et ce qu'on montre pendant ce temps."""

    debut: float
    fin: float
    image: str
    titre: str


def _nu(texte: str) -> str:
    """Le texte réduit à ce que deux transcriptions d'une même phrase ont en commun.

    Accents, casse et ponctuation retirés : le transcripteur les place à sa façon, et les comparer
    reviendrait à mesurer son orthographe plutôt que ce qui a été dit.
    """
    sans_accent = "".join(c for c in unicodedata.normalize("NFD", texte.lower())
                          if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", sans_accent)).strip()


def _ressemblance(attendu: str, entendu: str) -> float:
    """À quel point un segment entendu contient la phrase attendue.

    Le segment est souvent plus long que la ligne du script : le transcripteur recolle deux phrases
    en une, ou poursuit sur la suivante. Comparer les deux textes entiers jugerait alors différente
    une ligne qui s'y trouve mot pour mot, seulement noyée.

    On mesure donc la part de la ligne attendue qui se retrouve, dans l'ordre, dans ce qui a été
    entendu — et non la ressemblance des deux textes. Une ligne entièrement présente vaut 1, quelle
    que soit la longueur de ce qui l'entoure.
    """
    a, b = _nu(attendu), _nu(entendu)
    if not a or not b:
        return 0.0
    commun = sum(bloc.size for bloc in difflib.SequenceMatcher(None, a, b).get_matching_blocks())
    return commun / len(a)


def segments(transcription: dict) -> tuple[tuple[float, str], ...]:
    """Le JSON de whisper.cpp réduit à ce qui sert : (instant en secondes, texte) par segment.

    Une transcription sans segments rend un tuple vide plutôt qu'une erreur : le refus appartient à
    `caler`, qui saura dire *quel* bloc manque.
    """
    lus = []
    for segment in transcription.get("transcription", ()):
        horodatage = segment.get("timestamps", {}).get("from", "")
        trouve = re.match(r"(\d+):(\d+):(\d+)[.,](\d+)", horodatage)
        if not trouve:
            continue
        h, m, s, ms = (int(g) for g in trouve.groups())
        lus.append((h * 3600 + m * 60 + s + ms / 1000, segment.get("text", "").strip()))
    return tuple(lus)


def _instant_du_bloc(lignes, bande, depuis: float) -> float | None:
    """L'instant du segment qui dit le mieux la première ligne du bloc, à partir de `depuis`.

    La recherche part de `depuis` et non du début : une phrase peut se répéter dans un script, et
    c'est son occurrence *suivante* qu'on veut. Cela rend aussi le calage linéaire, donc stable.
    """
    premiere = next((l for l in lignes if l.strip()), "")
    meilleur, quand = 0.0, None
    for instant, texte in bande:
        if instant < depuis:
            continue
        score = _ressemblance(premiere, texte)
        if score > meilleur:
            meilleur, quand = score, instant
    return quand if meilleur >= RESSEMBLANCE_MINIMALE else None


class EtapeIntrouvable(CalageImpossible):
    """L'amorce d'une étape n'est dite nulle part dans l'intervalle de son bloc."""


def caler_etapes(amorces, bande, debut: float, fin: float) -> tuple[float, ...]:
    """Les instants où poser les traits successifs d'un dessin, pris sur la prise.

    Une étape est un trait de plus sur la même feuille, et son amorce est la ligne du script qu'elle
    dessine. La poser quand cette ligne est dite est le seul calage qui ait un sens : réparties à
    intervalle égal, les étapes dérivent. Mesuré sur la séance 03, « ne se vérifie pas » était dit à
    27,8 s et son trait arrivait à 37 s — le dessin illustrait la phrase précédente.

    La première étape ouvre le bloc quoi qu'en dise la bande, comme le premier bloc ouvre le film :
    au moment où le bloc commence, son premier trait est déjà là, et un fond nu serait pire.

    La recherche est linéaire et bornée par le bloc. Une amorce introuvable arrête tout plutôt que
    de se poser au hasard : un trait au mauvais moment coûte un remontage, et ne se voit qu'en
    regardant le film en entier.
    """
    poses = [debut]
    for amorce in list(amorces)[1:]:
        meilleur, quand = 0.0, None
        for instant, texte in bande:
            if instant < poses[-1] or instant >= fin:
                continue
            score = _ressemblance(amorce, texte)
            if score > meilleur:
                meilleur, quand = score, instant
        if quand is None or meilleur < RESSEMBLANCE_MINIMALE:
            raise EtapeIntrouvable(
                f"étape « {amorce[:50]} » introuvable entre {poses[-1]:.1f}s et {fin:.1f}s")
        poses.append(quand)
    return _etaler_dans_le_souffle(poses, list(amorces), bande, fin)


def _fin_du_segment(instant: float, bande, fin: float) -> float:
    """La fin du segment qui commence a `instant` : le segment suivant, ou la coupe du bloc."""
    suivants = [i for i, _ in bande if i > instant]
    return min(suivants[0], fin) if suivants else fin


def _etaler_dans_le_souffle(poses, amorces, bande, fin: float) -> tuple[float, ...]:
    """Plusieurs lignes du script dans un seul segment : elles se partagent sa duree.

    whisper decoupe sur la respiration, pas sur la ponctuation. « Vous attendez une reponse, lui ne
    repond pas, il classe. » est un seul segment de la prise de la seance 02, et ses trois traits se
    posaient donc tous sur son premier instant : le dessin se completait d'un coup, et « il classe »
    etait a l'ecran cinq secondes avant d'etre dit.

    Le partage est au prorata du texte, parce que c'est ce que la voix passe a le dire. C'est une
    approximation, et elle n'a cours qu'a l'interieur d'un segment : des que la bande distingue deux
    instants, ce sont eux qui decident, et rien n'est reparti.
    """
    etales = list(poses)
    rang = 0
    while rang < len(etales):
        suite = rang
        while suite + 1 < len(etales) and etales[suite + 1] == etales[rang]:
            suite += 1
        if suite > rang:
            depart = etales[rang]
            borne = _fin_du_segment(depart, bande, fin)
            parts = [max(len(amorce), 1) for amorce in amorces[rang:suite + 1]]
            total = sum(parts)
            avance = 0
            for pas, part in enumerate(parts[:-1]):
                avance += part
                etales[rang + pas + 1] = depart + (borne - depart) * avance / total
        rang = suite + 1
    return tuple(etales)


def caler(blocs, bande, duree: float) -> tuple[Repere, ...]:
    """Les blocs du script posés sur la bande : début, fin et image de chacun.

    Le premier bloc part de zéro quoi qu'en dise la bande — le film commence, et son premier dessin
    est déjà là. Chaque bloc finit où le suivant commence, sans trou ni recouvrement : un trou
    montrerait le fond nu, un recouvrement cacherait un dessin. Le dernier tient jusqu'au bout.
    """
    debuts: list[float] = []
    for rang, (titre, lignes, _image) in enumerate(blocs):
        if rang == 0:
            debuts.append(0.0)
            continue
        quand = _instant_du_bloc(lignes, bande, debuts[-1])
        if quand is None:
            raise BlocIntrouvable(f"bloc « {titre} » introuvable dans la bande")
        debuts.append(quand)

    bornes = debuts + [duree]
    if any(b >= s for b, s in zip(bornes, bornes[1:])):
        raise ReperesDesordonnes(f"repères non croissants ou débordant la bande : {bornes}")

    return tuple(Repere(debut=debuts[i], fin=bornes[i + 1], image=blocs[i][2], titre=blocs[i][0])
                 for i in range(len(blocs)))
