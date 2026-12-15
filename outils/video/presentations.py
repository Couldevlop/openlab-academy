"""Les vidéos de présentation d'une filière : une générale, puis un explicatif par sous-parcours.

L'organisation est la même pour chaque filière, et dans cet ordre :

1. **la générale**, une seule vidéo en deux temps :
   * le **visage** : l'ouverture face caméra, déjà écrite dans `conducteurs.py` et référencée ici
     par sa clé, jamais recopiée (une prise peut déjà exister, et deux copies d'un texte divergent) ;
   * la **voix sur dessins** : la carte des parties, ce qui relie l'une à l'autre, le projet commun ;
2. **un explicatif par sous-parcours**, dans l'ordre de la carte de filière, chacun en voix sur
   dessins et toujours sur les trois mêmes questions : ce que vous allez voir, ce qu'il faut retenir,
   ce que vous saurez faire.

Les explicatifs ont la forme des scripts de `voix_off.py` : `monter_voix_off.py` les trouve donc,
et les monte dès que leurs dessins existent. La générale se monte en deux rendus (la prise visage
par `habiller.py`, la voix par `monter_voix_off.py`), joints bout à bout : la fiche de montage
écrite par ce script en donne l'ordre.

Les nombres dits ne sont pas écrits à la main. « {seances} séances » est remplacé par le compte lu
dans le YAML du sous-parcours, « {parties} » par le compte de la carte : un chiffre faux dit à
voix haute ne se corrige pas comme une page.

Chaque phrase vient du sous-parcours qu'elle présente, ramenée à un français simple : la cible de
ces vidéos est large, et une phrase qui se relit ne se réécoute pas.

Usage : python outils/video/presentations.py [dossier de sortie, docs/Ressources/scripts-video par défaut]
"""
from __future__ import annotations

import pathlib
import re
import sys
from dataclasses import dataclass

import voix_off

VERS = voix_off.VERS
# Les scripts se rangent dans le dépôt, à côté du plan de tournage : relus, versionnés, retrouvés.
SORTIE = pathlib.Path(__file__).resolve().parents[2] / "docs" / "Ressources" / "scripts-video"
DONNEES = (pathlib.Path(__file__).resolve().parents[2]
           / "apps" / "openlab_academy" / "openlab_academy" / "data")

# Le début d'un sous-parcours dit ce qu'il vise, ce qu'il demande, et ce qu'il laisse entre les
# mains de l'apprenant : de deux à trois minutes, et non une annonce.
SECTIONS = ("Les objectifs", "Ce qu'on attend de vous", "Ce que vous obtiendrez à la fin")


@dataclass(frozen=True)
class Explicatif:
    cle: str
    membre: str        # le nom du YAML du sous-parcours, sans extension
    numero: str        # « Partie III », tel qu'il s'affiche en tête du script
    sections: tuple    # ((question, lignes, image), ...), dans l'ordre de SECTIONS


@dataclass(frozen=True)
class Generale:
    cle: str
    visage: str        # la clé du conducteur face caméra qui ouvre la vidéo
    blocs: tuple       # ((repère, lignes, image), ...) dits en voix off après le visage


@dataclass(frozen=True)
class Filiere:
    cle: str
    generale: Generale
    explicatifs: tuple
    sections: tuple = SECTIONS  # les trois questions de chaque explicatif, dans l'ordre


COUVERTURE = "Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix."
LIVRABLES = "Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme."


# --- Vibecoding --------------------------------------------------------------------------------

ATTENTES = "Les prérequis cochés un à un, puis le rythme : une séance, un livrable, et le jalon au bout."


def _ouverture(objectifs, dessin, attentes, resultat) -> tuple:
    return ((SECTIONS[0], tuple(objectifs), f"{COUVERTURE} Puis : {dessin}"),
            (SECTIONS[1], tuple(attentes), ATTENTES),
            (SECTIONS[2], tuple(resultat), LIVRABLES))


