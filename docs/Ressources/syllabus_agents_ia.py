# -*- coding: utf-8 -*-
"""Écrit le syllabus des quatre sous-parcours Agents IA, 65 séances de 3 h chacun.

Les numéros sont calculés, jamais écrits à la main : un syllabus où l'on compte les séances soi-même
se périme à la première insertion. Le script échoue si une partie n'en compte pas 65, si elle n'a pas
six modules de contenu plus une fermeture, ou si les dix-huit séances du bloc ne sont pas toutes
replacées.

Découpage des modules aligné le 28 novembre 2026 sur la maquette « Agents IA Engineering » : ses
vingt-quatre séances de 7 h sont nos vingt-quatre modules, chacun de dix séances de 3 h.
"""
import io
import pathlib

RACINE = pathlib.Path(__file__).resolve().parents[2]
CIBLE = RACINE / "docs" / "specs" / "2026-11-27-agents-ia-quatre-sous-parcours-65-seances.md"

# (titre du module, apport au jalon, [(titre de séance, origine)])
# origine : "" pour une séance à écrire, "sNN" pour une séance héritée du fichier d'un bloc.
# Les six premiers modules d'une partie portent le titre d'une séance de la maquette ; le septième
# est la fermeture, qui prépare le rendu de fin de partie.
PARTIE_I = ("Agents IA I : comprendre et piloter un modèle de langage",
            "Jalon I : le registre de prompts et le plafond de coût", [
    ("Comprendre les LLM", "le vocabulaire commun du projet", [
        ("Histoire de l'IA agentique, de 1966 à aujourd'hui", "s01"),
        ("Ce qui est vraiment nouveau depuis 2022, et ce qui ne l'est pas", ""),
        ("Le vocabulaire de l'IA générative, terme par terme", ""),
        ("Les modèles de langage, de l'intérieur", "s02"),
        ("Le neurone, la couche, le réseau : le minimum qui sert", ""),
        ("L'attention, expliquée sans équations", ""),
        ("Le transformeur, bloc par bloc", ""),
        ("Pré-entraînement, alignement et RLHF : les trois temps d'un modèle", ""),
        ("Panorama des familles de modèles, propriétaires et ouvertes", ""),
        ("Pourquoi un modèle hallucine, et quand c'est prévisible", ""),
    ]),
    ("Tokenisation, contexte et génération", "de quoi expliquer une sortie au lieu de la subir", [
        ("Tokenisation : comment votre texte devient des nombres", ""),
        ("Compter ses jetons, en français et en anglais", ""),
        ("Embeddings : la géométrie du sens", ""),
        ("La fenêtre de contexte : ce qui entre, ce qui tombe", ""),
        ("L'information perdue au milieu, et comment le vérifier", ""),
        ("Décodage autorégressif : le texte se fabrique jeton par jeton", ""),
        ("Ce qu'on met dans le contexte, et ce qu'on en retire", ""),
        ("Résumer pour tenir dans la fenêtre, sans perdre le sens", ""),
        ("Mémoire courte d'une conversation, écrite à la main", ""),
        ("Ce qu'un modèle ne fera pas pour vous, mesures en main", ""),
    ]),
    ("Prompt engineering", "les prompts du projet, versionnés", [
        ("Le prompting, pratiques qui tiennent à la mesure", "s03"),
        ("Rôle, tâche, format : l'anatomie d'une consigne", ""),
        ("Exemples dans la consigne : zéro, un, quelques", ""),
        ("Chaîne de raisonnement, et quand elle ne sert à rien", ""),
        ("Découper une consigne trop grosse", ""),
        ("Le prompt système, et ce qu'il verrouille vraiment", ""),
        ("Écrire pour un programme, pas pour un lecteur", ""),
        ("Gabarits et interpolation sûre", ""),
        ("Les consignes qui vieillissent mal, et comment les versionner", ""),
        ("Bibliothèque de prompts : rangement, nommage, tests de non-régression", ""),
    ]),
    ("Paramètres d'inférence et sorties structurées", "le contrat de sortie du projet", [
        ("L'échantillonnage : température, top-p, pénalités", ""),
        ("Longueur maximale, séquences d'arrêt et graine", ""),
        ("Déterminisme : ce qu'on peut reproduire, et ce qu'on ne peut pas", ""),
        ("Mesurer la variance : cinq réglages, cinquante appels", ""),
        ("Sorties structurées et schémas validés", ""),
        ("JSON Schema et Pydantic : décrire, valider, réparer", ""),
        ("Extraire une facture en objet validé", ""),
        ("Quand le modèle refuse de produire la forme demandée", ""),
        ("Données du métier dans une consigne : formats, unités, dates", ""),
        ("Francs CFA, dates et nombres : les pièges de localisation", ""),
    ]),
    ("APIs LLM et multi-modèles", "le client multi-modèles du projet", [
        ("Appeler un modèle par son API : la première requête", ""),
        ("Le client HTTP : délais, reprises, limites de débit", ""),
        ("Clés d'API : où elles vivent, où elles ne vivent pas", ""),
        ("Une interface commune pour plusieurs fournisseurs", ""),
        ("OpenAI, Anthropic, Gemini : les mêmes idées, trois dialectes", ""),
        ("Un modèle ouvert chez soi : Llama ou Qwen avec Ollama", ""),
        ("Souveraineté des données : ce qui sort de la machine, ce qui reste", ""),
        ("Flux de sortie, et l'attente côté utilisateur", ""),
        ("Bascule automatique quand un fournisseur tombe", ""),
        ("Changer de fournisseur sans réécrire son code", ""),
    ]),
    ("Coûts, latence et qualité", "la note de coût, son plafond et le jeu d'essai", [
        ("Les jetons, unité de facturation", ""),
        ("Lire une grille tarifaire, et la vérifier", ""),
        ("Estimer le coût d'une exécution avant de l'écrire", ""),
        ("Plafond de dépense par exécution, par jour, par cohorte", ""),
        ("Cache de consignes, et ce qu'il change à la facture", ""),
        ("Latence : d'où elle vient, comment on la mesure", ""),
        ("Routage par complexité : le petit modèle d'abord", ""),
        ("Qualité, latence, coût : le triangle, chiffres en main", ""),
        ("Le jeu d'essai de référence : trente cas, et le verdict", ""),
        ("Lire un relevé sans se raconter d'histoires", ""),
    ]),
    ("Fermeture de la partie", "le jalon, assemblé et défendu", [
        ("Mesurer une consigne : jeu d'essai, attendu, verdict", ""),
        ("Comparer deux versions : écart, bruit, conclusion honnête", ""),
        ("L'instruction cachée dans une donnée : la reconnaître", ""),
        ("Le registre de prompts du projet, assemblé", ""),
        ("La note de coût du projet, calculée et défendue", ""),
    ]),
])

