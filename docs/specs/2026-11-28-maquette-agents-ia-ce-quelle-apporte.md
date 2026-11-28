# La maquette « Agents IA Engineering » : ce qu'elle apporte au parcours de lancement

Analyse du 28 novembre 2026.

**Sources lues.** `docs/OpenLab_Academy_Maquette_Agents_IA_Engineering.pdf` (23 pages, 27 novembre
2026, avec la figure de l'architecture cible en page 6). `docs/LMS/` : la maquette AI Engineering au
format Word (13 sous-parcours, gabarit de leçon en 11 rubriques, modèle de données du LMS, règles
éditoriales des sources), l'index des documentations de référence, les treize illustrations de
projets, celle du Capstone et la maquette visuelle de l'écran de leçon.

Le `.gitignore` du dépôt exclut `*.docx` et `*.png` : **le document Word, les quatorze illustrations
et l'archive ne sont pas versionnés**, seuls le `README.txt` et `SOURCES_ET_LIENS.md` le sont. Ce
qu'ils apportent est donc restitué ici, et le PDF de la maquette, lui, est au dépôt.

**Ce que ce document n'est pas.** Il ne redéfinit pas le découpage. Celui-ci reste celui du
27 novembre : quatre sous-parcours de 65 séances de 3 h. La maquette décrit le même parcours à un
autre grain, ses 24 séances de 7 h étant nos 24 modules, et c'est à ce titre qu'elle a été versée
dans `2026-11-27-agents-ia-quatre-sous-parcours-65-seances.md`, qui reste la référence du découpage.

---

## 1. Ce que nous avons, mesuré

`06-ia-agentique.yaml` est le parcours de lancement (`TITRE_LANCEMENT`,
`domain/reglages.py:11`), et la source des quatre sous-parcours.

| Mesure | Valeur |
|---|---|
| Séances | 18, plus un projet final (`capstone`) |
| Lignes de YAML | 12 643 |
| Sections de cours | 300, de 10 à 25 par séance |
| Quiz | 5 questions par séance, 90 au total |
| Travaux pratiques, livrable, mise en situation | 18 sur 18 |
| Figures référencées | 111 noms distincts, toutes présentes |
| Archives de code | 17 séances sur 18 |
| Vidéos | 0 |
| Renvois « séance *n* » dans la prose | 124 |
| Livrables numérotés « Étape *n* : » | 18 |

Les quatre sous-parcours `19` à `22` sont **générés** par `docs/Ressources/decouper_agents_ia.py` :
séances recopiées ligne par ligne, en-têtes et trois jalons écrits dans le script,
`tests/test_filiere_agents_ia.py` refusant le découpage dès que les deux copies diffèrent. La filière
est déclarée dans `data/filieres/agents-ia.yaml`. Toute correction passe par le bloc, puis par le
script.

Rapporté au référentiel, le livré couvre **18 séances sur 260**, et il ouvre 18 des 24 modules.

---

## 2. Ce que la maquette apporte, et où c'est versé

| Apport | Était-ce là ? | Versé dans |
|---|---|---|
| Titre et ordre des 24 modules | non, nos modules étaient 28 et nommés autrement | les six modules de chaque partie du référentiel |
| Référentiel de compétences C1 à C10 | absent | section « Référentiel de compétences » du référentiel |
| Architecture cible en six couches, chaque couche rattachée à une partie | absent | section « Architecture cible » |
| Catalogue d'agents du projet final, 4 obligatoires et 2 au choix | absent | section « Catalogue d'agents », exprimé sur le recouvrement, **ajouté** au projet final livré et non substitué |
| Grilles de jalon pondérées (critère, attendu, poids) | jalons écrits, sans grille chiffrée | à écrire, travail de cadrage avant le premier module |
| Quiz de 6 questions, seuil 5 sur 6 | 5 questions, et un seuil de 100 % | arbitrage rendu : 6 questions fixes. `questions_par_quiz`, `score_min` et `tentatives_max` sont des champs **du parcours** (`domain/parcours.py:369-379`), pas du site : seul le parcours Agents IA change. Il faut `questions_par_quiz: 6` et `score_min: 83`, sinon le seuil reste à 100 % |
| Trois tentatives par quiz | déjà là : `tentatives_max: 3`, posé sur `max_attempts` du LMS | rien à faire ; c'est la **remise à zéro toutes les 24 h** qui n'existe pas |
| Diagnostic de 5 questions avant chaque partie | absent | resté ouvert, à chiffrer dans le domaine |
| Gabarit de leçon en 8 rubriques | 6 rubriques, résumé, astuces et sources en fin de cours | les objectifs ouvrent déjà la première section ; les prérequis restent à sortir |
| Entreprise fictive : corpus, base de données, API métier | 12 factures fictives | travail de cadrage avant le premier module |

### Les manques que la maquette nomme, et leur séance

| Manque | Séance qui le traite désormais |
|---|---|
| Interrogation d'une base en langue naturelle, en lecture seule | II, *Function calling et outils*, séance 29 ; durcie en IV, *Sécurité*, séance 18 |
| Paramètres d'inférence, graine, variance mesurée | I, *Paramètres d'inférence et sorties structurées*, séances 31 à 34 |
| JSON Schema, validation et réparation | I, même module, séances 35 à 38 |
| Modèle ouvert auto-hébergé, souveraineté et coût | I, *APIs LLM et multi-modèles*, séances 46 et 47 |
| Jeu d'essai de référence créé tôt, puis enrichi | I, séance 59 (trente cas) ; III, fermeture (cinquante) ; IV, séance 03 (cent) |
| Planification, plan typé, replanification | II, *Planification et décomposition*, module entier |
| Reprise au niveau de l'appel, distincte de la tâche et du service | II, *Erreurs, limites et reprise* (appel), *État d'exécution* (tâche), IV, *Fiabilité et exploitation* (service) |
| Lecture de documents scannés, tableaux, déduplication | III, *Document engineering et ingestion*, module entier |
| File d'approbation, criticité, piste d'audit, délégation | IV, *Human in the loop*, module entier |
| API multicanale, authentification, flux, appel entrant | IV, *Backend et API*, module entier |
| OWASP des applications à modèle, RGPD, AI Act, loi ivoirienne 2013-450 | IV, *Sécurité*, séances 11 et 19 |

### Ce que la maquette dit et que nous ne suivons pas

- **Le format de 7 h encadrées**, en cohorte de 12 à 20, avec un formateur et un mentor. Arbitrage
  rendu : deux formats sur une même fiche, autoformation gratuite de 3 h par séance pour le
  lancement, cohorte encadrée de 7 h par module pour la version payante. Le contenu est le même.
- **Le fil rouge d'entreprise générique** avec envoi de courriel. Arbitrage rendu : le recouvrement
  reste le fil rouge, rien n'est jamais envoyé, le canal courriel est un appel entrant simulé.
- **Le Capstone « AI Enterprise Operations Platform » ne remplace pas le nôtre, il s'ajoute.**
  Arbitrage rendu : le projet final livré reste le terrain par défaut, avec sa grille sur 100, ses
  cinq contrôles éliminatoires, ses six exigences et ses sept livrables. La plateforme de la
  maquette est ouverte **en option**, pour qui veut présenter un orchestrateur et un catalogue
  plutôt qu'un cas d'usage. Une seule grille note les deux. L'option n'ouvre droit à aucun point de
  plus, impose de monter son propre jeu de données (corpus, base en lecture seule, API métier
  simulée) et s'annonce dans `decisions.md` avant de commencer. Écrit dans le projet final, section
  « Deux terrains possibles, une seule grille », avec les quatre agents attendus exprimés sur l'un
  et l'autre terrain.
- **La banque de 18 questions avec tirage aléatoire, et la remise à zéro des tentatives toutes les
  24 h.** Le LMS ne sait pas tirer au sort, et son compteur de tentatives ne se réarme pas : ce
  serait 432 questions et un développement. Remis. La limite de trois tentatives, elle, est déjà en
  place.
- **Les labels ISO 27001, ISO 9001 et Cyber Essentials.** La maquette les traite déjà comme des
  exigences d'alignement, pas comme des certifications délivrées. Rien à changer.

---

## 3. Les visuels de `docs/LMS/`, et ce qu'on en fait

**L'écran de leçon** (`images/maquette_visuelle_lms.png`) est la seule pièce directement utile. Il
montre la leçon en onglets : Introduction, Cas pratique, Contenu, Résumé, Quiz (6 questions), Sources,
Astuce ; la liste des leçons avec cadenas sur les suivantes ; un encadré « Réussite requise » qui
annonce le seuil ; une carte « Projet du parcours » et une carte « Projet Capstone » dans la barre
latérale. Il confirme trois choses que nous faisons déjà (le verrouillage séquentiel, le quiz
obligatoire, le projet visible depuis la leçon) et deux que nous ne faisons pas : le seuil affiché
avant de commencer, et la séparation du contenu en onglets plutôt qu'en sections à la suite.

**Les quatorze illustrations de projets** (treize sous-parcours plus le Capstone) sont des visuels de
couverture : un titre en anglais, un sous-titre en français et un motif générique répété par famille
(le même graphe pour le Capstone et pour l'agent métier, le même réseau de neurones pour les projets
de modèles). Leur README le dit : ce sont des illustrations conceptuelles, pas des captures. Elles ne
portent donc aucune information pédagogique.

Décision : elles ne sont pas reprises telles quelles. Nos figures sont du code, en thème clair et
sombre, vérifiées par la CI ; celles-ci sont des images matricielles, en thème sombre seulement, avec
des titres anglais. Si une couverture de jalon est voulue, elle se redessine dans la trousse
`docs/Ressources/schemas/`, en reprenant l'idée, pas le fichier.

**L'index des sources** (`SOURCES_ET_LIENS.md`) recense 80 adresses de documentation officielle par
sous-parcours. Il alimente les tableaux de sources des séances à écrire, sous la règle du dépôt : une
adresse n'entre dans un tableau qu'après avoir été ouverte.

---

## 4. Où atterrit chacune des 18 séances livrées

Une séance héritée ouvre son module en version guidée, et la séance « assemblé » qui ferme le module
reprend son livrable et l'étend. Quatre modules reçoivent deux séances héritées ou plus : la séance
qui n'ouvre pas le module s'y insère au rang où son prérequis est satisfait, et le tableau le dit.

L'ordre du bloc est conservé partout, parce que les séances héritées se citent l'une l'autre : le
générateur refuse un découpage qui les désordonne. Deux modules sont donc pris dans l'ordre inverse
de celui de la maquette, et c'est voulu : les outils avant la boucle en partie II, MCP avant les
multi-agents en partie III.

| Séance livrée | Module qu'elle ouvre | Partie |
|---|---|---|
| s01 Histoire de l'IA agentique | Comprendre les LLM | I |
| s02 Les modèles de langage, de l'intérieur | Comprendre les LLM (4ᵉ séance du module) | I |
| s03 Le prompting | Prompt engineering | I |
| s04 Anatomie d'un agent IA | Anatomie d'un agent IA | II |
| s05 Tool calling et boucle d'agent | Function calling et outils | II |
| s06 L'orchestrateur sans framework | Boucle Think, Act, Observe | II |
| s07 Brancher un vrai modèle | Boucle Think, Act, Observe (8ᵉ séance du module) | II |
| s08 État, mémoire et reprise | État d'exécution et persistance | II |
| s09 Mémoire longue et recherche documentaire | Embeddings et mémoire vectorielle | III |
| s10 Les chaînes LangChain | Frameworks | III |
| s11 Le même orchestrateur avec LangGraph | Frameworks (3ᵉ séance du module) | III |
| s12 CrewAI, PydanticAI et GenAI | Frameworks (7ᵉ séance du module) | III |
| s13 MCP et interopérabilité | Interopérabilité et MCP | III |
| s14 Architectures multi-agents et A2A | Orchestration multi-agents | III |
| s15 Sécurité, évaluation et observabilité | Évaluation et tests, en panorama d'ouverture de la partie | IV |
| s16 Empaqueter et déployer par pipeline | Docker, déploiement et observabilité | IV |
| s17 Exploiter l'agent en production | Fiabilité et exploitation | IV |
| s18 Brancher l'agent sur un SI réel | Fermeture de la partie IV | IV |

**Deux déplacements à noter.** La maquette place l'abstraction multi-fournisseurs en partie I (C3,
et le client multi-modèles est une pièce du Jalon I) ; s07 reste en partie II, parce qu'elle branche
le client *sur la boucle*, et la partie I écrit à neuf le client qu'elle branchera. Et s18 ferme la
partie IV au lieu d'ouvrir un module : la maquette n'a pas de séance de système d'information, elle
a un dossier de mise en production.