VIBECODING = Filiere(
    cle="vibecoding",
    generale=Generale(
        cle="VC.generale",
        visage="VC.I.1.1-ouverture",
        blocs=(
            ("La carte", (
                "Voici le chemin en entier.",
                "Le parcours compte {parties} parties et {seances} séances de trois heures.",
                "Elles suivent un ordre simple : comprendre, cadrer, construire, vérifier, protéger, livrer.",
             ), "Carte de la filière : les dix parties en ligne, regroupées en six étapes colorées."),
            ("Comprendre et cadrer", (
                "Les parties I et II expliquent ce que calcule un modèle, et comment parler à un agent.",
                "Vous y installez Claude Code, et vous lui posez des limites écrites.",
                "La partie III décrit le produit avant le code : pour qui, quel problème, quels écrans.",
             ), "Carte : les parties I à III s'allument, les autres restent grisées."),
            ("Construire et vérifier", (
                "La partie IV construit l'application, de l'écran jusqu'à la base de données.",
                "La partie V outille l'agent, pour qu'il travaille chaque jour de la même façon.",
                "La partie VI ajoute des tests qui détectent les erreurs, et que l'agent ne peut pas désarmer.",
             ), "Carte : les parties IV à VI s'allument."),
            ("Protéger et livrer", (
                "Les parties VII et VIII cherchent ce qui peut mal tourner, et le referment.",
                "La partie IX met l'application en ligne, la surveille, et prépare le retour en arrière.",
                "La partie X vous fait défendre votre travail devant un examinateur.",
             ), "Carte : les parties VII à X s'allument ; la dernière porte une médaille."),
            ("Le fil rouge", (
                "Un même projet traverse les {parties} parties : un logiciel en ligne pour les pharmacies de quartier.",
                "Il montre le soir même l'écart de caisse, et les produits périmés avant la vente.",
                "Chaque partie en ajoute une pièce, et chaque partie se certifie seule.",
                "Au début de chaque partie, une vidéo dit ses objectifs, ses attentes et son résultat.",
                "On commence.",
             ), "L'application finie à l'écran, puis la carte entière, et le générique."),
        )),
    explicatifs=(
        Explicatif("VC.I.explicatif", "23-vibecoding-culture-ia", "Partie I", _ouverture(
            ("Partie I : la culture IA dont un développeur a besoin.",
             "Avant de confier une ligne de code à un agent, il faut savoir ce qu'il calcule.",
             "Premier objectif : distinguer quatre mots qu'on mélange souvent.",
             "IA, apprentissage automatique, apprentissage profond, IA générative.",
             "Deuxième objectif : comprendre les jetons, et ce que coûte une question.",
             "Vous verrez ce qui tient dans la fenêtre de contexte, et ce qui en tombe.",
             "Troisième objectif : savoir chercher dans des documents avant de répondre.",
             "Quatrième objectif : reconnaître une hallucination, et la vérifier.",
             "Enfin, ouvrir un agent : son modèle, ses outils, sa boucle et ses permissions."),
            "le modèle entouré de ses outils, de sa boucle et de ses limites.",
            ("Pour suivre cette partie, il faut savoir lire du code et ouvrir un terminal.",
             "Il faut aussi comprendre, dans les grandes lignes, comment marche une application web.",
             "Aucune mathématique n'est demandée, et aucun entraînement de modèle.",
             "La partie compte {seances} séances de trois heures, et aucune ligne de code.",
             "Chaque séance se termine par un livrable court, que vous rendez sur la plateforme.",
             "On vous demande surtout une habitude : vérifier avant de croire.",
             "Dès la première séance, vous écrirez une grille de vérification.",
             "Vous l'appliquerez à chaque réponse d'un modèle, même quand elle semble juste."),
            ("À la fin, vous saurez dire ce que calcule un modèle, ce qu'il ignore, et ce qu'il invente.",
             "Vous saurez estimer en jetons ce que coûtera votre idée, avant de l'écrire.",
             "Vous saurez expliquer ce qu'est un agent, et pourquoi son autonomie se borne.",
             "Vous obtiendrez votre dossier de culture IA, avec cinq pièces et votre grille.",
             "C'est la première pièce du projet fil rouge, et elle se rend seule.",
             "Cette partie se certifie seule : son attestation est à vous, même si vous vous arrêtez là.",
             "Et votre grille vous servira dans toutes les parties suivantes.")),
         ),

        Explicatif("VC.II.explicatif", "24-vibecoding-prompting-et-claude-code", "Partie II", _ouverture(
            ("Partie II : le prompting, le contexte, et la prise en main de Claude Code.",
             "Un prompt vague produit du code vague.",
             "Premier objectif : écrire une demande complète, qu'un agent peut exécuter et vous vérifier.",
             "Contexte, objectif, contraintes, format, et critères de réussite.",
             "Deuxième objectif : séparer les étapes du travail.",
             "Comprendre, clarifier, planifier, faire valider le plan, puis seulement écrire et relire.",
             "Troisième objectif : tenir le contexte comme un budget, ce qu'on donne, résume ou jette.",
             "Enfin, installer Claude Code, et l'enfermer dans un périmètre que vous avez choisi."),
            "les cinq étapes en escalier, puis trois filets troués et Git tendu dessous.",
            ("Il faut avoir suivi la partie I, ou savoir ce qu'est un jeton et un agent.",
             "Il vous faut un terminal, et un accès à Claude Code.",
             "Git devient indispensable à la sixième séance : installez-le avant.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous de la rigueur : chaque demande à l'agent s'écrit, se garde et se relit.",
             "Vous tiendrez un journal de vos sessions, avec ce qui a marché et ce qui a dérivé.",
             "Et vous testerez chaque protection, au lieu de la croire sur parole."),
            ("À la fin, vous saurez écrire une demande qu'un agent exécute sans deviner.",
             "Vous saurez écrire le fichier d'instructions de votre projet, court et vérifiable.",
             "Vous saurez régler les permissions de l'agent, et dire ce qu'elles ne couvrent pas.",
             "Vous saurez revenir en arrière avec Git, en quelques minutes, chronomètre en main.",
             "Vous obtiendrez la fiche de cadrage de votre agent, avec la carte de ses trous.",
             "Elle devient la deuxième pièce du projet fil rouge.",
             "Et cette partie, elle aussi, se certifie seule.")),
         ),

        Explicatif("VC.III.explicatif", "25-vibecoding-cadrage-et-mvp", "Partie III", _ouverture(
            ("Partie III : de l'idée au MVP, le cadrage du produit et l'interface.",
             "Un agent construit ce qu'on lui décrit, y compris le flou.",
             "Cette partie décrit donc le produit avant d'écrire la moindre ligne de code.",
             "Premier objectif : écrire un brief qui dit pour qui, quel problème, et quelle valeur.",
             "Deuxième objectif : définir un produit minimal, et écrire ce qu'il ne fera pas.",
             "Troisième objectif : écrire des récits utilisateurs et des critères qui peuvent échouer.",
             "Enfin, décrire chaque écran dans ses cinq états, et le rendre accessible."),
            "le même écran en cinq vignettes, une par état ; seule celle du succès est remplie au départ.",
            ("Il faut avoir suivi les parties I et II, ou savoir piloter un agent dans un dépôt cadré.",
             "Aucun talent de dessinateur n'est demandé : on parle d'écrans et d'états, pas de couleurs.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous des choix assumés.",
             "Dire non à une fonction, et écrire pourquoi, fait partie du travail.",
             "Chaque critère que vous écrivez doit pouvoir échouer, sinon il ne vérifie rien.",
             "Et chaque écran doit montrer ce qui se passe quand il n'y a rien, ou quand ça casse."),
            ("À la fin, vous saurez écrire un brief que des faits peuvent contredire.",
             "Vous saurez couper un périmètre, et défendre ce qui en est exclu.",
             "Vous saurez écrire des critères d'acceptation qu'un test pourra vérifier.",
             "Vous obtiendrez un dossier de produit complet, que l'agent peut suivre.",
             "Et un prototype qui montre ses cinq états : chargement, vide, erreur, succès, droits manquants.",
             "C'est la troisième pièce du projet fil rouge.",
             "Elle se certifie seule, et c'est elle qui guidera tout le code à venir.")),
         ),

        Explicatif("VC.IV.explicatif", "26-vibecoding-construire-l-application", "Partie IV", _ouverture(
            ("Partie IV : construire l'application, du formulaire à la base de données.",
             "C'est la partie où l'agent écrit le plus, et où il faut le plus relire.",
             "Premier objectif : lancer un projet propre, avec sa configuration hors du code.",
             "Deuxième objectif : ranger le code par domaine, sans architecture plus grande que le besoin.",
             "Troisième objectif : poser les règles dans la base de données, avec ses contraintes.",
             "Quatrième objectif : écrire une API qui valide côté serveur, et renvoie des erreurs claires.",
             "Enfin, construire les écrans, et choisir les serveurs MCP qui valent la peine."),
            "la tranche verticale, de l'écran à la base, avec le contrôle posé côté serveur.",
            ("Il faut avoir suivi les trois premières parties, et tenir votre dossier de produit.",
             "La pile technique du projet est fixée avant la première séance.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous que vous compreniez chaque fichier que l'agent écrit.",
             "Un code que vous ne savez pas expliquer n'est pas encore à vous.",
             "Vous refuserez les architectures trop grandes que l'agent propose souvent.",
             "Et chaque règle métier devra être tenue par le serveur, pas par l'écran."),
            ("À la fin, vous saurez lancer un projet en quelques commandes, et le configurer proprement.",
             "Vous saurez écrire un modèle de données qui refuse les valeurs impossibles.",
             "Vous saurez valider les données côté serveur, et documenter le contrat de votre API.",
             "Vous obtiendrez une première tranche qui marche, de l'écran jusqu'à la base.",
             "Elle réalise votre liste de priorités, et pas une fonction de plus.",
             "C'est la quatrième pièce du projet fil rouge : l'application existe enfin.",
             "Et cette partie se certifie seule, comme les autres.")),
         ),

        Explicatif("VC.V.explicatif", "27-vibecoding-outiller-l-agent", "Partie V", _ouverture(
            ("Partie V : outiller l'agent avec les skills, les subagents, les hooks et les plugins.",
             "Savoir écrire un prompt ne suffit pas : vous dépendriez de votre seule attention.",
             "Premier objectif : écrire une mémoire de projet courte, précise et vérifiable.",
             "Deuxième objectif : écrire un skill, qui apprend un savoir-faire à l'agent.",
             "Troisième objectif : déléguer une relecture à un sous-agent, sans polluer votre session.",
             "Quatrième objectif : poser un hook, une garde qui s'exécute à chaque fois.",
             "Enfin, réunir le tout dans un plugin qu'une équipe installe."),
            "trois marches, orienter, interdire, garantir ; puis une bibliothèque barrée en rouge.",
            ("Il faut avoir suivi les quatre premières parties, et avoir un projet qui tourne.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous un choix justifié pour chaque mécanisme.",
             "Une règle oriente, une permission interdit, un hook garantit : il faut savoir lequel servir.",
             "Vous prouverez qu'une règle est chargée, puis qu'elle est suivie.",
             "Et vous relirez ce que l'agent propose : il lui arrive d'inventer une bibliothèque.",
             "Rien ici ne se copie sans être compris."),
            ("À la fin, vous saurez écrire un skill, un sous-agent de relecture et un hook de garde.",
             "Vous saurez rendre le travail de l'agent prévisible, d'une session à l'autre.",
             "Vous saurez repérer un diff inattendu, ou une dépendance qui n'existe pas.",
             "Vous obtiendrez un kit d'équipe versionné, installé par quelqu'un d'autre que vous.",
             "Ce kit sera éprouvé trou par trou, et ses limites seront écrites.",
             "C'est la cinquième pièce du projet fil rouge.",
             "Et cette partie se certifie seule.")),
         ),

        Explicatif("VC.VI.explicatif", "28-vibecoding-qualite-et-tests", "Partie VI", _ouverture(
            ("Partie VI : l'architecture, la qualité, et des tests qui prouvent quelque chose.",
             "Votre application marche, mais personne ne sait ce qui casserait si on y touchait.",
             "Premier objectif : séparer le domaine, l'application et l'infrastructure, quand cela paie.",
             "Deuxième objectif : écrire les règles métier qui doivent toujours rester vraies.",
             "Troisième objectif : rembourser la dette technique sans changer le comportement.",
             "Quatrième objectif : écrire les tests qui détectent une régression.",
             "Enfin, déjouer le piège de l'agent, qui affaiblit un test au lieu de corriger le code."),
            "un test vert dont l'assertion se vide sous nos yeux, puis le cadenas qui l'en empêche.",
            ("Il faut avoir suivi les cinq premières parties, et avoir une application qui tourne en local.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous un test écrit avant le correctif, chaque fois que c'est possible.",
             "Un bon test est un test qui échoue quand le code casse : vous le vérifierez.",
             "Vous ne confondrez jamais remanier et changer le comportement.",
             "Et vous traiterez le pourcentage de couverture pour ce qu'il mesure, pas plus.",
             "Une suite verte ne prouve rien si personne ne l'a vue échouer."),
            ("À la fin, vous saurez écrire les quelques tests qui protègent vraiment vos règles.",
             "Vous saurez reconnaître un test que l'agent a désarmé.",
             "Vous saurez remanier un module sans changer ce qu'il fait.",
             "Vous obtiendrez une suite qui détecte les erreurs, avec la preuve qu'elle détecte.",
             "Et le verrou qui empêche l'agent de la désarmer.",
             "C'est la sixième pièce du projet fil rouge.",
             "Et cette partie se certifie seule.")),
         ),

        Explicatif("VC.VII.explicatif", "29-vibecoding-securite-du-code", "Partie VII", _ouverture(
            ("Partie VII : la sécurité du code, des données, et de l'agent lui-même.",
             "Jusqu'ici, la question était : est-ce que ça marche ?",
             "Ici, la question devient : qu'est-ce qui peut mal tourner ?",
             "Premier objectif : lister les menaces de votre projet, sur une page.",
             "Deuxième objectif : fermer les failles que l'agent écrit le plus souvent.",
             "Troisième objectif : protéger les secrets et les dépendances.",
             "Quatrième objectif : comprendre les consignes cachées dans ce que l'agent lit.",
             "Enfin, auditer un skill, un plugin ou un serveur MCP avant de l'installer."),
            "le triangle des trois capacités, dont un côté se casse.",
            ("Il faut avoir suivi les six premières parties.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "Les ateliers se font sur du code de laboratoire, marqué et sans danger.",
             "On attend de vous une discipline stricte : on n'attaque que ce qu'on a le droit d'attaquer.",
             "Quand un secret fuit, vous le révoquerez d'abord, et vous nettoierez ensuite.",
             "Vous traiterez toute extension comme du code étranger qui tourne avec vos droits.",
             "Et chaque faille fermée devra l'être devant témoin, preuve à l'appui."),
            ("À la fin, vous saurez écrire une fiche de menaces pour votre projet.",
             "Vous saurez fermer les failles les plus courantes du classement OWASP.",
             "Vous saurez retirer à l'agent l'une des trois capacités qui rendent une attaque possible.",
             "Vous saurez dire si une extension peut être installée, et pourquoi.",
             "Vous obtiendrez le dossier de sécurité du projet, avec trois failles refermées devant témoin.",
             "C'est la septième pièce du projet fil rouge.",
             "Et cette partie se certifie seule.")),
         ),

        Explicatif("VC.VIII.explicatif", "30-vibecoding-securite-en-fonctionnement", "Partie VIII", _ouverture(
            ("Partie VIII : la sécurité de l'application qui tourne, et la chaîne de contrôles.",
             "Un scan rend des alertes, pas des vérités.",
             "Premier objectif : connaître les quatre familles d'outils d'analyse, et leurs angles morts.",
             "Deuxième objectif : tester les droits d'une API, utilisateur par utilisateur.",
             "Troisième objectif : qualifier une alerte, selon son exposition et son impact réel.",
             "Quatrième objectif : placer chaque contrôle au bon endroit de la chaîne.",
             "Enfin, faire travailler l'agent dans l'intégration continue, avec une personne qui fusionne."),
            "quatre portes en ligne, chacune avec son contrôle, et une main humaine à la dernière.",
            ("Il faut avoir suivi la partie VII.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "Les analyses se font uniquement sur l'application de laboratoire autorisée.",
             "Scanner un système qui n'est pas à vous reste interdit, ici comme ailleurs.",
             "On attend de vous un tri argumenté : une alerte grave n'est pas forcément urgente.",
             "Vous prouverez chaque correction par un test, pas par une affirmation.",
             "Et vous garderez la décision finale entre des mains humaines."),
            ("À la fin, vous saurez lancer les outils d'analyse, et lire ce qu'ils ne voient pas.",
             "Vous saurez transformer un tableau de droits en tests automatiques.",
             "Vous saurez trier des dizaines d'alertes, puis défendre ce tri.",
             "Vous obtiendrez une chaîne de contrôles qui tourne à chaque fusion.",
             "Et un tri d'alertes que vous pouvez justifier ligne par ligne.",
             "C'est la huitième pièce du projet fil rouge.",
             "Et cette partie se certifie seule.")),
         ),

        Explicatif("VC.IX.explicatif", "31-vibecoding-deploiement-et-exploitation", "Partie IX", _ouverture(
            ("Partie IX : le déploiement, l'exploitation et l'observation.",
             "Une application qui tourne sur votre poste ne prouve rien.",
             "Premier objectif : construire des environnements reproductibles, configurés hors du code.",
             "Deuxième objectif : écrire une image de conteneur propre, sans droits d'administrateur.",
             "Troisième objectif : prévoir les migrations, les sauvegardes et le retour en arrière.",
             "Quatrième objectif : observer l'application, par ses journaux, ses sondes et ses alertes.",
             "Enfin, vérifier après chaque livraison que la nouvelle version répond."),
            "une flèche de retour sur le code, et la même flèche barrée sur la base de données.",
            ("Il faut avoir suivi les huit premières parties, et avoir une application testée.",
             "La partie compte {seances} séances de trois heures, avec un livrable à chacune.",
             "On attend de vous une règle ferme : l'agent ne déclenche jamais la mise en production seul.",
             "C'est une personne qui décide, et c'est vous.",
             "Vous écrirez votre plan de retour en arrière à froid, avant d'en avoir besoin.",
             "Et vous l'essaierez pour de vrai, chronomètre en main.",
             "Le code revient en arrière facilement ; la donnée, non : vous la protégerez d'abord."),
            ("À la fin, vous saurez mettre une application en ligne, et savoir où elle en est.",
             "Vous saurez restaurer une sauvegarde, en sachant combien de temps cela prend.",
             "Vous saurez écrire des sondes et des alertes qui disent quelque chose d'utile.",
             "Vous obtiendrez votre application en service, accessible en démonstration.",
             "Avec un retour en arrière essayé, et des sondes qui répondent.",
             "C'est la neuvième pièce du projet fil rouge.",
             "Et cette partie se certifie seule.")),
         ),

        Explicatif("VC.X.explicatif", "32-vibecoding-soutenance", "Partie X", _ouverture(
            ("Partie X : la finalisation, les preuves, et la soutenance.",
             "Réussir, ce n'est pas seulement livrer une application qui marche.",
             "C'est expliquer ce qu'on a livré, et le prouver.",
             "Premier objectif : relire votre dépôt comme un inconnu, et corriger ce que l'agent a laissé.",
             "Deuxième objectif : rejouer les tests, les scans et la construction, et dater les résultats.",
             "Troisième objectif : écrire les anomalies restantes et les limites connues.",
             "Enfin, préparer la démonstration et la défense de votre projet."),
            "le dépôt ouvert d'un côté, trois questions de l'examinateur de l'autre.",
            ("Il faut avoir suivi les neuf premières parties, et avoir le projet déployé en démonstration.",
             "La partie compte {seances} séances de trois heures, puis la soutenance.",
             "On attend de vous que vous expliquiez chaque partie du code que vous livrez.",
             "Vous justifierez chaque droit accordé à l'agent.",
             "Vous direz ce que les scans ont rendu, et ce que vous en avez fait.",
             "« La suite passait » ne suffit pas : un résultat se date et se rejoue.",
             "Ce qui est noté, c'est la preuve, pas la diapositive."),
            ("À la fin, vous saurez défendre un projet le dépôt ouvert, preuves à l'appui.",
             "Vous saurez écrire ce qui reste à faire, sans le cacher.",
             "Vous saurez répondre aux questions d'un examinateur sur le code, l'agent et la sécurité.",
             "Vous obtiendrez votre projet fil rouge complet : une application testée, sécurisée et déployée.",
             "Avec le dossier de preuves qui la soutient.",
             "Cette partie se certifie seule, et elle ferme le parcours.",
             "Vous repartez avec un projet que vous savez expliquer, de la première ligne à la dernière.")),
         ),
    ))


