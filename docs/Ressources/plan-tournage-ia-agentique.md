# Plan de tournage, filière IA agentique

Ce document liste les capsules à tourner, séance par séance, et ce qui apparaît à l'écran pour
chacune. Il est écrit pour être exécuté : chaque capsule porte une durée visée, une intention
quand elle n'est pas évidente, et la nature de l'image.

**Refait le 2 décembre 2026.** La version précédente était écrite pour le parcours en huit séances
de 24 h. La filière a été redécoupée depuis en **quatre sous-parcours autonomes**, 18 séances de
3 h plus quatre jalons, soit 66 h. Les numéros de capsules de l'ancienne version (2.2, 3.6, 8.4)
ne pointaient plus sur rien. Les principes de tournage, eux, n'ont pas bougé : ils sont repris
tels quels ci-dessous, et c'est la table des capsules qui a été refaite sur la structure réelle.

## Principes de tournage

**Une capsule, une idée.** Si vous ne pouvez pas résumer la capsule en une phrase, c'est qu'il y
en a deux. Une capsule de sept minutes qui traite deux sujets se revoit mal : l'apprenant qui
cherche le second doit retrouver l'instant où il commence.

**Le cours écrit fait foi.** Les leçons de la plateforme portent déjà le détail, les tableaux et
le code. La vidéo ne les récite pas : elle montre ce qu'un texte montre mal, c'est-à-dire un
enchaînement qui se déroule, une erreur qui apparaît, une décision qui se prend. Tout ce qui se
lit mieux qu'il ne s'écoute reste écrit.

**Le visage ne sert que trois fois par sous-parcours.** Ouverture de la partie, moment de mise en
garde, remise du jalon. Le reste se tourne en capture d'écran avec voix. Cela réduit le temps de
tournage, allège le montage, et supprime la contrainte de lumière — celle qui a coûté la prise du
22 novembre.

Douze capsules face caméra sur quatre-vingts. C'est le modèle de DeepLearning.AI : on voit
l'enseignant assez pour le reconnaître et lui faire confiance, et on passe le reste du temps
devant ce qu'il montre.

**Trois par partie, et pas une de moins.** Chaque sous-parcours se vend, se suit et se certifie
seul. Un apprenant qui n'achète que la partie III ne doit pas traverser vingt et une heures sans
jamais voir qui lui parle.

**Pas de direct, pas de promesse de date.** Une capsule qui cite une date ou une version précise
devra être retournée ; préférez « la version du dépôt que vous avez téléchargée ».

**Le son prime sur l'image.** Une capture d'écran correcte avec un son net passe ; une belle image
avec un son souffle ne passe pas. C'est le seul poste où dépenser, et il ne coûte rien de plus
que du soin.

**Le rapport visé est d'un pour sept.** Une heure de vidéo pour sept heures de travail. Un
parcours où l'on regarde plus qu'on ne pratique n'enseigne pas la construction d'agents.

## Ce que veut dire la colonne « à l'écran »

| Nature | Ce qu'on voit | Ce que cela coûte à tourner |
| --- | --- | --- |
| **visage** | vous, plein cadre, sur le fond de marque | une mise en lumière, un prompteur, plusieurs prises |
| **schéma** | une figure de la séance, animée par étapes | aucune lumière, une voix posée, le montage fait tout |
| **terminal** | une exécution réelle, du lancement au résultat | préparer l'état du dépôt avant d'enregistrer |
| **éditeur** | le fichier qui s'écrit, en direct | répéter une fois, car on tape mal en parlant |
| **navigateur** | une fiche, une console, un tableau de bord réel | masquer les identifiants avant d'enregistrer |

---

# Vidéos de présentation, à tourner avant les capsules

Elles ne remplacent aucune capsule : elles se placent devant. Deux sortes, dans cet ordre.

1. **La générale**, une seule vidéo pour la filière, en deux temps enchaînés. D'abord le face
   caméra `I.1.1-ouverture`, **moins d'une minute et quart** ; puis, dans la même vidéo, la
   description de la formation en voix sur dessins, **environ deux minutes** : la carte des parties,
   le projet commun, la façon d'avancer. Script : `IA.generale`.
