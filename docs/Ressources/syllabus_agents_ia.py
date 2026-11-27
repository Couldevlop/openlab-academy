# -*- coding: utf-8 -*-
"""Écrit le syllabus des quatre sous-parcours Agents IA, 65 séances de 3 h chacun.

Les numéros sont calculés, jamais écrits à la main : un syllabus où l'on compte les séances soi-même
se périme à la première insertion. Le script échoue si une partie n'en compte pas 65.
"""
import io
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[2]
CIBLE = RACINE / "docs" / "specs" / "2026-11-27-agents-ia-quatre-sous-parcours-65-seances.md"

# (titre du module, apport au jalon, [(titre de séance, origine)])
# origine : "" pour une séance à écrire, "sNN" pour une séance héritée du fichier d'un bloc.
PARTIE_I = ("Agents IA I : comprendre et piloter un modèle de langage",
            "Jalon I : le registre de prompts et le plafond de coût", [
    ("Histoire et cadrage", "le vocabulaire commun du projet", [
        ("Histoire de l'IA agentique, de 1966 à aujourd'hui", "s01"),
        ("Ce qui est vraiment nouveau depuis 2022, et ce qui ne l'est pas", ""),
        ("Le vocabulaire de l'IA générative, terme par terme", ""),
        ("Panorama des familles de modèles, et à quoi chacune sert", ""),
        ("Ce qu'un modèle ne fera pas pour vous, mesures en main", ""),
    ]),
    ("Dans le modèle", "de quoi expliquer une sortie au lieu de la subir", [
        ("Les modèles de langage, de l'intérieur", "s02"),
        ("Le neurone, la couche, le réseau : le minimum qui sert", ""),
        ("L'attention, expliquée sans équations", ""),
        ("Le transformeur, bloc par bloc", ""),
        ("Tokenisation : comment votre texte devient des nombres", ""),
        ("Embeddings : la géométrie du sens", ""),
        ("L'échantillonnage : température, top-p, pénalités", ""),
        ("La fenêtre de contexte : ce qui entre, ce qui tombe", ""),
        ("Pourquoi un modèle hallucine, et quand c'est prévisible", ""),
    ]),
    ("Écrire une consigne", "les prompts du projet, versionnés", [
        ("Le prompting, pratiques qui tiennent à la mesure", "s03"),
        ("Rôle, tâche, format : l'anatomie d'une consigne", ""),
        ("Exemples dans la consigne : zéro, un, quelques", ""),
        ("Chaîne de raisonnement, et quand elle ne sert à rien", ""),
        ("Découper une consigne trop grosse", ""),
        ("Le prompt système, et ce qu'il verrouille vraiment", ""),
        ("Écrire pour un programme, pas pour un lecteur", ""),
        ("Sorties structurées et schémas validés", ""),
        ("Les consignes qui vieillissent mal, et comment les versionner", ""),
        ("Bibliothèque de prompts : rangement, nommage, revue", ""),
    ]),
    ("Ingénierie de contexte", "le gabarit de consigne du projet", [
        ("Ce qu'on met dans le contexte, et ce qu'on en retire", ""),
        ("Résumer pour tenir dans la fenêtre, sans perdre le sens", ""),
        ("Mémoire courte d'une conversation, écrite à la main", ""),
        ("Des documents dans la consigne : le pas encore RAG", ""),
        ("Gabarits et interpolation sûre", ""),
        ("Données du métier dans une consigne : formats, unités, dates", ""),
        ("Francs CFA, dates et nombres : les pièges de localisation", ""),
        ("Instructions contradictoires : laquelle gagne, et pourquoi", ""),
    ]),
    ("Mesurer", "le jeu d'essai et le relevé de mesures du projet", [
        ("Mesurer une consigne : jeu d'essai, attendu, verdict", ""),
        ("Construire un jeu de référence de dix cas", ""),
        ("Juger une sortie : exacte, partielle, hors sujet", ""),
        ("Le modèle juge : promesse, biais, garde-fous", ""),
        ("Comparer deux versions : écart, bruit, conclusion honnête", ""),
        ("Les mesures de consigne dans la suite de tests du dépôt", ""),
        ("Non-régression : la consigne qui marchait la semaine dernière", ""),
        ("Mesurer la fidélité à une source", ""),
        ("Mesurer le refus : ce que le modèle doit ne pas dire", ""),
        ("Lire un relevé sans se raconter d'histoires", ""),
    ]),
    ("Coût et choix du modèle", "la note de coût et son plafond", [
        ("Les jetons, unité de facturation", ""),
        ("Lire une grille tarifaire, et la vérifier", ""),
        ("Estimer le coût d'une exécution avant de l'écrire", ""),
        ("Plafond de dépense par exécution, par jour, par cohorte", ""),
        ("Cache de consignes, et ce qu'il change à la facture", ""),
        ("Latence : d'où elle vient, comment on la mesure", ""),
        ("Qualité, latence, coût : le triangle, chiffres en main", ""),
        ("Choisir un modèle sur des mesures, pas sur un classement", ""),
        ("Modèle distant ou modèle local : la comparaison honnête", ""),
        ("Faire tourner un petit modèle sur sa machine", ""),
    ]),
    ("Au-delà du texte, et le cadre", "les limites écrites noir sur blanc", [
        ("Modèles multimodaux : ce qu'on peut leur demander", ""),
        ("Lire un document scanné : ce que le modèle voit", ""),
        ("La voix et le texte : dictée, synthèse, limites", ""),
        ("Fenêtres très longues : promesses et vérifications", ""),
        ("Spécialiser un modèle : consigne, exemples ou entraînement", ""),
        ("Ce que coûte un entraînement, et pourquoi on l'évite d'abord", ""),
        ("Données personnelles dans une consigne : ce qu'on n'envoie pas", ""),
        ("Le cadre juridique minimal, avant le premier envoi", ""),
    ]),
    ("Fermeture de la partie", "le jalon, assemblé et défendu", [
        ("L'instruction cachée dans une donnée : la reconnaître", ""),
        ("Pourquoi une donnée ne devient jamais une consigne", ""),
        ("Le registre de prompts du projet, assemblé", ""),
        ("La note de coût du projet, calculée et défendue", ""),
        ("Revue de la partie I : relire ses mesures d'un œil neuf", ""),
    ]),
])