PARTIE_II = ("Agents IA II : construire un agent sans framework",
             "Jalon II : l'agent complet, de la boucle à la reprise", [
    ("Anatomie d'un agent IA", "le dessin de l'agent avant son code", [
        ("Anatomie d'un agent IA", "s04"),
        ("Les six briques, une par une", ""),
        ("Objectif, critère d'arrêt, définition du succès", ""),
        ("L'agent et le programme : qui décide quoi", ""),
        ("Workflow déterministe ou agent autonome : la frontière", ""),
        ("Les agents qui n'en sont pas, et c'est très bien ainsi", ""),
        ("Les quatre conditions qui justifient un agent", ""),
        ("Degrés d'autonomie, du chatbot au système multi-agent", ""),
        ("Dessiner son agent avant de l'écrire", ""),
        ("Le dépôt de départ, visite guidée", ""),
    ]),
    ("Function calling et outils", "le catalogue d'outils validés", [
        ("Tool calling et boucle d'agent", "s05"),
        ("Déclarer un outil : nom, description, schéma", ""),
        ("Écrire une description d'outil que le modèle comprend", ""),
        ("Valider les arguments avant d'exécuter", ""),
        ("Les outils qui lisent, les outils qui écrivent", ""),
        ("Un outil, une responsabilité", ""),
        ("Les erreurs d'un outil, et ce que l'agent en fait", ""),
        ("Appels d'outils en parallèle", ""),
        ("Interroger une base en langage naturel : l'outil SQL en lecture seule", ""),
        ("Le catalogue d'outils du projet", ""),
    ]),
    ("Boucle Think, Act, Observe", "la boucle et son journal", [
        ("L'orchestrateur sans framework", "s06"),
        ("La boucle : percevoir, décider, agir, observer", ""),
        ("Le patron ReAct, et d'où il vient", ""),
        ("L'historique de messages, d'un tour à l'autre", ""),
        ("Budget d'étapes et arrêt net", ""),
        ("Reconnaître l'agent qui tourne en rond", ""),
        ("Le journal des décisions, et comment rejouer une exécution", ""),
        ("Brancher un vrai modèle sur votre boucle", "s07"),
        ("Le modèle simulé, et pourquoi il reste indispensable", ""),
        ("La boucle du projet, assemblée", ""),
    ]),
    ("Planification et décomposition", "le plan révisable du projet", [
        ("Planifier d'abord, exécuter ensuite", ""),
        ("Décomposer une mission en sous-tâches vérifiables", ""),
        ("Un plan typé, et non une liste de phrases", ""),
        ("Dépendances entre tâches, et ordre d'exécution", ""),
        ("Réviser un plan en cours de route", ""),
        ("Décomposition hiérarchique : le plan qui contient des plans", ""),
        ("Sorties non conformes : réparer ou refuser", ""),
        ("Quand le plan coûte plus cher que l'exécution", ""),
        ("Mesurer un plan : étapes utiles, étapes perdues", ""),
        ("Le planificateur du projet, assemblé", ""),
    ]),
    ("Erreurs, limites et reprise", "la preuve de résistance aux pannes", [
        ("Les pannes d'un agent, catalogue raisonné", ""),
        ("Délais et dépassements : le temps comme limite dure", ""),
        ("Reprises avec attente croissante", ""),
        ("Repli : ce qu'on fait quand la reprise ne suffit pas", ""),
        ("Appels concurrents, et ce qu'ils cassent", ""),
        ("Idempotence : la clé qui évite le doublon", ""),
        ("Budget d'itérations et budget de dépense", ""),
        ("Boucles de réparation : l'agent qui se corrige", ""),
        ("Injecter des pannes, et prouver la résistance", ""),
        ("Le bac à sable : fichiers, réseau, temps", ""),
    ]),
    ("État d'exécution et persistance", "le fichier d'état et la reprise prouvée", [
        ("État, mémoire et reprise sur erreur", "s08"),
        ("Ce qu'il faut écrire, et à quel moment l'écrire", ""),
        ("Points de contrôle après chaque étape", ""),
        ("Reprendre une exécution interrompue", ""),
        ("Ce qui se persiste, ce qui se recalcule", ""),
        ("Mémoire courte : ce que l'agent garde d'un tour à l'autre", ""),
        ("Oublier : la politique de rétention", ""),
        ("Verrous : deux exécutions en même temps", ""),
        ("Fichier, base ou file : où l'on met l'état", ""),
        ("Le test qui coupe le courant", ""),
    ]),
    ("Fermeture de la partie", "le dépôt prêt pour un correcteur", [
        ("Validation humaine : où l'insérer, en version minimale", ""),
        ("Documenter un agent pour un correcteur", ""),
        ("Le README qui fait installer en dix minutes", ""),
        ("Dix minutes sur une machine vierge : la répétition", ""),
        ("Revue de la partie II, et les écarts classiques du jalon", ""),
    ]),
])

