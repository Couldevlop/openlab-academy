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

## Agents IA I : comprendre et piloter un modèle de langage
`19-agents-ia-comprendre.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). 3 séances héritées du bloc (s01, s02, s03), 62 à écrire.

### Histoire et cadrage
*Apporte au rendu de fin de partie : le vocabulaire commun du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Histoire de l'IA agentique, de 1966 à aujourd'hui | héritée s01 |
| 02 | Ce qui est vraiment nouveau depuis 2022, et ce qui ne l'est pas | à écrire |
| 03 | Le vocabulaire de l'IA générative, terme par terme | à écrire |
| 04 | Panorama des familles de modèles, et à quoi chacune sert | à écrire |
| 05 | Ce qu'un modèle ne fera pas pour vous, mesures en main | à écrire |

### Dans le modèle
*Apporte au rendu de fin de partie : de quoi expliquer une sortie au lieu de la subir.*

| Séance | Titre | Origine |
|---|---|---|
| 06 | Les modèles de langage, de l'intérieur | héritée s02 |
| 07 | Le neurone, la couche, le réseau : le minimum qui sert | à écrire |
| 08 | L'attention, expliquée sans équations | à écrire |
| 09 | Le transformeur, bloc par bloc | à écrire |
| 10 | Tokenisation : comment votre texte devient des nombres | à écrire |
| 11 | Embeddings : la géométrie du sens | à écrire |
| 12 | L'échantillonnage : température, top-p, pénalités | à écrire |
| 13 | La fenêtre de contexte : ce qui entre, ce qui tombe | à écrire |
| 14 | Pourquoi un modèle hallucine, et quand c'est prévisible | à écrire |

### Écrire une consigne
*Apporte au rendu de fin de partie : les prompts du projet, versionnés.*

| Séance | Titre | Origine |
|---|---|---|
| 15 | Le prompting, pratiques qui tiennent à la mesure | héritée s03 |
| 16 | Rôle, tâche, format : l'anatomie d'une consigne | à écrire |
| 17 | Exemples dans la consigne : zéro, un, quelques | à écrire |
| 18 | Chaîne de raisonnement, et quand elle ne sert à rien | à écrire |
| 19 | Découper une consigne trop grosse | à écrire |
| 20 | Le prompt système, et ce qu'il verrouille vraiment | à écrire |
| 21 | Écrire pour un programme, pas pour un lecteur | à écrire |
| 22 | Sorties structurées et schémas validés | à écrire |
| 23 | Les consignes qui vieillissent mal, et comment les versionner | à écrire |
| 24 | Bibliothèque de prompts : rangement, nommage, revue | à écrire |

### Ingénierie de contexte
*Apporte au rendu de fin de partie : le gabarit de consigne du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 25 | Ce qu'on met dans le contexte, et ce qu'on en retire | à écrire |
| 26 | Résumer pour tenir dans la fenêtre, sans perdre le sens | à écrire |
| 27 | Mémoire courte d'une conversation, écrite à la main | à écrire |
| 28 | Des documents dans la consigne : le pas encore RAG | à écrire |
| 29 | Gabarits et interpolation sûre | à écrire |
| 30 | Données du métier dans une consigne : formats, unités, dates | à écrire |
| 31 | Francs CFA, dates et nombres : les pièges de localisation | à écrire |
| 32 | Instructions contradictoires : laquelle gagne, et pourquoi | à écrire |

### Mesurer
*Apporte au rendu de fin de partie : le jeu d'essai et le relevé de mesures du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 33 | Mesurer une consigne : jeu d'essai, attendu, verdict | à écrire |
| 34 | Construire un jeu de référence de dix cas | à écrire |
| 35 | Juger une sortie : exacte, partielle, hors sujet | à écrire |
| 36 | Le modèle juge : promesse, biais, garde-fous | à écrire |
| 37 | Comparer deux versions : écart, bruit, conclusion honnête | à écrire |
| 38 | Les mesures de consigne dans la suite de tests du dépôt | à écrire |
| 39 | Non-régression : la consigne qui marchait la semaine dernière | à écrire |
| 40 | Mesurer la fidélité à une source | à écrire |
| 41 | Mesurer le refus : ce que le modèle doit ne pas dire | à écrire |
| 42 | Lire un relevé sans se raconter d'histoires | à écrire |

### Coût et choix du modèle
*Apporte au rendu de fin de partie : la note de coût et son plafond.*

| Séance | Titre | Origine |
|---|---|---|
| 43 | Les jetons, unité de facturation | à écrire |
| 44 | Lire une grille tarifaire, et la vérifier | à écrire |
| 45 | Estimer le coût d'une exécution avant de l'écrire | à écrire |
| 46 | Plafond de dépense par exécution, par jour, par cohorte | à écrire |
| 47 | Cache de consignes, et ce qu'il change à la facture | à écrire |
| 48 | Latence : d'où elle vient, comment on la mesure | à écrire |
| 49 | Qualité, latence, coût : le triangle, chiffres en main | à écrire |
| 50 | Choisir un modèle sur des mesures, pas sur un classement | à écrire |
| 51 | Modèle distant ou modèle local : la comparaison honnête | à écrire |
| 52 | Faire tourner un petit modèle sur sa machine | à écrire |

### Au-delà du texte, et le cadre
*Apporte au rendu de fin de partie : les limites écrites noir sur blanc.*

| Séance | Titre | Origine |
|---|---|---|
| 53 | Modèles multimodaux : ce qu'on peut leur demander | à écrire |
| 54 | Lire un document scanné : ce que le modèle voit | à écrire |
| 55 | La voix et le texte : dictée, synthèse, limites | à écrire |
| 56 | Fenêtres très longues : promesses et vérifications | à écrire |
| 57 | Spécialiser un modèle : consigne, exemples ou entraînement | à écrire |
| 58 | Ce que coûte un entraînement, et pourquoi on l'évite d'abord | à écrire |
| 59 | Données personnelles dans une consigne : ce qu'on n'envoie pas | à écrire |
| 60 | Le cadre juridique minimal, avant le premier envoi | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le jalon, assemblé et défendu.*

| Séance | Titre | Origine |
|---|---|---|
| 61 | L'instruction cachée dans une donnée : la reconnaître | à écrire |
| 62 | Pourquoi une donnée ne devient jamais une consigne | à écrire |
| 63 | Le registre de prompts du projet, assemblé | à écrire |
| 64 | La note de coût du projet, calculée et défendue | à écrire |
| 65 | Revue de la partie I : relire ses mesures d'un œil neuf | à écrire |

**Rendu de fin de partie : Jalon I : le registre de prompts et le plafond de coût.**

## Agents IA II : construire un agent sans framework
`20-agents-ia-construire.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). 5 séances héritées du bloc (s04, s05, s06, s07, s08), 60 à écrire.