2. **Un explicatif par sous-parcours**, quatre en tout, dans l'ordre de la carte de filière. Voix sur
   dessins, **de deux à trois minutes**, et toujours les trois mêmes temps : les objectifs, ce
   qu'on attend de vous, ce que vous obtiendrez à la fin. Chacun se pose en vidéo d'introduction de
   son sous-parcours.

Les textes vivent dans `outils/video/presentations.py`, et `python outils/video/presentations.py`
les rend dans `docs/Ressources/scripts-video/` : `agents-ia.scripts.md` à relire, et pour chacun le script de montage (`.voix.docx`), le prompteur (`.prompteur.html`), plus une
fiche de montage par filière (`agents-ia.montage.md`) qui donne l'ordre. Les nombres dits (parties,
séances) sont comptés dans les YAML, jamais écrits à la main.

Ce qui est automatisé, et ce qui ne l'est pas encore :

- la voix des explicatifs et de la générale se monte par `monter_voix_off.py`, qui leur accorde
  trois minutes de voix au lieu des deux d'une séance ; il refuse tant que leurs **dessins**
  n'existent pas. `dessins.py` porte ceux des explicatifs des parties II, III et IV ; ceux de la
  partie I et de la générale restent à écrire ;
- la prise face caméra s'habille par `habiller.py`, comme les autres ;
- la jonction des deux rendus de la générale se fait à la main, bout à bout : aucune composition
  ne sait encore enchaîner une prise filmée et des dessins dans le même rendu.

# Partie I — Comprendre et piloter un modèle de langage

Trois séances et un jalon, 12 h. **Vingt capsules, 2 h 00.**

## Séance 1, histoire de l'IA agentique

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| I.1.1 | Ce que vous allez construire, et ce qu'on attend de vous | 5 min | **visage**, puis la démonstration de l'agent fini |
| I.1.2 | Soixante ans en six temps, de 1966 à aujourd'hui | 7 min | frise animée, un temps par étape |
| I.1.3 | Les mots de 2026, et ce qu'ils désignent vraiment | 5 min | schéma, un mot démonté à la fois |
| I.1.4 | Les trois erreurs que l'histoire répète | 6 min | **visage** |
| I.1.5 | Le marché en chiffres datés, et comment les lire | 4 min | tableau animé, sources affichées |

**I.1.1, intention :** c'est la première minute de toute la filière. Montrer le résultat final
avant d'annoncer quoi que ce soit : l'agent qui tourne sur les douze factures, la validation
humaine, le fait qu'aucun courriel ne part jamais. Puis poser le contrat, et seulement ensuite
dire qu'on commence par de l'histoire — sinon l'apprenant décroche avant de comprendre pourquoi.

**I.1.4, intention :** la capsule de mise en garde de la partie. Les trois erreurs que l'histoire
répète sont celles que l'apprenant est en train de commettre en s'inscrivant. Face caméra, parce
qu'une mise en garde dite par une voix sur un schéma ne s'entend pas.

## Séance 2, les modèles de langage, de l'intérieur

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| I.2.1 | Un modèle prédit le jeton suivant, et rien d'autre | 6 min | schéma, la prédiction déroulée jeton par jeton |
| I.2.2 | Cinq phrases, et ce que le modèle en fait vraiment | 5 min | navigateur, les cinq passées en direct |
| I.2.3 | Mesurez vos jetons vous-même, une fois pour toutes | 7 min | terminal, du texte à la facture |
| I.2.4 | Les plongements, quand le sens devient de la géométrie | 6 min | schéma, projection animée |
| I.2.5 | Attention et fenêtre de contexte, le coût caché | 6 min | schéma, la fenêtre qui glisse |
| I.2.6 | L'échantillonnage, ou comment on règle le hasard | 5 min | terminal, même prompt à quatre températures |
| I.2.7 | Quatre limites structurelles, et la parade de chacune | 6 min | schéma, une limite et sa parade par temps |
| I.2.8 | Lire la fiche d'un modèle, et le faire tourner chez soi | 8 min | navigateur puis terminal |

**I.2.3, intention :** la capsule qui change le rapport de l'apprenant au sujet. Tant qu'il n'a pas
compté ses propres jetons, le coût reste une abstraction et il écrira des prompts de deux mille
mots. Faire la mesure devant lui, sur son texte à lui, et finir sur le prix en francs.