PARTIE_III = ("Agents IA III : mémoire, documents, cadres et interopérabilité",
              "Jalon III : la recherche citée et le choix de cadre", [
    ("Embeddings et mémoire vectorielle", "la mémoire longue du projet", [
        ("Mémoire longue et recherche documentaire", "s09"),
        ("Trois mémoires, trois durées de vie", ""),
        ("Vectoriser un corpus", ""),
        ("Base vectorielle : créer, indexer, interroger", ""),
        ("Qdrant et pgvector : deux façons de ranger des vecteurs", ""),
        ("L'index HNSW, et ce qu'il échange contre la vitesse", ""),
        ("Recherche sémantique : ce qu'elle trouve, ce qu'elle rate", ""),
        ("Mémoire épisodique et mémoire sémantique", ""),
        ("Rappeler les préférences d'un utilisateur entre deux sessions", ""),
        ("Oublier sur demande, et le prouver", ""),
    ]),
    ("Document engineering et ingestion", "le corpus du projet, ingéré et versionné", [
        ("Architecture d'un RAG : ingestion, recherche, génération", ""),
        ("Lire les documents : PDF, texte, tableur", ""),
        ("Texte scanné et reconnaissance de caractères", ""),
        ("Les tableaux d'un document, et pourquoi ils résistent", ""),
        ("Découper un document : fixe, récursif, sémantique", ""),
        ("Métadonnées : ce qui permettra de filtrer plus tard", ""),
        ("Dédoublonner un corpus", ""),
        ("Du fichier à l'objet validé : extraction structurée", ""),
        ("Mesurer la qualité d'une ingestion", ""),
        ("Le corpus du projet, ingéré et versionné", ""),
    ]),
    ("RAG et réponses sourcées", "les réponses citées et le refus sans source", [
        ("Recherche lexicale, et pourquoi elle revient toujours", ""),
        ("Fusionner lexical et vectoriel", ""),
        ("Reclasser les passages retenus", ""),
        ("Réécrire la question avant de chercher", ""),
        ("Plusieurs requêtes pour une seule question", ""),
        ("Citer : du passage à la réponse opposable", ""),
        ("Refuser sans source", ""),
        ("Mesurer un RAG : pertinence, fidélité, exactitude", ""),
        ("Permissions : qui a le droit de lire quoi", ""),
        ("Fraîcheur : réindexer sans tout refaire", ""),
    ]),
    ("Frameworks : LangGraph, LangChain, LlamaIndex", "la note de choix de cadre", [
        ("Les chaînes LangChain, et la recherche refaite avec le cadre", "s10"),
        ("Composer des chaînes, outils et agents dans LangChain", ""),
        ("Le même orchestrateur avec LangGraph", "s11"),
        ("État partagé, nœuds, arêtes conditionnelles", ""),
        ("Points de reprise et exécution durable dans un graphe", ""),
        ("LlamaIndex : index, moteurs de requête et workflows", ""),
        ("CrewAI, PydanticAI et GenAI, puis le comparatif", "s12"),
        ("Mesurer le surcoût d'un cadre", ""),
        ("Quand ne pas prendre de cadre, et migrer sans tout réécrire", ""),
        ("La note de choix de cadre du projet", ""),
    ]),
    ("Interopérabilité et MCP", "les outils du projet publiés en MCP", [
        ("MCP et interopérabilité", "s13"),
        ("Client, serveur, transports", ""),
        ("Outils, ressources et invites", ""),
        ("Écrire un serveur MCP", ""),
        ("Exposer les outils du projet", ""),
        ("Consommer un serveur tiers", ""),
        ("Sécurité d'un serveur MCP", ""),
        ("Authentification et cycle de vie d'une session", ""),
        ("Versions, compatibilité et déploiement d'un serveur MCP", ""),
        ("Tester un serveur MCP, et le faire consommer par deux clients", ""),
    ]),
    ("Orchestration multi-agents", "le choix d'architecture, chiffré", [
        ("Architectures multi-agents et A2A", "s14"),
        ("Découper : quand deux agents valent mieux qu'un", ""),
        ("Le superviseur, et le contrat qu'il passe", ""),
        ("Routage, délégation et passage de main", ""),
        ("Partager un état entre agents", ""),
        ("Critères de terminaison d'une équipe", ""),
        ("Se parler entre agents : A2A", ""),
        ("Les pannes propres au multi-agents", ""),
        ("Mesurer le surcoût d'une équipe d'agents", ""),
        ("L'orchestrateur et ses trois agents spécialisés", ""),
    ]),
    ("Fermeture de la partie", "le jalon, assemblé et défendu", [
        ("Graphes de connaissances, et Graph RAG quand il vaut la peine", ""),
        ("Le jeu de questions de référence, porté à cinquante cas", ""),
        ("Tracer une conversation d'agents", ""),
        ("Le choix d'architecture du projet, chiffré", ""),
        ("Revue de la partie III", ""),
    ]),
])

