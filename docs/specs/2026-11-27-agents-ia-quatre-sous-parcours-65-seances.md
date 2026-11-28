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

## Référentiel de compétences

Repris de la maquette. Chaque séance annonce en ouverture la compétence qu'elle sert.

| Code | Compétence | Partie | Évaluée par |
|---|---|---|---|
| C1 | Expliquer le fonctionnement d'un modèle de langage et en choisir un selon des critères de qualité, de coût, de latence et de souveraineté | I | Jalon I |
| C2 | Concevoir, versionner et tester des consignes et des sorties structurées | I | Jalon I |
| C3 | Intégrer plusieurs fournisseurs de modèles derrière une abstraction commune, avec suivi des coûts | I | Jalon I |
| C4 | Implémenter une boucle agentique avec appels d'outils, planification et gestion d'erreurs, sans aucun cadre | II | Jalon II |
| C5 | Persister et reprendre l'état d'exécution d'un agent | II | Jalon II |
| C6 | Construire une chaîne d'ingestion documentaire et une recherche augmentée aux réponses sourcées | III | Jalon III |
| C7 | Orchestrer plusieurs agents avec un cadre, et exposer des outils en MCP | III | Jalon III |
| C8 | Évaluer un agent avec un jeu de tests et des mesures automatisées | IV | Projet final |
| C9 | Sécuriser un agent : permissions, garde-fous, validation humaine, conformité des données | IV | Projet final |
| C10 | Déployer, observer et exploiter un agent en production | IV | Projet final |

## Architecture cible, et la partie qui livre chaque couche

La plateforme du projet final se lit en six couches. Chacune est livrée par une partie identifiée, ce qui rend la progression lisible pour l'apprenant comme pour une entreprise cliente.

| Couche | Partie | Modules |
|---|---|---|
| Canaux d'accès : web, conversation, API, courriel | IV | Backend et API |
| Orchestrateur central : planifier, router, coordonner, superviser | II et III | Boucle Think Act Observe, Planification, Orchestration multi-agents |
| Couche modèles : client multi-modèles, consignes versionnées, plafond de coûts | I | APIs LLM et multi-modèles, Coûts latence et qualité |
| Catalogue d'agents : quatre obligatoires, deux au choix | transversale | Function calling, Document engineering, RAG, Human in the loop |
| Outils et intégrations : base relationnelle, base vectorielle, documents, serveurs MCP | II et III | Function calling, Embeddings, Interopérabilité et MCP |
| Socle entreprise : sécurité, conformité, observabilité, audit, performance | IV | Sécurité, Docker et observabilité, Fiabilité et exploitation |

## Catalogue d'agents du projet final

Quatre agents obligatoires, deux au choix pour la mention la plus haute. Le catalogue de la maquette est exprimé sur le fil rouge du recouvrement : rien n'est jamais envoyé, l'action finale reste une simulation locale.

| Agent | Statut | Capacité démontrée | Modules sources |
|---|---|---|---|
| Interrogation chiffrée du portefeuille | obligatoire | question en langue naturelle, requête en lecture seule, réponse chiffrée et requête affichée | II, Function calling · IV, Sécurité |
| Documents et contrats | obligatoire | analyse d'un contrat, extraction des clauses, réponse sourcée | III, Document engineering · III, RAG |
| Assistant interne | obligatoire | réponse à un collègue, avec mémoire et citations | III, Embeddings · III, RAG |
| Du fichier à la donnée | obligatoire | fichier non structuré, objet validé, écriture simulée | I, Sorties structurées · III, Document engineering |
| Enchaînement métier | au choix | suite d'actions métier soumise à approbation humaine | II, Planification · IV, Human in the loop |
| Canal supplémentaire | au choix | même agent, atteint par un autre canal que le web | I, APIs · IV, Backend et API |