# --- Agents IA ---------------------------------------------------------------------------------

AGENTS_IA = Filiere(
    cle="agents-ia",
    generale=Generale(
        cle="IA.generale",
        visage="I.1.1-ouverture",
        blocs=(
            ("La carte", (
                "Voici le chemin en entier.",
                "Le parcours compte {parties} parties et {seances} séances de trois heures.",
                "Elles suivent un ordre simple : comprendre, construire, outiller, exploiter.",
             ), "Carte de la filière : les quatre parties en ligne, le projet final au bout."),
            ("Le projet", (
                "Le fil rouge est un agent de recouvrement.",
                "Il repère les factures impayées, écarte les litiges, et rédige des relances.",
                "Il demande toujours l'accord d'une personne avant d'agir.",
                "Une consigne malveillante est cachée dans ses données, et doit rester une donnée.",
                "Toutes ses données sont fictives, et rien n'est jamais envoyé.",
             ), "Dessin : une pile de factures triée par l'agent, puis une main qui valide."),
            ("Les quatre étapes", (
                "La partie I ouvre le modèle de langage, et apprend à mesurer un prompt.",
                "La partie II écrit l'agent à la main : la boucle, les outils, l'état et la reprise.",
                "La partie III lui donne une mémoire, et une recherche qui cite ses sources.",
                "Elle compare aussi les frameworks, et publie les outils en MCP.",
                "La partie IV le sécurise, le déploie, et le tient en production.",
                "Elle le branche enfin sur un vrai système d'information, en lecture seule d'abord.",
             ), "Carte : les quatre parties s'allument l'une après l'autre."),
            ("Comment avancer", (
                "Chaque partie se suit et se certifie seule.",
                "Chaque partie se ferme sur un jalon, une pièce du projet final.",
                "Tout le code s'écrit dans le cours, fichier après fichier, avec ses tests.",
                "Au début de chaque partie, une vidéo dit ses objectifs, ses attentes et son résultat.",
                "On commence.",
             ), "L'agent qui tourne à l'écran, puis la carte entière, et le générique."),
        )),
    explicatifs=(
        Explicatif("IA.I.explicatif", "19-agents-ia-comprendre", "Partie I", _ouverture(
            ("Partie I : comprendre et piloter un modèle de langage.",
             "Avant d'écrire le moindre agent, il faut savoir ce que le modèle calcule.",
             "Premier objectif : situer les agents dans leur histoire, depuis 1966.",
             "Vous saurez dire ce qui est nouveau, et ce qui ne l'est pas.",
             "Deuxième objectif : ouvrir le modèle, ses jetons, ses plongements et son attention.",
             "Vous saurez dire ce qu'il calcule, ce qu'il ignore, et ce qu'il invente.",
             "Troisième objectif : lire une facture de jetons, et poser un plafond de dépense.",
             "Quatrième objectif : écrire un prompt qui se mesure, au lieu de se deviner."),
            "la boîte du modèle qui s'ouvre, puis un prompt rangé dans un dossier versionné.",
            ("Pour suivre cette partie, il faut savoir lire et modifier un programme Python simple.",
             "Il faut aussi être à l'aise avec un terminal, et installer des dépendances.",
             "Aucun compte chez un fournisseur de modèle n'est demandé ici.",
             "Les mesures se font sur un modèle simulé, et sur des relevés publiés.",
             "La partie compte {seances} séances de trois heures, puis un jalon.",
             "Chaque séance ajoute une étape au même dépôt, et se ferme sur un livrable.",
             "On vous demande surtout de tenir votre fichier de décisions dès la première séance.",
             "Chaque choix y est écrit, avec la mesure qui le justifie."),
            ("À la fin, vous saurez comparer deux modèles sur vingt cas, et choisir.",
             "Vous saurez écrire le prompt d'un agent, et la description de ses outils.",
             "Vous saurez prouver qu'une version du prompt fait mieux que la précédente.",
             "Vous obtiendrez un registre de prompts versionnés, avec son jeu d'essai et ses mesures.",
             "Et une note de coût, avec un plafond par exécution et par jour.",
             "C'est la première des quatre pièces que la revue technique relira.",
             "Cette partie se certifie seule : son attestation est à vous, même si vous vous arrêtez là.")),
         ),

        Explicatif("IA.II.explicatif", "20-agents-ia-construire", "Partie II", _ouverture(
            ("Partie II : construire un agent, sans aucun framework.",
             "C'est le cœur du parcours : la mécanique, avant les outils tout faits.",
             "Premier objectif : nommer les six briques d'un agent, et trouver celle qui manque.",
             "Deuxième objectif : déclarer des outils, et valider chaque argument avant de l'exécuter.",
             "Troisième objectif : écrire la boucle à la main, avec un budget d'étapes et un arrêt.",
             "Quatrième objectif : brancher un vrai modèle, distant ou local, et tenir son coût.",
             "Enfin, donner à l'agent un état durable, et une reprise qui ne crée pas de doublon."),
            "la boucle en quatre temps, avec son compteur de tours et la main qui valide.",
            ("Pour suivre cette partie, il faut la partie I, ou savoir déjà ce qu'est un jeton.",
             "Il faut aussi lire du Python simple, et ouvrir un terminal.",
             "Le dépôt de départ vous est fourni à l'état où la partie I le laisse.",
             "Personne n'est bloqué par la partie précédente.",
             "Jusqu'à la séance six, la boucle est déterministe : aucun compte n'est nécessaire.",
             "À partir de la séance sept, prévoyez une clé d'API, ou un modèle local.",
             "La partie compte {seances} séances de trois heures, puis un jalon.",
             "On vous demande de lancer les tests à chaque étape, et de les garder verts."),
            ("À la fin, vous saurez écrire une boucle d'agent en Python, et dire pourquoi elle s'arrête.",
             "Vous saurez refuser une action tant qu'une personne ne l'a pas validée.",
             "Vous saurez interrompre l'agent, puis le reprendre sans refaire deux fois la même action.",
             "Vous obtiendrez un agent complet, installable sur une machine vierge.",
             "Avec sa suite de tests, le journal d'une exécution, et son fichier d'état.",
             "C'est la deuxième pièce du projet final.",
             "Et la partie se certifie seule, comme les trois autres.")),
         ),

        Explicatif("IA.III.explicatif", "21-agents-ia-outiller", "Partie III", _ouverture(
            ("Partie III : la mémoire, les documents, les frameworks et l'interopérabilité.",
             "Premier objectif : donner à l'agent une mémoire longue.",
             "Et une recherche dans les documents qui cite toujours ses sources.",
             "Deuxième objectif : refaire le même agent avec LangChain, puis LangGraph.",
             "Vous verrez ce que le cadre apporte, et ce qu'il cache.",
             "Troisième objectif : comparer CrewAI, PydanticAI et GenAI sur des mesures, pas sur des slogans.",
             "Quatrième objectif : publier vos outils en MCP, pour qu'un autre programme les utilise.",
             "Enfin, découper le travail entre plusieurs agents, et mesurer ce que cela coûte."),
            "une réponse reliée par un fil à son document source, puis cinq écritures du même agent côte à côte.",
            ("Pour suivre cette partie, il faut la partie II.",
             "Ou un agent qui a déjà sa boucle, son état et sa reprise.",
             "Le dépôt de départ vous est fourni à l'état où la partie II le laisse.",
             "Cette fois, une clé d'API ou un modèle local est nécessaire dès la première séance.",
             "Le modèle simulé reste utilisable pour tous les tests.",
             "La partie compte {seances} séances de trois heures, puis un jalon.",
             "On vous demande de mesurer avant de choisir.",
             "Chaque framework passe les mêmes douze critères, et vous notez les résultats."),
            ("À la fin, vous saurez construire une recherche documentaire qui cite ses sources.",
             "Vous saurez écrire le même agent avec plusieurs frameworks, et défendre votre choix.",
             "Vous saurez publier des outils en MCP, sans exposer ceux qui écrivent.",
             "Vous obtiendrez la recherche citée, avec son jeu de questions et ses mesures.",
             "Et une note de deux pages qui choisit un framework, chiffres à l'appui.",
             "C'est la troisième pièce du projet final.",
             "La partie se certifie seule.")),
         ),

        Explicatif("IA.IV.explicatif", "22-agents-ia-exploiter", "Partie IV", _ouverture(
            ("Partie IV : sécuriser, déployer et exploiter un agent.",
             "C'est la dernière partie, et elle porte le projet final.",
             "Premier objectif : nommer les risques propres aux agents, et poser leurs garde-fous.",
             "Une consigne malveillante peut se cacher dans un document que l'agent lit.",
             "Deuxième objectif : évaluer l'agent en continu, et tracer chacune de ses décisions.",
             "Troisième objectif : l'empaqueter, et le déployer par un pipeline, sans geste à la main.",
             "Quatrième objectif : l'exploiter, avec ses mesures, ses alertes et son plafond de dépense.",
             "Enfin, le brancher sur Odoo, Dolibarr ou ERPNext, en lecture seule d'abord."),
            "un document qui cache une consigne, arrêté par la liste des outils permis.",
            ("Pour suivre cette partie, il faut la partie III, ou un agent avec sa mémoire et sa recherche.",
             "Il faut aussi savoir lancer une image de conteneur.",
             "Le dépôt de départ vous est fourni à l'état où la partie III le laisse.",
             "Une clé d'API ou un modèle local est nécessaire.",
             "La partie compte {seances} séances de trois heures, puis le projet final.",
             "On vous demande de rendre un dépôt que quelqu'un d'autre installe en suivant une page.",
             "Et de présenter votre agent en revue technique, preuves à l'appui."),
            ("À la fin, vous saurez tenir un agent en production, et conduire un incident.",
             "Vous saurez expliquer une décision de l'agent un mois plus tard, grâce à ses traces.",
             "Vous obtiendrez le projet final : un dépôt exécutable et documenté.",
             "Avec ses diagrammes, ses tests, ses traces et ses mesures.",
             "La revue technique relit aussi les trois pièces des parties précédentes.",
             "Cette partie se certifie seule, et elle ferme le parcours.")),
         ),
    ))

