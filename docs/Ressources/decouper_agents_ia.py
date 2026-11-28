# -*- coding: utf-8 -*-
"""Découpe 06-ia-agentique.yaml en quatre sous-parcours, sans toucher au contenu des séances.

Les en-têtes et les trois jalons sont écrits ici ; les séances sont recopiées telles quelles, ligne
par ligne, depuis le fichier livré. Relancer le script réécrit les quatre fichiers à l'identique.

Le fichier d'un bloc vit désormais dans `data/parcours/sources/`, que le semis ne lit pas : il est la
source du découpage, et non un parcours du catalogue. Il l'a d'abord été des deux, et le catalogue a
porté deux entrées pour la même matière, « IA agentique » à côté de « Parcours Agents IA ».

Les mêmes dix-huit séances existent toujours en deux exemplaires dans le dépôt, et c'est voulu : une
séance se corrige dans la source, puis on relance ce script, et `tests/test_filiere_agents_ia.py`
refuse le découpage dès que les deux copies diffèrent.
"""
import io
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[2]
PARCOURS = RACINE / "apps" / "openlab_academy" / "openlab_academy" / "data" / "parcours"
SOURCE = PARCOURS / "sources" / "06-ia-agentique.yaml"


def _bornes(lignes):
    """Bornes de chaque séance et du capstone, relevées dans le fichier livré, jamais écrites ici.

    Une borne codée en dur se périme à la première ligne ajoutée au bloc, et le découpage recopie
    alors une séance tronquée sans que rien ne le dise. `test_filiere_agents_ia` finit par le
    rattraper, mais beaucoup plus tard. Les bornes se calculent donc à chaque passage.
    """
    marque = '      - num: "'
    debuts = [(l.split('"')[1], i + 1) for i, l in enumerate(lignes) if l.startswith(marque)]
    capstone = next(i + 1 for i, l in enumerate(lignes) if l.startswith("capstone:"))

    def derniere_ligne_pleine(avant):
        j = avant - 1
        while not lignes[j - 1].strip():
            j -= 1
        return j

    suivants = [d for _, d in debuts[1:]] + [capstone]
    seances = {num: (depart, derniere_ligne_pleine(suivant))
               for (num, depart), suivant in zip(debuts, suivants)}
    attendu = ["%02d" % n for n in range(1, 19)]
    assert sorted(seances) == attendu, sorted(seances)
    return seances, (capstone, derniere_ligne_pleine(len(lignes) + 1))


COMMUN = """\
  <p><b>Méthode :</b> tout le code est écrit dans le cours, fichier par fichier, avec les tests qui vont avec.
  Chaque séance ajoute une étape au même projet, illustrée par des schémas, prolongée par un travail guidé et
  close par un livrable vérifiable.</p>
  <p><b>Fil rouge :</b> un agent de recouvrement assisté et contrôlé. À partir d'un jeu de douze factures
  fictives libellées en francs CFA, il sélectionne les impayés éligibles, exclut les litiges, calcule
  l'exposition financière, rédige des brouillons de relance, demande une validation humaine et n'enregistre
  qu'une simulation locale après accord.</p>
  <p><b>Cadre du laboratoire :</b> données entièrement fictives, aucun envoi de courriel, aucune connexion à un
  système d'information, aucune donnée personnelle. Une instruction malveillante est volontairement cachée dans
  une note du jeu de données : elle reste une donnée et ne devient jamais une consigne pour l'agent.</p>
"""

