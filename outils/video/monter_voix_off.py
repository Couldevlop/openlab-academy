#!/usr/bin/env python3
"""Monte un explicatif de voix off : une bande son, des dessins calés dessus, l'habillage autour.

    python outils/video/monter_voix_off.py I.2.voix --audio .../1.2.voix.m4a --vers sorties/...
        --parcours "Agents IA I : comprendre et piloter un modèle de langage"

La séance 01 est filmée : `habiller.py` l'habille, et la composition `seance` encadre la prise. Les
séances 02 et 03 ne le sont pas — il n'y a qu'une voix et des dessins — d'où une seconde composition
et ce module, qui lui prépare ses propriétés.

Trois choses se décident ici, et aucune ne se voit dans un rendu vert :

* **les instants viennent de la prise**, par `reperes.py`. Les repères écrits dans les scripts ont été
  posés à un débit supposé, faux de onze pour cent ;
* **ils sont comptés depuis la bande**, non depuis le rendu. Le générique et le carton passent avant,
  et la composition décale déjà la séquence entière : les ajouter ici les compterait deux fois ;
* **le film doit tenir sous deux minutes habillé**. La séance 02 sort à 1 min 58 : la marge est de
  deux secondes, et personne ne regarde un rendu jusqu'au bout avant de le publier.
* **le parcours n'a pas de valeur par défaut**. Le premier montage de la séance 03 est sorti avec
  « Initiation à l'IA » en plaque de fin, parce que la commande portait ce nom en défaut : le film
  annonçait la suite dans un parcours qui n'est pas le sien. Les séances voisines appartiennent à
  des sous-parcours différents, donc aucun défaut n'est vrai plus d'une fois.

Tout ce qui décide est pur. `ffprobe` ne mesure que la bande, et `npx remotion` ne vient qu'au bout.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

import reperes
from voix_off import VOIX_OFF, habillage_s

COMPOSITION = "voix-off"
RACINE_HABILLAGE = pathlib.Path(__file__).resolve().parent / "habillage"

# La règle du catalogue : une vidéo d'introduction ne dépasse pas deux minutes. Elle porte sur le
# film, habillage compris, et non sur la voix seule — voir `voix_off.duree_film`.
LIMITE_FILM_S = 120.0

# La vidéo qui ouvre un sous-parcours dit ses objectifs, ses attentes et son résultat : de deux à
# trois minutes de voix, d'après `presentations.py`. La limite des séances refusait chacune.
LIMITE_PRESENTATION_VOIX_S = 180.0


def limite_du_film(cle: str) -> float:
    """La durée maximale à l'écran, habillage compris, selon que le script est une séance ou une
    vidéo de présentation."""
    import presentations
    if any(c == cle for c, _, _, _ in presentations.scripts_de_voix()):
        return LIMITE_PRESENTATION_VOIX_S + habillage_s()
    return LIMITE_FILM_S


class MontageImpossible(RuntimeError):
    """Le film ne peut pas être monté tel que demandé."""


class FilmTropLong(MontageImpossible):
    """Le film dépasserait la limite du catalogue une fois habillé."""


class DessinManquant(MontageImpossible):
    """Un bloc du script n'a pas de dessin : son passage rendrait un fond nu."""


def _mn_s(secondes: float) -> str:
    return f"{int(secondes // 60)} min {int(secondes % 60):02d} s"


def proprietes(titre: str, parcours: str, mention: str, audio: str, duree_audio: float,
               blocs, bande, dessins: dict[str, str],
               etapes: dict[str, list[dict]] | None = None,
               limite: float = LIMITE_FILM_S) -> dict:
    """Les propriétés que la composition `voix-off` attend, et rien de plus.

    Une clé en trop est ignorée par Remotion sans un mot ; une clé manquante rend du vide. Le test
    confronte donc ce dictionnaire au type TypeScript, clé par clé.
    """
    film = duree_audio + habillage_s()
    if film > limite:
        raise FilmTropLong(
            f"{_mn_s(film)} à l'écran pour {_mn_s(duree_audio)} dits : au-delà des "
            f"{_mn_s(limite)} du catalogue. Retaillez le script avant d'enregistrer.")

    poses = reperes.caler(blocs, bande, duree_audio)

    manques = [p.titre for p in poses if p.image not in dessins]
    if manques:
        raise DessinManquant("sans dessin, donc fond nu à l'écran : " + ", ".join(
            t.split(" · ")[-1] for t in manques))

    return {
        "titre": titre,
        "parcours": parcours,
        "mention": mention,
        "audio": audio,
        "dureeAudio": duree_audio,
        "vues": [{"debut": p.debut, "fin": p.fin, "fichier": dessins[p.image],
                  "etapes": _etapes_calees(etapes, dessins[p.image], p, bande),
                  "titre": p.titre.split(" · ")[-1]} for p in poses],
    }


