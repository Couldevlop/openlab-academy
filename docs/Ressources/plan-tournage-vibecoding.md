# Plan de tournage, filière Vibecoding avec Claude Code

Ce document liste les capsules à tourner, séance par séance, et ce qui apparaît à l'écran pour
chacune. Il est écrit pour être exécuté : chaque capsule porte une durée visée, une intention quand
elle n'est pas évidente, et la nature de l'image.

**Écrit le 8 décembre 2026**, au moment où la partie I est rédigée et publiée. Les neuf autres
parties sont annoncées mais pas encore écrites : leur table de capsules sera ajoutée ici au fur et
à mesure, et pas avant. Un plan de tournage écrit pour un contenu qui n'existe pas annonce des
capsules dont personne ne sait ce qu'elles montreraient.

**Mis à jour le 11 décembre 2026.** Les dix parties sont désormais écrites et publiées. Leurs
tables de capsules restent à écrire, partie par partie ; leurs vidéos de présentation, elles, sont
prêtes : voir la section qui suit.

Les principes de tournage sont ceux de la filière IA agentique, repris tels quels :
[plan-tournage-ia-agentique.md](plan-tournage-ia-agentique.md) les porte avec leur justification.
Ce qui suit n'en rappelle que ce qui change ou mérite d'être relu.

## Principes, rappelés

**Une capsule, une idée.** Si vous ne pouvez pas résumer la capsule en une phrase, c'est qu'il y en
a deux.

**Le cours écrit fait foi.** La leçon porte le détail, les tableaux, les sources et le livrable. La
vidéo montre ce qu'un texte montre mal : un enchaînement qui se déroule, une erreur qui apparaît,
une décision qui se prend. Tout ce qui se lit mieux qu'il ne s'écoute reste écrit.

**Trois capsules face caméra par partie, et pas une de moins.** Ouverture de la partie, mise en
garde, remise du jalon. Chaque sous-parcours se vend, se suit et se certifie seul : un apprenant qui
n'achète que la partie VII ne doit pas traverser dix-huit heures sans jamais voir qui lui parle.

**Pas de direct, pas de promesse de date.** Cette filière porte sur un outil qui change vite. Une
capsule qui cite un numéro de version, un tarif ou un nom de commande devra être retournée. Dites
« la version que vous venez d'installer », montrez la commande à l'écran, et laissez le texte de la
leçon porter ce qui se périme.

**Le son prime sur l'image.** C'est le seul poste où dépenser, et il ne coûte que du soin.

**Le rapport visé est d'un pour sept.** Une heure de vidéo pour sept heures de travail.

## Ce que veut dire la colonne « à l'écran »

| Nature | Ce qu'on voit | Ce que cela coûte à tourner |
| --- | --- | --- |
| **visage** | vous, plein cadre, sur le fond de marque | une mise en lumière, un prompteur, plusieurs prises |
| **schéma** | une figure de la séance, animée par étapes | aucune lumière, une voix posée, le montage fait tout |
| **terminal** | une exécution réelle, du lancement au résultat | préparer l'état du dépôt avant d'enregistrer |
| **éditeur** | le fichier qui s'écrit, en direct | répéter une fois, car on tape mal en parlant |
| **navigateur** | une fiche, une console, un tableau de bord réel | masquer les identifiants avant d'enregistrer |
| **tableur** | une feuille qui se recalcule sous l'œil | préparer la feuille vide, et ne remplir qu'à l'écran |

---

# Vidéos de présentation, à tourner avant les capsules

Elles ne remplacent aucune capsule : elles se placent devant. Deux sortes, dans cet ordre.

1. **La générale**, une seule vidéo pour la filière, en deux temps enchaînés. D'abord le face
   caméra `VC.I.1.1-ouverture`, **moins d'une minute et quart** ; puis, dans la même vidéo, la
   description de la formation en voix sur dessins, **environ deux minutes** : la carte des parties,
   le projet commun, la façon d'avancer. Script : `VC.generale`.