PARTIE_II = ("Agents IA II : construire un agent sans framework",
             "Jalon II : l'agent complet, de la boucle à la reprise", [
    ("Anatomie d'un agent", "le dessin de l'agent avant son code", [
        ("Anatomie d'un agent IA", "s04"),
        ("Les six briques, une par une", ""),
        ("Objectif, critère d'arrêt, définition du succès", ""),
        ("L'agent et le programme : qui décide quoi", ""),
        ("Les agents qui n'en sont pas, et c'est très bien ainsi", ""),
        ("Dessiner son agent avant de l'écrire", ""),
        ("Le dépôt de départ, visite guidée", ""),
    ]),
    ("Les outils", "le catalogue d'outils validés", [
        ("Tool calling et boucle d'agent", "s05"),
        ("Déclarer un outil : nom, description, schéma", ""),
        ("Écrire une description d'outil que le modèle comprend", ""),
        ("Valider les arguments avant d'exécuter", ""),
        ("Les outils qui lisent, les outils qui écrivent", ""),
        ("Un outil, une responsabilité", ""),
        ("Les erreurs d'un outil, et ce que l'agent en fait", ""),
        ("Outils coûteux : quotas et garde-fous", ""),
        ("Tester un outil sans modèle", ""),
        ("Le catalogue d'outils du projet", ""),
    ]),
    ("L'orchestrateur", "la boucle et son journal", [
        ("L'orchestrateur sans framework", "s06"),
        ("La boucle : percevoir, décider, agir, observer", ""),
        ("Budget d'étapes et arrêt net", ""),
        ("Reconnaître l'agent qui tourne en rond", ""),
        ("Le journal des décisions", ""),
        ("Rejouer une exécution depuis son journal", ""),
        ("Planifier d'abord, exécuter ensuite", ""),
        ("Décomposer une mission en sous-tâches vérifiables", ""),
        ("Réviser un plan en cours de route", ""),
        ("L'orchestrateur du projet, assemblé", ""),
    ]),
    ("Le vrai modèle", "l'agent qui tourne sur un modèle réel", [
        ("Brancher un vrai modèle sur votre boucle", "s07"),
        ("Le client HTTP : délais, reprises, limites de débit", ""),
        ("Le modèle simulé, et pourquoi il reste indispensable", ""),
        ("Sorties non conformes : réparer ou refuser", ""),
        ("Flux de sortie, et l'attente côté utilisateur", ""),
        ("Appels concurrents, et ce qu'ils cassent", ""),
        ("Clés d'API : où elles vivent, où elles ne vivent pas", ""),
        ("Un modèle local derrière la même interface", ""),
        ("Changer de fournisseur sans réécrire l'agent", ""),
    ]),
    ("État et reprise", "le fichier d'état et la reprise prouvée", [
        ("État, mémoire et reprise sur erreur", "s08"),
        ("Ce qu'il faut écrire, et à quel moment l'écrire", ""),
        ("Idempotence : la clé qui évite le doublon", ""),
        ("Reprendre une exécution interrompue", ""),
        ("Mémoire courte : ce que l'agent garde d'un tour à l'autre", ""),
        ("Oublier : la politique de rétention", ""),
        ("Verrous : deux exécutions en même temps", ""),
        ("Fichier, base ou file : où l'on met l'état", ""),
        ("Le test qui coupe le courant", ""),
        ("L'état du projet, assemblé", ""),
    ]),
    ("Fiabilité et contrôle humain", "la demande de validation et ses preuves", [
        ("Les pannes d'un agent, catalogue raisonné", ""),
        ("Délais, reprises, repli", ""),
        ("Boucles de réparation : l'agent qui se corrige", ""),
        ("Validation humaine : où l'insérer", ""),
        ("Rédiger une demande de validation lisible", ""),
        ("Ce qui ne doit jamais être automatique", ""),
        ("Simuler l'action finale, et le prouver", ""),
        ("Tester un agent : ce qu'on fige, ce qu'on laisse vivre", ""),
        ("Une journalisation encore utile un mois plus tard", ""),
        ("Mesurer un agent : succès, étapes, coût", ""),
    ]),
    ("Fermeture de la partie", "le dépôt prêt pour un correcteur", [
        ("Lire le code de son agent comme un attaquant", ""),
        ("Le périmètre : ce que l'agent ne peut pas atteindre", ""),
        ("Bac à sable : fichiers, réseau, temps", ""),
        ("Documenter un agent pour un correcteur", ""),
        ("Le README qui fait installer en dix minutes", ""),
        ("Dix minutes sur une machine vierge : la répétition", ""),
        ("Revue croisée d'un agent", ""),
        ("Les écarts classiques du jalon II", ""),
        ("Revue de la partie II", ""),
    ]),
])