PARTIE_IV = ("Agents IA IV : sécuriser, déployer et exploiter un agent",
             "Projet final et revue technique", [
    ("Évaluation et tests", "le rapport d'évaluation du projet", [
        ("Sécurité, évaluation et observabilité", "s15"),
        ("Protocole d'évaluation : critères, métriques, verdict", ""),
        ("Jeu de référence et notation, porté à cent cas", ""),
        ("Juger une sortie : exacte, partielle, hors sujet", ""),
        ("Le modèle juge, encadré", ""),
        ("Évaluer une recherche documentaire", ""),
        ("Évaluer un agent : trajectoire, outils, résultat", ""),
        ("Hallucination et étaiement", ""),
        ("Non-régression automatisée dans la chaîne d'intégration", ""),
        ("Les outils d'évaluation, et ce qu'ils mesurent vraiment", ""),
    ]),
    ("Sécurité, permissions et garde-fous", "le dossier de risques du projet", [
        ("Les dix risques des applications à modèle", ""),
        ("Injection de consigne, directe", ""),
        ("Injection indirecte, par une donnée", ""),
        ("Contournement et jailbreak", ""),
        ("Exfiltration par une sortie", ""),
        ("Garde-fous d'entrée et garde-fous de sortie", ""),
        ("Permissions d'un agent : le moindre privilège, outil par outil", ""),
        ("Durcir l'outil SQL : lecture seule, et rien d'autre", ""),
        ("Données personnelles : détecter, masquer, et le cadre juridique", ""),
        ("Campagne d'attaques, et le dossier de risques signé", ""),
    ]),
    ("Human in the loop", "le circuit d'approbation et sa piste d'audit", [
        ("Validation humaine : où l'insérer", ""),
        ("Classer les actions par criticité", ""),
        ("Rédiger une demande de validation lisible", ""),
        ("Interrompre, attendre, reprendre", ""),
        ("La file d'approbation", ""),
        ("Ce qui ne doit jamais être automatique", ""),
        ("Déléguer une approbation, et la tracer", ""),
        ("La piste d'audit : qui a décidé quoi, et quand", ""),
        ("Simuler l'action finale, et le prouver", ""),
        ("Le circuit d'approbation du projet", ""),
    ]),
    ("Backend et API", "l'API multicanale du projet", [
        ("Une porte d'entrée HTTP pour un agent", ""),
        ("FastAPI et Pydantic : la requête validée", ""),
        ("Authentification : OAuth2 et jetons", ""),
        ("Quotas, limitation de débit et abus", ""),
        ("Flux de sortie en HTTP", ""),
        ("Tâches longues en arrière-plan", ""),
        ("Un webhook entrant, et le canal courriel", ""),
        ("Plusieurs canaux, une seule porte", ""),
        ("Documenter son API, et la faire essayer", ""),
        ("L'API du projet, assemblée", ""),
    ]),
    ("Docker, déploiement et observabilité", "le pipeline et les traces du projet", [
        ("Empaqueter et déployer par pipeline", "s16"),
        ("L'image de conteneur d'un agent", ""),
        ("Configuration par l'environnement, jamais par le code", ""),
        ("Secrets au déploiement", ""),
        ("Pipeline : tests, image, publication", ""),
        ("Environnements, déploiement progressif et retour arrière", ""),
        ("Traces : la portée, et ce qu'elle porte", ""),
        ("OpenTelemetry pour un agent", ""),
        ("Le tableau de bord d'un agent : qualité, latence, coût", ""),
        ("Confidentialité des traces, et leur conservation", ""),
    ]),
    ("Fiabilité et exploitation", "le contrat de service de l'agent", [
        ("Exploiter l'agent en production", "s17"),
        ("Le premier jour, en observation", ""),
        ("Astreinte : ce qu'on regarde d'abord", ""),
        ("Conduite d'un incident, et bilan sans blâme", ""),
        ("Plafond de dépense en production, et limitation de débit", ""),
        ("Dégradation volontaire", ""),
        ("Cache sémantique et routage de modèles", ""),
        ("Mise à l'échelle et files d'attente", ""),
        ("Test de charge, et le contrat de service", ""),
        ("Changer de modèle en production, sans surprise", ""),
    ]),
    ("Fermeture de la partie", "le dossier de mise en production", [
        ("Brancher l'agent sur un système d'information réel", "s18"),
        ("Odoo, Dolibarr, ERPNext : un port, un adaptateur, deux mondes", ""),
        ("Une période en observation, sans aucune écriture", ""),
        ("Le dossier de mise en production", ""),
        ("Revue de la partie IV, avant la soutenance", ""),
    ]),
])