2. **Un explicatif par sous-parcours**, dix en tout, dans l'ordre de la carte de filière. Voix sur
   dessins, **de deux à trois minutes**, et toujours les trois mêmes temps : les objectifs, ce
   qu'on attend de vous, ce que vous obtiendrez à la fin. Chacun se pose en vidéo d'introduction de
   son sous-parcours.

Les textes vivent dans `outils/video/presentations.py`, et `python outils/video/presentations.py`
rend pour chacun le script de montage (`.voix.docx`), le prompteur (`.prompteur.html`), plus une
fiche de montage par filière (`vibecoding.montage.md`) qui donne l'ordre. Les nombres dits (parties,
séances) sont comptés dans les YAML, jamais écrits à la main.

Ce qui est automatisé, et ce qui ne l'est pas encore :

- la voix des explicatifs et de la générale se monte par `monter_voix_off.py`, qui les connaît
  déjà ; il refuse tant que leurs **dessins** n'existent pas (`dessins.py` ne les porte pas encore) ;
- la prise face caméra s'habille par `habiller.py`, comme les autres ;
- la jonction des deux rendus de la générale se fait à la main, bout à bout : aucune composition
  ne sait encore enchaîner une prise filmée et des dessins dans le même rendu.

# Partie I — La culture IA dont un développeur a besoin

Cinq séances et un jalon, 18 h. **Vingt-trois capsules, 2 h 22.**

Aucune ligne de code dans cette partie : rien à exécuter, donc aucune capsule de terminal. C'est la
partie la plus facile à tourner de toute la filière, et c'est une raison de commencer par elle.

## Séance 1, quatre mots, quatre choses

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.1.1 | Ce que vous allez construire, et ce qu'on attend de vous | 5 min | **visage**, puis l'application finie qui tourne |
| VC.I.1.2 | Quatre mots, quatre ensembles emboîtés | 6 min | schéma, un cercle démonté à la fois |
| VC.I.1.3 | Un modèle de langage ne fait qu'une chose | 5 min | schéma, la prédiction déroulée jeton par jeton |
| VC.I.1.4 | Trois façons d'apprendre, et le bateau qui tourne en rond | 6 min | schéma, puis la séquence du bateau de CoastRunners |
| VC.I.1.5 | Dix phrases de bureau, classées en direct | 5 min | tableau animé, une ligne à la fois |

**VC.I.1.1, intention :** c'est la première minute de toute la filière. Montrer le résultat final
avant d'annoncer quoi que ce soit, c'est-à-dire le logiciel de caisse et de stock des pharmacies qui tourne,
testée, déployée. Puis poser le contrat, et seulement ensuite dire qu'on commence par du
vocabulaire — sinon l'apprenant décroche avant de comprendre pourquoi.

**VC.I.1.4, intention :** la capsule qui décide du reste. Le détournement de la récompense n'est pas
une curiosité : c'est le mécanisme qu'on retrouvera à la séance 05 avec le test réécrit, et à la
partie VI avec la couverture de tests satisfaite sans rien vérifier. Montrer le bateau une fois vaut
dix explications.

## Séance 2, jetons et fenêtre de contexte

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.2.1 | Un jeton n'est ni un mot ni un caractère | 6 min | navigateur, un compteur de jetons en direct |
| VC.I.2.2 | Mesurez votre propre coefficient, une fois pour toutes | 6 min | navigateur, cinq textes à vous passés au compteur |
| VC.I.2.3 | La fenêtre n'est pas une mémoire | 5 min | schéma, la table qu'on débarrasse après chaque appel |
| VC.I.2.4 | Pourquoi le dixième tour repaie neuf fois le début | 6 min | schéma, les six tours empilés avec leur cumul |
| VC.I.2.5 | Trois scénarios chiffrés, en direct dans un tableur | 8 min | tableur, les trois lignes remplies et comparées |

**VC.I.2.2, intention :** la seule capsule de la partie où l'apprenant doit mettre les mains tout de
suite. Faites-le sur un texte à vous, pas sur un exemple : le coefficient mesuré sur son propre
corpus est celui qui servira, et c'est ce geste qu'on veut installer.