## Agents IA I : comprendre et piloter un modèle de langage
`19-agents-ia-comprendre.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). Six modules de contenu, titrés d'après la maquette, et la fermeture. 3 séances héritées du bloc (s01, s02, s03), 62 à écrire.

### Comprendre les LLM
*Apporte au rendu de fin de partie : le vocabulaire commun du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Histoire de l'IA agentique, de 1966 à aujourd'hui | héritée s01 |
| 02 | Ce qui est vraiment nouveau depuis 2022, et ce qui ne l'est pas | à écrire |
| 03 | Le vocabulaire de l'IA générative, terme par terme | à écrire |
| 04 | Les modèles de langage, de l'intérieur | héritée s02 |
| 05 | Le neurone, la couche, le réseau : le minimum qui sert | à écrire |
| 06 | L'attention, expliquée sans équations | à écrire |
| 07 | Le transformeur, bloc par bloc | à écrire |
| 08 | Pré-entraînement, alignement et RLHF : les trois temps d'un modèle | à écrire |
| 09 | Panorama des familles de modèles, propriétaires et ouvertes | à écrire |
| 10 | Pourquoi un modèle hallucine, et quand c'est prévisible | à écrire |

### Tokenisation, contexte et génération
*Apporte au rendu de fin de partie : de quoi expliquer une sortie au lieu de la subir.*

| Séance | Titre | Origine |
|---|---|---|
| 11 | Tokenisation : comment votre texte devient des nombres | à écrire |
| 12 | Compter ses jetons, en français et en anglais | à écrire |
| 13 | Embeddings : la géométrie du sens | à écrire |
| 14 | La fenêtre de contexte : ce qui entre, ce qui tombe | à écrire |
| 15 | L'information perdue au milieu, et comment le vérifier | à écrire |
| 16 | Décodage autorégressif : le texte se fabrique jeton par jeton | à écrire |
| 17 | Ce qu'on met dans le contexte, et ce qu'on en retire | à écrire |
| 18 | Résumer pour tenir dans la fenêtre, sans perdre le sens | à écrire |
| 19 | Mémoire courte d'une conversation, écrite à la main | à écrire |
| 20 | Ce qu'un modèle ne fera pas pour vous, mesures en main | à écrire |

### Prompt engineering
*Apporte au rendu de fin de partie : les prompts du projet, versionnés.*

| Séance | Titre | Origine |
|---|---|---|
| 21 | Le prompting, pratiques qui tiennent à la mesure | héritée s03 |
| 22 | Rôle, tâche, format : l'anatomie d'une consigne | à écrire |
| 23 | Exemples dans la consigne : zéro, un, quelques | à écrire |
| 24 | Chaîne de raisonnement, et quand elle ne sert à rien | à écrire |
| 25 | Découper une consigne trop grosse | à écrire |
| 26 | Le prompt système, et ce qu'il verrouille vraiment | à écrire |
| 27 | Écrire pour un programme, pas pour un lecteur | à écrire |
| 28 | Gabarits et interpolation sûre | à écrire |
| 29 | Les consignes qui vieillissent mal, et comment les versionner | à écrire |
| 30 | Bibliothèque de prompts : rangement, nommage, tests de non-régression | à écrire |

### Paramètres d'inférence et sorties structurées
*Apporte au rendu de fin de partie : le contrat de sortie du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 31 | L'échantillonnage : température, top-p, pénalités | à écrire |
| 32 | Longueur maximale, séquences d'arrêt et graine | à écrire |
| 33 | Déterminisme : ce qu'on peut reproduire, et ce qu'on ne peut pas | à écrire |
| 34 | Mesurer la variance : cinq réglages, cinquante appels | à écrire |
| 35 | Sorties structurées et schémas validés | à écrire |
| 36 | JSON Schema et Pydantic : décrire, valider, réparer | à écrire |
| 37 | Extraire une facture en objet validé | à écrire |
| 38 | Quand le modèle refuse de produire la forme demandée | à écrire |
| 39 | Données du métier dans une consigne : formats, unités, dates | à écrire |
| 40 | Francs CFA, dates et nombres : les pièges de localisation | à écrire |

### APIs LLM et multi-modèles
*Apporte au rendu de fin de partie : le client multi-modèles du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 41 | Appeler un modèle par son API : la première requête | à écrire |
| 42 | Le client HTTP : délais, reprises, limites de débit | à écrire |
| 43 | Clés d'API : où elles vivent, où elles ne vivent pas | à écrire |
| 44 | Une interface commune pour plusieurs fournisseurs | à écrire |
| 45 | OpenAI, Anthropic, Gemini : les mêmes idées, trois dialectes | à écrire |
| 46 | Un modèle ouvert chez soi : Llama ou Qwen avec Ollama | à écrire |
| 47 | Souveraineté des données : ce qui sort de la machine, ce qui reste | à écrire |
| 48 | Flux de sortie, et l'attente côté utilisateur | à écrire |
| 49 | Bascule automatique quand un fournisseur tombe | à écrire |
| 50 | Changer de fournisseur sans réécrire son code | à écrire |

### Coûts, latence et qualité
*Apporte au rendu de fin de partie : la note de coût, son plafond et le jeu d'essai.*

| Séance | Titre | Origine |
|---|---|---|
| 51 | Les jetons, unité de facturation | à écrire |
| 52 | Lire une grille tarifaire, et la vérifier | à écrire |
| 53 | Estimer le coût d'une exécution avant de l'écrire | à écrire |
| 54 | Plafond de dépense par exécution, par jour, par cohorte | à écrire |
| 55 | Cache de consignes, et ce qu'il change à la facture | à écrire |
| 56 | Latence : d'où elle vient, comment on la mesure | à écrire |
| 57 | Routage par complexité : le petit modèle d'abord | à écrire |
| 58 | Qualité, latence, coût : le triangle, chiffres en main | à écrire |
| 59 | Le jeu d'essai de référence : trente cas, et le verdict | à écrire |
| 60 | Lire un relevé sans se raconter d'histoires | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le jalon, assemblé et défendu.*

| Séance | Titre | Origine |
|---|---|---|
| 61 | Mesurer une consigne : jeu d'essai, attendu, verdict | à écrire |
| 62 | Comparer deux versions : écart, bruit, conclusion honnête | à écrire |
| 63 | L'instruction cachée dans une donnée : la reconnaître | à écrire |
| 64 | Le registre de prompts du projet, assemblé | à écrire |
| 65 | La note de coût du projet, calculée et défendue | à écrire |

**Rendu de fin de partie : Jalon I : le registre de prompts et le plafond de coût.**

## Agents IA II : construire un agent sans framework
`20-agents-ia-construire.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). Six modules de contenu, titrés d'après la maquette, et la fermeture. 5 séances héritées du bloc (s04, s05, s06, s07, s08), 60 à écrire.

