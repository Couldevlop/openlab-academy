"""La retouche d'image, avant la découpe : ramener le visage à une exposition juste.

Ce qui est **mesuré** sur les prises du 2 décembre 2026, et c'est tout ce dont cet outil part : luminance
moyenne entre 214 et 234 sur 255, et une médiane de visage entre 133 et 184 là où une peau foncée bien
exposée se tient vers 105. L'image entière est trop claire.

Ce n'est pas du contre-jour. Un contre-jour laisse le visage **sombre**, le temps que l'automatisme
expose pour la fenêtre derrière ; ici le visage est trop clair en même temps que le mur. Et ce n'est pas
une erreur de pose : l'exposition dérive à l'intérieur d'une même prise, de 133 à 179 en trente-cinq
secondes sur `suite111`, sans que personne ne bouge.

La cause exacte n'a pas été isolée — c'est un automatisme d'exposition qui monte trop et qui cherche. Ce
qui compte ici, c'est que la mesure le dit et qu'elle suffit à régler la correction.

Ce que cet outil rattrape, et ce qu'il ne rattrape pas :

* il **rattrape** le visage, tant qu'il n'est pas lui-même écrêté : il reste de la matière entre 130 et
  250, et une courbe la redéploie ;
* il ne **rattrape pas** ce qui est à 255. Ces pixels-là ne contiennent plus rien, et aucune courbe ne
  réinvente un front qui n'a pas été exposé. Sur le mur c'est sans importance — un blanc pur derrière
  l'orateur fait un fond de studio acceptable, et c'est lui que l'habillage encadre.

Le vrai réglage reste à la prise : baisser l'exposition ou la verrouiller dans l'application de caméra.
Cet outil sert aux prises déjà faites.

Sa place dans la chaîne est **avant** `decouper.py` : la découpe réencode déjà, et étaler la retouche
sur un fichier déjà coupé ajouterait une génération de perte pour rien.

Usage : python outils/video/retoucher.py <prise.mp4> --vers <retouchee.mp4> [--sans-rendu]
"""
import argparse
import math
import pathlib
import shutil
import statistics
import subprocess
import sys
import tempfile

# La médiane visée pour le visage, sur 1. Mesurée sur l'image de `suite111` à 5 s, la seule des quatre
# prises que l'automatisme n'avait pas encore emballée : 133/255. C'est donc un niveau atteint par cette
# caméra, dans cette pièce, et non une valeur de manuel.
CIBLE_VISAGE = 133 / 255

# La fenêtre où se trouve le visage, en parts du cadre. L'orateur est cadré tête et épaules, centré :
# cette boîte tombe sur les joues et le front, et évite le mur comme le col du vêtement.
CADRE_VISAGE = (0.44, 0.28, 0.60, 0.70)

# Les abscisses où la courbe est échantillonnée. ffmpeg interpole entre les points ; huit suffisent, et
# au-delà on décrit du bruit de mesure.
ABSCISSES = (0.0, 0.14, 0.35, 0.60, 0.82, 0.93, 0.97, 1.0)

IMAGES_MESUREES = 9


def boite_visage(largeur: int, hauteur: int) -> tuple[int, int, int, int]:
    gx, hy, dx, by = CADRE_VISAGE
    return int(largeur * gx), int(hauteur * hy), int(largeur * dx), int(hauteur * by)


def mediane(valeurs) -> float:
    """La médiane des luminances d'une zone, ramenée sur 1.

    Médiane et non moyenne : une mèche de cheveux ou un reflet de lunettes tire une moyenne, pas une
    médiane, et c'est le niveau de la peau qu'on veut régler.
    """
    valeurs = list(valeurs)
    if not valeurs:
        raise ValueError("aucune luminance mesurée : impossible de régler la courbe")
    return statistics.median(valeurs) / 255


def exposition(medianes) -> float:
    """Une seule exposition pour toute la prise, et donc une seule courbe.

    L'automatisme de la caméra dérive en cours de prise. On pourrait suivre image par image ; ce serait
    pire : la correction pomperait au rythme de l'automatisme, et un battement de luminosité se voit
    bien plus qu'une exposition un peu haute mais stable.
    """
    medianes = list(medianes)
    if not medianes:
        raise ValueError("aucune image mesurée")
    return statistics.median(medianes)


def appliquer(mediane_mesuree: float, x: float, cible: float = CIBLE_VISAGE) -> float:
    """La courbe elle-même, en un point.

    C'est un gamma — `x ** g`, avec `g` choisi pour que la médiane du visage tombe sur la cible — suivi
    d'un épaulement qui ramène les hautes lumières vers l'identité. Sans cet épaulement, le gamma
    assombrit aussi le mur, et un mur gris derrière l'orateur est plus laid qu'un mur brûlé.

    Un gamma, et non une courbe en S dessinée à la main : il laisse le noir noir et le blanc blanc par
    construction, il ne peut pas s'inverser, et il n'a qu'un paramètre, réglé sur une mesure.
    """
    if mediane_mesuree <= cible:
        return x
    if x <= 0.0 or x >= 1.0:
        return x
    y = x ** (math.log(cible) / math.log(mediane_mesuree))
    if x > mediane_mesuree:
        poids = ((x - mediane_mesuree) / (1.0 - mediane_mesuree)) ** 0.7
        y += (x - y) * poids
    return y