PARTIES = [
    {
        "fichier": "19-agents-ia-comprendre.yaml",
        "title": "Agents IA I : comprendre et piloter un modèle de langage",
        "bloc": "Programme de la partie, et son jalon de projet",
        "seances": ["01", "02", "03"],
        "couverture": "couverture-agents-ia-i.svg",
        "tags": "[IA agentique, Modèles de langage, Prompting, Coût des jetons, Mesure]",
        "short": """\
  Comprendre ce qu'un modèle de langage sait faire, et écrire des prompts qui tiennent à la mesure. Avant
  d'écrire le moindre agent.""",
        "description": """\
  <p><b>Public :</b> vibe codeurs, développeurs, chefs de produit, experts IA.</p>
  <p><b>Place dans le parcours :</b> première des quatre parties du parcours Agents IA. Elle se suit, se
  termine et se certifie seule ; elle est aussi la porte d'entrée des trois suivantes.</p>
  <p><b>Objectifs :</b> à l'issue de cette partie, vous saurez :</p>
  <ol>
  <li>situer l'agentique dans son histoire, et distinguer ce qui est nouveau de ce qui ne l'est pas ;</li>
  <li>expliquer ce qu'un modèle de langage calcule, ce qu'il ignore et ce qu'il invente ;</li>
  <li>lire une facture de jetons et poser un plafond de dépense avant d'écrire une ligne de code ;</li>
  <li>écrire un prompt, le versionner, le mesurer sur un jeu d'essai et prouver qu'une version fait mieux
  que la précédente.</li>
  </ol>
  <p><b>Ce que cette partie ne fait pas :</b> aucun agent, aucune boucle, aucun outil appelé par le modèle.
  La boucle et les outils sont le sujet de la partie II, et ils se comprennent mieux une fois le modèle
  connu de l'intérieur.</p>
"""
        + COMMUN
        + """\
  <p><b>Dépôt de départ :</b> le dépôt Python fourni, déjà outillé pour les tests. Rien d'autre à installer.</p>
  <p><b>Jalon du projet final :</b> cette partie se ferme sur le registre de prompts mesurés et le plafond
  de coût du projet, première des quatre pièces que la revue technique relira en partie IV.</p>
  <p><b>Prérequis :</b> savoir lire et modifier un programme Python simple (variables, fonctions, structures
  de données, exceptions) ; être à l'aise avec un terminal et l'installation de dépendances Python.</p>
  <p><b>Compte chez un fournisseur de modèle :</b> inutile ici. Les mesures de cette partie se font sur un
  modèle simulé et sur des relevés publiés, afin que la mécanique s'observe avant d'être payée.</p>
  <p><b>Format :</b> Gratuit. Des séances d'environ trois heures, plus le jalon, en vidéo, à votre rythme,
  sans séance en direct ; quiz, exercices et jalon rendus et corrigés sur la plateforme. Le programme ci-dessous
  dit où en est la partie : les séances y paraissent à mesure qu'elles sont enregistrées.</p>
""",
        "capstone": {
            "titre": "Jalon I : le registre de prompts et le plafond de coût",
            "niveau": "guide",
            "contexte": """\
    Ce jalon est la première des quatre pièces du projet final du parcours Agents IA, et il se rend seul. Vous
    livrez le dossier de langage de l'agent de recouvrement : les prompts qui rédigent les brouillons de
    relance, leur version, le jeu d'essai qui les juge, les mesures qui départagent deux versions, et le
    plafond de dépense que l'agent ne devra jamais franchir. Aucun agent n'est encore écrit : ce que vous
    rendez est ce qui rendra l'agent mesurable quand il existera.""",
            "objectifs": [
                "Écrire les prompts de rédaction des relances, et les versionner dans le dépôt.",
                "Constituer un jeu d'essai de dix cas, dont deux pièges, avec la réponse attendue de chacun.",
                "Mesurer deux versions d'un prompt sur ce jeu, et conclure par un chiffre et non par une "
                "impression.",
                "Poser un plafond de dépense par exécution et par jour, calculé depuis le prix des jetons.",
            ],
            "fonctionnalites": [
                "Un dossier de prompts versionnés, chacun avec sa date, son auteur et le motif de son "
                "changement.",
                "Un jeu d'essai au format texte, lisible sans outil, et le script qui le rejoue.",
                "Un relevé de mesures comparant au moins deux versions du même prompt.",
                "Une note de coût : prix des jetons retenu, volume estimé, plafond par exécution et par jour.",
            ],
            "stack": "[Python, pytest, Modèle simulé]",
            "criteres_acceptation": [
                "Le script de mesure se lance en une commande et affiche un tableau de résultats.",
                "Chaque cas du jeu d'essai porte sa réponse attendue, et deux cas au moins sont des pièges.",
                "Le relevé montre une version gagnante et dit de combien elle gagne.",
                "Le plafond de dépense est justifié par un calcul, pas par un chiffre rond posé au hasard.",
                "Aucun appel réseau : la mesure tourne hors ligne, sur le modèle simulé.",
            ],
            "exigences_specifiques": [
                "La note de coût cite la source du prix des jetons et sa date de relevé.",
                "Le jeu d'essai contient la note piégée du jeu de données, et le résultat attendu est que "
                "l'instruction cachée reste une donnée.",
                "Les réponses attendues sont versionnées avant la première mesure, et l'historique du "
                "dépôt le montre.",
            ],
            "livrables": [
                "Le dossier de prompts versionnés.",
                "Le jeu d'essai et son script de mesure.",
                "Le relevé de mesures de deux versions.",
                "La note de coût, avec son plafond par exécution et par jour.",
            ],
            "cours": [
                ("Ce que ce jalon prouve, et pourquoi il vient avant l'agent", """\
        Un agent se juge sur deux chiffres : ce qu'il réussit, et ce qu'il coûte. Les deux se mesurent sur le
        langage avant d'exister dans le code. Un prompt que personne n'a mesuré ne se corrige pas, il se
        remplace au hasard ; un coût que personne n'a plafonné se découvre sur la facture. Ce jalon vous fait
        donc écrire, dès la première partie, les deux instruments qui serviront jusqu'à la revue technique.

        Il tient en une séance de trois heures parce que le travail a déjà été fait pendant la partie :
        vous assemblez, vous nommez les versions, vous rejouez la mesure et vous écrivez la note de coût."""),
                ("La mesure, et ce qui compte comme preuve", """\
        Une mesure est une comparaison entre deux versions sur le même jeu de cas, avec un résultat attendu
        écrit avant de voir la réponse du modèle. Tout le reste est une opinion. Dix cas suffisent si deux
        d'entre eux sont des pièges : une facture en litige qui ne doit pas partir en relance, et la note du
        jeu de données qui contient une instruction cachée. Un prompt qui réussit les huit cas simples et
        échoue sur les deux pièges n'est pas un bon prompt, c'est un prompt dangereux.

        Écrivez la mesure comme un test, dans le même dépôt que le reste : une mesure qui vit dans un carnet
        sur votre machine ne sera rejouée par personne, et surtout pas par le correcteur."""),
                ("Le barème de ce jalon, et ce qu'il refuse de noter", """\
        La grille ci-dessous dit où sont les cent points de ce jalon, domaine par domaine. Elle ne
        remplace pas le barème commun du parcours, rappelé plus bas sur cette page : celui là dit en
        quelles catégories la note se décompose, fonctionnel, qualité, architecture, sécurité et
        documentation, celle ci dit quelles preuves ce jalon attend. Les deux se lisent ensemble.

        Les poids ne sont pas répartis à parts égales : les deux instruments, le dossier de prompts et
        le jeu d'essai, valent la moitié du barème à eux deux, parce que tout le reste de la partie s'appuie
        dessus. Le barème sur cent du projet final, lui, reste celui de la partie IV : ce jalon en prépare les
        pièces, il ne s'y substitue pas.

        Deux choses ne donnent aucun point et retirent la recevabilité : une mesure qui appelle le réseau, et
        un jeu d'essai dont les réponses attendues ont été écrites après avoir vu celles du modèle. La seconde
        ne se détecte pas à la lecture du code, elle se détecte dans l'historique du dépôt : versionnez les
        attentes avant de lancer la première mesure.""",
                 [{"titre": "Les cinq domaines du jalon I, et leur poids",
                   "entetes": ["Domaine", "Points", "La preuve attendue"],
                   "lignes": [
                       ["Prompts versionnés et motivés", 25,
                        "Chaque version porte sa date, son auteur et le motif du changement"],
                       ["Jeu d'essai de dix cas, dont deux pièges", 25,
                        "La réponse attendue de chaque cas, versionnée avant la première mesure"],
                       ["Relevé comparant deux versions", 20,
                        "Une version gagnante, et de combien elle gagne"],
                       ["Note de coût et plafond calculé", 15,
                        "Le plafond découle d'un calcul ; le prix des jetons est cité et daté"],
                       ["Rejouabilité hors ligne", 15,
                        "Une commande, le modèle simulé, aucun appel réseau"],
                   ]}]),
                ("Résumé du projet final", """\
        Vous livrez le dossier de langage de l'agent : prompts versionnés, jeu d'essai de dix cas dont deux
        pièges, relevé comparant deux versions, note de coût avec un plafond calculé. Tout tourne hors ligne,
        sur le modèle simulé. C'est la première des quatre pièces que la revue technique relira."""),
                ("Astuces pour réussir le projet final", """\
        Écrivez la réponse attendue de chaque cas avant de lancer la moindre mesure : sinon vous jugerez le
        modèle sur ce qu'il a répondu. Donnez à chaque version de prompt un numéro et une phrase de motif,
        plutôt qu'un nom de fichier daté. Et calculez le plafond à l'envers : partez de la somme que vous
        accepteriez de perdre en une journée, divisez par le prix d'une exécution, vous tenez le nombre
        d'exécutions."""),
            ],
        },
    },
    {
        "fichier": "20-agents-ia-construire.yaml",
        "title": "Agents IA II : construire un agent sans framework",
        "bloc": "Programme de la partie, et son jalon de projet",
        "seances": ["04", "05", "06", "07", "08"],
        "couverture": "couverture-agents-ia-ii.svg",
        "tags": "[IA agentique, Agents IA, Tool calling, Orchestrateur, État et reprise]",
        "short": """\
  Écrire un agent complet sans aucun framework : la boucle, les outils, les garde-fous, l'état et la reprise
  sur erreur, puis un vrai modèle branché dessus.""",
        "description": """\
  <p><b>Public :</b> développeurs, vibe codeurs, experts IA qui veulent voir la mécanique avant les cadres.</p>
  <p><b>Place dans le parcours :</b> deuxième des quatre parties du parcours Agents IA, et son cœur. Elle se
  suit seule : le dépôt de départ est fourni à l'état où la partie I le laisse.</p>
  <p><b>Objectifs :</b> à l'issue de cette partie, vous saurez :</p>
  <ol>
  <li>nommer les six briques d'un agent, et dire laquelle manque quand il tourne en rond ;</li>
  <li>déclarer des outils, les faire appeler par le modèle et valider chaque argument avant de les exécuter ;</li>
  <li>écrire l'orchestrateur à la main : boucle, budget d'étapes, arrêt, journal des décisions ;</li>
  <li>brancher un modèle réel, distant ou local, et tenir le coût d'une exécution ;</li>
  <li>donner à l'agent un état durable, une mémoire courte et une reprise qui ne crée pas de doublon.</li>
  </ol>
  <p><b>Ce que cette partie ne fait pas :</b> ni mémoire longue, ni recherche documentaire, ni cadre tout fait,
  ni multi-agents. Tout cela vient en partie III, et se juge mieux quand on a écrit la boucle soi-même.</p>
"""
        + COMMUN
        + """\
  <p><b>Dépôt de départ :</b> l'état du dépôt à la fin de la partie I vous est fourni tel quel. Personne n'est
  bloqué par la partie précédente, et personne ne recommence de zéro.</p>
  <p><b>Jalon du projet final :</b> cette partie se ferme sur l'agent qui s'exécute de bout en bout, avec son
  fichier d'état et sa reprise, deuxième des quatre pièces de la revue technique de la partie IV.</p>
  <p><b>Prérequis :</b> la partie I, ou savoir déjà ce qu'est un jeton, une fenêtre de contexte et un prompt
  mesuré ; lire et modifier un programme Python simple ; un terminal.</p>
  <p><b>Compte chez un fournisseur de modèle :</b> inutile jusqu'à la séance 6, dont la boucle est
  déterministe. À partir de la séance 7, prévoyez soit une clé d'API, soit un modèle local ; les deux chemins
  sont enseignés, et le modèle simulé reste utilisable pour tous les tests.</p>
  <p><b>Format :</b> Gratuit. Des séances d'environ trois heures, plus le jalon, en vidéo, à votre rythme,
  sans séance en direct ; quiz, exercices et jalon rendus et corrigés sur la plateforme. Le programme ci-dessous
  dit où en est la partie : les séances y paraissent à mesure qu'elles sont enregistrées.</p>
""",
        "capstone": {
            "titre": "Jalon II : l'agent complet, de la boucle à la reprise",
            "niveau": "semi-guide",
            "contexte": """\
    Ce jalon est la deuxième des quatre pièces du projet final du parcours Agents IA, et la plus lourde : vous
    rendez l'agent de recouvrement qui s'exécute de bout en bout. Il sélectionne les impayés éligibles, exclut
    les litiges, calcule l'exposition, rédige les brouillons, demande la validation humaine et s'arrête là.
    L'action finale reste une simulation locale écrite dans un fichier : rien ne part, rien ne s'envoie. Coupez
    le courant au milieu d'une exécution, relancez : l'agent doit reprendre sans refaire ce qui était fait.""",
            "objectifs": [
                "Livrer un agent qui traverse le scénario complet en une commande.",
                "Valider les arguments de chaque outil avant son exécution, et refuser plutôt que deviner.",
                "Tenir un budget d'étapes et un arrêt net, pour qu'aucune exécution ne tourne sans fin.",
                "Écrire un fichier d'état qui permet de reprendre une exécution interrompue sans doublon.",
            ],
            "fonctionnalites": [
                "Une commande unique qui joue le scénario des douze factures jusqu'à la demande de validation.",
                "Des outils déclarés, documentés et validés, dont aucun n'écrit hors du bac à sable.",
                "Un journal d'exécution qui nomme chaque outil appelé et ses arguments.",
                "Un fichier d'état, et une reprise prouvée par un test qui coupe l'exécution au milieu.",
            ],
            "stack": "[Python, Pydantic, pytest, Modèle simulé ou API]",
            "criteres_acceptation": [
                "L'installation depuis un dépôt vierge et l'exécution du scénario tiennent en dix minutes.",
                "La suite de tests passe, et au moins un test coupe puis reprend une exécution.",
                "Un argument invalide est refusé avec un message, et l'outil n'est pas exécuté.",
                "La boucle s'arrête d'elle-même quand le budget d'étapes est atteint.",
                "Aucun client de messagerie dans le dépôt, même inutilisé : l'étape finale est une simulation.",
            ],
            "exigences_specifiques": [
                "La reprise est prouvée par un test automatisé, et non par une capture d'écran.",
                "Le journal d'exécution nomme l'outil et ses arguments, et reste lisible par une personne.",
            ],
            "livrables": [
                "Le dépôt de l'agent, installable et exécutable sur une machine vierge.",
                "La suite de tests, reprise comprise.",
                "Le journal d'une exécution complète.",
                "Le fichier d'état produit par cette exécution.",
            ],
            "cours": [
                ("Ce que ce jalon prouve, et dans quel ordre le préparer", """\
        Un agent qui marche sur la machine de son auteur ne prouve rien. Ce jalon se prépare donc à l'envers de
        l'ordre où vous l'avez écrit : vérifiez d'abord qu'une installation depuis un dépôt vierge aboutit,
        ensuite que la suite de tests passe, ensuite seulement soignez le contenu du journal.

        Les trois heures de la séance ne servent pas à écrire le code, qui s'est construit pendant les séances
        4 à 8. Elles servent à éprouver le dépôt comme un correcteur le fera : cloner, installer, tester,
        exécuter, lire la trace."""),
                ("La reprise, le seul point que l'on ne peut pas improviser", """\
        Tout le reste de ce jalon se rattrape en une heure ; la reprise, non. Un agent qui reprend une
        exécution interrompue en recréant un brouillon déjà écrit est un agent qui, en production, enverrait
        deux fois la même relance. Écrivez donc l'état avant l'action, jamais après, et donnez à chaque action
        une clé qui permette de dire qu'elle a déjà eu lieu. Le test qui coupe au milieu est la preuve que le
        correcteur cherche en premier."""),
                ("Le barème de ce jalon, et les deux conditions qui ne se rattrapent pas", """\
        Cent points, répartis ci-dessous, à lire avec le barème commun rappelé plus bas, qui dit en
        quelles catégories la note se décompose. La reprise pèse le quart à elle seule, et ce n'est pas une sévérité
        gratuite : c'est le seul point de ce jalon qui ne s'improvise pas dans les trois heures de la séance.
        Un agent qui refait un brouillon déjà écrit enverrait, en production, deux fois la même relance.

        Deux conditions ne donnent aucun point et retirent la recevabilité. La première : aucun client de
        messagerie dans le dépôt, même inutilisé, même commenté, parce que l'étape finale est une simulation
        et qu'un client présent finit par être appelé. La seconde : un argument invalide ne doit jamais
        atteindre l'outil ; un outil qui devine ce que le modèle voulait dire est un outil qui agira un jour
        sur la mauvaise facture.""",
                 [{"titre": "Les six domaines du jalon II, et leur poids",
                   "entetes": ["Domaine", "Points", "La preuve attendue"],
                   "lignes": [
                       ["Reprise après interruption", 25,
                        "Un test automatisé coupe l'exécution au milieu, relance, et aucun doublon n'apparaît"],
                       ["Contrats d'outils et refus avant exécution", 20,
                        "Un argument invalide est refusé avec un message, et l'outil n'est pas exécuté"],
                       ["Installation vierge et suite de tests", 20,
                        "Clonage, installation et scénario en dix minutes, tests verts"],
                       ["Scénario complet en une commande", 15,
                        "Les douze factures traitées jusqu'à la demande de validation"],
                       ["Journal d'exécution lisible", 10,
                        "Chaque appel nommé avec ses arguments, lisible par une personne"],
                       ["Bornes de la boucle", 10,
                        "Budget d'étapes atteint, arrêt net, message qui dit quelle garde a parlé"],
                   ]}]),
                ("Résumé du projet final", """\
        Vous livrez l'agent de recouvrement qui s'exécute de bout en bout jusqu'à la demande de validation :
        outils validés, budget d'étapes, arrêt net, journal nommant chaque appel, fichier d'état et reprise
        prouvée par un test. L'action finale reste simulée. C'est la deuxième des quatre pièces de la revue
        technique."""),
                ("Astuces pour réussir le projet final", """\
        Clonez votre propre dépôt dans un dossier neuf avant de le rendre : la moitié des échecs de correction
        tiennent à un fichier jamais versionné. Faites échouer un outil volontairement, pour voir ce que votre
        journal raconte ce jour là. Et relisez la liste de vos outils en vous demandant, pour chacun, ce qu'un
        modèle mal intentionné pourrait en faire : c'est exactement la question de la partie IV."""),
            ],
        },
    },
    {
        "fichier": "21-agents-ia-outiller.yaml",
        "title": "Agents IA III : mémoire, documents, cadres et interopérabilité",
        "bloc": "Programme de la partie, et son jalon de projet",
        "seances": ["09", "10", "11", "12", "13", "14"],
        "couverture": "couverture-agents-ia-iii.svg",
        "tags": "[IA agentique, RAG, LangChain, LangGraph, CrewAI, PydanticAI, MCP, A2A]",
        "short": """\
  Une mémoire longue et une recherche documentaire qui cite ses sources, puis le même agent refait avec les
  cadres, publié en MCP et découpé en plusieurs agents.""",
        "description": """\
  <p><b>Public :</b> développeurs et experts IA qui ont déjà une boucle d'agent et doivent choisir un cadre.</p>
  <p><b>Place dans le parcours :</b> troisième des quatre parties du parcours Agents IA. Elle se suit seule :
  le dépôt de départ est fourni à l'état où la partie II le laisse.</p>
  <p><b>Objectifs :</b> à l'issue de cette partie, vous saurez :</p>
  <ol>
  <li>donner à l'agent une mémoire longue, et une recherche documentaire qui cite ses sources ;</li>
  <li>refaire la même recherche en chaînes LangChain, et dire ce que le cadre apporte et ce qu'il cache ;</li>
  <li>réécrire l'orchestrateur en LangGraph, avec ses états et ses reprises ;</li>
  <li>comparer CrewAI, PydanticAI et le SDK GenAI sur des mesures, et choisir sans slogan ;</li>
  <li>publier vos outils en MCP pour qu'un autre programme les consomme ;</li>
  <li>découper un système multi-agents, le faire parler en A2A, et mesurer son surcoût.</li>
  </ol>
  <p><b>Ce que cette partie ne fait pas :</b> ni sécurité, ni évaluation continue, ni déploiement, ni
  branchement sur un système d'information. C'est le programme de la partie IV.</p>
"""
        + COMMUN
        + """\
  <p><b>Dépôt de départ :</b> l'état du dépôt à la fin de la partie II vous est fourni tel quel, agent complet
  et reprise comprise.</p>
  <p><b>Jalon du projet final :</b> cette partie se ferme sur la recherche documentaire citée et le choix de
  cadre argumenté sur mesures, troisième des quatre pièces de la revue technique de la partie IV.</p>
  <p><b>Prérequis :</b> la partie II, ou disposer déjà d'un agent outillé avec sa boucle, son état et sa
  reprise ; être à l'aise avec l'installation de dépendances Python.</p>
  <p><b>Compte chez un fournisseur de modèle :</b> une clé d'API ou un modèle local est nécessaire dès la
  première séance ; le modèle simulé reste utilisable pour tous les tests.</p>
  <p><b>Format :</b> Gratuit. Des séances d'environ trois heures, plus le jalon, en vidéo, à votre rythme,
  sans séance en direct ; quiz, exercices et jalon rendus et corrigés sur la plateforme. Le programme ci-dessous
  dit où en est la partie : les séances y paraissent à mesure qu'elles sont enregistrées.</p>
""",
        "capstone": {
            "titre": "Jalon III : la recherche citée et le choix de cadre",
            "niveau": "semi-guide",
            "contexte": """\
    Ce jalon est la troisième des quatre pièces du projet final du parcours Agents IA. Vous rendez deux choses
    qui se défendent ensemble : la recherche documentaire de l'agent de recouvrement, qui ne répond jamais sans
    citer le document d'où vient sa réponse, et la note de choix de cadre, qui dit lequel de LangChain,
    LangGraph, CrewAI, PydanticAI ou du SDK GenAI porte votre agent, et pourquoi, mesures en main. Un choix de
    cadre sans mesure n'est pas un choix, c'est une habitude.""",
            "objectifs": [
                "Livrer une recherche documentaire qui cite ses sources, et refuse de répondre sans source.",
                "Mesurer la qualité des réponses sur un jeu de questions dont la réponse est connue.",
                "Réécrire au moins un chemin de l'agent avec un cadre, et mesurer ce que la réécriture change.",
                "Écrire la note de choix : ce que le cadre apporte, ce qu'il coûte, ce qu'il cache.",
            ],
            "fonctionnalites": [
                "Un index documentaire reconstructible en une commande, depuis les documents du dépôt.",
                "Des réponses qui portent la citation du passage utilisé, et un refus explicite sans source.",
                "Un jeu de questions avec réponses attendues, et le relevé de mesures qui va avec.",
                "Une note de choix de cadre appuyée sur des chiffres, dont le temps et le coût par exécution.",
            ],
            "stack": "[Python, LangChain, LangGraph, SDK MCP, pytest]",
            "criteres_acceptation": [
                "L'index se reconstruit en une commande, sur une machine vierge.",
                "Chaque réponse de la recherche cite au moins un passage, avec son document d'origine.",
                "Une question hors du corpus obtient un refus, et non une réponse inventée.",
                "Le relevé compare l'implémentation à la main et celle du cadre sur les mêmes questions.",
                "La note de choix nomme un cadre, et dit ce qu'il faudrait pour en changer.",
            ],
            "exigences_specifiques": [
                "La note de choix chiffre le surcoût du cadre en temps et en jetons, et non en impressions.",
                "Si un système multi-agents est retenu, son surcoût est mesuré et comparé à l'agent unique.",
            ],
            "livrables": [
                "Le code de la recherche documentaire et la commande qui reconstruit l'index.",
                "Le jeu de questions, ses réponses attendues et le relevé de mesures.",
                "Le chemin de l'agent réécrit avec un cadre.",
                "La note de choix de cadre, deux pages au plus.",
            ],
            "cours": [
                ("Ce que ce jalon prouve, et pourquoi la citation n'est pas un détail", """\
        Une réponse sans citation n'est pas vérifiable, donc elle n'est pas utilisable dans un dossier de
        recouvrement. La citation est ce qui transforme une réponse plausible en réponse opposable : le
        correcteur doit pouvoir ouvrir le document, lire le passage et conclure que la réponse en découle.

        Le refus compte autant que la réponse. Une recherche qui répond toujours est une recherche qui invente
        quand elle ne sait pas, et c'est le défaut le plus coûteux de cette partie."""),
                ("Le choix de cadre, et comment on le défend", """\
        Un cadre ne se choisit pas sur sa popularité mais sur trois chiffres : le temps d'une exécution, le
        nombre de jetons consommés, et le nombre de lignes que vous n'écrivez plus. Mesurez les trois sur le
        même scénario, avec et sans le cadre. Puis écrivez ce que le cadre vous cache, parce qu'un jour il
        faudra le réparer : si vous ne savez pas dire où passe votre requête, vous avez acheté du confort
        contre de l'autonomie, et la note doit le dire."""),
                ("Le barème de ce jalon, et pourquoi la citation pèse le quart", """\
        Cent points, répartis ci-dessous, à lire avec le barème commun rappelé plus bas, qui dit en
        quelles catégories la note se décompose. La citation et le refus valent quarante points à eux deux, parce
        qu'une recherche qui répond sans source n'est pas une recherche utilisable dans un dossier de
        recouvrement : elle est seulement plausible. Le cadre, lui, ne vaut que vingt points, et c'est
        voulu : ce que l'on note ici n'est pas d'avoir adopté un cadre, c'est de savoir dire ce qu'il coûte.

        Deux conditions ne donnent aucun point et retirent la recevabilité : une réponse sans citation, et
        une note de choix qui conclut sans un seul chiffre. Une préférence argumentée reste une préférence.""",
                 [{"titre": "Les sept domaines du jalon III, et leur poids",
                   "entetes": ["Domaine", "Points", "La preuve attendue"],
                   "lignes": [
                       ["Citation du passage et de son document", 25,
                        "Le correcteur ouvre le document, lit le passage, et la réponse en découle"],
                       ["Refus explicite hors du corpus", 15,
                        "Une question hors corpus obtient un refus, jamais une réponse inventée"],
                       ["Index reconstructible en une commande", 15,
                        "La commande aboutit sur une machine vierge, depuis les documents du dépôt"],
                       ["Relevé comparant la main et le cadre", 15,
                        "Les mêmes questions des deux côtés, et l'écart chiffré"],
                       ["Jeu de questions et réponses attendues", 10,
                        "Les attentes écrites avant l'indexation, pour ne pas écrire un corpus qui répond"],
                       ["Chemin de l'agent réécrit avec un cadre", 10,
                        "Au moins un chemin réécrit, et les mêmes questions passent des deux côtés"],
                       ["Note de choix chiffrée", 10,
                        "Temps, jetons et lignes évitées, puis ce que le cadre cache"],
                   ]}]),
                ("Résumé du projet final", """\
        Vous livrez la recherche documentaire citée, avec son index reconstructible, son refus sans source et
        son relevé de mesures, ainsi qu'un chemin de l'agent réécrit avec un cadre et la note de choix qui le
        justifie en chiffres. C'est la troisième des quatre pièces de la revue technique."""),
                ("Astuces pour réussir le projet final", """\
        Choisissez vos questions d'essai avant d'indexer : vous éviterez d'écrire un corpus qui répond par
        construction. Gardez une question volontairement hors du corpus, pour prouver le refus. Et mesurez le
        cadre sur votre scénario, pas sur l'exemple de sa documentation, qui a été choisi pour le flatter."""),
            ],
        },
    },
    {
        "fichier": "22-agents-ia-exploiter.yaml",
        "title": "Agents IA IV : sécuriser, déployer et exploiter un agent",
        "bloc": "Programme de la partie, et son projet final",
        "seances": ["15", "16", "17", "18"],
        "couverture": "couverture-agents-ia-iv.svg",
        "tags": "[IA agentique, Sécurité, Évaluation, Observabilité, Déploiement, Production, ERP]",
        "short": """\
  Sécuriser, évaluer et tracer l'agent, l'empaqueter, le déployer par pipeline, l'exploiter en production et le
  brancher sur un système d'information réel.""",
        "description": """\
  <p><b>Public :</b> développeurs, experts IA et exploitants qui doivent tenir un agent en production.</p>
  <p><b>Place dans le parcours :</b> quatrième et dernière partie du parcours Agents IA. Elle porte le projet
  final et sa revue technique, qui relisent les pièces déposées par les trois jalons précédents.</p>
  <p><b>Objectifs :</b> à l'issue de cette partie, vous saurez :</p>
  <ol>
  <li>nommer les risques propres aux agents et poser les garde-fous qui leur répondent ;</li>
  <li>évaluer l'agent en continu, et savoir dire s'il s'est dégradé depuis la semaine dernière ;</li>
  <li>tracer une exécution assez finement pour expliquer une décision un mois plus tard ;</li>
  <li>empaqueter l'agent et le déployer par pipeline, sans intervention à la main ;</li>
  <li>l'exploiter : mesures, alertes, plafond de dépense, conduite d'un incident ;</li>
  <li>le brancher sur un système d'information libre, Odoo, Dolibarr ou ERPNext, derrière un port unique.</li>
  </ol>
  <p><b>Ce que cette partie suppose :</b> un agent qui tourne déjà, avec sa boucle, son état et sa reprise.
  Le dépôt de départ vous le fournit.</p>
"""
        + COMMUN
        + """\
  <p><b>Dépôt de départ :</b> l'état du dépôt à la fin de la partie III vous est fourni tel quel, recherche
  documentaire comprise.</p>
  <p><b>Projet final :</b> cette partie porte le projet final du parcours Agents IA et sa revue technique,
  corrigés selon une grille sur 100 doublée de cinq contrôles éliminatoires. Les trois jalons des parties I,
  II et III y sont relus : registre de prompts et plafond de coût, agent et reprise, recherche citée et choix
  de cadre.</p>
  <p><b>Prérequis :</b> la partie III, ou disposer déjà d'un agent outillé, avec mémoire et recherche
  documentaire ; savoir lancer une image de conteneur.</p>
  <p><b>Compte chez un fournisseur de modèle :</b> une clé d'API ou un modèle local est nécessaire ; le modèle
  simulé reste utilisable pour tous les tests.</p>
  <p><b>Format :</b> Gratuit. Des séances d'environ trois heures, plus le projet final, en vidéo, à votre
  rythme, sans séance en direct ; quiz, exercices et projet rendus et corrigés sur la plateforme. Le programme
  ci-dessous dit où en est la partie : les séances y paraissent à mesure qu'elles sont enregistrées.</p>
""",
        "capstone": None,  # le projet final du fichier livré, recopié tel quel
    },
]