PARTIE_III = ("Agents IA III : mémoire, documents, cadres et interopérabilité",
              "Jalon III : la recherche citée et le choix de cadre", [
    ("Mémoire longue et recherche écrite à la main", "l'index documentaire du projet", [
        ("Mémoire longue et recherche documentaire", "s09"),
        ("Architecture d'un RAG : ingestion, recherche, génération", ""),
        ("Lire les documents : PDF, texte, tableur", ""),
        ("Texte scanné et reconnaissance de caractères", ""),
        ("Découper un document : fixe, récursif, sémantique", ""),
        ("Métadonnées : ce qui permettra de filtrer plus tard", ""),
        ("Vectoriser un corpus", ""),
        ("Base vectorielle : créer, indexer, interroger", ""),
        ("Recherche sémantique : ce qu'elle trouve, ce qu'elle rate", ""),
        ("Recherche lexicale, et pourquoi elle revient toujours", ""),
        ("Fusionner lexical et vectoriel", ""),
        ("Reclasser les passages retenus", ""),
    ]),
    ("Recherche avancée", "les réponses citées et le refus sans source", [
        ("Réécrire la question avant de chercher", ""),
        ("Plusieurs requêtes pour une seule question", ""),
        ("Citer : du passage à la réponse opposable", ""),
        ("Refuser sans source", ""),
        ("Mesurer un RAG : pertinence, fidélité, exactitude", ""),
        ("Le jeu de questions de référence", ""),
        ("Permissions : qui a le droit de lire quoi", ""),
        ("Fraîcheur : réindexer sans tout refaire", ""),
        ("Graphes de connaissances", ""),
        ("Graph RAG, et quand il vaut la peine", ""),
    ]),
    ("LangChain", "un chemin du projet réécrit avec le cadre", [
        ("Les chaînes LangChain, et la recherche refaite avec le cadre", "s10"),
        ("Ce que le cadre apporte, ce qu'il cache", ""),
        ("Composer des chaînes", ""),
        ("Outils et agents dans LangChain", ""),
        ("La mémoire de conversation fournie par le cadre", ""),
        ("Mesurer le surcoût du cadre", ""),
        ("Migrer un chemin sans tout réécrire", ""),
        ("Quand ne pas prendre de cadre", ""),
    ]),
    ("LangGraph", "l'orchestrateur en graphe, mesuré", [
        ("Le même orchestrateur avec LangGraph", "s11"),
        ("État partagé, nœuds, arêtes", ""),
        ("Conditions et branches", ""),
        ("Points de reprise et exécution durable", ""),
        ("Validation humaine dans un graphe", ""),
        ("Tâches longues", ""),
        ("Observer un graphe en marche", ""),
        ("Comparer son orchestrateur et le graphe", ""),
    ]),
    ("Les autres cadres", "la note de choix de cadre", [
        ("CrewAI : équipes et coordinateur", ""),
        ("PydanticAI : les types d'abord", ""),
        ("Le SDK GenAI", ""),
        ("LlamaIndex : les workflows", ""),
        ("CrewAI, PydanticAI et GenAI, puis le comparatif", "s12"),
        ("Choisir, écrire la note, et s'y tenir", ""),
        ("Le coût d'un changement d'avis", ""),
    ]),
    ("MCP", "les outils du projet publiés en MCP", [
        ("MCP et interopérabilité", "s13"),
        ("Client, serveur, transports", ""),
        ("Outils, ressources et invites", ""),
        ("Écrire un serveur MCP", ""),
        ("Exposer les outils du projet", ""),
        ("Consommer un serveur tiers", ""),
        ("Sécurité d'un serveur MCP", ""),
        ("Versions et compatibilité", ""),
        ("Déployer un serveur MCP", ""),
        ("Tester un serveur MCP", ""),
    ]),
    ("Plusieurs agents", "le choix d'architecture, chiffré", [
        ("Architectures multi-agents et A2A", "s14"),
        ("Découper : quand deux agents valent mieux qu'un", ""),
        ("Le coordinateur", ""),
        ("Se parler entre agents : A2A", ""),
        ("Partager un état entre agents", ""),
        ("Mesurer le surcoût d'une équipe d'agents", ""),
        ("Les pannes propres au multi-agents", ""),
        ("Tracer une conversation d'agents", ""),
        ("Le choix d'architecture du projet", ""),
        ("Revue de la partie III", ""),
    ]),
])

