# Scripts des vidéos de présentation, IA agentique : comprendre, concevoir et maîtriser les agents IA

Rendu par `python outils/video/presentations.py` : ne pas corriger ici, corriger la source.

## 1. Vidéo d'ouverture

### Face caméra · `I.1.1-ouverture`

**0:00 – 0:11   Qui parle**

> Bonjour.  
> Je suis Waopron Coulibaly, passionné d'intelligence artificielle, comme vous.  
> Ce parcours s'appelle « Agents IA ».  
> «  silence, 2 secondes comptées  »  

**0:11 – 0:28   Ce que promet le parcours**

> Il va du modèle de langage jusqu'à l'agent tenu en production.  
> Un agent qui tourne, se mesure, et se reprend quand il tombe.  
> À la fin, vous aurez un agent de recouvrement branché sur un vrai système d'information.  

**0:28 – 0:46   Comment il est fait**

> Quatre parties, dix-huit séances de trois heures, et un jalon au bout de chacune.  
> Chaque partie se suit et se certifie seule.  
> Un même projet les traverse toutes, et la dernière le défend.  
> «  silence, 2 secondes comptées  »  

**0:46 – 1:11   Ce qu'on vous demande**

> Savoir lire un programme Python simple, et ouvrir un terminal.  
> Tout le code s'écrit dans le cours, avec ses tests.  
> Ce qu'on attend de vous : ne jamais croire une réponse que vous n'avez pas mesurée.  
> Je serai heureux de faire ce chemin avec vous.  
> Voici la formation en entier.  

**Puis générique**

> [ne rien dire, le carton prend la suite]  

### Puis la description de la formation · `IA.generale`

*Présentation · IA agentique : comprendre, concevoir et maîtriser les agents IA · 1 min 48 s à l'écran*

**0:00 – 0:12 · La carte**

*Image : Carte de la filière : les quatre parties en ligne, le projet final au bout.*

> Voici le chemin en entier.  
> Le parcours compte quatre parties et dix-huit séances de trois heures.  
> Elles suivent un ordre simple : comprendre, construire, outiller, exploiter.  

**0:12 – 0:37 · Le projet**

*Image : Dessin : une pile de factures triée par l'agent, puis une main qui valide.*

> Le fil rouge est un agent de recouvrement.  
> Il repère les factures impayées, écarte les litiges, et rédige des relances.  
> Il demande toujours l'accord d'une personne avant d'agir.  
> Une consigne malveillante est cachée dans ses données, et doit rester une donnée.  
> Toutes ses données sont fictives, et rien n'est jamais envoyé.  

**0:37 – 1:17 · Les quatre étapes**

*Image : Carte : les quatre parties s'allument l'une après l'autre.*

> La partie I ouvre le modèle de langage, et apprend à mesurer un prompt.  
> La partie II écrit l'agent à la main : la boucle, les outils, l'état et la reprise.  
> La partie III lui donne une mémoire, et une recherche qui cite ses sources.  
> Elle compare aussi les frameworks, et publie les outils en MCP.  
> La partie IV le sécurise, le déploie, et le tient en production.  
> Elle le branche enfin sur un vrai système d'information, en lecture seule d'abord.  

**1:17 – 1:41 · Comment avancer**

*Image : L'agent qui tourne à l'écran, puis la carte entière, et le générique.*

> Chaque partie se suit et se certifie seule.  
> Chaque partie se ferme sur un jalon, une pièce du projet final.  
> Tout le code s'écrit dans le cours, fichier après fichier, avec ses tests.  
> Au début de chaque partie, une vidéo dit ses objectifs, ses attentes et son résultat.  
> On commence.  

## 2. Début de chaque sous-parcours

### `IA.I.explicatif`

*Partie I · Agents IA I : comprendre et piloter un modèle de langage · 2 min 30 s à l'écran*

**0:00 – 0:49 · Les objectifs**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix. Puis : la boîte du modèle qui s'ouvre, puis un prompt rangé dans un dossier versionné.*