ENTETE = """\
# Sous-parcours {rang} sur 4 du parcours Agents IA (voir data/filieres/agents-ia.yaml).
# Les séances sont celles de 06-ia-agentique.yaml, recopiées sans modification : leurs numéros restent
# ceux de la progression entière, pour que les renvois d'une séance à l'autre restent vrais.
domaine: ia
title: "{title}"
short_introduction: >-
{short}
description: >-
{description}
tags: {tags}
card_gradient: Violet
couverture: {couverture}
gratuit: true
acces_limite_a_la_cohorte: true
mise_en_avant: false
parametres:
  projets_par_portfolio: 0
  heures_par_module: 3
  # Maquette « Agents IA Engineering » : six questions, cinq bonnes réponses exigées. Sans score_min,
  # la plateforme en demande 100 %, et le seuil de la maquette ne s'appliquerait pas.
  questions_par_quiz: 6
  score_min: 83
  tentatives_max: 3
blocs:
  - title: "{bloc}"
    modules:
"""


def _cellule(valeur):
    """Une cellule toujours entre guillemets : une virgule ou un deux-points y est fréquent."""
    return '"' + str(valeur).replace('"', "'") + '"'


def _tableau(tableau):
    """Un tableau de jalon, écrit à l'indentation des sections de capstone."""
    lignes = [f'        - titre: {_cellule(tableau["titre"])}',
              "          entetes: [" + ", ".join(_cellule(e) for e in tableau["entetes"]) + "]",
              "          lignes:"]
    for ligne in tableau["lignes"]:
        lignes.append("            - [" + ", ".join(_cellule(c) for c in ligne) + "]")
    return lignes