**I.2.8, intention :** elle désamorce la dépendance. Montrer qu'un modèle tourne sur la machine de
l'apprenant, sans compte et sans carte bancaire, retire l'excuse la plus fréquente d'abandon.

## Séance 3, le prompting qui tient à la mesure

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| I.3.1 | Un prompt est un composant, pas une conversation | 5 min | éditeur, le prompt sorti du code |
| I.3.2 | Les cinq couches, et la trame C.L.A.I.R. | 7 min | schéma puis éditeur |
| I.3.3 | La frontière entre consigne et donnée | 6 min | éditeur, une injection montrée qui passe |
| I.3.4 | Obtenir des sorties structurées, et non ce qui y ressemble | 6 min | terminal, le JSON qui casse puis qui tient |
| I.3.5 | Refonte d'un prompt réel, ligne à ligne | 9 min | éditeur |
| I.3.6 | Versionner, tester et faire évoluer un prompt | 6 min | terminal, les tests d'abord |

**I.3.3, intention :** la première rencontre avec l'injection. Montrer l'attaque qui marche avant
de montrer la défense : un apprenant qui n'a pas vu une injection réussir ne protégera rien.

**I.3.5, intention :** la capsule décisive de la partie. Partir d'un prompt réel et mauvais,
le refaire ligne à ligne en disant ce qu'on retire et pourquoi, et finir sur la mesure qui prouve
le gain. C'est la seule capsule où l'on voit une compétence s'exercer plutôt que s'expliquer.

## Jalon I

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| I.J.1 | Le registre de prompts et le plafond de coût : ce qui est attendu | 5 min | **visage**, puis le rendu type à l'écran |

**I.J.1, intention :** montrer un rendu accepté et un rendu refusé, côte à côte, en disant ce qui
les sépare. C'est la première des quatre pièces que la revue technique relira en partie IV, et
l'apprenant doit savoir dès maintenant qu'elle sera relue.

---

# Partie II — Construire un agent sans framework

Cinq séances et un jalon, 18 h. **Trente et une capsules, 3 h 18.**

## Séance 4, anatomie d'un agent IA

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.4.1 | Ce que vous allez écrire en cinq séances | 5 min | **visage**, puis le dépôt qui tourne |
| II.4.2 | Le cas du fil rouge, et son domaine écrit en entier | 6 min | schéma puis éditeur |
| II.4.3 | La boucle percevoir, raisonner, agir, observer | 6 min | schéma animé par étapes |
| II.4.4 | La même demande, traitée par les quatre familles | 8 min | terminal partagé, quatre exécutions |
| II.4.5 | Degrés d'autonomie et frontière de validation | 5 min | schéma, l'échelle construite action par action |
| II.4.6 | Charger les données, et refuser celles qui sont douteuses | 6 min | éditeur et tests côte à côte |

**II.4.4, intention :** la capsule décisive de la séance. Même demande, quatre résultats. Le
spectateur doit voir le chatbot répondre sans lire les factures, le RAG citer une procédure, le
workflow sortir un résultat exact, et l'agent prendre une initiative que personne n'avait écrite.
Terminer sur la phrase qui compte : l'initiative est ce que l'on achète, et ce qui oblige à tracer.

## Séance 5, tool calling et boucle d'agent

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.5.1 | Ce qu'un modèle voit d'un outil | 5 min | le contrat JSON, champ par champ |
| II.5.2 | Le contrat, écrit avant le code | 6 min | éditeur, les tests en premier |
| II.5.3 | Où se place la validation, et pourquoi là | 6 min | code exécuté avec des arguments fautifs |
| II.5.4 | Ajouter un filtre de montant minimal, les quatre gestes | 9 min | éditeur et terminal côte à côte |
| II.5.5 | Un appel tracé de bout en bout | 8 min | schéma puis le journal réel |
| II.5.6 | Le plafond d'étapes, et ce qu'il révèle | 4 min | une exécution qui boucle, et son journal |
| II.5.7 | Séparer ce qui lit de ce qui écrit | 5 min | **visage** |

**II.5.4, intention :** la capsule la plus imitée du parcours. Quatre gestes, dans l'ordre, sans
en sauter un : le test, le contrat, l'implémentation, la trace. L'apprenant rejouera cette capsule
chaque fois qu'il ajoutera un outil, pendant tout le reste de la filière.