### Anatomie d'un agent
*Apporte au rendu de fin de partie : le dessin de l'agent avant son code.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Anatomie d'un agent IA | héritée s04 |
| 02 | Les six briques, une par une | à écrire |
| 03 | Objectif, critère d'arrêt, définition du succès | à écrire |
| 04 | L'agent et le programme : qui décide quoi | à écrire |
| 05 | Les agents qui n'en sont pas, et c'est très bien ainsi | à écrire |
| 06 | Dessiner son agent avant de l'écrire | à écrire |
| 07 | Le dépôt de départ, visite guidée | à écrire |

### Les outils
*Apporte au rendu de fin de partie : le catalogue d'outils validés.*

| Séance | Titre | Origine |
|---|---|---|
| 08 | Tool calling et boucle d'agent | héritée s05 |
| 09 | Déclarer un outil : nom, description, schéma | à écrire |
| 10 | Écrire une description d'outil que le modèle comprend | à écrire |
| 11 | Valider les arguments avant d'exécuter | à écrire |
| 12 | Les outils qui lisent, les outils qui écrivent | à écrire |
| 13 | Un outil, une responsabilité | à écrire |
| 14 | Les erreurs d'un outil, et ce que l'agent en fait | à écrire |
| 15 | Outils coûteux : quotas et garde-fous | à écrire |
| 16 | Tester un outil sans modèle | à écrire |
| 17 | Le catalogue d'outils du projet | à écrire |