### Anatomie d'un agent IA
*Apporte au rendu de fin de partie : le dessin de l'agent avant son code.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Anatomie d'un agent IA | héritée s04 |
| 02 | Les six briques, une par une | à écrire |
| 03 | Objectif, critère d'arrêt, définition du succès | à écrire |
| 04 | L'agent et le programme : qui décide quoi | à écrire |
| 05 | Workflow déterministe ou agent autonome : la frontière | à écrire |
| 06 | Les agents qui n'en sont pas, et c'est très bien ainsi | à écrire |
| 07 | Les quatre conditions qui justifient un agent | à écrire |
| 08 | Degrés d'autonomie, du chatbot au système multi-agent | à écrire |
| 09 | Dessiner son agent avant de l'écrire | à écrire |
| 10 | Le dépôt de départ, visite guidée | à écrire |

### Function calling et outils
*Apporte au rendu de fin de partie : le catalogue d'outils validés.*

| Séance | Titre | Origine |
|---|---|---|
| 11 | Tool calling et boucle d'agent | héritée s05 |
| 12 | Déclarer un outil : nom, description, schéma | à écrire |
| 13 | Écrire une description d'outil que le modèle comprend | à écrire |
| 14 | Valider les arguments avant d'exécuter | à écrire |
| 15 | Les outils qui lisent, les outils qui écrivent | à écrire |
| 16 | Un outil, une responsabilité | à écrire |
| 17 | Les erreurs d'un outil, et ce que l'agent en fait | à écrire |
| 18 | Appels d'outils en parallèle | à écrire |
| 19 | Interroger une base en langage naturel : l'outil SQL en lecture seule | à écrire |
| 20 | Le catalogue d'outils du projet | à écrire |