def _etapes_calees(etapes, fichier: str, pose, bande) -> list[dict]:
    """Les traits d'un dessin, chacun pose a l'instant ou sa ligne est dite sur la prise.

    L'amorce d'une etape est la ligne du script qu'elle dessine, et `reperes.caler_etapes` la
    cherche dans l'intervalle du bloc. Reparties a intervalle egal, les etapes derivaient : mesure
    sur la seance 03, « ne se verifie pas » etait dit a 27,8 s et son trait arrivait a 37 s, c'est
    a dire un dessin qui illustrait la phrase precedente.

    Une figure encore sans decoupage garde son image entiere, posee a l'ouverture du bloc. Elle
    reste fixe, elle ne disparait pas du film sous pretexte qu'elle n'est pas animee.
    """
    decoupage = (etapes or {}).get(fichier)
    if not decoupage:
        return [{"fichier": fichier, "debut": pose.debut}]
    instants = reperes.caler_etapes([e["amorce"] for e in decoupage], bande, pose.debut, pose.fin)
    return [{"fichier": e["fichier"], "debut": quand}
            for e, quand in zip(decoupage, instants)]


def duree_de_la_bande(audio: pathlib.Path, ffprobe: str = "ffprobe") -> float:
    """La durée lue dans l'en-tête du fichier, et non déduite du nombre de mots.

    C'est la seule mesure que ce module prend sur le disque. Elle décide de la longueur du rendu :
    une valeur devinée produirait un film qui s'arrête avant la dernière phrase, ou du silence.
    """
    rendu = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", str(audio)], capture_output=True, text=True)
    if rendu.returncode != 0 or not rendu.stdout.strip():
        raise MontageImpossible(f"durée illisible dans {audio.name} : {rendu.stderr.strip()}")
    return float(rendu.stdout.strip())


def npx_du_poste() -> str:
    """`npx` sous Unix, `npx.cmd` sous Windows : le nom nu n'y est pas un executable.

    `subprocess` sans `shell=True` appelle `CreateProcess`, qui ne connait pas PATHEXT et ne trouve
    donc pas `npx`. L'echec arrive apres le calage, juste avant le rendu, et ne dit que
    « fichier introuvable » sans nommer lequel. Et `shell=True` n'est pas la reponse : les
    proprietes passees contiennent du JSON avec des guillemets et du texte francais, que le shell
    recouperait.
    """
    return "npx.cmd" if sys.platform == "win32" else "npx"


def commande_de_rendu(vers: pathlib.Path, props: dict, dossier: pathlib.Path,
                      concurrence: int = 1, npx: str | None = None) -> list[str]:
    """La commande de rendu, séparée de son exécution pour être lisible par un test.

    `--concurrency=1` par défaut, et non le défaut de Remotion : ce poste n'a pas la mémoire pour
    plusieurs onglets de rendu, et un rendu tué à mi-course laisse un fichier qui s'ouvre et qui
    s'arrête au milieu.
    """
    return [npx or npx_du_poste(), "remotion", "render", COMPOSITION, str(vers),
            f"--props={json.dumps(props, ensure_ascii=False)}",
            f"--public-dir={dossier}", f"--concurrency={concurrence}"]


def _dessins_declares(cle: str, dossier: pathlib.Path) -> dict[str, str]:
    """Les dessins du script, lus dans `<dossier>/<cle>.json` plutôt que devinés d'après l'image.

    La note d'image d'un script est une phrase en français — « une bibliothèque fermée à clé » — pas
    un nom de fichier. Le lien entre les deux est écrit à la main, une fois, dans un fichier que le
    montage relit : c'est la seule façon de voir d'un coup d'œil ce qui reste à dessiner.
    """
    fichier = dossier / f"{cle}.json"
    if not fichier.is_file():
        raise MontageImpossible(f"table des dessins absente : {fichier}")
    return json.loads(fichier.read_text(encoding="utf-8"))