PARTIE_IV = ("Agents IA IV : sécuriser, déployer et exploiter un agent",
             "Projet final et revue technique", [
    ("Sécurité", "le dossier de risques du projet", [
        ("Sécurité, évaluation et observabilité", "s15"),
        ("Les dix risques des applications à modèle", ""),
        ("Injection de consigne, directe", ""),
        ("Injection indirecte, par une donnée", ""),
        ("Contournement et jailbreak", ""),
        ("Exfiltration par une sortie", ""),
        ("Garde-fous d'entrée", ""),
        ("Garde-fous de sortie", ""),
        ("Données personnelles : détecter, masquer", ""),
        ("Secrets : portée, rotation, journalisation", ""),
        ("Permissions d'un agent : le moindre privilège", ""),
        ("Le dossier de risques, écrit et signé", ""),
    ]),
    ("Évaluation", "le rapport d'évaluation du projet", [
        ("Protocole d'évaluation : critères, métriques, verdict", ""),
        ("Jeu de référence et notation", ""),
        ("Évaluer une recherche documentaire", ""),
        ("Évaluer un agent : trajectoire, outils, résultat", ""),
        ("Hallucination et étaiement", ""),
        ("Non-régression automatisée", ""),
        ("Les outils d'évaluation, et ce qu'ils mesurent vraiment", ""),
        ("Le modèle juge, encadré", ""),
        ("Évaluation continue en production", ""),
        ("Lire une dérive", ""),
    ]),
    ("Observabilité", "les traces que la revue technique relira", [
        ("Traces : la portée, et ce qu'elle porte", ""),
        ("OpenTelemetry pour un agent", ""),
        ("Journaux utiles, journaux illisibles", ""),
        ("Mesures : qualité, latence, coût", ""),
        ("Le tableau de bord d'un agent", ""),
        ("Alertes qui réveillent, alertes qu'on ignore", ""),
        ("Expliquer une décision un mois plus tard", ""),
        ("Confidentialité des traces", ""),
        ("Conserver, archiver, effacer", ""),
    ]),
    ("Empaqueter et déployer", "le pipeline du projet", [
        ("Empaqueter et déployer par pipeline", "s16"),
        ("L'image de conteneur d'un agent", ""),
        ("Configuration par l'environnement, jamais par le code", ""),
        ("Secrets au déploiement", ""),
        ("Pipeline : tests, image, publication", ""),
        ("Environnements : essai, préproduction, production", ""),
        ("Déploiement progressif", ""),
        ("Revenir en arrière en une commande", ""),
        ("Servir un modèle local", ""),
        ("Mise à l'échelle et files d'attente", ""),
        ("Coûts d'infrastructure", ""),
        ("Le pipeline du projet, assemblé", ""),
    ]),
    ("Exploiter", "le contrat de service de l'agent", [
        ("Exploiter l'agent en production", "s17"),
        ("Le premier jour, en observation", ""),
        ("Astreinte : ce qu'on regarde d'abord", ""),
        ("Conduite d'un incident", ""),
        ("Plafond de dépense en production", ""),
        ("Limiter le débit", ""),
        ("Dégradation volontaire", ""),
        ("Bilan d'incident, sans blâme", ""),
        ("Changer de modèle en production", ""),
        ("Gouvernance des versions de modèle", ""),
        ("Le contrat de service d'un agent", ""),
        ("Ce qu'on promet à l'utilisateur, et rien de plus", ""),
    ]),
    ("Brancher le système d'information", "le dossier de mise en production", [
        ("Brancher l'agent sur un système d'information réel", "s18"),
        ("Odoo, Dolibarr, ERPNext : ce qu'ils exposent", ""),
        ("Un port, un adaptateur, deux mondes", ""),
        ("Authentification de service", ""),
        ("Écrire dans un système d'information : jamais sans trace", ""),
        ("Une période en observation, sans aucune écriture", ""),
        ("Réconcilier : l'écart et sa preuve", ""),
        ("Du bac à sable à la bascule", ""),
        ("Le dossier de mise en production", ""),
        ("Revue de la partie IV, avant la soutenance", ""),
    ]),
])