**II.5.7, intention :** la mise en garde de la partie. Un outil qui écrit et un outil qui lit ne se
traitent pas pareil, et c'est la confusion des deux qui produit les incidents dont on parle en
partie IV. Face caméra, et court.

## Séance 6, l'orchestrateur sans framework

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.6.1 | Quatre patterns, quatre signes dans le besoin | 6 min | schéma |
| II.6.2 | Routage, parallélisation, réflexion, chaînage | 8 min | schéma animé, un pattern par temps |
| II.6.3 | Quand ne pas prendre d'agent du tout | 5 min | schéma, l'arbre de décision |
| II.6.4 | Composer trois patterns sur le fil rouge | 9 min | éditeur |
| II.6.5 | La boucle, enfin écrite en entier | 8 min | éditeur |
| II.6.6 | Le modèle simulé, pour tester sans dépenser un franc | 6 min | terminal |

**II.6.3, intention :** une capsule qui dit de ne pas acheter ce qu'on vend est la plus crédible du
parcours. Elle doit être nette, chiffrée, et sans ironie.

## Séance 7, brancher un vrai modèle sur votre boucle

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.7.1 | La configuration et les secrets | 5 min | éditeur |
| II.7.2 | L'interface que votre code connaîtra | 5 min | éditeur |
| II.7.3 | L'adaptateur distant, écrit en entier | 8 min | éditeur |
| II.7.4 | La première exécution avec un vrai modèle | 7 min | terminal |
| II.7.5 | L'adaptateur local, pour travailler sans budget | 6 min | terminal |
| II.7.6 | Tester sans dépenser un centime, puis mesurer le coût réel | 7 min | terminal |

**II.7.4, intention :** le moment où le projet devient réel. Ne pas couper l'attente : laisser voir
la latence, et la commenter. Un apprenant qui découvre seul que c'est lent se croit en panne.

## Séance 8, état, mémoire et reprise sur erreur

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.8.1 | Trois mémoires qu'il ne faut pas confondre | 5 min | schéma |
| II.8.2 | L'état écrit avant d'agir, et la clé d'idempotence | 7 min | éditeur puis schéma |
| II.8.3 | Couper le courant au bon moment | 8 min | terminal, l'exécution tuée puis reprise |
| II.8.4 | Le contexte qui enfle, et trois façons de le contenir | 6 min | schéma |
| II.8.5 | L'état durable, écrit en entier | 7 min | éditeur |

**II.8.3, intention :** la capsule que personne d'autre ne tourne. Tuer l'exécution en plein appel
d'outil, relancer, et montrer que rien n'est fait deux fois. C'est ce qui sépare un agent d'une
démonstration, et cela ne se raconte pas.

## Jalon II

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| II.J.1 | L'agent complet, de la boucle à la reprise : ce qui est attendu | 6 min | **visage**, puis le rendu type |

---

# Partie III — Mémoire, documents, cadres et interopérabilité

Six séances et un jalon, 21 h. **Trente-quatre capsules, 3 h 26.**

## Séance 9, mémoire longue et recherche documentaire

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.9.1 | Ce que votre agent ne sait pas encore faire | 5 min | **visage**, puis l'agent qui oublie |
| III.9.2 | Trois mémoires, trois durées de vie | 5 min | schéma |
| III.9.3 | Découper les documents en passages | 6 min | éditeur, le corpus du fil rouge |
| III.9.4 | L'index lexical, écrit à la main | 7 min | éditeur |
| III.9.5 | Les vecteurs, et la fusion des deux recherches | 8 min | schéma puis terminal |
| III.9.6 | La recherche exposée comme un outil, citations obligatoires | 7 min | éditeur et terminal |
| III.9.7 | Mesurer la qualité de la recherche | 6 min | terminal |

**III.9.1, intention :** l'ouverture de la partie. Montrer l'agent de la partie II poser deux fois
la même question, parce qu'il a tout oublié entre les deux. Le besoin se voit en vingt secondes ;
il ne se décrit pas.

**III.9.6, intention :** citations obligatoires veut dire que la réponse sans source est refusée
par le code, pas déconseillée dans un prompt. Montrer le refus.