---

## 5. Ce que l'alignement a coûté : 114 intitulés réécrits

Le budget est fixe, 65 séances par partie. La maquette impose des sujets que le référentiel du
27 novembre n'avait pas ; chacun prend la place d'un autre. Mesuré en comparant les deux versions du
générateur : **114 intitulés changent** (24 en partie I, 25 en II, 28 en III, 37 en IV), dont 8 qui
changent simplement de partie, les autres étant des fusions, des reformulations, ou des retraits.

**Déplacés d'une partie à l'autre, sans rien perdre** : le client HTTP, les clés d'API et le flux de
sortie passent de la partie II à la partie I, où la maquette place l'abstraction multi-fournisseurs ;
la validation humaine, la demande d'approbation lisible, ce qui ne doit jamais être automatique et la
simulation de l'action finale passent de la partie II à la partie IV, qui leur consacre un module ;
juger une sortie passe de la partie I à la partie IV, pour tenir la frontière entre mesurer une
consigne et évaluer un système.

**Fusionnés**, parce que la maquette en fait une seule séance : les garde-fous d'entrée et de sortie ;
le journal des décisions et le rejeu d'une exécution ; la conduite d'un incident et son bilan ; le
plafond de dépense et la limitation de débit ; les environnements, le déploiement progressif et le
retour arrière ; les quatre cadres comparés, qui tiennent désormais dans un module au lieu de trois ;
Odoo, Dolibarr et ERPNext avec le port et l'adaptateur.