FILIERES = {f.cle: f for f in (VIBECODING, AGENTS_IA)}


# --- Ce qui se lit dans les YAML ---------------------------------------------------------------

_UNITES = ("zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze "
           "quinze seize dix-sept dix-huit dix-neuf").split()
_DIZAINES = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante"}


def en_lettres(n: int) -> str:
    """Un nombre de 0 à 69, écrit comme il se dit. Au-delà, aucun compte de cette trousse n'arrive."""
    if n < 20:
        return _UNITES[n]
    if n >= 70:
        raise ValueError(f"{n} : hors de ce que ces vidéos comptent")
    dizaine, unite = divmod(n, 10)
    if unite == 0:
        return _DIZAINES[dizaine]
    if unite == 1:
        return f"{_DIZAINES[dizaine]} et un"
    return f"{_DIZAINES[dizaine]}-{_UNITES[unite]}"


def _lignes(chemin: pathlib.Path) -> list[str]:
    # Lecture ligne à ligne, sans analyseur YAML : cette trousse ne partage pas les dépendances de
    # l'application. Certains fichiers ont des fins de ligne Windows : on les retire avant de lire.
    return [l.rstrip("\r") for l in chemin.read_text(encoding="utf-8").splitlines()]


def _yaml_du_parcours(membre: str) -> pathlib.Path:
    return DONNEES / "parcours" / f"{membre}.yaml"