**VC.I.2.5, intention :** c'est la capsule qui vend la séance 03 sans la nommer. À la fin, le
scénario documentaire coûte plus que le scénario à cinq cents courriels, et personne ne l'avait
prévu. Laissez le silence après le résultat.

## Séance 3, plongements, recherche sémantique et RAG

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.3.1 | « Je n'arrive pas à me connecter » ne trouve pas « mot de passe » | 5 min | navigateur, la recherche par mots-clés qui échoue |
| VC.I.3.2 | Un texte devenu un point | 6 min | schéma, la projection animée des vingt phrases |
| VC.I.3.3 | Les six étapes, et ce qui se paie à chacune | 7 min | schéma, une étape à la fois |
| VC.I.3.4 | Vingt phrases, une similarité cosinus écrite à la main | 9 min | éditeur, du vecteur au classement affiché |
| VC.I.3.5 | La question hors sujet, et le score qui n'est pas nul | 6 min | éditeur, le classement trompeur puis le seuil posé |

**VC.I.3.4, intention :** la seule capsule d'éditeur de la partie. Vingt lignes, sans bibliothèque
de recherche. Tapez-les en parlant, et laissez voir une faute d'indice avant de la corriger.

**VC.I.3.5, intention :** c'est le moment où l'apprenant comprend qu'un moteur ne dit jamais « je ne
trouve rien » tout seul. Montrez le score du premier résultat sur une question absente du corpus,
lisez-le à voix haute, puis posez le seuil.

## Séance 4, hallucinations, connaissances datées et vérification

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.4.1 | Une fonction qui n'existe pas, décrite parfaitement | 6 min | navigateur, la réponse puis la documentation vide |
| VC.I.4.2 | Trois défauts, trois corrections, et pourquoi on se trompe d'endroit | 6 min | schéma, les trois chemins de correction |
| VC.I.4.3 | 95, 77, 59, 36 | 5 min | schéma, la multiplication déroulée étape par étape |
| VC.I.4.4 | Ce que votre assistant fera sur votre projet | 7 min | **visage**, puis le relevé des dix questions |
| VC.I.4.5 | Écrire une grille qu'un autre sait appliquer | 6 min | tableau animé, une ligne mauvaise réécrite en bonne |

**VC.I.4.3, intention :** quatre nombres, et toute l'architecture des agents en découle. Ne
l'allongez pas : la capsule la plus courte de la partie est celle qu'on revoit le plus.

**VC.I.4.4, intention :** la capsule de mise en garde de la partie, et donc face caméra. Une mise en
garde dite par une voix sur un schéma ne s'entend pas. Dites que la démonstration qu'on leur a
montrée a été choisie par celui qui la montrait, et que la seule mesure qui vaut est la leur, sur
leurs dix questions, avec les réponses écrites avant.

## Séance 5, agent, outils, boucle et permissions

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.5.1 | La boucle qui réécrit le test pour qu'il passe | 6 min | schéma, les quarante minutes résumées en six tours |
| VC.I.5.2 | Cinq pièces, et une seule est un modèle | 7 min | schéma, l'anatomie démontée pièce à pièce |
| VC.I.5.3 | Le modèle décide, le code exécute | 5 min | schéma, le trajet d'un appel d'outil |
| VC.I.5.4 | Dérouler une boucle sur papier, incident compris | 8 min | tableau animé, les cinq rejeux l'un après l'autre |

**VC.I.5.3, intention :** la phrase qui tient toute la sécurité des parties suivantes. Si une seule
capsule de la partie devait survivre, c'est celle-là.

**VC.I.5.4, intention :** le cinquième rejeu est celui du courriel qui s'adresse à l'agent. Lisez-le
à voix haute, posément, et laissez l'apprenant voir que rien dans la boucle ne l'arrête. C'est
l'ouverture de la partie VII.

## Jalon I, le dossier de culture IA