PARTIES = [("19-agents-ia-comprendre", PARTIE_I), ("20-agents-ia-construire", PARTIE_II),
           ("21-agents-ia-outiller", PARTIE_III), ("22-agents-ia-exploiter", PARTIE_IV)]

# Référentiel de compétences de la maquette : code, intitulé, partie, ce qui l'évalue.
COMPETENCES = [
    ("C1", "Expliquer le fonctionnement d'un modèle de langage et en choisir un selon des critères "
           "de qualité, de coût, de latence et de souveraineté", "I", "Jalon I"),
    ("C2", "Concevoir, versionner et tester des consignes et des sorties structurées", "I", "Jalon I"),
    ("C3", "Intégrer plusieurs fournisseurs de modèles derrière une abstraction commune, avec suivi "
           "des coûts", "I", "Jalon I"),
    ("C4", "Implémenter une boucle agentique avec appels d'outils, planification et gestion "
           "d'erreurs, sans aucun cadre", "II", "Jalon II"),
    ("C5", "Persister et reprendre l'état d'exécution d'un agent", "II", "Jalon II"),
    ("C6", "Construire une chaîne d'ingestion documentaire et une recherche augmentée aux réponses "
           "sourcées", "III", "Jalon III"),
    ("C7", "Orchestrer plusieurs agents avec un cadre, et exposer des outils en MCP", "III",
     "Jalon III"),
    ("C8", "Évaluer un agent avec un jeu de tests et des mesures automatisées", "IV",
     "Projet final"),
    ("C9", "Sécuriser un agent : permissions, garde-fous, validation humaine, conformité des "
           "données", "IV", "Projet final"),
    ("C10", "Déployer, observer et exploiter un agent en production", "IV", "Projet final"),
]