PARTIES = [("19-agents-ia-comprendre", PARTIE_I), ("20-agents-ia-construire", PARTIE_II),
           ("21-agents-ia-outiller", PARTIE_III), ("22-agents-ia-exploiter", PARTIE_IV)]

ENTETE = """\
# Agents IA : quatre sous-parcours de 65 séances

Référentiel de découpage, 27 novembre 2026. Décision prise : **quatre sous-parcours, 65 séances de
trois heures chacun**, soit 195 heures de séances par partie, 780 heures en tout, auxquelles
s'ajoutent les quatre rendus de fin de partie de 3 heures : 792 heures au total.
Le fichier d'un bloc (`06-ia-agentique.yaml`, 18 séances) devient la source de 18 de ces 260 séances.

## Ce que ce document fixe, et ce qu'il laisse ouvert

Il fixe l'ordre, les modules et le titre de chaque séance : c'est ce qui ne doit plus bouger une fois
la rédaction lancée, parce qu'une séance déplacée casse un prérequis et un jalon sans rien casser dans
le code. Il ne contient pas le contenu des séances, ni même leur portée en une ligne : celle-ci
s'écrit à l'ouverture de chaque module, quand on sait exactement ce que les séances précédentes ont
déjà dit. Chaque séance apporte, comme les dix-huit déjà livrées, son cours, son cas pratique avec
livrable, son résumé, ses astuces, ses sources vérifiées et son quiz.

Trois frontières sont à tracer à ce moment-là, sous peine de redites : mesurer une consigne (partie I)
face à évaluer un système (partie IV) ; l'instruction cachée dans une donnée (partie I) face à
l'injection indirecte (partie IV) ; et le modèle local, abordé trois fois, une fois pour l'essayer,
une fois pour le brancher derrière l'interface, une fois pour le servir en production.

### Ce que « héritée » veut dire

Une séance héritée garde son cours et son quiz, mais pas son numéro : hors la première, toutes
changent de rang, donc leur livrable (« Étape *n* : ») est renuméroté et les renvois d'une séance à
l'autre sont réécrits. Et un livrable hérité couvre souvent tout un module à lui seul (la boucle, son
état, sa reprise) : dans ce découpage, la séance héritée **ouvre** son module en version guidée, et la
séance « assemblé » qui le ferme reprend ce livrable pour l'étendre. Le comparatif des cadres, lui,
reste placé après les cadres qu'il compare. Cette reprise est un travail de rédaction, pas une copie.

Trois décisions sont prises, et un point reste ouvert :

1. **Gratuit, et décidé dans l'administration.** Les quatre parties restent gratuites : c'est la
   formation de lancement. Le passage au payant viendra, et il se décide dans l'administration, pas
   dans les fichiers : décochée sur la fiche du parcours, la case « Parcours gratuit (MOOC) » n'est
   plus recochée par la publication suivante, et une marque dit que la décision vient d'ici
   (`gratuite_administree_frappe`). Reste câblée, elle, la durée de la fenêtre d'un parcours limité :
   un mois exactement (`un_mois_apres`), ce qui ne tient pas pour 195 heures de séances. À régler
   quand une partie approchera de sa taille.
2. **Soixante-cinq séances, et les anciennes valeurs cèdent.** Le référentiel AI Engineering du
   27 novembre 2026 fixe « entre 8 et 25 leçons » par sous-parcours, et son parcours agentique en
   compte douze : c'est lui qui sera aligné sur ce découpage, pas l'inverse. Le domaine accepte une
   partie de cette taille, éprouvé par `tests/test_filiere_agents_ia.py`.
3. **Plus aucun compte dans les fiches.** Elles annonçaient trois, cinq, six et quatre séances. Un
   compte dans une fiche se périme à chaque séance ajoutée, et une fiche qui annonce soixante-cinq
   séances quand elle en porte trois ment : les fiches disent désormais le format d'une séance et
   renvoient au programme, qui est la seule source du compte.
4. **Le quiz, à trancher.** Les séances livrées portent cinq questions ; la maquette en demande six,
   avec un diagnostic de cinq questions par parcours. Le domaine impose un nombre unique par
   parcours (`questions_par_quiz`), réglable par fiche : la question est pédagogique, pas technique.

## Le projet final, qui traverse les quatre parties

| Partie | Rendu de fin de partie | Ce qu'il dépose dans le projet final |
|---|---|---|
| I | Jalon I : le registre de prompts et le plafond de coût | les consignes versionnées, le jeu d'essai, la note de coût |
| II | Jalon II : l'agent complet, de la boucle à la reprise | l'agent qui s'exécute, son état, sa reprise prouvée |
| III | Jalon III : la recherche citée et le choix de cadre | l'index documentaire, les réponses citées, la note de cadre |
| IV | Projet final et revue technique | le dossier de risques, l'évaluation, les traces, le pipeline, la mise en production |

La revue technique de la partie IV relit les trois jalons : une partie suivie seule garde donc son
rendu, et une partie suivie dans l'ordre nourrit le projet final sans travail supplémentaire.
"""