## Séance 10, les chaînes LangChain

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.10.1 | Pourquoi refaire avec un cadre ce que vous venez d'écrire | 5 min | schéma |
| III.10.2 | Installer et figer les versions | 4 min | terminal |
| III.10.3 | Votre première chaîne, et ce qu'elle remplace | 7 min | éditeur, votre code à gauche, la chaîne à droite |
| III.10.4 | La chaîne de recherche augmentée, citations comprises | 8 min | éditeur |
| III.10.5 | Voir enfin ce qui part vraiment au modèle | 6 min | terminal, la trace complète |
| III.10.6 | Ce que le cadre vous donne, et ce qu'il vous prend | 5 min | schéma |

**III.10.3, intention :** l'écran partagé est tout l'enseignement de la séance. Vingt lignes à
gauche, trois à droite, et la question posée à voix haute : qu'avez-vous perdu en route ?

## Séance 11, le même orchestrateur avec LangGraph

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.11.1 | Pourquoi réécrire ce qui marche déjà | 4 min | schéma |
| III.11.2 | L'état du graphe, et les nœuds qui sont vos fonctions | 7 min | éditeur |
| III.11.3 | Assembler, compiler, exécuter | 7 min | éditeur et terminal |
| III.11.4 | Interrompre et reprendre | 6 min | terminal |
| III.11.5 | Tester le graphe sans réseau | 5 min | terminal |

## Séance 12, CrewAI, PydanticAI, GenAI, et le comparatif

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.12.1 | La règle qui rend la comparaison honnête | 5 min | schéma |
| III.12.2 | CrewAI, penser en équipe de rôles | 6 min | éditeur |
| III.12.3 | PydanticAI, penser en types garantis | 6 min | éditeur |
| III.12.4 | GenAI, au plus près du modèle | 5 min | éditeur |
| III.12.5 | Les cinq écritures passées aux mêmes critères | 8 min | tableau construit en direct |
| III.12.6 | Choisir, et savoir défendre son choix | 5 min | **visage** |

**III.12.1, intention :** la règle est que les cinq écritures font exactement la même chose, sur le
même jeu d'essai. Sans elle, le comparatif est une opinion. La dire avant de montrer une ligne.

**III.12.6, intention :** la mise en garde de la partie. Le choix de cadre est la décision que
l'apprenant devra justifier en entretien, et la seule bonne réponse est une mesure, jamais une
préférence. Face caméra, parce que c'est un conseil de carrière autant que de technique.

## Séance 13, MCP et interopérabilité

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.13.1 | Le problème N fois M, et ce qu'un protocole y change | 6 min | schéma animé |
| III.13.2 | Ce qu'un serveur peut exposer, et qui le contrôle | 6 min | schéma |
| III.13.3 | Le serveur MCP du fil rouge, écrit en entier | 8 min | éditeur |
| III.13.4 | Le client, et la frontière de confiance | 7 min | éditeur et terminal |
| III.13.5 | Un serveur MCP est du code tiers | 5 min | navigateur, le chiffre affiché |

**III.13.5, intention :** courte et sèche. Un serveur MCP installé est du code tiers qui tourne
avec vos droits. Montrer le chiffre de la séance, et s'arrêter là.

## Séance 14, architectures multi-agents et A2A

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.14.1 | Pourquoi plusieurs agents, et pourquoi rarement | 6 min | schéma |
| III.14.2 | Le superviseur passe un contrat, pas une conversation | 7 min | éditeur |
| III.14.3 | Les trois pannes propres au multi-agents | 6 min | schéma, une panne reproduite par temps |
| III.14.4 | Mesurer le surcoût du superviseur | 6 min | terminal |

**III.14.4, intention :** le surcoût se mesure en jetons et en secondes, et il est souvent
rédhibitoire. C'est la capsule qui évite à l'apprenant de proposer du multi-agents en entretien
sans savoir ce que cela coûte.

## Jalon III

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| III.J.1 | La recherche citée et le choix de cadre : ce qui est attendu | 6 min | **visage**, puis le rendu type |

---

# Partie IV — Sécuriser, déployer et exploiter un agent

Quatre séances et le projet final, 15 h. **Vingt-sept capsules, 2 h 44.**