### L'orchestrateur
*Apporte au rendu de fin de partie : la boucle et son journal.*

| Séance | Titre | Origine |
|---|---|---|
| 18 | L'orchestrateur sans framework | héritée s06 |
| 19 | La boucle : percevoir, décider, agir, observer | à écrire |
| 20 | Budget d'étapes et arrêt net | à écrire |
| 21 | Reconnaître l'agent qui tourne en rond | à écrire |
| 22 | Le journal des décisions | à écrire |
| 23 | Rejouer une exécution depuis son journal | à écrire |
| 24 | Planifier d'abord, exécuter ensuite | à écrire |
| 25 | Décomposer une mission en sous-tâches vérifiables | à écrire |
| 26 | Réviser un plan en cours de route | à écrire |
| 27 | L'orchestrateur du projet, assemblé | à écrire |

### Le vrai modèle
*Apporte au rendu de fin de partie : l'agent qui tourne sur un modèle réel.*

| Séance | Titre | Origine |
|---|---|---|
| 28 | Brancher un vrai modèle sur votre boucle | héritée s07 |
| 29 | Le client HTTP : délais, reprises, limites de débit | à écrire |
| 30 | Le modèle simulé, et pourquoi il reste indispensable | à écrire |
| 31 | Sorties non conformes : réparer ou refuser | à écrire |
| 32 | Flux de sortie, et l'attente côté utilisateur | à écrire |
| 33 | Appels concurrents, et ce qu'ils cassent | à écrire |
| 34 | Clés d'API : où elles vivent, où elles ne vivent pas | à écrire |
| 35 | Un modèle local derrière la même interface | à écrire |
| 36 | Changer de fournisseur sans réécrire l'agent | à écrire |

### État et reprise
*Apporte au rendu de fin de partie : le fichier d'état et la reprise prouvée.*

| Séance | Titre | Origine |
|---|---|---|
| 37 | État, mémoire et reprise sur erreur | héritée s08 |
| 38 | Ce qu'il faut écrire, et à quel moment l'écrire | à écrire |
| 39 | Idempotence : la clé qui évite le doublon | à écrire |
| 40 | Reprendre une exécution interrompue | à écrire |
| 41 | Mémoire courte : ce que l'agent garde d'un tour à l'autre | à écrire |
| 42 | Oublier : la politique de rétention | à écrire |
| 43 | Verrous : deux exécutions en même temps | à écrire |
| 44 | Fichier, base ou file : où l'on met l'état | à écrire |
| 45 | Le test qui coupe le courant | à écrire |
| 46 | L'état du projet, assemblé | à écrire |

### Fiabilité et contrôle humain
*Apporte au rendu de fin de partie : la demande de validation et ses preuves.*

| Séance | Titre | Origine |
|---|---|---|
| 47 | Les pannes d'un agent, catalogue raisonné | à écrire |
| 48 | Délais, reprises, repli | à écrire |
| 49 | Boucles de réparation : l'agent qui se corrige | à écrire |
| 50 | Validation humaine : où l'insérer | à écrire |
| 51 | Rédiger une demande de validation lisible | à écrire |
| 52 | Ce qui ne doit jamais être automatique | à écrire |
| 53 | Simuler l'action finale, et le prouver | à écrire |
| 54 | Tester un agent : ce qu'on fige, ce qu'on laisse vivre | à écrire |
| 55 | Une journalisation encore utile un mois plus tard | à écrire |
| 56 | Mesurer un agent : succès, étapes, coût | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le dépôt prêt pour un correcteur.*