> Partie I : comprendre et piloter un modèle de langage.  
> Avant d'écrire le moindre agent, il faut savoir ce que le modèle calcule.  
> Premier objectif : situer les agents dans leur histoire, depuis 1966.  
> Vous saurez dire ce qui est nouveau, et ce qui ne l'est pas.  
> Deuxième objectif : ouvrir le modèle, ses jetons, ses plongements et son attention.  
> Vous saurez dire ce qu'il calcule, ce qu'il ignore, et ce qu'il invente.  
> Troisième objectif : lire une facture de jetons, et poser un plafond de dépense.  
> Quatrième objectif : écrire un prompt qui se mesure, au lieu de se deviner.  

**0:49 – 1:38 · Ce qu'on attend de vous**

*Image : Les prérequis cochés un à un, puis le rythme : une séance, un livrable, et le jalon au bout.*

> Pour suivre cette partie, il faut savoir lire et modifier un programme Python simple.  
> Il faut aussi être à l'aise avec un terminal, et installer des dépendances.  
> Aucun compte chez un fournisseur de modèle n'est demandé ici.  
> Les mesures se font sur un modèle simulé, et sur des relevés publiés.  
> La partie compte trois séances de trois heures, puis un jalon.  
> Chaque séance ajoute une étape au même dépôt, et se ferme sur un livrable.  
> On vous demande surtout de tenir votre fichier de décisions dès la première séance.  
> Chaque choix y est écrit, avec la mesure qui le justifie.  

**1:38 – 2:23 · Ce que vous obtiendrez à la fin**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> À la fin, vous saurez comparer deux modèles sur vingt cas, et choisir.  
> Vous saurez écrire le prompt d'un agent, et la description de ses outils.  
> Vous saurez prouver qu'une version du prompt fait mieux que la précédente.  
> Vous obtiendrez un registre de prompts versionnés, avec son jeu d'essai et ses mesures.  
> Et une note de coût, avec un plafond par exécution et par jour.  
> C'est la première des quatre pièces que la revue technique relira.  
> Cette partie se certifie seule : son attestation est à vous, même si vous vous arrêtez là.  

### `IA.II.explicatif`

*Partie II · Agents IA II : construire un agent sans framework · 2 min 23 s à l'écran*

**0:00 – 0:46 · Les objectifs**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix. Puis : la boucle en quatre temps, avec son compteur de tours et la main qui valide.*

> Partie II : construire un agent, sans aucun framework.  
> C'est le cœur du parcours : la mécanique, avant les outils tout faits.  
> Premier objectif : nommer les six briques d'un agent, et trouver celle qui manque.  
> Deuxième objectif : déclarer des outils, et valider chaque argument avant de l'exécuter.  
> Troisième objectif : écrire la boucle à la main, avec un budget d'étapes et un arrêt.  
> Quatrième objectif : brancher un vrai modèle, distant ou local, et tenir son coût.  
> Enfin, donner à l'agent un état durable, et une reprise qui ne crée pas de doublon.  

**0:46 – 1:36 · Ce qu'on attend de vous**

*Image : Les prérequis cochés un à un, puis le rythme : une séance, un livrable, et le jalon au bout.*

> Pour suivre cette partie, il faut la partie I, ou savoir déjà ce qu'est un jeton.  
> Il faut aussi lire du Python simple, et ouvrir un terminal.  
> Le dépôt de départ vous est fourni à l'état où la partie I le laisse.  
> Personne n'est bloqué par la partie précédente.  
> Jusqu'à la séance six, la boucle est déterministe : aucun compte n'est nécessaire.  
> À partir de la séance sept, prévoyez une clé d'API, ou un modèle local.  
> La partie compte cinq séances de trois heures, puis un jalon.  
> On vous demande de lancer les tests à chaque étape, et de les garder verts.  

**1:36 – 2:16 · Ce que vous obtiendrez à la fin**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> À la fin, vous saurez écrire une boucle d'agent en Python, et dire pourquoi elle s'arrête.  
> Vous saurez refuser une action tant qu'une personne ne l'a pas validée.  
> Vous saurez interrompre l'agent, puis le reprendre sans refaire deux fois la même action.  
> Vous obtiendrez un agent complet, installable sur une machine vierge.  
> Avec sa suite de tests, le journal d'une exécution, et son fichier d'état.  
> C'est la deuxième pièce du projet final.  
> Et la partie se certifie seule, comme les trois autres.  

### `IA.III.explicatif`

*Partie III · Agents IA III : mémoire, documents, cadres et interopérabilité · 2 min 15 s à l'écran*