# Architecture cible de la plateforme, en six couches (maquette, page 6) : couche, partie qui la
# livre, modules concernés.
COUCHES = [
    ("Canaux d'accès : web, conversation, API, courriel", "IV", "Backend et API"),
    ("Orchestrateur central : planifier, router, coordonner, superviser",
     "II et III", "Boucle Think Act Observe, Planification, Orchestration multi-agents"),
    ("Couche modèles : client multi-modèles, consignes versionnées, plafond de coûts", "I",
     "APIs LLM et multi-modèles, Coûts latence et qualité"),
    ("Catalogue d'agents : quatre obligatoires, deux au choix", "transversale",
     "Function calling, Document engineering, RAG, Human in the loop"),
    ("Outils et intégrations : base relationnelle, base vectorielle, documents, serveurs MCP",
     "II et III", "Function calling, Embeddings, Interopérabilité et MCP"),
    ("Socle entreprise : sécurité, conformité, observabilité, audit, performance", "IV",
     "Sécurité, Docker et observabilité, Fiabilité et exploitation"),
]

# Catalogue d'agents du projet final, exprimé sur le fil rouge du recouvrement.
CATALOGUE = [
    ("Interrogation chiffrée du portefeuille", "obligatoire",
     "question en langue naturelle, requête en lecture seule, réponse chiffrée et requête affichée",
     "II, Function calling · IV, Sécurité"),
    ("Documents et contrats", "obligatoire",
     "analyse d'un contrat, extraction des clauses, réponse sourcée",
     "III, Document engineering · III, RAG"),
    ("Assistant interne", "obligatoire",
     "réponse à un collègue, avec mémoire et citations",
     "III, Embeddings · III, RAG"),
    ("Du fichier à la donnée", "obligatoire",
     "fichier non structuré, objet validé, écriture simulée",
     "I, Sorties structurées · III, Document engineering"),
    ("Enchaînement métier", "au choix",
     "suite d'actions métier soumise à approbation humaine",
     "II, Planification · IV, Human in the loop"),
    ("Canal supplémentaire", "au choix",
     "même agent, atteint par un autre canal que le web",
     "I, APIs · IV, Backend et API"),
]