| Séance | Titre | Origine |
|---|---|---|
| 57 | Lire le code de son agent comme un attaquant | à écrire |
| 58 | Le périmètre : ce que l'agent ne peut pas atteindre | à écrire |
| 59 | Bac à sable : fichiers, réseau, temps | à écrire |
| 60 | Documenter un agent pour un correcteur | à écrire |
| 61 | Le README qui fait installer en dix minutes | à écrire |
| 62 | Dix minutes sur une machine vierge : la répétition | à écrire |
| 63 | Revue croisée d'un agent | à écrire |
| 64 | Les écarts classiques du jalon II | à écrire |
| 65 | Revue de la partie II | à écrire |

**Rendu de fin de partie : Jalon II : l'agent complet, de la boucle à la reprise.**

## Agents IA III : mémoire, documents, cadres et interopérabilité
`21-agents-ia-outiller.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). 6 séances héritées du bloc (s09, s10, s11, s12, s13, s14), 59 à écrire.

### Mémoire longue et recherche écrite à la main
*Apporte au rendu de fin de partie : l'index documentaire du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Mémoire longue et recherche documentaire | héritée s09 |
| 02 | Architecture d'un RAG : ingestion, recherche, génération | à écrire |
| 03 | Lire les documents : PDF, texte, tableur | à écrire |
| 04 | Texte scanné et reconnaissance de caractères | à écrire |
| 05 | Découper un document : fixe, récursif, sémantique | à écrire |
| 06 | Métadonnées : ce qui permettra de filtrer plus tard | à écrire |
| 07 | Vectoriser un corpus | à écrire |
| 08 | Base vectorielle : créer, indexer, interroger | à écrire |
| 09 | Recherche sémantique : ce qu'elle trouve, ce qu'elle rate | à écrire |
| 10 | Recherche lexicale, et pourquoi elle revient toujours | à écrire |
| 11 | Fusionner lexical et vectoriel | à écrire |
| 12 | Reclasser les passages retenus | à écrire |

### Recherche avancée
*Apporte au rendu de fin de partie : les réponses citées et le refus sans source.*

| Séance | Titre | Origine |
|---|---|---|
| 13 | Réécrire la question avant de chercher | à écrire |
| 14 | Plusieurs requêtes pour une seule question | à écrire |
| 15 | Citer : du passage à la réponse opposable | à écrire |
| 16 | Refuser sans source | à écrire |
| 17 | Mesurer un RAG : pertinence, fidélité, exactitude | à écrire |
| 18 | Le jeu de questions de référence | à écrire |
| 19 | Permissions : qui a le droit de lire quoi | à écrire |
| 20 | Fraîcheur : réindexer sans tout refaire | à écrire |
| 21 | Graphes de connaissances | à écrire |
| 22 | Graph RAG, et quand il vaut la peine | à écrire |

### LangChain
*Apporte au rendu de fin de partie : un chemin du projet réécrit avec le cadre.*

| Séance | Titre | Origine |
|---|---|---|
| 23 | Les chaînes LangChain, et la recherche refaite avec le cadre | héritée s10 |
| 24 | Ce que le cadre apporte, ce qu'il cache | à écrire |
| 25 | Composer des chaînes | à écrire |
| 26 | Outils et agents dans LangChain | à écrire |
| 27 | La mémoire de conversation fournie par le cadre | à écrire |
| 28 | Mesurer le surcoût du cadre | à écrire |
| 29 | Migrer un chemin sans tout réécrire | à écrire |
| 30 | Quand ne pas prendre de cadre | à écrire |

### LangGraph
*Apporte au rendu de fin de partie : l'orchestrateur en graphe, mesuré.*

| Séance | Titre | Origine |
|---|---|---|
| 31 | Le même orchestrateur avec LangGraph | héritée s11 |
| 32 | État partagé, nœuds, arêtes | à écrire |
| 33 | Conditions et branches | à écrire |
| 34 | Points de reprise et exécution durable | à écrire |
| 35 | Validation humaine dans un graphe | à écrire |
| 36 | Tâches longues | à écrire |
| 37 | Observer un graphe en marche | à écrire |
| 38 | Comparer son orchestrateur et le graphe | à écrire |

### Les autres cadres
*Apporte au rendu de fin de partie : la note de choix de cadre.*

| Séance | Titre | Origine |
|---|---|---|
| 39 | CrewAI : équipes et coordinateur | à écrire |
| 40 | PydanticAI : les types d'abord | à écrire |
| 41 | Le SDK GenAI | à écrire |
| 42 | LlamaIndex : les workflows | à écrire |
| 43 | CrewAI, PydanticAI et GenAI, puis le comparatif | héritée s12 |
| 44 | Choisir, écrire la note, et s'y tenir | à écrire |
| 45 | Le coût d'un changement d'avis | à écrire |

### MCP
*Apporte au rendu de fin de partie : les outils du projet publiés en MCP.*

| Séance | Titre | Origine |
|---|---|---|
| 46 | MCP et interopérabilité | héritée s13 |
| 47 | Client, serveur, transports | à écrire |
| 48 | Outils, ressources et invites | à écrire |
| 49 | Écrire un serveur MCP | à écrire |
| 50 | Exposer les outils du projet | à écrire |
| 51 | Consommer un serveur tiers | à écrire |
| 52 | Sécurité d'un serveur MCP | à écrire |
| 53 | Versions et compatibilité | à écrire |
| 54 | Déployer un serveur MCP | à écrire |
| 55 | Tester un serveur MCP | à écrire |

### Plusieurs agents
*Apporte au rendu de fin de partie : le choix d'architecture, chiffré.*

| Séance | Titre | Origine |
|---|---|---|
| 56 | Architectures multi-agents et A2A | héritée s14 |
| 57 | Découper : quand deux agents valent mieux qu'un | à écrire |
| 58 | Le coordinateur | à écrire |
| 59 | Se parler entre agents : A2A | à écrire |
| 60 | Partager un état entre agents | à écrire |
| 61 | Mesurer le surcoût d'une équipe d'agents | à écrire |
| 62 | Les pannes propres au multi-agents | à écrire |
| 63 | Tracer une conversation d'agents | à écrire |
| 64 | Le choix d'architecture du projet | à écrire |
| 65 | Revue de la partie III | à écrire |

**Rendu de fin de partie : Jalon III : la recherche citée et le choix de cadre.**

## Agents IA IV : sécuriser, déployer et exploiter un agent
`22-agents-ia-exploiter.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). 4 séances héritées du bloc (s15, s16, s17, s18), 61 à écrire.