### Boucle Think, Act, Observe
*Apporte au rendu de fin de partie : la boucle et son journal.*

| Séance | Titre | Origine |
|---|---|---|
| 21 | L'orchestrateur sans framework | héritée s06 |
| 22 | La boucle : percevoir, décider, agir, observer | à écrire |
| 23 | Le patron ReAct, et d'où il vient | à écrire |
| 24 | L'historique de messages, d'un tour à l'autre | à écrire |
| 25 | Budget d'étapes et arrêt net | à écrire |
| 26 | Reconnaître l'agent qui tourne en rond | à écrire |
| 27 | Le journal des décisions, et comment rejouer une exécution | à écrire |
| 28 | Brancher un vrai modèle sur votre boucle | héritée s07 |
| 29 | Le modèle simulé, et pourquoi il reste indispensable | à écrire |
| 30 | La boucle du projet, assemblée | à écrire |

### Planification et décomposition
*Apporte au rendu de fin de partie : le plan révisable du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 31 | Planifier d'abord, exécuter ensuite | à écrire |
| 32 | Décomposer une mission en sous-tâches vérifiables | à écrire |
| 33 | Un plan typé, et non une liste de phrases | à écrire |
| 34 | Dépendances entre tâches, et ordre d'exécution | à écrire |
| 35 | Réviser un plan en cours de route | à écrire |
| 36 | Décomposition hiérarchique : le plan qui contient des plans | à écrire |
| 37 | Sorties non conformes : réparer ou refuser | à écrire |
| 38 | Quand le plan coûte plus cher que l'exécution | à écrire |
| 39 | Mesurer un plan : étapes utiles, étapes perdues | à écrire |
| 40 | Le planificateur du projet, assemblé | à écrire |

### Erreurs, limites et reprise
*Apporte au rendu de fin de partie : la preuve de résistance aux pannes.*

| Séance | Titre | Origine |
|---|---|---|
| 41 | Les pannes d'un agent, catalogue raisonné | à écrire |
| 42 | Délais et dépassements : le temps comme limite dure | à écrire |
| 43 | Reprises avec attente croissante | à écrire |
| 44 | Repli : ce qu'on fait quand la reprise ne suffit pas | à écrire |
| 45 | Appels concurrents, et ce qu'ils cassent | à écrire |
| 46 | Idempotence : la clé qui évite le doublon | à écrire |
| 47 | Budget d'itérations et budget de dépense | à écrire |
| 48 | Boucles de réparation : l'agent qui se corrige | à écrire |
| 49 | Injecter des pannes, et prouver la résistance | à écrire |
| 50 | Le bac à sable : fichiers, réseau, temps | à écrire |

### État d'exécution et persistance
*Apporte au rendu de fin de partie : le fichier d'état et la reprise prouvée.*

| Séance | Titre | Origine |
|---|---|---|
| 51 | État, mémoire et reprise sur erreur | héritée s08 |
| 52 | Ce qu'il faut écrire, et à quel moment l'écrire | à écrire |
| 53 | Points de contrôle après chaque étape | à écrire |
| 54 | Reprendre une exécution interrompue | à écrire |
| 55 | Ce qui se persiste, ce qui se recalcule | à écrire |
| 56 | Mémoire courte : ce que l'agent garde d'un tour à l'autre | à écrire |
| 57 | Oublier : la politique de rétention | à écrire |
| 58 | Verrous : deux exécutions en même temps | à écrire |
| 59 | Fichier, base ou file : où l'on met l'état | à écrire |
| 60 | Le test qui coupe le courant | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le dépôt prêt pour un correcteur.*

| Séance | Titre | Origine |
|---|---|---|
| 61 | Validation humaine : où l'insérer, en version minimale | à écrire |
| 62 | Documenter un agent pour un correcteur | à écrire |
| 63 | Le README qui fait installer en dix minutes | à écrire |
| 64 | Dix minutes sur une machine vierge : la répétition | à écrire |
| 65 | Revue de la partie II, et les écarts classiques du jalon | à écrire |