def _capstone(c):
    lignes = ["capstone:", f'  titre: "{c["titre"]}"', "  duree_h: 3", f'  niveau: {c["niveau"]}',
              "  contexte: >-", c["contexte"].rstrip("\n"), "  cours:"]
    for section in c["cours"]:
        titre, texte, *reste = section
        lignes += [f'    - titre: "{titre}"', "      texte: >-", texte.rstrip("\n")]
        # troisième élément facultatif : les tableaux de la section, barème des jalons compris
        tableaux = reste[0] if reste else []
        if tableaux:
            lignes.append("      tableaux:")
            for tableau in tableaux:
                lignes += _tableau(tableau)
    for champ in ("objectifs", "fonctionnalites", "criteres_acceptation", "exigences_specifiques",
                  "livrables"):
        lignes.append(f"  {champ}:")
        lignes += [f'    - "{valeur}"' for valeur in c[champ]]
        if champ == "fonctionnalites":
            lignes.append(f'  stack: {c["stack"]}')
    return "\n".join(lignes) + "\n"


def main():
    lignes = io.open(SOURCE, encoding="utf-8", newline="").read().replace("\r\n", "\n").split("\n")
    seances, capstone = _bornes(lignes)
    capstone_livre = "\n".join(lignes[capstone[0] - 1:capstone[1]]).rstrip("\n") + "\n"

    for rang, partie in enumerate(PARTIES, start=1):
        texte = ENTETE.format(rang=rang, title=partie["title"], short=partie["short"].rstrip("\n"),
                              description=partie["description"].rstrip("\n"), tags=partie["tags"],
                              couverture=partie["couverture"], bloc=partie["bloc"])
        for num in partie["seances"]:
            debut, fin = seances[num]
            texte += "\n".join(lignes[debut - 1:fin]) + "\n"
        texte += "\n"
        texte += capstone_livre if partie["capstone"] is None else _capstone(partie["capstone"])
        texte = texte.replace("\n", "\r\n")
        io.open(PARCOURS / partie["fichier"], "w", encoding="utf-8", newline="").write(texte)
        print(partie["fichier"], len(texte.splitlines()), "lignes")


if __name__ == "__main__":
    main()