### Sécurité
*Apporte au rendu de fin de partie : le dossier de risques du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Sécurité, évaluation et observabilité | héritée s15 |
| 02 | Les dix risques des applications à modèle | à écrire |
| 03 | Injection de consigne, directe | à écrire |
| 04 | Injection indirecte, par une donnée | à écrire |
| 05 | Contournement et jailbreak | à écrire |
| 06 | Exfiltration par une sortie | à écrire |
| 07 | Garde-fous d'entrée | à écrire |
| 08 | Garde-fous de sortie | à écrire |
| 09 | Données personnelles : détecter, masquer | à écrire |
| 10 | Secrets : portée, rotation, journalisation | à écrire |
| 11 | Permissions d'un agent : le moindre privilège | à écrire |
| 12 | Le dossier de risques, écrit et signé | à écrire |

### Évaluation
*Apporte au rendu de fin de partie : le rapport d'évaluation du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 13 | Protocole d'évaluation : critères, métriques, verdict | à écrire |
| 14 | Jeu de référence et notation | à écrire |
| 15 | Évaluer une recherche documentaire | à écrire |
| 16 | Évaluer un agent : trajectoire, outils, résultat | à écrire |
| 17 | Hallucination et étaiement | à écrire |
| 18 | Non-régression automatisée | à écrire |
| 19 | Les outils d'évaluation, et ce qu'ils mesurent vraiment | à écrire |
| 20 | Le modèle juge, encadré | à écrire |
| 21 | Évaluation continue en production | à écrire |
| 22 | Lire une dérive | à écrire |