**0:00 – 0:46 · Les objectifs**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix. Puis : une réponse reliée par un fil à son document source, puis cinq écritures du même agent côte à côte.*

> Partie III : la mémoire, les documents, les frameworks et l'interopérabilité.  
> Premier objectif : donner à l'agent une mémoire longue.  
> Et une recherche dans les documents qui cite toujours ses sources.  
> Deuxième objectif : refaire le même agent avec LangChain, puis LangGraph.  
> Vous verrez ce que le cadre apporte, et ce qu'il cache.  
> Troisième objectif : comparer CrewAI, PydanticAI et GenAI sur des mesures, pas sur des slogans.  
> Quatrième objectif : publier vos outils en MCP, pour qu'un autre programme les utilise.  
> Enfin, découper le travail entre plusieurs agents, et mesurer ce que cela coûte.  

**0:46 – 1:31 · Ce qu'on attend de vous**

*Image : Les prérequis cochés un à un, puis le rythme : une séance, un livrable, et le jalon au bout.*

> Pour suivre cette partie, il faut la partie II.  
> Ou un agent qui a déjà sa boucle, son état et sa reprise.  
> Le dépôt de départ vous est fourni à l'état où la partie II le laisse.  
> Cette fois, une clé d'API ou un modèle local est nécessaire dès la première séance.  
> Le modèle simulé reste utilisable pour tous les tests.  
> La partie compte six séances de trois heures, puis un jalon.  
> On vous demande de mesurer avant de choisir.  
> Chaque framework passe les mêmes douze critères, et vous notez les résultats.  

**1:31 – 2:08 · Ce que vous obtiendrez à la fin**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> À la fin, vous saurez construire une recherche documentaire qui cite ses sources.  
> Vous saurez écrire le même agent avec plusieurs frameworks, et défendre votre choix.  
> Vous saurez publier des outils en MCP, sans exposer ceux qui écrivent.  
> Vous obtiendrez la recherche citée, avec son jeu de questions et ses mesures.  
> Et une note de deux pages qui choisit un framework, chiffres à l'appui.  
> C'est la troisième pièce du projet final.  
> La partie se certifie seule.  

### `IA.IV.explicatif`

*Partie IV · Agents IA IV : sécuriser, déployer et exploiter un agent · 2 min 12 s à l'écran*

**0:00 – 0:47 · Les objectifs**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix. Puis : un document qui cache une consigne, arrêté par la liste des outils permis.*

> Partie IV : sécuriser, déployer et exploiter un agent.  
> C'est la dernière partie, et elle porte le projet final.  
> Premier objectif : nommer les risques propres aux agents, et poser leurs garde-fous.  
> Une consigne malveillante peut se cacher dans un document que l'agent lit.  
> Deuxième objectif : évaluer l'agent en continu, et tracer chacune de ses décisions.  
> Troisième objectif : l'empaqueter, et le déployer par un pipeline, sans geste à la main.  
> Quatrième objectif : l'exploiter, avec ses mesures, ses alertes et son plafond de dépense.  
> Enfin, le brancher sur Odoo, Dolibarr ou ERPNext, en lecture seule d'abord.  

**0:47 – 1:31 · Ce qu'on attend de vous**

*Image : Les prérequis cochés un à un, puis le rythme : une séance, un livrable, et le jalon au bout.*

> Pour suivre cette partie, il faut la partie III, ou un agent avec sa mémoire et sa recherche.  
> Il faut aussi savoir lancer une image de conteneur.  
> Le dépôt de départ vous est fourni à l'état où la partie III le laisse.  
> Une clé d'API ou un modèle local est nécessaire.  
> La partie compte quatre séances de trois heures, puis le projet final.  
> On vous demande de rendre un dépôt que quelqu'un d'autre installe en suivant une page.  
> Et de présenter votre agent en revue technique, preuves à l'appui.  

**1:31 – 2:05 · Ce que vous obtiendrez à la fin**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> À la fin, vous saurez tenir un agent en production, et conduire un incident.  
> Vous saurez expliquer une décision de l'agent un mois plus tard, grâce à ses traces.  
> Vous obtiendrez le projet final : un dépôt exécutable et documenté.  
> Avec ses diagrammes, ses tests, ses traces et ses mesures.  
> La revue technique relit aussi les trois pièces des parties précédentes.  
> Cette partie se certifie seule, et elle ferme le parcours.