**Rendu de fin de partie : Jalon II : l'agent complet, de la boucle à la reprise.**

## Agents IA III : mémoire, documents, cadres et interopérabilité
`21-agents-ia-outiller.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). Six modules de contenu, titrés d'après la maquette, et la fermeture. 6 séances héritées du bloc (s09, s10, s11, s12, s13, s14), 59 à écrire.

### Embeddings et mémoire vectorielle
*Apporte au rendu de fin de partie : la mémoire longue du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Mémoire longue et recherche documentaire | héritée s09 |
| 02 | Trois mémoires, trois durées de vie | à écrire |
| 03 | Vectoriser un corpus | à écrire |
| 04 | Base vectorielle : créer, indexer, interroger | à écrire |
| 05 | Qdrant et pgvector : deux façons de ranger des vecteurs | à écrire |
| 06 | L'index HNSW, et ce qu'il échange contre la vitesse | à écrire |
| 07 | Recherche sémantique : ce qu'elle trouve, ce qu'elle rate | à écrire |
| 08 | Mémoire épisodique et mémoire sémantique | à écrire |
| 09 | Rappeler les préférences d'un utilisateur entre deux sessions | à écrire |
| 10 | Oublier sur demande, et le prouver | à écrire |

### Document engineering et ingestion
*Apporte au rendu de fin de partie : le corpus du projet, ingéré et versionné.*

| Séance | Titre | Origine |
|---|---|---|
| 11 | Architecture d'un RAG : ingestion, recherche, génération | à écrire |
| 12 | Lire les documents : PDF, texte, tableur | à écrire |
| 13 | Texte scanné et reconnaissance de caractères | à écrire |
| 14 | Les tableaux d'un document, et pourquoi ils résistent | à écrire |
| 15 | Découper un document : fixe, récursif, sémantique | à écrire |
| 16 | Métadonnées : ce qui permettra de filtrer plus tard | à écrire |
| 17 | Dédoublonner un corpus | à écrire |
| 18 | Du fichier à l'objet validé : extraction structurée | à écrire |
| 19 | Mesurer la qualité d'une ingestion | à écrire |
| 20 | Le corpus du projet, ingéré et versionné | à écrire |

### RAG et réponses sourcées
*Apporte au rendu de fin de partie : les réponses citées et le refus sans source.*

| Séance | Titre | Origine |
|---|---|---|
| 21 | Recherche lexicale, et pourquoi elle revient toujours | à écrire |
| 22 | Fusionner lexical et vectoriel | à écrire |
| 23 | Reclasser les passages retenus | à écrire |
| 24 | Réécrire la question avant de chercher | à écrire |
| 25 | Plusieurs requêtes pour une seule question | à écrire |
| 26 | Citer : du passage à la réponse opposable | à écrire |
| 27 | Refuser sans source | à écrire |
| 28 | Mesurer un RAG : pertinence, fidélité, exactitude | à écrire |
| 29 | Permissions : qui a le droit de lire quoi | à écrire |
| 30 | Fraîcheur : réindexer sans tout refaire | à écrire |

### Frameworks : LangGraph, LangChain, LlamaIndex
*Apporte au rendu de fin de partie : la note de choix de cadre.*

| Séance | Titre | Origine |
|---|---|---|
| 31 | Les chaînes LangChain, et la recherche refaite avec le cadre | héritée s10 |
| 32 | Composer des chaînes, outils et agents dans LangChain | à écrire |
| 33 | Le même orchestrateur avec LangGraph | héritée s11 |
| 34 | État partagé, nœuds, arêtes conditionnelles | à écrire |
| 35 | Points de reprise et exécution durable dans un graphe | à écrire |
| 36 | LlamaIndex : index, moteurs de requête et workflows | à écrire |
| 37 | CrewAI, PydanticAI et GenAI, puis le comparatif | héritée s12 |
| 38 | Mesurer le surcoût d'un cadre | à écrire |
| 39 | Quand ne pas prendre de cadre, et migrer sans tout réécrire | à écrire |
| 40 | La note de choix de cadre du projet | à écrire |

### Interopérabilité et MCP
*Apporte au rendu de fin de partie : les outils du projet publiés en MCP.*

| Séance | Titre | Origine |
|---|---|---|
| 41 | MCP et interopérabilité | héritée s13 |
| 42 | Client, serveur, transports | à écrire |
| 43 | Outils, ressources et invites | à écrire |
| 44 | Écrire un serveur MCP | à écrire |
| 45 | Exposer les outils du projet | à écrire |
| 46 | Consommer un serveur tiers | à écrire |
| 47 | Sécurité d'un serveur MCP | à écrire |
| 48 | Authentification et cycle de vie d'une session | à écrire |
| 49 | Versions, compatibilité et déploiement d'un serveur MCP | à écrire |
| 50 | Tester un serveur MCP, et le faire consommer par deux clients | à écrire |

### Orchestration multi-agents
*Apporte au rendu de fin de partie : le choix d'architecture, chiffré.*

| Séance | Titre | Origine |
|---|---|---|
| 51 | Architectures multi-agents et A2A | héritée s14 |
| 52 | Découper : quand deux agents valent mieux qu'un | à écrire |
| 53 | Le superviseur, et le contrat qu'il passe | à écrire |
| 54 | Routage, délégation et passage de main | à écrire |
| 55 | Partager un état entre agents | à écrire |
| 56 | Critères de terminaison d'une équipe | à écrire |
| 57 | Se parler entre agents : A2A | à écrire |
| 58 | Les pannes propres au multi-agents | à écrire |
| 59 | Mesurer le surcoût d'une équipe d'agents | à écrire |
| 60 | L'orchestrateur et ses trois agents spécialisés | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le jalon, assemblé et défendu.*

| Séance | Titre | Origine |
|---|---|---|
| 61 | Graphes de connaissances, et Graph RAG quand il vaut la peine | à écrire |
| 62 | Le jeu de questions de référence, porté à cinquante cas | à écrire |
| 63 | Tracer une conversation d'agents | à écrire |
| 64 | Le choix d'architecture du projet, chiffré | à écrire |
| 65 | Revue de la partie III | à écrire |

**Rendu de fin de partie : Jalon III : la recherche citée et le choix de cadre.**

## Agents IA IV : sécuriser, déployer et exploiter un agent
`22-agents-ia-exploiter.yaml` — 65 séances de 3 h, soit 195 h, plus le rendu de fin de partie (3 h). Six modules de contenu, titrés d'après la maquette, et la fermeture. 4 séances héritées du bloc (s15, s16, s17, s18), 61 à écrire.

### Évaluation et tests
*Apporte au rendu de fin de partie : le rapport d'évaluation du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 01 | Sécurité, évaluation et observabilité | héritée s15 |
| 02 | Protocole d'évaluation : critères, métriques, verdict | à écrire |
| 03 | Jeu de référence et notation, porté à cent cas | à écrire |
| 04 | Juger une sortie : exacte, partielle, hors sujet | à écrire |
| 05 | Le modèle juge, encadré | à écrire |
| 06 | Évaluer une recherche documentaire | à écrire |
| 07 | Évaluer un agent : trajectoire, outils, résultat | à écrire |
| 08 | Hallucination et étaiement | à écrire |
| 09 | Non-régression automatisée dans la chaîne d'intégration | à écrire |
| 10 | Les outils d'évaluation, et ce qu'ils mesurent vraiment | à écrire |

### Sécurité, permissions et garde-fous
*Apporte au rendu de fin de partie : le dossier de risques du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 11 | Les dix risques des applications à modèle | à écrire |
| 12 | Injection de consigne, directe | à écrire |
| 13 | Injection indirecte, par une donnée | à écrire |
| 14 | Contournement et jailbreak | à écrire |
| 15 | Exfiltration par une sortie | à écrire |
| 16 | Garde-fous d'entrée et garde-fous de sortie | à écrire |
| 17 | Permissions d'un agent : le moindre privilège, outil par outil | à écrire |
| 18 | Durcir l'outil SQL : lecture seule, et rien d'autre | à écrire |
| 19 | Données personnelles : détecter, masquer, et le cadre juridique | à écrire |
| 20 | Campagne d'attaques, et le dossier de risques signé | à écrire |

### Human in the loop
*Apporte au rendu de fin de partie : le circuit d'approbation et sa piste d'audit.*

| Séance | Titre | Origine |
|---|---|---|
| 21 | Validation humaine : où l'insérer | à écrire |
| 22 | Classer les actions par criticité | à écrire |
| 23 | Rédiger une demande de validation lisible | à écrire |
| 24 | Interrompre, attendre, reprendre | à écrire |
| 25 | La file d'approbation | à écrire |
| 26 | Ce qui ne doit jamais être automatique | à écrire |
| 27 | Déléguer une approbation, et la tracer | à écrire |
| 28 | La piste d'audit : qui a décidé quoi, et quand | à écrire |
| 29 | Simuler l'action finale, et le prouver | à écrire |
| 30 | Le circuit d'approbation du projet | à écrire |

### Backend et API
*Apporte au rendu de fin de partie : l'API multicanale du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 31 | Une porte d'entrée HTTP pour un agent | à écrire |
| 32 | FastAPI et Pydantic : la requête validée | à écrire |
| 33 | Authentification : OAuth2 et jetons | à écrire |
| 34 | Quotas, limitation de débit et abus | à écrire |
| 35 | Flux de sortie en HTTP | à écrire |
| 36 | Tâches longues en arrière-plan | à écrire |
| 37 | Un webhook entrant, et le canal courriel | à écrire |
| 38 | Plusieurs canaux, une seule porte | à écrire |
| 39 | Documenter son API, et la faire essayer | à écrire |
| 40 | L'API du projet, assemblée | à écrire |

### Docker, déploiement et observabilité
*Apporte au rendu de fin de partie : le pipeline et les traces du projet.*

| Séance | Titre | Origine |
|---|---|---|
| 41 | Empaqueter et déployer par pipeline | héritée s16 |
| 42 | L'image de conteneur d'un agent | à écrire |
| 43 | Configuration par l'environnement, jamais par le code | à écrire |
| 44 | Secrets au déploiement | à écrire |
| 45 | Pipeline : tests, image, publication | à écrire |
| 46 | Environnements, déploiement progressif et retour arrière | à écrire |
| 47 | Traces : la portée, et ce qu'elle porte | à écrire |
| 48 | OpenTelemetry pour un agent | à écrire |
| 49 | Le tableau de bord d'un agent : qualité, latence, coût | à écrire |
| 50 | Confidentialité des traces, et leur conservation | à écrire |

### Fiabilité et exploitation
*Apporte au rendu de fin de partie : le contrat de service de l'agent.*

| Séance | Titre | Origine |
|---|---|---|
| 51 | Exploiter l'agent en production | héritée s17 |
| 52 | Le premier jour, en observation | à écrire |
| 53 | Astreinte : ce qu'on regarde d'abord | à écrire |
| 54 | Conduite d'un incident, et bilan sans blâme | à écrire |
| 55 | Plafond de dépense en production, et limitation de débit | à écrire |
| 56 | Dégradation volontaire | à écrire |
| 57 | Cache sémantique et routage de modèles | à écrire |
| 58 | Mise à l'échelle et files d'attente | à écrire |
| 59 | Test de charge, et le contrat de service | à écrire |
| 60 | Changer de modèle en production, sans surprise | à écrire |

### Fermeture de la partie
*Apporte au rendu de fin de partie : le dossier de mise en production.*

| Séance | Titre | Origine |
|---|---|---|
| 61 | Brancher l'agent sur un système d'information réel | héritée s18 |
| 62 | Odoo, Dolibarr, ERPNext : un port, un adaptateur, deux mondes | à écrire |
| 63 | Une période en observation, sans aucune écriture | à écrire |
| 64 | Le dossier de mise en production | à écrire |
| 65 | Revue de la partie IV, avant la soutenance | à écrire |

**Rendu de fin de partie : Projet final et revue technique.**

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