### Observabilité
*Apporte au rendu de fin de partie : les traces que la revue technique relira.*

| Séance | Titre | Origine |
|---|---|---|
| 23 | Traces : la portée, et ce qu'elle porte | à écrire |
| 24 | OpenTelemetry pour un agent | à écrire |
| 25 | Journaux utiles, journaux illisibles | à écrire |
| 26 | Mesures : qualité, latence, coût | à écrire |
| 27 | Le tableau de bord d'un agent | à écrire |
| 28 | Alertes qui réveillent, alertes qu'on ignore | à écrire |
| 29 | Expliquer une décision un mois plus tard | à écrire |
| 30 | Confidentialité des traces | à écrire |
| 31 | Conserver, archiver, effacer | à écrire |

### Empaqueter et déployer
*Apporte au rendu de fin de partie : le pipeline du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 32 | Empaqueter et déployer par pipeline | héritée s16 |
| 33 | L'image de conteneur d'un agent | à écrire |
| 34 | Configuration par l'environnement, jamais par le code | à écrire |
| 35 | Secrets au déploiement | à écrire |
| 36 | Pipeline : tests, image, publication | à écrire |
| 37 | Environnements : essai, préproduction, production | à écrire |
| 38 | Déploiement progressif | à écrire |
| 39 | Revenir en arrière en une commande | à écrire |
| 40 | Servir un modèle local | à écrire |
| 41 | Mise à l'échelle et files d'attente | à écrire |
| 42 | Coûts d'infrastructure | à écrire |
| 43 | Le pipeline du projet, assemblé | à écrire |

### Exploiter
*Apporte au rendu de fin de partie : le contrat de service de l'agent.*

| Séance | Titre | Origine |
|---|---|---|
| 44 | Exploiter l'agent en production | héritée s17 |
| 45 | Le premier jour, en observation | à écrire |
| 46 | Astreinte : ce qu'on regarde d'abord | à écrire |
| 47 | Conduite d'un incident | à écrire |
| 48 | Plafond de dépense en production | à écrire |
| 49 | Limiter le débit | à écrire |
| 50 | Dégradation volontaire | à écrire |
| 51 | Bilan d'incident, sans blâme | à écrire |
| 52 | Changer de modèle en production | à écrire |
| 53 | Gouvernance des versions de modèle | à écrire |
| 54 | Le contrat de service d'un agent | à écrire |
| 55 | Ce qu'on promet à l'utilisateur, et rien de plus | à écrire |

### Brancher le système d'information
*Apporte au rendu de fin de partie : le dossier de mise en production.*

| Séance | Titre | Origine |
|---|---|---|
| 56 | Brancher l'agent sur un système d'information réel | héritée s18 |
| 57 | Odoo, Dolibarr, ERPNext : ce qu'ils exposent | à écrire |
| 58 | Un port, un adaptateur, deux mondes | à écrire |
| 59 | Authentification de service | à écrire |
| 60 | Écrire dans un système d'information : jamais sans trace | à écrire |
| 61 | Une période en observation, sans aucune écriture | à écrire |
| 62 | Réconcilier : l'écart et sa preuve | à écrire |
| 63 | Du bac à sable à la bascule | à écrire |
| 64 | Le dossier de mise en production | à écrire |
| 65 | Revue de la partie IV, avant la soutenance | à écrire |

**Rendu de fin de partie : Projet final et revue technique.**

## Ordre de production

La maquette du 27 novembre 2026 recommande de produire un parcours pilote en entier avant
d'industrialiser, et c'est aussi ce que la rédaction des 18 premières séances a montré : une séance
coûte son cours, son cas pratique, ses figures, son quiz et ses sources vérifiées une à une. L'ordre
retenu est donc : partie I module par module, jusqu'au jalon, avant d'ouvrir la partie II.

Chaque tranche se termine verte : fiche à jour, séances chargées par le domaine, typographie et
invariants vérifiés, et le syllabus de ce document épinglé par `tests/test_filiere_agents_ia.py`.