def nombre_de_seances(membre: str) -> int:
    return sum(1 for l in _lignes(_yaml_du_parcours(membre)) if re.match(r'^      - num: "\d+"$', l))


def titre_du_parcours(membre: str) -> str:
    for l in _lignes(_yaml_du_parcours(membre)):
        if l.startswith("title:"):
            return l[len("title:"):].strip().strip('"')
    raise ValueError(f"{membre} : pas de titre")


def titre_de_la_filiere(cle: str) -> str:
    for l in _lignes(DONNEES / "filieres" / f"{cle}.yaml"):
        if l.startswith("titre:"):
            return l[len("titre:"):].strip().strip('"')
    raise ValueError(f"{cle} : pas de titre")


# --- Ce qui se dit -----------------------------------------------------------------------------

def _m_ss(secondes: float) -> str:
    return f"{int(secondes // 60)}:{int(secondes % 60):02d}"


def _avec_reperes(blocs, valeurs: dict) -> list:
    """Remplit les nombres, puis pose les repères au débit mesuré de la voix off."""
    rendus, t = [], 0.0
    for titre, lignes, image in blocs:
        dites = [l.format(**valeurs) for l in lignes]
        duree = sum(len(l.split()) for l in dites) / voix_off.MOTS_PAR_SECONDE
        rendus.append((f"{_m_ss(t)} – {_m_ss(t + duree)} · {titre}", dites, image))
        t += duree
    return rendus


