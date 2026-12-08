#!/usr/bin/env python3
"""Nettoie une prise de voix off avant le montage : grondement, souffles entre les phrases, niveau.

    python outils/video/nettoyer_voix.py brut/1.2.voix.m4a --vers brut/1.2.voix.propre.m4a

Jusqu'ici la bande entrait dans le film telle qu'elle sortait du micro : `monter_voix_off` passait
le fichier a Remotion, et `<Audio>` le jouait sans rien lui faire. Aucune etape de la chaine ne
touchait au son, donc rien n'etait enleve, et la question « pourquoi le bruit est-il reste »
n'avait qu'une reponse : parce que personne ne l'avait enleve.

MESURE AVANT DE FILTRER

Sur la prise de la seance 02, le plancher mesure dans un silence est a -60,5 dB de moyenne et
-43,2 dB de crete, soit 43 dB sous la parole. Ce n'est pas un souffle de preampli : un debruiteur
spectral agressif n'aurait rien a prendre et abimerait les consonnes. Ce qui s'entend vraiment,
c'est le grondement sous la voix, la respiration entre deux phrases, et une parole a -17,7 LUFS,
soit deux decibels sous ce qu'une video web demande.

D'ou quatre traitements, et pas un de plus :

* **passe-haut a 80 Hz** : rien d'une voix ne vit la-dessous, tout ce qui s'y trouve est la table,
  la clim ou la voiture d'en bas ;
* **debruitage spectral leger** (12 dB) : assez pour le fond de piece, trop peu pour metalliser ;
* **porte douce** : les silences descendent, les attaques ne sont pas coupees — le relachement est
  long (250 ms) exactement pour cela, une porte rapide avale le debut des mots ;
* **normalisation a -16 LUFS**, crete a -1,5 dBTP : le niveau du catalogue.

Aucun filtre ne coupe ni n'etire le temps, et c'est une condition, non un effet de bord : les
instants des dessins sont calcules sur la transcription de la prise d'origine. Une bande raccourcie
d'un dixieme de seconde decalerait tous les traits du film, sans qu'aucun test ne le voie. Le
reencodage AAC ajoute son bourrage de fin, mesure a 24 ms sur la seance 02 et 57 ms sur la 03,
c'est a dire moins de deux images : la parole, elle, commence a la meme milliseconde.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess

PASSE_HAUT_HZ = 80
DEBRUITAGE_DB = 12
CIBLE_LUFS = -16.0
CRETE_DBTP = -1.5


class NettoyageImpossible(RuntimeError):
    """La prise n'a pas pu etre nettoyee."""


def chaine_de_filtres() -> str:
    """Les filtres ffmpeg, dans l'ordre ou ils doivent s'appliquer.

    L'ordre n'est pas decoratif. Le passe-haut passe avant le debruiteur, sinon celui-ci depense son
    budget sur un grondement qu'un filtre a un pole enleve mieux. La porte passe avant la
    normalisation, sinon elle se declencherait sur un niveau qui n'est pas celui du rendu final.
    """
    return ",".join((
        f"highpass=f={PASSE_HAUT_HZ}",
        f"afftdn=nr={DEBRUITAGE_DB}:nf=-45:tn=1",
        "agate=threshold=0.004:ratio=2:attack=10:release=250",
        f"loudnorm=I={CIBLE_LUFS}:TP={CRETE_DBTP}:LRA=7",
    ))


def commande(source: pathlib.Path, vers: pathlib.Path, ffmpeg: str = "ffmpeg") -> list[str]:
    """La commande entiere, pour qu'un test la lise sans lancer ffmpeg."""
    return [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(source),
            "-af", chaine_de_filtres(), "-c:a", "aac", "-b:a", "160k", str(vers)]


def nettoyer(source: pathlib.Path, vers: pathlib.Path, ffmpeg: str = "ffmpeg") -> pathlib.Path:
    if not source.is_file():
        raise NettoyageImpossible(f"prise introuvable : {source}")
    vers.parent.mkdir(parents=True, exist_ok=True)
    rendu = subprocess.run(commande(source, vers, ffmpeg), capture_output=True, text=True)
    if rendu.returncode != 0 or not vers.is_file():
        raise NettoyageImpossible(f"ffmpeg a refusé {source.name} : {rendu.stderr.strip()[:300]}")
    return vers


def main(argv=None) -> int:
    parse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parse.add_argument("source", type=pathlib.Path, help="la prise, telle qu'elle sort du micro")
    parse.add_argument("--vers", required=True, type=pathlib.Path)
    parse.add_argument("--ffmpeg", default="ffmpeg")
    args = parse.parse_args(argv)
    try:
        ecrit = nettoyer(args.source, args.vers, args.ffmpeg)
    except NettoyageImpossible as refus:
        print(f"nettoyage refusé : {refus}")
        return 1
    print(f"écrit : {ecrit}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