def main():
    morceaux = [ENTETE]
    for cle, (titre, rendu, modules) in PARTIES:
        seances = [(t, o) for _, _, lot in modules for t, o in lot]
        assert len(seances) == 65, (cle, len(seances))
        heritees = [o for _, o in seances if o]
        morceaux.append(f"\n## {titre}\n")
        morceaux.append(f"`{cle}.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie "
                        f"(3 h). {len(heritees)} séances héritées du bloc ({', '.join(heritees)}), "
                        f"{65 - len(heritees)} à écrire.\n")
        numero = 0
        for module, apport in ((m, a) for m, a, _ in modules):
            lot = next(lot for m, _, lot in modules if m == module)
            morceaux.append(f"\n### {module}\n")
            morceaux.append(f"*Apporte au rendu de fin de partie : {apport}.*\n\n")
            morceaux.append("| Séance | Titre | Origine |\n|---|---|---|\n")
            for t, o in lot:
                numero += 1
                morceaux.append(f"| {numero:02d} | {t} | {'héritée ' + o if o else 'à écrire'} |\n")
        morceaux.append(f"\n**Rendu de fin de partie : {rendu}.**\n")
    morceaux.append("""
## Ordre de production

La maquette du 27 novembre 2026 recommande de produire un parcours pilote en entier avant
d'industrialiser, et c'est aussi ce que la rédaction des 18 premières séances a montré : une séance
coûte son cours, son cas pratique, ses figures, son quiz et ses sources vérifiées une à une. L'ordre
retenu est donc : partie I module par module, jusqu'au jalon, avant d'ouvrir la partie II.

Chaque tranche se termine verte : fiche à jour, séances chargées par le domaine, typographie et
invariants vérifiés, et le syllabus de ce document épinglé par `tests/test_filiere_agents_ia.py`.
""")
    texte = "".join(morceaux)
    CIBLE.parent.mkdir(parents=True, exist_ok=True)
    io.open(CIBLE, "w", encoding="utf-8", newline="\r\n").write(texte)
    total = sum(1 for _, (_, _, mods) in PARTIES for _, _, lot in mods for _ in lot)
    print(CIBLE.name, len(texte.splitlines()), "lignes,", total, "seances")


if __name__ == "__main__":
    main()