ENTETE = """\
# Agents IA : quatre sous-parcours de 65 séances

Référentiel de découpage, 27 novembre 2026, modules alignés sur la maquette le 28 novembre 2026.
Décision maintenue : **quatre sous-parcours, 65 séances de trois heures chacun**, soit 195 heures de
séances par partie, 780 heures en tout, auxquelles s'ajoutent les quatre rendus de fin de partie de
3 heures : 792 heures au total.
Le fichier d'un bloc (`06-ia-agentique.yaml`, 18 séances) devient la source de 18 de ces 260 séances.

## Ce que la maquette du 27 novembre a changé ici

`docs/OpenLab_Academy_Maquette_Agents_IA_Engineering.pdf` décrit le même parcours en quatre
sous-parcours de **six séances de 7 heures**, soit vingt-quatre séances. Ce n'est pas un autre
programme, c'est le même, à un autre grain : **une séance de 7 h de la maquette est un module de ce
document**, et un module porte dix séances de 3 h. Les deux documents disent donc la même chose, et
la maquette fixe désormais le titre et l'ordre des vingt-quatre modules.

Quatre apports de la maquette sont repris tels quels : le référentiel de compétences C1 à C10,
l'architecture cible en six couches, le catalogue d'agents du projet final, et les manques qu'elle
nomme (interrogation d'une base en lecture seule, paramètres d'inférence et variance, lecture de
documents scannés, trois niveaux de reprise distincts, file d'approbation et piste d'audit, API
multicanale). Chacun a désormais sa séance.

Quatre arbitrages ont été rendus le 28 novembre 2026, et ils ne se rouvrent pas :

1. **Le fil rouge reste l'agent de recouvrement.** Le catalogue d'agents de la maquette s'exprime
   dessus ; le canal courriel reste un appel entrant simulé, jamais un envoi.
2. **Deux formats sur une même fiche.** Même contenu et même découpage : autoformation gratuite de
   3 h par séance pour le lancement, cohorte encadrée de 7 h par module pour la version payante.
3. **Le quiz passe à six questions fixes.** Le seuil de 5 sur 6 de la maquette s'applique. La banque
   de dix-huit questions avec tirage aléatoire demande un développement du LMS : elle est remise.
4. **Le projet final livré est conservé, et la plateforme de la maquette devient un second terrain,
   au choix.** « Projet final et revue technique », l'agent de recouvrement assisté et contrôlé,
   reste le terrain par défaut : sa grille sur 100, ses cinq contrôles éliminatoires, ses six
   exigences et ses sept livrables ne changent pas. L'« AI Enterprise Operations Platform » de la
   maquette est ouverte en option à qui veut présenter un orchestrateur et un catalogue plutôt qu'un
   cas d'usage. **Une seule grille note les deux** : elle ne connaît pas le terrain, elle demande une
   boucle bornée, des outils sous contrat, un état qui reprend, une recherche qui cite, une action
   qui attend un accord, des traces et un registre. L'option n'ouvre droit à aucun point de plus,
   impose de monter son propre jeu de données, et s'annonce avant de commencer. Les contrôles
   éliminatoires priment sur la mention : un projet qui en rate un ne se rattrape par aucun agent de
   catalogue. Le choix est posé dans la section « Deux terrains possibles, une seule grille » du
   projet final.

## Ce que ce document fixe, et ce qu'il laisse ouvert

Il fixe l'ordre, les modules et le titre de chaque séance : c'est ce qui ne doit plus bouger une fois
la rédaction lancée, parce qu'une séance déplacée casse un prérequis et un jalon sans rien casser dans
le code. Il ne contient pas le contenu des séances, ni même leur portée en une ligne : celle-ci
s'écrit à l'ouverture de chaque module, quand on sait exactement ce que les séances précédentes ont
déjà dit. Chaque séance apporte, comme les dix-huit déjà livrées, son cours, son cas pratique avec
livrable, son résumé, ses astuces, ses sources vérifiées et son quiz de six questions.

Trois frontières sont à tracer à ce moment-là, sous peine de redites : mesurer une consigne (partie I)
face à évaluer un système (partie IV) ; l'instruction cachée dans une donnée (partie I) face à
l'injection indirecte (partie IV) ; et le modèle ouvert auto-hébergé, abordé deux fois, une fois
pour le brancher derrière l'interface commune (partie I) et une fois pour le servir en production
(partie IV).

### Ce que « héritée » veut dire

Une séance héritée garde son cours et son quiz, mais pas son numéro : hors la première, toutes
changent de rang, donc leur livrable (« Étape *n* : ») est renuméroté et les renvois d'une séance à
l'autre sont réécrits. Et un livrable hérité couvre souvent tout un module à lui seul (la boucle, son
état, sa reprise) : dans ce découpage, la séance héritée **ouvre** son module en version guidée, et la
séance « assemblé » qui le ferme reprend ce livrable pour l'étendre. Le comparatif des cadres, lui,
reste placé après les cadres qu'il compare. Cette reprise est un travail de rédaction, pas une copie.

Aucune séance héritée ne change de partie, et leur ordre reste celui du bloc : elles se citent l'une
l'autre, et le script refuse un découpage qui les désordonne. Deux modules sont donc pris dans
l'ordre inverse de celui de la maquette, et c'est voulu : les outils avant la boucle en partie II
(la séance 5 du bloc écrit les outils que la séance 7 présente au modèle), et MCP avant les
multi-agents en partie III (la séance 14 renvoie à ce que la séance 13 a dit d'A2A).

Deux séances héritées changent de rôle : l'abstraction multi-fournisseurs, que la maquette place en
partie I, y est écrite à neuf, et la séance 7 du bloc la branche ensuite sur la boucle en partie II ;
le système d'information réel, séance 18 du bloc, ferme la partie IV au lieu d'ouvrir un module.

Deux points restent ouverts :

1. **Gratuit, et décidé dans l'administration.** Les quatre parties restent gratuites : c'est la
   formation de lancement. Le passage au payant viendra, et il se décide dans l'administration, pas
   dans les fichiers : décochée sur la fiche du parcours, la case « Parcours gratuit (MOOC) » n'est
   plus recochée par la publication suivante, et une marque dit que la décision vient d'ici
   (`gratuite_administree_frappe`). Reste câblée, elle, la durée de la fenêtre d'un parcours limité :
   un mois exactement (`un_mois_apres`), ce qui ne tient pas pour 195 heures de séances. À régler
   quand une partie approchera de sa taille.
2. **Le diagnostic de cinq questions par partie**, que la maquette demande avant chaque sous-parcours,
   n'a pas d'emplacement dans le domaine. À chiffrer avant de promettre.

## Le projet final, qui traverse les quatre parties

| Partie | Rendu de fin de partie | Ce qu'il dépose dans le projet final |
|---|---|---|
| I | Jalon I : le registre de prompts et le plafond de coût | les consignes versionnées, le client multi-modèles, le jeu d'essai, la note de coût |
| II | Jalon II : l'agent complet, de la boucle à la reprise | l'agent qui s'exécute, ses outils, son plan, son état, sa reprise prouvée |
| III | Jalon III : la recherche citée et le choix de cadre | l'index documentaire, les réponses citées, les outils en MCP, la note de cadre |
| IV | Projet final et revue technique | le dossier de risques, l'évaluation, l'approbation humaine, l'API, les traces, le pipeline, la mise en production |

La revue technique de la partie IV relit les trois jalons : une partie suivie seule garde donc son
rendu, et une partie suivie dans l'ordre nourrit le projet final sans travail supplémentaire.
"""