## Séance 15, sécurité, évaluation et observabilité

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| IV.15.1 | Ici, un projet d'agent se gagne ou se perd | 5 min | **visage** |
| IV.15.2 | L'injection indirecte, expliquée simplement | 6 min | terminal, l'attaque qui réussit |
| IV.15.3 | La triade fatale, un test en trois questions | 5 min | schéma |
| IV.15.4 | Les trois défenses qui tiennent | 7 min | éditeur |
| IV.15.5 | Évaluer un agent, c'est tester des propriétés | 7 min | terminal |
| IV.15.6 | Prouver qu'une note n'influence rien | 7 min | terminal |
| IV.15.7 | La trace, et ce qu'elle ne doit jamais contenir | 6 min | éditeur, une trace expurgée en direct |
| IV.15.8 | L'OWASP Top 10 agentique, et ce que votre projet couvre | 6 min | tableau, couverture construite ligne à ligne |
| IV.15.9 | Les contrôles éliminatoires | 5 min | **visage** |

**IV.15.1, intention :** l'ouverture de la partie, et la plus facile à rater. Ne pas promettre de
la sécurité : annoncer que tout ce qui a été construit en trois parties va maintenant être
attaqué, et que c'est le programme.

**IV.15.2, intention :** l'attaque doit réussir à l'écran avant qu'une seule défense soit montrée.
Une injection racontée ne se croit pas ; une injection qui exfiltre devant l'apprenant se retient.

**IV.15.9, intention :** la mise en garde de la partie. Les contrôles éliminatoires le sont
vraiment : un projet qui en rate un ne passe pas la revue technique, quelle que soit sa qualité
par ailleurs. Le dire en face, une fois, sans l'adoucir.

## Séance 16, empaqueter et déployer par pipeline

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| IV.16.1 | Pourquoi « ça marche chez moi » ne suffit plus | 4 min | schéma |
| IV.16.2 | Une porte d'entrée HTTP, écrite en entier | 7 min | éditeur |
| IV.16.3 | Le conteneur, ligne par ligne | 7 min | éditeur et terminal |
| IV.16.4 | Les secrets, et la seule façon correcte de les passer | 6 min | éditeur |
| IV.16.5 | Le pipeline qui refuse de déployer | 7 min | navigateur, un pipeline rouge puis vert |
| IV.16.6 | Le retour arrière, répété avant d'en avoir besoin | 5 min | terminal |

**IV.16.5, intention :** le pipeline doit d'abord refuser. Montrer le rouge, lire le motif, le
corriger, et seulement alors le vert. Un pipeline qui passe du premier coup n'enseigne rien.

## Séance 17, exploiter l'agent en production

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| IV.17.1 | Les quatre questions auxquelles vous devez pouvoir répondre | 5 min | schéma |
| IV.17.2 | Les mesures, écrites en entier | 7 min | éditeur |
| IV.17.3 | Le plafond de dépense, qui coupe vraiment | 6 min | terminal, le budget atteint et l'agent arrêté |
| IV.17.4 | Un journal qu'on peut interroger, sans fuite | 6 min | navigateur |
| IV.17.5 | La fiabilité composée, la loi la plus ignorée du métier | 6 min | schéma, le calcul fait à l'écran |
| IV.17.6 | La marche à suivre en incident | 6 min | navigateur, un incident rejoué |

**IV.17.3, intention :** le plafond doit couper pour de vrai pendant la capsule. Un plafond qu'on
décrit sans le voir se déclencher n'est jamais implémenté par l'apprenant.

**IV.17.5, intention :** quatre-vingt-dix-neuf pour cent par étape, vingt étapes, et il reste
quatre-vingt-deux. Faire le calcul à l'écran, lentement. C'est la capsule la plus citée des
retours d'anciens apprenants sur ce type de cours.

## Séance 18, brancher l'agent sur un système d'information réel

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| IV.18.1 | Le port d'abord, les ERP ensuite | 6 min | éditeur |
| IV.18.2 | L'adaptateur Odoo, écrit en entier | 8 min | éditeur et navigateur |
| IV.18.3 | Le bac à sable, et pourquoi on ne branche jamais la production | 5 min | navigateur |
| IV.18.4 | Les tests, sans ERP allumé | 6 min | terminal |
| IV.18.5 | Le pilotage : Metabase, n8n et Grafana | 6 min | navigateur |