def _etapes_declarees(cle: str, dossier: pathlib.Path) -> dict[str, list[dict]]:
    """Le decoupage des figures, lu dans `<dossier>/<cle>.etapes.json`, ou rien s'il est absent.

    Le montage ne connait pas la trousse de dessin, et c'est voulu : il monte ce qu'on lui pose,
    d'ou que viennent les images. Une figure dessinee a la main, deposee en trois fichiers avec la
    ligne que chacun illustre, s'anime exactement comme une figure ecrite en code.

    Le fichier est facultatif : sans lui, chaque figure garde son image entiere et reste fixe. Un
    explicatif deja monte ne cesse donc pas de se monter parce que ce module a appris a animer.
    """
    fichier = dossier / f"{cle}.etapes.json"
    if not fichier.is_file():
        return {}
    return json.loads(fichier.read_text(encoding="utf-8"))


def _console_en_utf8() -> None:
    """La console Windows est en cp1252, et le compte rendu du montage est en francais.

    Sans cela, la fleche d'un intervalle fait lever `UnicodeEncodeError` au moment d'afficher le
    recapitulatif, c'est a dire apres le calage et juste avant de lancer le rendu : tout le travail
    est fait, rien n'est produit, et la trace ne parle que d'encodage. `errors` reste a "replace"
    pour qu'une console vraiment incapable degrade l'affichage au lieu d'arreter un rendu.
    """
    for flux in (sys.stdout, sys.stderr):
        essai = getattr(flux, "reconfigure", None)
        if essai is not None:
            essai(encoding="utf-8", errors="replace")


def scripts_montables() -> list:
    """Les scripts de séance, puis les vidéos de présentation des filières : même forme, même chaîne."""
    import presentations
    return list(VOIX_OFF) + presentations.scripts_de_voix()


def main(argv=None) -> int:
    parse = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parse.add_argument("cle", help="la clé du script, par exemple I.2.voix ou VC.III.explicatif")
    parse.add_argument("--audio", required=True, type=pathlib.Path)
    parse.add_argument("--vers", required=True, type=pathlib.Path)
    parse.add_argument("--transcription", required=True, type=pathlib.Path,
                       help="le JSON de whisper.cpp pour cette prise")
    parse.add_argument("--dessins", required=True, type=pathlib.Path,
                       help="le dossier des dessins, servi comme dossier public du rendu")
    parse.add_argument("--parcours", required=True,
                       help="le titre exact du parcours, tel qu'il est dans son YAML : il "
                            "s'affiche en générique, en carton, en bandeau et en plaque de fin")
    parse.add_argument("--mention", default="")
    parse.add_argument("--concurrence", type=int, default=1)
    args = parse.parse_args(argv)
    _console_en_utf8()

    trouve = [(c, t, b) for c, _, t, b in scripts_montables() if c == args.cle]
    if not trouve:
        print(f"script inconnu : {args.cle}", file=sys.stderr)
        return 2
    _, titre, blocs = trouve[0]

    try:
        props = proprietes(
            titre=titre, parcours=args.parcours, mention=args.mention or args.cle,
            audio=args.audio.name, duree_audio=duree_de_la_bande(args.audio), blocs=blocs,
            bande=reperes.segments(json.loads(args.transcription.read_text(encoding="utf-8"))),
            dessins=_dessins_declares(args.cle, args.dessins),
            etapes=_etapes_declarees(args.cle, args.dessins),
            limite=limite_du_film(args.cle))
    except (MontageImpossible, reperes.CalageImpossible) as refus:
        print(f"montage refusé : {refus}", file=sys.stderr)
        return 1

    print(f"{args.cle} : {_mn_s(props['dureeAudio'] + habillage_s())} à l'écran, "
          f"{len(props['vues'])} vues")
    for vue in props["vues"]:
        print(f"  {vue['debut']:6.1f}s → {vue['fin']:6.1f}s  "
              f"{len(vue['etapes']):>2} traits  {vue['titre']}")

    args.vers.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(commande_de_rendu(args.vers, props, args.dessins, args.concurrence),
                   cwd=RACINE_HABILLAGE, check=True)
    print(f"\nécrit : {args.vers}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
