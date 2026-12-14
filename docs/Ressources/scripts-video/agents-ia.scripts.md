# Scripts des vidéos de présentation, IA agentique : comprendre, concevoir et maîtriser les agents IA

Rendu par `python outils/video/presentations.py` : ne pas corriger ici, corriger la source.

## 1. Vidéo d'ouverture

### Face caméra · `I.1.1-ouverture`

**0:00 – 0:11   Qui parle**

> Bonjour.  
> Je suis Waopron Coulibaly, passionné d'intelligence artificielle, comme vous.  
> Le parcours que je m'apprête à entamer avec vous s'intitule « Agent IA ».  
> «  silence, 2 secondes comptées  »  

**0:11 – 0:26   Ce que promet le parcours**

> Il va de ce que sait faire un modèle de langage,  
> jusqu'à l'agent tenu en production, branché sur un vrai système d'information.  
> Pas seulement une démonstration.  
> Un agent qui tourne, qui se mesure, et qui se reprend quand il tombe.  

**0:26 – 0:47   Comment il est fait**

> Ce parcours est organisé en quatre parties, composées de vingt-deux séances.  
> Chaque partie se suit et se certifie seule.  
> Prises dans l'ordre, elles forment une progression complète.  
> Un projet final commun les traverse :  
> les trois premières parties en déposent une base,  
> la quatrième la rend et la défend.  
> «  silence, 2 secondes comptées  »  

**0:47 – 1:12   Ce qu'on vous demande**

> Tout le code s'écrit dans le cours, fichier après fichier, avec ses tests.  
> Vous n'avez donc besoin d'aucun compte chez un fournisseur de modèle pour commencer.  
> Ce qu'on vous demande, c'est de taper ce que vous voyez,  
> et de tenir votre fichier de décisions dès la première séance.  
> Je serai heureux de faire ce chemin avec vous.  
> Alors, sans tarder, on commence par la partie I.  

**Puis générique**

> [ne rien dire, le carton prend la suite]  

### Puis la description de la formation · `IA.generale`

*Présentation · IA agentique : comprendre, concevoir et maîtriser les agents IA · 1 min 20 s à l'écran*

**0:00 – 0:10 · La carte**

*Image : Carte de la filière : les quatre parties en ligne, le projet final au bout.*

> Avant d'entrer dans la partie I, voici le chemin en entier.  
> Le parcours compte quatre parties, dix-huit séances, et un projet final.  

**0:10 – 0:24 · Le projet**

*Image : Dessin : une pile de factures triée par l'agent, puis une main qui valide.*

> Le fil rouge est un agent de recouvrement.  
> Il repère les factures impayées, écarte les litiges, et rédige des relances.  
> Il demande toujours l'accord d'une personne avant d'agir.  

**0:24 – 0:50 · Les quatre étapes**

*Image : Carte : les quatre parties s'allument l'une après l'autre.*

> La partie I ouvre le modèle de langage, et apprend à écrire des prompts mesurés.  
> La partie II construit l'agent à la main, sans aucun framework.  
> La partie III lui donne une mémoire, une recherche dans les documents, et compare les frameworks.  
> La partie IV le sécurise, le déploie, et le tient en production.  

**0:50 – 1:13 · Comment avancer**

*Image : La carte entière, puis le générique.*

> Chaque partie se suit et se certifie seule.  
> Chaque partie dépose une pièce du projet final.  
> Tout le code s'écrit dans le cours, avec ses tests.  
> Au début de chaque partie, une courte vidéo dit ce que vous allez voir, retenir et savoir faire.  
> On commence.  

## 2. Début de chaque sous-parcours

### `IA.I.explicatif`

*Partie I · Agents IA I : comprendre et piloter un modèle de langage · 1 min 22 s à l'écran*

**0:00 – 0:24 · Ce que vous allez voir**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix.*

> Partie I : comprendre et piloter un modèle de langage.  
> trois séances, avant d'écrire le moindre agent.  
> Vous verrez l'histoire des agents, et ce que chaque époque a appris.  
> Puis l'intérieur d'un modèle : les jetons, les plongements, l'attention.  
> Et enfin un prompting qui se mesure, au lieu de se deviner.  

**0:24 – 0:49 · Ce qu'il faut retenir**

*Image : Dessin : la boîte du modèle qui s'ouvre, puis un prompt rangé dans un dossier versionné.*

> Un modèle de langage prédit le jeton suivant. Tout le reste en découle.  
> Ses échecs ne sont pas arbitraires : on les prévoit quand on sait ce qu'il calcule.  
> Le prompt d'un agent n'est pas une conversation.  
> C'est un composant : on le versionne, on le teste, on le mesure.  