def blocs_de(e: Explicatif) -> list:
    return _avec_reperes(e.sections, {"seances": en_lettres(nombre_de_seances(e.membre))})


def blocs_de_la_generale(f: Filiere) -> list:
    seances = sum(nombre_de_seances(e.membre) for e in f.explicatifs)
    return _avec_reperes(f.generale.blocs, {"parties": en_lettres(len(f.explicatifs)),
                                            "seances": en_lettres(seances)})


def scripts_de_voix() -> list:
    """Tout ce qui se dit en voix off ici, dans la forme de `voix_off.VOIX_OFF`."""
    scripts = []
    for f in FILIERES.values():
        scripts.append((f.generale.cle, "Présentation", titre_de_la_filiere(f.cle),
                        blocs_de_la_generale(f)))
        scripts += [(e.cle, e.numero, titre_du_parcours(e.membre), blocs_de(e))
                    for e in f.explicatifs]
    return scripts


def ordre_de_montage(f: Filiere) -> list[tuple[str, str]]:
    return ([("visage", f.generale.visage), ("voix", f.generale.cle)]
            + [("voix", e.cle) for e in f.explicatifs])


def _fiche_de_montage(dossier: pathlib.Path, f: Filiere) -> pathlib.Path:
    titres = {cle: titre for cle, _, titre, _ in scripts_de_voix()}
    films = {cle: voix_off.duree_film(blocs) for cle, _, _, blocs in scripts_de_voix()}
    lignes = [f"# Montage des vidéos de présentation, {titre_de_la_filiere(f.cle)}", "",
              "## 1. La générale, une seule vidéo", "",
              f"1. Prise face caméra : conducteur `{f.generale.visage}` (prompteur rendu par "
              "`conducteurs.py`), habillée par `habiller.py` ;",
              f"2. puis la voix sur dessins : `{f.generale.cle}` "
              f"({voix_off._mn_s(films[f.generale.cle])} habillée), montée par `monter_voix_off.py` ;",
              "3. les deux rendus joints bout à bout, la plaque de fin de la prise retirée.", "",
              "## 2. Les explicatifs, un par sous-parcours, dans l'ordre de la carte", ""]
    for rang, e in enumerate(f.explicatifs, 1):
        lignes.append(f"{rang}. `{e.cle}` · {titres[e.cle]} · {voix_off._mn_s(films[e.cle])} "
                      f"· à poser en vidéo d'introduction de `{e.membre}`")
    vers = dossier / f"{f.cle}.montage.md"
    vers.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return vers


