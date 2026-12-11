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

Usage : python outils/video/presentations.py [dossier de sortie]
"""
from __future__ import annotations

import pathlib
import re
import sys
from dataclasses import dataclass

import voix_off

VERS = voix_off.VERS
DONNEES = (pathlib.Path(__file__).resolve().parents[2]
           / "apps" / "openlab_academy" / "openlab_academy" / "data")

SECTIONS = ("Ce que vous allez voir", "Ce qu'il faut retenir", "Ce que vous saurez faire")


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


def _trois(voir, image_voir, retenir, image_retenir, faire, image_faire) -> tuple:
    return ((SECTIONS[0], tuple(voir), image_voir),
            (SECTIONS[1], tuple(retenir), image_retenir),
            (SECTIONS[2], tuple(faire), image_faire))


COUVERTURE = "Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix."
LIVRABLES = "Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme."


# --- Vibecoding --------------------------------------------------------------------------------

VIBECODING = Filiere(
    cle="vibecoding",
    generale=Generale(
        cle="VC.generale",
        visage="VC.I.1.1-ouverture",
        blocs=(
            ("La carte", (
                "Avant d'entrer dans la partie I, voici le chemin en entier.",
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
                "Au début de chaque partie, une courte vidéo dit ce que vous allez voir, retenir et savoir faire.",
                "On commence.",
             ), "L'application finie à l'écran, puis la carte entière, et le générique."),
        )),
    explicatifs=(
        Explicatif("VC.I.explicatif", "23-vibecoding-culture-ia", "Partie I", _trois(
            ("Partie I : la culture IA dont un développeur a besoin.",
             "{seances} séances de trois heures, et aucune ligne de code.",
             "Vous verrez la différence entre quatre mots qu'on mélange souvent.",
             "IA, apprentissage automatique, apprentissage profond, IA générative.",
             "Vous verrez ce qu'est un jeton, ce que coûte une question, et ce qui tient dans la fenêtre.",
             "Puis comment chercher dans des documents avant de répondre, et ce qu'est vraiment un agent."),
            COUVERTURE,
            ("Un modèle de langage ne fait qu'une chose : il prédit la suite d'un texte.",
             "Il ne distingue pas ce qu'il sait de ce qu'il invente.",
             "Les deux sortent du même calcul, avec la même assurance.",
             "Un agent, c'est ce modèle entouré d'outils, d'une boucle et de limites."),
            "Dessin : la phrase inachevée et ses mots classés, puis le modèle entouré de ses outils.",
            ("Vous saurez dire ce que calcule un modèle, ce qu'il ignore, et ce qu'il invente.",
             "Vous saurez estimer en jetons ce que coûtera votre idée, avant de l'écrire.",
             "Et vous aurez une grille de vérification, écrite avant de lire la réponse.",
             "Elle vous servira dans toutes les parties suivantes.",
             "La partie se ferme sur votre dossier de culture IA, première pièce du projet."),
            LIVRABLES)),

        Explicatif("VC.II.explicatif", "24-vibecoding-prompting-et-claude-code", "Partie II", _trois(
            ("Partie II : le prompting, le contexte, et la prise en main de Claude Code.",
             "{seances} séances, en deux temps.",
             "D'abord, écrire pour un agent : une demande complète, des étapes séparées, un contexte bien tenu.",
             "Ensuite, borner l'agent : ses instructions, ses permissions, et Git comme filet."),
            COUVERTURE,
            ("Un prompt vague produit du code vague.",
             "La séquence qui tient : cadrer, planifier, faire valider le plan, écrire, relire.",
             "La fenêtre de contexte est un budget : ce qu'on donne, ce qu'on résume, ce qu'on jette.",
             "Aucune protection n'est complète.",
             "Git reste le filet quand les autres ont cédé."),
            "Dessin : les cinq étapes en escalier, puis trois filets troués et Git tendu dessous.",
            ("Vous saurez écrire une demande qu'un agent peut exécuter, et que vous pouvez vérifier.",
             "Vous saurez installer Claude Code et écrire son fichier d'instructions.",
             "Vous saurez régler ses permissions, et revenir en arrière en quelques minutes.",
             "La partie se ferme sur la fiche de cadrage de votre agent, avec la carte de ses trous."),
            LIVRABLES)),

        Explicatif("VC.III.explicatif", "25-vibecoding-cadrage-et-mvp", "Partie III", _trois(
            ("Partie III : de l'idée au MVP, le cadrage du produit et l'interface.",
             "{seances} séances, avant d'écrire la moindre ligne de code.",
             "Vous verrez comment écrire un brief, et décider ce qu'on ne fera pas.",
             "Puis comment écrire des critères d'acceptation, décrire les écrans, et les rendre accessibles."),
            COUVERTURE,
            ("Un agent construit ce qu'on lui décrit, y compris le flou.",
             "Un périmètre où tout est prioritaire ne dit rien : il faut savoir couper.",
             "Un écran a cinq états : chargement, vide, erreur, succès, droits manquants.",
             "L'agent ne pense qu'au succès. Les quatre autres, c'est à vous de les demander."),
            "Dessin : le même écran en cinq vignettes, une par état ; seule celle du succès est remplie au départ.",
            ("Vous saurez écrire un brief que des faits peuvent contredire.",
             "Vous saurez définir un MVP, et écrire ce qui en est exclu.",
             "Vous saurez écrire des critères qui peuvent échouer, donc se vérifier.",
             "Vous aurez un dossier de produit que l'agent peut suivre.",
             "La partie se ferme sur un prototype qui montre ses cinq états."),
            LIVRABLES)),

        Explicatif("VC.IV.explicatif", "26-vibecoding-construire-l-application", "Partie IV", _trois(
            ("Partie IV : construire l'application, du formulaire à la base de données.",
             "{seances} séances, et c'est la partie où l'agent écrit le plus.",
             "Vous verrez comment ranger le code par domaine, et poser les règles dans la base.",
             "Puis l'API, les écrans, et les serveurs MCP qui valent la peine d'être installés."),
            COUVERTURE,
            ("Le navigateur conseille, le serveur décide.",
             "Une règle écrite dans le code se contourne. Une règle écrite dans la base, non.",
             "L'agent propose toujours une architecture plus grande que le projet.",
             "Une frontière de plus doit payer son coût."),
            "Dessin : la tranche verticale, de l'écran à la base, avec le contrôle posé côté serveur.",
            ("Vous saurez lancer un projet en trois commandes, avec sa configuration hors du code.",
             "Vous saurez valider les données côté serveur, et renvoyer des erreurs claires.",
             "Et vous aurez une première tranche qui marche, de l'écran jusqu'à la base.",
             "La partie se ferme sur une tranche qui réalise votre liste de priorités."),
            LIVRABLES)),

        Explicatif("VC.V.explicatif", "27-vibecoding-outiller-l-agent", "Partie V", _trois(
            ("Partie V : outiller l'agent avec les skills, les subagents, les hooks et les plugins.",
             "{seances} séances, sur le projet qui tourne déjà.",
             "Vous verrez à quoi sert chaque mécanisme, et quand il ne sert à rien.",
             "Puis comment réunir le tout en un kit qu'une autre personne installe."),
            COUVERTURE,
            ("Savoir écrire un prompt ne suffit pas : vous dépendriez de votre seule attention.",
             "Une règle oriente. Une permission interdit.",
             "Un hook garantit, parce qu'il s'exécute à chaque fois.",
             "Aucun outil ne rend l'agent exact : il invente parfois une bibliothèque. Il faut relire."),
            "Dessin : trois marches, orienter, interdire, garantir ; puis une bibliothèque barrée en rouge.",
            ("Vous saurez écrire un skill, un sous-agent de relecture et un hook de garde.",
             "Vous saurez prouver qu'une règle est chargée, puis qu'elle est suivie.",
             "Et vous saurez distribuer ce kit à une équipe.",
             "La partie se ferme sur un kit installé par quelqu'un d'autre, et éprouvé trou par trou."),
            LIVRABLES)),

        Explicatif("VC.VI.explicatif", "28-vibecoding-qualite-et-tests", "Partie VI", _trois(
            ("Partie VI : l'architecture, la qualité, et des tests qui prouvent quelque chose.",
             "{seances} séances pour vérifier que l'application marche, et qu'elle pourra encore évoluer.",
             "Vous verrez les couches du code, les règles qui doivent rester vraies, et la dette technique.",
             "Puis la pyramide des tests, et le piège que tend l'agent."),
            COUVERTURE,
            ("Sous pression, un agent affaiblit souvent le test au lieu de corriger le code.",
             "La suite est verte, mais elle ne vérifie plus rien.",
             "Un bon test est un test qui échoue quand le code casse.",
             "Remanier et changer le comportement sont deux gestes à ne jamais mélanger."),
            "Dessin : un test vert dont l'assertion se vide sous nos yeux, puis le cadenas qui l'en empêche.",
            ("Vous saurez écrire les quelques tests qui détectent une régression.",
             "Vous saurez reconnaître un test que l'agent a désarmé.",
             "Et vous saurez poser le verrou qui l'en empêche.",
             "La partie se ferme sur une suite qui détecte les erreurs, et ne peut plus être désarmée."),
            LIVRABLES)),

        Explicatif("VC.VII.explicatif", "29-vibecoding-securite-du-code", "Partie VII", _trois(
            ("Partie VII : la sécurité du code, des données, et de l'agent lui-même.",
             "{seances} séances, sur du code de laboratoire sans danger.",
             "Vous verrez comment lister les menaces, et les failles que l'agent écrit le plus souvent.",
             "Puis les secrets, les dépendances, et les attaques cachées dans ce que l'agent lit."),
            COUVERTURE,
            ("Un skill, un plugin ou un serveur MCP, c'est du code étranger qui tourne avec vos droits.",
             "On ne peut pas empêcher une consigne cachée d'arriver jusqu'à l'agent.",
             "On peut lui retirer l'une des trois capacités qui rendent l'attaque possible.",
             "Quand un secret fuit, on le révoque d'abord. On nettoie ensuite."),
            "Dessin : le triangle des trois capacités, dont un côté se casse.",
            ("Vous saurez écrire une fiche de menaces d'une page pour votre projet.",
             "Vous saurez fermer les failles les plus courantes du classement OWASP.",
             "Et vous saurez auditer une extension avant de l'installer.",
             "La partie se ferme sur le dossier de sécurité du projet, et trois failles refermées devant témoin."),
            LIVRABLES)),

        Explicatif("VC.VIII.explicatif", "30-vibecoding-securite-en-fonctionnement", "Partie VIII", _trois(
            ("Partie VIII : la sécurité de l'application qui tourne, et la chaîne de contrôles.",
             "{seances} séances, sur une application de laboratoire autorisée.",
             "Vous verrez les quatre familles d'outils d'analyse, et ce que chacune ne voit pas.",
             "Puis les tests de droits d'une API, et l'agent placé dans la chaîne d'intégration."),
            COUVERTURE,
            ("Un scan rend des alertes, pas des vérités.",
             "Une alerte grave n'est pas forcément urgente : il faut la qualifier.",
             "Chaque contrôle a sa place, selon le temps qu'il prend et le bruit qu'il fait.",
             "Et c'est toujours une personne qui fusionne."),
            "Dessin : quatre portes en ligne, chacune avec son contrôle, et une main humaine à la dernière.",
            ("Vous saurez lancer les outils d'analyse, et lire ce qu'ils ne voient pas.",
             "Vous saurez transformer un tableau de droits en tests.",
             "Et vous saurez trier des alertes, puis défendre ce tri.",
             "La partie se ferme sur une chaîne de contrôles qui tourne, et un tri d'alertes qui se défend."),
            LIVRABLES)),

        Explicatif("VC.IX.explicatif", "31-vibecoding-deploiement-et-exploitation", "Partie IX", _trois(
            ("Partie IX : le déploiement, l'exploitation et l'observation.",
             "{seances} séances pour mettre l'application en ligne, et savoir où elle en est.",
             "Vous verrez les environnements, l'image de conteneur, les migrations et les sauvegardes.",
             "Puis les journaux, les sondes, les alertes, et les tests de fumée."),
            COUVERTURE,
            ("Une application qui tourne sur votre poste ne prouve rien.",
             "Le code revient en arrière. La donnée, non.",
             "Un plan de retour en arrière s'écrit à froid, avant d'en avoir besoin.",
             "La mise en production est déclenchée par une personne, jamais par l'agent seul."),
            "Dessin : une flèche de retour sur le code, et la même flèche barrée sur la base de données.",
            ("Vous saurez écrire une image de conteneur propre, sans droits d'administrateur.",
             "Vous saurez restaurer une sauvegarde, en sachant combien de temps cela prend.",
             "Et vous saurez vérifier, après chaque livraison, que la nouvelle version répond.",
             "La partie se ferme sur l'application en service, et un retour en arrière essayé pour de vrai."),
            LIVRABLES)),

        Explicatif("VC.X.explicatif", "32-vibecoding-soutenance", "Partie X", _trois(
            ("Partie X : la finalisation, les preuves, et la soutenance.",
             "{seances} séances, puis la soutenance de votre projet.",
             "Vous verrez comment relire votre dépôt comme un inconnu, et rejouer tests et scans.",
             "Puis comment écrire les limites connues, et préparer la démonstration."),
            COUVERTURE,
            ("Réussir, ce n'est pas seulement livrer une application qui marche.",
             "C'est expliquer le code livré, et justifier chaque droit donné à l'agent.",
             "« La suite passait » ne vaut rien : un résultat se date et se rejoue.",
             "Défendre n'est pas présenter : on se prépare avec le dépôt ouvert."),
            "Dessin : le dépôt ouvert d'un côté, trois questions de l'examinateur de l'autre.",
            ("Vous saurez relire et corriger ce que l'agent a produit.",
             "Vous saurez écrire ce qui reste à faire, sans le cacher.",
             "Et vous saurez répondre aux questions d'un examinateur, preuves à l'appui.",
             "La partie se ferme sur la soutenance : votre projet, défendu le dépôt ouvert."),
            LIVRABLES)),
    ))


# --- Agents IA ---------------------------------------------------------------------------------

AGENTS_IA = Filiere(
    cle="agents-ia",
    generale=Generale(
        cle="IA.generale",
        visage="I.1.1-ouverture",
        blocs=(
            ("La carte", (
                "Avant d'entrer dans la partie I, voici le chemin en entier.",
                "Le parcours compte {parties} parties, {seances} séances, et un projet final.",
             ), "Carte de la filière : les quatre parties en ligne, le projet final au bout."),
            ("Le projet", (
                "Le fil rouge est un agent de recouvrement.",
                "Il repère les factures impayées, écarte les litiges, et rédige des relances.",
                "Il demande toujours l'accord d'une personne avant d'agir.",
             ), "Dessin : une pile de factures triée par l'agent, puis une main qui valide."),
            ("Les quatre étapes", (
                "La partie I ouvre le modèle de langage, et apprend à écrire des prompts mesurés.",
                "La partie II construit l'agent à la main, sans aucun framework.",
                "La partie III lui donne une mémoire, une recherche dans les documents, et compare les frameworks.",
                "La partie IV le sécurise, le déploie, et le tient en production.",
             ), "Carte : les quatre parties s'allument l'une après l'autre."),
            ("Comment avancer", (
                "Chaque partie se suit et se certifie seule.",
                "Chaque partie dépose une pièce du projet final.",
                "Tout le code s'écrit dans le cours, avec ses tests.",
                "Au début de chaque partie, une courte vidéo dit ce que vous allez voir, retenir et savoir faire.",
                "On commence.",
             ), "La carte entière, puis le générique."),
        )),
    explicatifs=(
        Explicatif("IA.I.explicatif", "19-agents-ia-comprendre", "Partie I", _trois(
            ("Partie I : comprendre et piloter un modèle de langage.",
             "{seances} séances, avant d'écrire le moindre agent.",
             "Vous verrez l'histoire des agents, et ce que chaque époque a appris.",
             "Puis l'intérieur d'un modèle : les jetons, les plongements, l'attention.",
             "Et enfin un prompting qui se mesure, au lieu de se deviner."),
            COUVERTURE,
            ("Un modèle de langage prédit le jeton suivant. Tout le reste en découle.",
             "Ses échecs ne sont pas arbitraires : on les prévoit quand on sait ce qu'il calcule.",
             "Le prompt d'un agent n'est pas une conversation.",
             "C'est un composant : on le versionne, on le teste, on le mesure."),
            "Dessin : la boîte du modèle qui s'ouvre, puis un prompt rangé dans un dossier versionné.",
            ("Vous saurez comparer deux modèles sur vingt cas, et choisir.",
             "Vous saurez écrire un prompt d'agent et la description d'un outil.",
             "Et vous saurez poser un plafond de dépense, avant d'écrire l'agent.",
             "La partie se ferme sur le registre de prompts et le plafond de coût.",
             "C'est la première pièce du projet final."),
            LIVRABLES)),

        Explicatif("IA.II.explicatif", "20-agents-ia-construire", "Partie II", _trois(
            ("Partie II : construire un agent sans framework.",
             "{seances} séances, avec tout le code écrit ensemble.",
             "Vous verrez l'anatomie d'un agent, l'appel d'outils, et la boucle.",
             "Puis un vrai modèle branché sur cette boucle, l'état, la mémoire et la reprise sur erreur."),
            COUVERTURE,
            ("Un agent, c'est une boucle : lire, décider, agir, observer, recommencer.",
             "Cette boucle a toujours une limite de tours et une condition d'arrêt.",
             "Les actions qui changent quelque chose attendent l'accord d'une personne.",
             "Une reprise ne refait jamais deux fois la même action."),
            "Dessin : la boucle en quatre temps, avec son compteur de tours et la main qui valide.",
            ("Vous saurez écrire une boucle d'agent en Python, sans framework.",
             "Vous saurez y brancher un vrai modèle, et mesurer ce qu'il coûte.",
             "Et vous saurez interrompre l'agent, puis le reprendre sans doublon.",
             "La partie se ferme sur l'agent complet, de la boucle jusqu'à la reprise."),
            LIVRABLES)),

        Explicatif("IA.III.explicatif", "21-agents-ia-outiller", "Partie III", _trois(
            ("Partie III : la mémoire, les documents, les frameworks et l'interopérabilité.",
             "{seances} séances.",
             "Vous verrez la mémoire longue, et une recherche dans les documents qui cite ses sources.",
             "Puis le même agent refait avec LangChain, LangGraph, CrewAI, PydanticAI et GenAI.",
             "Enfin MCP pour partager des outils, et plusieurs agents qui travaillent ensemble."),
            COUVERTURE,
            ("La fenêtre de contexte n'est pas un disque dur : l'agent oublie tout entre deux appels.",
             "Une réponse tirée des documents doit citer le document d'où elle vient.",
             "Un framework fait une partie du travail à votre place, et cela a un coût.",
             "On le choisit sur des mesures, pas sur sa réputation."),
            "Dessin : une réponse reliée par un fil à son document source ; puis cinq écritures du même agent côte à côte.",
            ("Vous saurez construire une recherche documentaire qui cite ses sources.",
             "Vous saurez écrire le même agent avec plusieurs frameworks, et choisir le bon.",
             "Et vous saurez publier des outils en MCP, sans exposer ceux qui écrivent.",
             "La partie se ferme sur une recherche qui cite ses sources, et le choix argumenté d'un framework."),
            LIVRABLES)),

        Explicatif("IA.IV.explicatif", "22-agents-ia-exploiter", "Partie IV", _trois(
            ("Partie IV : sécuriser, déployer et exploiter un agent.",
             "{seances} séances, puis le projet final.",
             "Vous verrez l'injection de prompt, l'évaluation et les traces.",
             "Puis le conteneur, le pipeline, la production, et un vrai système d'information."),
            COUVERTURE,
            ("Une consigne malveillante peut arriver cachée dans un document que l'agent lit.",
             "On s'en protège par le moindre privilège et la validation humaine.",
             "Un pipeline refuse de déployer quand un critère d'acceptation échoue.",
             "En production, il faut savoir ce que fait l'agent, ce qu'il coûte, et quoi faire s'il casse."),
            "Dessin : un document qui cache une consigne, arrêté par la liste des outils permis.",
            ("Vous saurez évaluer un agent, et tracer chacune de ses exécutions.",
             "Vous saurez l'empaqueter, et le déployer par un pipeline.",
             "Et vous saurez le brancher sur Odoo, Dolibarr ou ERPNext, en lecture seule d'abord.",
             "La partie se ferme sur le projet final, présenté en revue technique."),
            LIVRABLES)),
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


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0].startswith("-"):
        print(__doc__.strip())
        return 0
    dossier = pathlib.Path(argv[0]) if argv else VERS
    dossier.mkdir(parents=True, exist_ok=True)
    for cle, numero, titre, blocs in scripts_de_voix():
        voix_off._docx(dossier, cle, numero, titre, blocs)
        voix_off._html(dossier, cle, numero, titre, blocs)
        print(f"{cle:20} {voix_off._mn_s(voix_off.duree_film(blocs))} à l'écran  ·  {titre}")
    for f in FILIERES.values():
        print("fiche :", _fiche_de_montage(dossier, f))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