**Retirés, et c'est une perte assumée.** Une trentaine de sujets n'ont plus de séance. Les voici, pour
qu'ils soient réinscrits en connaissance de cause si une partie est un jour étendue :

| Partie | Sujets retirés |
|---|---|
| I | modèles multimodaux ; la voix, dictée et synthèse ; les fenêtres très longues ; spécialiser un modèle par entraînement et ce que cela coûte ; des documents dans la consigne, le pas encore RAG ; les instructions contradictoires |
| II | les outils coûteux et leurs quotas ; tester un outil sans modèle ; la revue croisée d'un agent ; lire le code de son agent comme un attaquant ; le périmètre, ce que l'agent ne peut pas atteindre |
| III | la mémoire de conversation fournie par le cadre ; observer un graphe en marche ; la validation humaine dans un graphe ; les tâches longues d'un graphe |
| IV | l'évaluation continue en production ; lire une dérive ; les alertes qui réveillent et celles qu'on ignore ; expliquer une décision un mois plus tard ; servir un modèle local ; les coûts d'infrastructure ; la gouvernance des versions de modèle ; ce qu'on promet à l'utilisateur, et rien de plus ; l'authentification de service ; écrire dans un système d'information, jamais sans trace ; réconcilier, l'écart et sa preuve ; du bac à sable à la bascule |