**IV.18.1, intention :** la séance entière tient dans l'ordre des deux. Écrire le port avant de
regarder le premier ERP est ce qui rend les trois adaptateurs interchangeables, et c'est
l'architecture hexagonale enseignée sans la nommer.

## Projet final et revue technique

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| IV.J.1 | Ce que la revue technique regarde, et dans quel ordre | 7 min | **visage**, puis les quatre pièces à l'écran |

**IV.J.1, intention :** la dernière capsule de la filière. Reprendre les trois jalons déposés,
montrer comment ils s'assemblent, et dire ce qui se passe en revue. Finir sur ce que l'apprenant
peut montrer à un recruteur : non pas un certificat, mais un dépôt qui tourne.

---

## Capsules transversales, tournées une fois

| # | Capsule | Durée | Usage |
|---|---|---|---|
| T.1 | Préparer son poste de travail | 6 min | avant la séance 1, servie dans les quatre parties |
| T.2 | Lire une trace d'exécution | 5 min | rappelée en séances 5, 8, 15 et 17 |
| T.3 | Écrire un test avant le code | 5 min | rappelée en séances 5, 8 et 15 |
| T.4 | Rendre son travail sur la plateforme | 3 min | avant chacun des quatre jalons |

Ces quatre-là ne sont rattachées à aucune partie : elles sont servies à l'identique dans les
quatre, parce qu'un apprenant qui n'achète que la partie III a besoin des mêmes gestes que les
autres.

## Le compte

| Partie | Séances | Capsules | Vidéo | Travail | Rapport |
| --- | --- | --- | --- | --- | --- |
| I | 3 + jalon | 20 | 2 h 00 | 12 h | 1 : 6,0 |
| II | 5 + jalon | 31 | 3 h 18 | 18 h | 1 : 5,5 |
| III | 6 + jalon | 34 | 3 h 26 | 21 h | 1 : 6,1 |
| IV | 4 + projet | 27 | 2 h 44 | 15 h | 1 : 5,5 |
| Transversales | — | 4 | 19 min | — | — |
| **Total** | **18 + 4** | **116** | **11 h 47** | **66 h** | **1 : 5,6** |

Douze capsules face caméra, cent quatre sans visage.

**Le plan sort à 1 : 5,6, et non au 1 : 7 visé.** C'est écrit ici plutôt que maquillé en
raccourcissant les durées sur le papier : les durées annoncées sont celles qu'il faut réellement.
Pour revenir à 1 : 7, il faut retirer deux heures, et les capsules à retirer en premier sont
celles qui montrent du code **écrit en entier** — II.6.5, II.7.3, III.9.4, III.13.3, IV.16.2,
IV.17.2, IV.18.2. Le texte de la leçon porte déjà ce code ligne à ligne ; la vidéo n'y ajoute que
le plaisir de le voir apparaître. Ce sont aussi les plus longues à tourner.

Ne retirez jamais à la place une capsule de mesure ou d'échec montré : ce sont celles qu'aucun
texte ne remplace.

## Ordre de tournage

Ne tournez pas dans l'ordre des séances.

1. **T.1, préparer son poste.** C'est la capsule la plus regardée de toute la filière, celle qui
   demande le plus de reprises, et celle dont la qualité décide du taux d'abandon. Vous
   apprendrez l'outillage dessus, et vous la retournerez une fois le reste en boîte.
2. **Les capsules de schéma**, les plus faciles, pour prendre le rythme : I.1.2, I.2.1, II.4.3,
   II.6.2, III.13.1, IV.15.3. Aucune lumière, aucune prise de risque, et le montage fait tout.
3. **Les capsules de terminal et d'éditeur**, qui demandent de préparer l'état du dépôt avant
   d'enregistrer. Tournez-les partie par partie, dans l'ordre du cours, parce que l'état du dépôt
   d'une capsule est celui que la précédente a laissé.
4. **Les douze capsules face caméra en dernier**, quand le reste est en boîte et que vous savez
   exactement ce que l'apprenant aura vu avant. Elles se tournent en une seule séance de plateau,
   avec la même lumière et le même cadrage, ce qui est la seule façon d'obtenir une série qui se
   tient.

Les conducteurs des capsules face caméra se génèrent avec `outils/video/conducteurs.py` ; le reste
de la chaîne, découpe, sous-titres et habillage, est décrit dans `docs/produire-une-video.md`.