def points_de_courbe(mediane_mesuree: float, cible: float = CIBLE_VISAGE) -> list[tuple[float, float]]:
    if mediane_mesuree <= cible:
        return [(0.0, 0.0), (1.0, 1.0)]
    points: list[tuple[float, float]] = []
    for x in ABSCISSES:
        y = round(appliquer(mediane_mesuree, x, cible), 4)
        if points and (y <= points[-1][1] or round(x, 4) <= points[-1][0]):
            continue
        points.append((round(x, 4), y))
    if points[0] != (0.0, 0.0):
        points.insert(0, (0.0, 0.0))
    if points[-1] != (1.0, 1.0):
        points.append((1.0, 1.0))
    return points


def courbe(mediane_mesuree: float, cible: float = CIBLE_VISAGE) -> str:
    return " ".join(f"{e}/{s}" for e, s in points_de_courbe(mediane_mesuree, cible))


def filtre(mediane_mesuree: float, cible: float = CIBLE_VISAGE) -> str:
    """Débruitage, courbe, désaturation, accentuation — dans cet ordre, et il compte.

    Le débruitage passe **avant** la courbe : la courbe étire les niveaux bas du visage, et elle étire
    le bruit avec. Débruiter après, c'est lisser un bruit déjà amplifié, donc lisser la peau avec.

    La désaturation vient après la courbe, pour la raison inverse : un gamma appliqué aux trois canaux
    sépare leurs valeurs et sursature la peau, qui vire au rouge brique. `0.82` ramène le teint là où il
    était avant la correction — c'est une compensation, pas un parti pris d'étalonnage.
    """
    return (f"hqdn3d=6:4:10:10,curves=all='{courbe(mediane_mesuree, cible)}',"
            f"eq=saturation=0.82:contrast=1.03,unsharp=3:3:0.25")


def commande_de_rendu(source: pathlib.Path, vers: pathlib.Path, mediane_mesuree: float,
                      ffmpeg: str = "ffmpeg", cible: float = CIBLE_VISAGE) -> list[str]:
    """La commande de rendu, à part pour qu'un test la lise sans lancer ffmpeg.

    `yuv420p` : la caméra sort du `yuvj422p` en pleine échelle. Beaucoup de navigateurs refusent le
    4:2:2 en H.264 et n'affichent rien, sans message. Le son est copié tel quel — la retouche ne touche
    qu'à l'image, et `decouper.py` le normalisera ensuite ; le réencoder ici n'ajouterait qu'une
    génération de perte.
    """
    return [ffmpeg, "-hide_banner", "-y", "-i", str(source),
            "-vf", filtre(mediane_mesuree, cible),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-color_range", "tv",
            "-c:a", "copy", str(vers)]


def _ffmpeg() -> str:
    chemin = shutil.which("ffmpeg")
    if not chemin:
        raise SystemExit("ffmpeg introuvable dans le PATH")
    return chemin


def mesurer(source: pathlib.Path, images: int = IMAGES_MESUREES) -> float:
    """Extrait quelques images réparties dans la prise et rend l'exposition du visage."""
    from PIL import Image
    duree = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(source)],
        capture_output=True, text=True, check=True).stdout.strip())
    medianes = []
    with tempfile.TemporaryDirectory() as dossier:
        for i in range(images):
            t = duree * (i + 0.5) / images
            vue = pathlib.Path(dossier) / f"{i}.png"
            subprocess.run([_ffmpeg(), "-nostdin", "-v", "error", "-ss", f"{t:.3f}",
                            "-i", str(source), "-frames:v", "1", "-y", str(vue)], check=True)
            with Image.open(vue) as im:
                gris = im.convert("L")
                medianes.append(mediane(gris.crop(boite_visage(*gris.size)).getdata()))
    return exposition(medianes)


def main(argv=None) -> int:
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("source", type=pathlib.Path)
    a.add_argument("--vers", type=pathlib.Path, required=True)
    a.add_argument("--cible", type=float, default=CIBLE_VISAGE,
                   help="mediane visee pour le visage, sur 1 (defaut : %(default).3f)")
    a.add_argument("--sans-rendu", action="store_true", help="mesurer et afficher, sans rendre")
    o = a.parse_args(argv)
    if not o.source.exists():
        raise SystemExit(f"introuvable : {o.source}")
    m = mesurer(o.source)
    print(f"{o.source.name} : visage mesure a {m * 255:.0f}/255, vise {o.cible * 255:.0f}/255")
    print(f"  courbe : {courbe(m, o.cible)}")
    if m <= o.cible:
        print("  prise deja bien exposee : rien a corriger.")
    if o.sans_rendu:
        return 0
    o.vers.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(commande_de_rendu(o.source, o.vers, m, _ffmpeg(), o.cible), check=True)
    print(f"  ecrit : {o.vers}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