Les deux pertes qui méritent un arbitrage plus tard : la voix et le multimodal, que la maquette
elle-même ne traite qu'en option du projet final ; et la bascule depuis le bac à sable vers la
production réelle, qui est la dernière marche du système d'information.

---

## 6. Les contraintes techniques, avant toute rédaction

1. **Les renvois.** 124 « séance *n* » dans la prose du bloc. Les numéros changent tous. Il faut une
   table ancien vers nouveau, appliquée mécaniquement, puis une relecture de sens : une séance
   héritée qui ouvre un module de dix renvoie désormais à un module, pas à une séance.
2. **Les livrables.** 18 « Étape *n* : » à renuméroter sur la numérotation de leur partie.
3. **Les figures.** 111 noms, dont des noms liés au numéro (`ouverture-01.jpg`). Elles sont du code,
   dans `docs/Ressources/schemas/` ; `construire_schemas.py --verifier` est un job de CI.
4. **Les copies.** `decouper_agents_ia.py` porte des bornes de lignes codées en dur (`SEANCES`), à
   recalculer après chaque modification du bloc.
5. **Aucune ébauche.** `test_aucun_texte_inacheve` interdit un titre sans corps : une séance arrive
   complète ou n'arrive pas.
6. **Typographie.** `test_typographie.py` interdit le tiret cadratin et le demi-cadratin dans la
   prose des parcours. La maquette en est pleine : tout texte repris du PDF se réécrit.
7. **Fin de séance.** « Sources de la séance », puis « Résumé de la séance », puis « Astuces pour
   retenir cette séance », dans cet ordre, test à l'appui.
8. **Le quiz.** `questions_par_quiz` impose un nombre unique par parcours. Passer à six oblige à
   compléter les 18 séances livrées, soit 18 questions nouvelles, avant d'écrire les suivantes.
9. **La fenêtre d'ouverture.** `un_mois_apres` est câblé et ne tient pas pour 195 heures de séances.

---

## 7. Ce qui vient ensuite

Travaux de cadrage, avant le premier module :

1. ~~Porter les 18 séances livrées de cinq à six questions de quiz, puis poser sur le parcours
   `questions_par_quiz: 6` et `score_min: 83`.~~ **Fait le 28 novembre 2026.** La sixième question
   est une mise en situation professionnelle à choix argumenté, tirée de la mise en situation de la
   séance, et placée en dernier. `tentatives_max: 3` est posé explicitement sur la fiche, pour que
   la valeur ne dépende plus du réglage du site. Les quatre copies sont régénérées, et
   `decouper_agents_ia.py` calcule désormais ses bornes au lieu de les porter en dur.
2. Écrire les quatre grilles de jalon pondérées, d'après les poids de la maquette.
3. Étendre le jeu de données du projet final conservé, sans le refonder : aux douze factures
   fictives s'ajoutent le corpus documentaire, la base interrogeable en lecture seule et l'API métier
   simulée dont le catalogue d'agents a besoin, le tout en francs CFA et sans aucune donnée
   personnelle.
4. Renuméroter le bloc, relire les 124 renvois et les 18 livrables, régénérer les figures, recalculer
   les bornes de `decouper_agents_ia.py`, relancer la suite par paquets.

Puis la rédaction, module par module, en commençant par *Comprendre les LLM*.

Deux points ouverts, qui ne bloquent pas : l'emplacement du diagnostic de cinq questions par partie,
et la fenêtre d'ouverture d'un parcours gratuit de 195 heures.