def _script_lisible(dossier: pathlib.Path, f: Filiere) -> pathlib.Path:
    """Tous les textes d'une filière, dans l'ordre de montage : le visage, la description, les
    explicatifs. Le .docx n'est pas versionné ; ce Markdown l'est, et c'est lui qu'on relit."""
    import conducteurs
    titres = {cle: (numero, titre) for cle, numero, titre, _ in scripts_de_voix()}
    lignes = [f"# Scripts des vidéos de présentation, {titre_de_la_filiere(f.cle)}", "",
              "Rendu par `python outils/video/presentations.py` : ne pas corriger ici, corriger la source.",
              "", "## 1. Vidéo d'ouverture", "",
              f"### Face caméra · `{f.generale.visage}`", ""]
    blocs_visage = next(b for c, _, _, b in conducteurs.CONDUCTEURS if c == f.generale.visage)
    for repere, dites in blocs_visage:
        lignes += [f"**{repere}**", ""] + [f"> {l}  " for l in dites] + [""]

    def _voix(cle, blocs):
        numero, titre = titres[cle]
        out = [f"*{numero} · {titre} · {voix_off._mn_s(voix_off.duree_film(blocs))} à l'écran*", ""]
        for repere, dites, image in blocs:
            out += [f"**{repere}**", "", f"*Image : {image}*", ""] + [f"> {l}  " for l in dites] + [""]
        return out

    lignes += [f"### Puis la description de la formation · `{f.generale.cle}`", ""]
    lignes += _voix(f.generale.cle, blocs_de_la_generale(f))
    lignes += ["## 2. Début de chaque sous-parcours", ""]
    for e in f.explicatifs:
        lignes += [f"### `{e.cle}`", ""] + _voix(e.cle, blocs_de(e))
    vers = dossier / f"{f.cle}.scripts.md"
    vers.write_text("\n".join(lignes).rstrip() + "\n", encoding="utf-8", newline="\n")
    return vers


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0].startswith("-"):
        print(__doc__.strip())
        return 0
    dossier = pathlib.Path(argv[0]) if argv else SORTIE
    dossier.mkdir(parents=True, exist_ok=True)
    for cle, numero, titre, blocs in scripts_de_voix():
        voix_off._docx(dossier, cle, numero, titre, blocs)
        voix_off._html(dossier, cle, numero, titre, blocs)
        print(f"{cle:20} {voix_off._mn_s(voix_off.duree_film(blocs))} à l'écran  ·  {titre}")
    for f in FILIERES.values():
        print("fiche :", _fiche_de_montage(dossier, f))
        print("scripts :", _script_lisible(dossier, f))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