def bloc_competences():
    lignes = ["\n## Référentiel de compétences\n\n",
              "Repris de la maquette. Chaque séance annonce en ouverture la compétence qu'elle "
              "sert.\n\n",
              "| Code | Compétence | Partie | Évaluée par |\n|---|---|---|---|\n"]
    for code, libelle, partie, evaluee in COMPETENCES:
        lignes.append(f"| {code} | {libelle} | {partie} | {evaluee} |\n")
    return "".join(lignes)


def bloc_couches():
    lignes = ["\n## Architecture cible, et la partie qui livre chaque couche\n\n",
              "La plateforme du projet final se lit en six couches. Chacune est livrée par une "
              "partie identifiée, ce qui rend la progression lisible pour l'apprenant comme pour "
              "une entreprise cliente.\n\n",
              "| Couche | Partie | Modules |\n|---|---|---|\n"]
    for couche, partie, modules in COUCHES:
        lignes.append(f"| {couche} | {partie} | {modules} |\n")
    return "".join(lignes)


def bloc_catalogue():
    lignes = ["\n## Catalogue d'agents du projet final\n\n",
              "Quatre agents obligatoires, deux au choix pour la mention la plus haute. Le "
              "catalogue de la maquette est exprimé sur le fil rouge du recouvrement : rien n'est "
              "jamais envoyé, l'action finale reste une simulation locale.\n\n",
              "| Agent | Statut | Capacité démontrée | Modules sources |\n|---|---|---|---|\n"]
    for agent, statut, capacite, modules in CATALOGUE:
        lignes.append(f"| {agent} | {statut} | {capacite} | {modules} |\n")
    return "".join(lignes)


def main():
    morceaux = [ENTETE, bloc_competences(), bloc_couches(), bloc_catalogue()]
    bloc_total = []
    for cle, (titre, rendu, modules) in PARTIES:
        seances = [(t, o) for _, _, lot in modules for t, o in lot]
        assert len(seances) == 65, (cle, len(seances))
        assert len(modules) == 7, (cle, "six modules de contenu plus la fermeture", len(modules))
        assert modules[-1][0] == "Fermeture de la partie", (cle, modules[-1][0])
        heritees = [o for _, o in seances if o]
        assert heritees == sorted(heritees), (cle, "les séances héritées gardent l'ordre du bloc, "
                                              "parce qu'elles se citent l'une l'autre", heritees)
        bloc_total.extend(heritees)
        morceaux.append(f"\n## {titre}\n")
        morceaux.append(f"`{cle}.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie "
                        f"(3 h). Six modules de contenu, titrés d'après la maquette, et la fermeture. "
                        f"{len(heritees)} séances héritées du bloc ({', '.join(heritees)}), "
                        f"{65 - len(heritees)} à écrire.\n")
        numero = 0
        for module, apport, lot in modules:
            morceaux.append(f"\n### {module}\n")
            morceaux.append(f"*Apporte au rendu de fin de partie : {apport}.*\n\n")
            morceaux.append("| Séance | Titre | Origine |\n|---|---|---|\n")
            for t, o in lot:
                numero += 1
                morceaux.append(f"| {numero:02d} | {t} | {'héritée ' + o if o else 'à écrire'} |\n")
        morceaux.append(f"\n**Rendu de fin de partie : {rendu}.**\n")
    attendu = [f"s{n:02d}" for n in range(1, 19)]
    assert sorted(bloc_total) == attendu, ("les 18 séances du bloc doivent être replacées une fois",
                                           sorted(bloc_total))
    morceaux.append("""
## Ordre de production

La maquette du 27 novembre 2026 recommande de produire un parcours pilote en entier avant
d'industrialiser, et c'est aussi ce que la rédaction des 18 premières séances a montré : une séance
coûte son cours, son cas pratique, ses figures, son quiz et ses sources vérifiées une à une. L'ordre
retenu est donc : partie I module par module, jusqu'au jalon, avant d'ouvrir la partie II.

Avant le premier module, trois travaux de cadrage que la maquette impose et qui ne sont pas des
séances : le passage des quiz livrés de cinq à six questions, les quatre grilles de jalon pondérées,
et l'entreprise fictive du projet final (corpus documentaire, base de données, API métier simulée).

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