| # | Capsule | Durée | À l'écran |
|---|---|---|---|
| VC.I.J.1 | Ce qu'on vous demande de déposer, et ce qui ne compte pas | 7 min | **visage**, puis les cinq pièces à l'écran |
| VC.I.J.2 | Faire exécuter sa grille par quelqu'un d'autre | 6 min | navigateur, une grille appliquée en direct par un tiers |

**VC.I.J.1, intention :** la remise du jalon, face caméra. Insistez sur les trois irrecevabilités,
parce que ce sont elles qui coûtent une reprise de dossier : une grille d'intentions, des réponses
attendues écrites après la mesure, une adresse citée sans avoir été ouverte.

---

# Parties II à X

Le contenu des parties est écrit ; leurs tables de capsules restent à écrire. Ce qui est déjà fixé, et
qui vaut pour chacune :

- **Trois capsules face caméra par partie** : ouverture, mise en garde, remise du jalon. Trente au
  total pour la filière.
- **Les capsules de terminal et d'éditeur dominent à partir de la partie IV**, puisque l'application
  s'écrit. Elles se tournent partie par partie, dans l'ordre du cours, parce que l'état du dépôt
  d'une capsule est celui que la précédente a laissé.
- **Aucune capsule ne montre une interface d'outil en gros plan sans montrer d'abord la commande.**
  Une interface change ; une commande dans un terminal se retrouve.

## Capsules transversales, tournées une fois

| # | Capsule | Durée | Usage |
|---|---|---|---|
| VC.T.1 | Préparer son poste de travail | 7 min | avant la séance 1, servie dans les dix parties |
| VC.T.2 | Lire une trace d'exécution | 5 min | rappelée dès la partie II |
| VC.T.3 | Écrire un test avant le code | 5 min | rappelée dès la partie VI |
| VC.T.4 | Rendre son travail sur la plateforme | 3 min | avant chacun des dix jalons |

Ces quatre-là ne sont rattachées à aucune partie : elles sont servies à l'identique dans les dix,
parce qu'un apprenant qui n'achète que la partie VII a besoin des mêmes gestes que les autres.

## Le compte, pour ce qui est écrit

| Partie | Séances | Capsules | Vidéo | Travail | Rapport |
| --- | --- | --- | --- | --- | --- |
| I | 5 + jalon | 23 | 2 h 22 | 18 h | 1 : 7,6 |
| II à X | 43 + 9 jalons | à écrire | — | — | — |
| Transversales | — | 4 | 20 min | — | — |

Trois capsules face caméra sur vingt-trois pour la partie I, et vingt sans visage.

La partie I sort à 1 : 7,6, au-delà du 1 : 7 visé, et c'est normal : elle ne contient aucun code à
montrer, donc aucune capsule longue. Les parties qui construisent l'application descendront sous le
rapport visé, et c'est là qu'il faudra couper.

## Ordre de tournage

Ne tournez pas dans l'ordre des séances.

1. **VC.T.1, préparer son poste.** La capsule la plus regardée de la filière, celle qui demande le
   plus de reprises, et celle dont la qualité décide du taux d'abandon. Retournez-la une fois le
   reste en boîte.
2. **Les capsules de schéma de la partie I**, les plus faciles, pour prendre le rythme : VC.I.1.2,
   VC.I.1.3, VC.I.2.3, VC.I.3.2, VC.I.4.3, VC.I.5.2. Aucune lumière, aucune prise de risque, et le
   montage fait tout.
3. **Les capsules de navigateur, de tableur et d'éditeur**, qui demandent de préparer l'état avant
   d'enregistrer.
4. **Les trois capsules face caméra en dernier**, quand le reste est en boîte et que vous savez
   exactement ce que l'apprenant aura vu avant. Elles se tournent en une seule séance de plateau,
   avec la même lumière et le même cadrage, ce qui est la seule façon d'obtenir une série qui se
   tient.

Les conducteurs des capsules face caméra se génèrent avec `outils/video/conducteurs.py`, les scripts
de voix off avec `outils/video/voix_off.py` ; le reste de la chaîne, découpe, sous-titres et
habillage, est décrit dans [../produire-une-video.md](../produire-une-video.md).