**0:49 – 1:15 · Ce que vous saurez faire**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> Vous saurez comparer deux modèles sur vingt cas, et choisir.  
> Vous saurez écrire un prompt d'agent et la description d'un outil.  
> Et vous saurez poser un plafond de dépense, avant d'écrire l'agent.  
> La partie se ferme sur le registre de prompts et le plafond de coût.  
> C'est la première pièce du projet final.  

### `IA.II.explicatif`

*Partie II · Agents IA II : construire un agent sans framework · 1 min 10 s à l'écran*

**0:00 – 0:20 · Ce que vous allez voir**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix.*

> Partie II : construire un agent sans framework.  
> cinq séances, avec tout le code écrit ensemble.  
> Vous verrez l'anatomie d'un agent, l'appel d'outils, et la boucle.  
> Puis un vrai modèle branché sur cette boucle, l'état, la mémoire et la reprise sur erreur.  

**0:20 – 0:41 · Ce qu'il faut retenir**

*Image : Dessin : la boucle en quatre temps, avec son compteur de tours et la main qui valide.*

> Un agent, c'est une boucle : lire, décider, agir, observer, recommencer.  
> Cette boucle a toujours une limite de tours et une condition d'arrêt.  
> Les actions qui changent quelque chose attendent l'accord d'une personne.  
> Une reprise ne refait jamais deux fois la même action.  

**0:41 – 1:03 · Ce que vous saurez faire**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> Vous saurez écrire une boucle d'agent en Python, sans framework.  
> Vous saurez y brancher un vrai modèle, et mesurer ce qu'il coûte.  
> Et vous saurez interrompre l'agent, puis le reprendre sans doublon.  
> La partie se ferme sur l'agent complet, de la boucle jusqu'à la reprise.  

### `IA.III.explicatif`

*Partie III · Agents IA III : mémoire, documents, cadres et interopérabilité · 1 min 24 s à l'écran*

**0:00 – 0:25 · Ce que vous allez voir**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix.*

> Partie III : la mémoire, les documents, les frameworks et l'interopérabilité.  
> six séances.  
> Vous verrez la mémoire longue, et une recherche dans les documents qui cite ses sources.  
> Puis le même agent refait avec LangChain, LangGraph, CrewAI, PydanticAI et GenAI.  
> Enfin MCP pour partager des outils, et plusieurs agents qui travaillent ensemble.  

**0:25 – 0:51 · Ce qu'il faut retenir**

*Image : Dessin : une réponse reliée par un fil à son document source ; puis cinq écritures du même agent côte à côte.*

> La fenêtre de contexte n'est pas un disque dur : l'agent oublie tout entre deux appels.  
> Une réponse tirée des documents doit citer le document d'où elle vient.  
> Un framework fait une partie du travail à votre place, et cela a un coût.  
> On le choisit sur des mesures, pas sur sa réputation.  

**0:51 – 1:17 · Ce que vous saurez faire**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> Vous saurez construire une recherche documentaire qui cite ses sources.  
> Vous saurez écrire le même agent avec plusieurs frameworks, et choisir le bon.  
> Et vous saurez publier des outils en MCP, sans exposer ceux qui écrivent.  
> La partie se ferme sur une recherche qui cite ses sources, et le choix argumenté d'un framework.  

### `IA.IV.explicatif`

*Partie IV · Agents IA IV : sécuriser, déployer et exploiter un agent · 1 min 11 s à l'écran*

**0:00 – 0:17 · Ce que vous allez voir**

*Image : Couverture du sous-parcours, puis ses séances qui s'inscrivent une à une, au rythme de la voix.*

> Partie IV : sécuriser, déployer et exploiter un agent.  
> quatre séances, puis le projet final.  
> Vous verrez l'injection de prompt, l'évaluation et les traces.  
> Puis le conteneur, le pipeline, la production, et un vrai système d'information.  

**0:17 – 0:41 · Ce qu'il faut retenir**

*Image : Dessin : un document qui cache une consigne, arrêté par la liste des outils permis.*

> Une consigne malveillante peut arriver cachée dans un document que l'agent lit.  
> On s'en protège par le moindre privilège et la validation humaine.  
> Un pipeline refuse de déployer quand un critère d'acceptation échoue.  
> En production, il faut savoir ce que fait l'agent, ce qu'il coûte, et quoi faire s'il casse.  

**0:41 – 1:04 · Ce que vous saurez faire**

*Image : Les livrables de la partie, posés l'un après l'autre, chacun coché quand la phrase le nomme.*

> Vous saurez évaluer un agent, et tracer chacune de ses exécutions.  
> Vous saurez l'empaqueter, et le déployer par un pipeline.  
> Et vous saurez le brancher sur Odoo, Dolibarr ou ERPNext, en lecture seule d'abord.  
> La partie se ferme sur le projet final, présenté en revue technique.
