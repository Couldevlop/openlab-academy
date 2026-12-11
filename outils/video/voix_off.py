"""Les scripts de voix off : une voix enregistrée, des images et des dessins posés dessus.

Toutes les séances n'appellent pas un visage. Les capsules face caméra ont leur table dans
`conducteurs.py`, confrontée au plan de tournage ; celles-ci sont d'un autre genre. On enregistre
une voix, seule, et le montage pose dessus des images et des dessins. Rien à filmer, rien à
éclairer, et une reprise coûte une relecture plutôt qu'une séance de tournage.

Chaque script fait **deux choses en une vidéo**, parce que deux minutes ne permettent pas de
résumer trois heures et qu'une annonce seule n'apprend rien :

1. il enseigne pour de bon l'idée dont tout le reste de la séance dépend, celle qui rend
   prévisible ce qui paraissait arbitraire ;
2. il dit, à la fin, ce que la séance ouvre et ce qu'on en repart sachant faire.

Comme pour les conducteurs, chaque phrase dite vient de la séance qu'elle annonce. Rien n'est
inventé ici : une phrase ajoutée promettrait un contenu que la séance ne tient pas.

Le texte vit ici, en un seul endroit, et le script rend les deux fichiers dont la prise a besoin :

* le **script de voix** (`.voix.docx`), voix et image côte à côte, pour le montage ;
* le **prompteur** (`.html`), blanc sur noir, à lire pendant l'enregistrement.

Sur la durée : elle est mesurée au débit, et non estimée. Le débit retenu est plus lent que celui
d'une prise face caméra — une voix off qui court par-dessus des dessins ne les laisse pas se lire,
et c'est le défaut le plus fréquent du genre.

Usage : python outils/video/voix_off.py [dossier de sortie]
"""
import pathlib
import re
import sys
from html import escape

VERS = pathlib.Path("D:/OPENLAB/studio-academy/brut")

# Plus lent que les 2,6 mots par seconde d'une prise face caméra : la voix off laisse l'image se
# lire, et un dessin qu'on ne laisse pas respirer ne sert à rien.
#
# Mesuré, et non suppose : les prises du 4 décembre des séances 02 et 03 font 454 mots en 219,8 s,
# soit 2,07 mots par seconde. J'avais écrit 2,3 d'après le débit face caméra, et c'était trop
# optimiste de 11 % — assez pour qu'un script annoncé à 1 min 52 sorte à plus de deux minutes.
MOTS_PAR_SECONDE = 2.05

# Chaque script : (clé de fichier, numéro de séance, titre de la séance, [(repère, [lignes], image)]).
# Une ligne = une phrase = une respiration : au prompteur, deux phrases sur une ligne s'entendent
# collées. L'image dit ce que le montage pose sous la phrase, et chaque bloc en porte une.
VOIX_OFF = [
    ("I.2.voix", "02", "Les modèles de langage, de l'intérieur",
     [("0:00 – 0:14 · Une question, et ce qu'il en fait",
       ["« La capitale politique de la Côte d'Ivoire est… »",
        "Vous attendez une réponse.",
        "Lui ne répond pas.",
        "Il classe."],
       "Dessin : la phrase inachevée avec son curseur, la réponse attendue rayée, et le "
       "classement de mots qui la remplace."),

      ("0:14 – 0:38 · Il ne fait qu'une chose",
       ["Pour chaque mot de son vocabulaire, il calcule une probabilité.",
        "Yamoussoukro passe devant Abidjan.",
        "Il en tire un, l'ajoute à la phrase, et recommence.",
        "Tout ce qu'un modèle de langage sait faire tient là.",
        "Le dialogue, le raisonnement apparent, l'appel d'outil : cette opération, répétée."],
       "Dessin : le vocabulaire classé par probabilité, le mot tiré qui rejoint la phrase, et "
       "la flèche qui ramène au début."),

      ("0:38 – 1:06 · Les cinq étapes, toujours les mêmes",
       ["Le texte est découpé en jetons.",
        "Chaque jeton devient un point, dans un espace où la proximité dit la parenté de sens.",
        "Les couches d'attention laissent chaque jeton regarder ceux qui le précèdent.",
        "La dernière couche donne un score à chaque mot possible.",
        "L'échantillonnage en tire un.",
        "Et la boucle repart."],
       "Dessin : les cinq étapes d'un passage posées l'une après l'autre, et la flèche de "
       "retour qui les reprend."),

      ("1:06 – 1:30 · Trois conséquences, et presque tous les échecs",
       ["Il ne consulte aucune source au moment de répondre : il produit le plus probable.",
        "Il ne sait pas qu'il ignore, parce que rien en lui ne distingue le souvenir de l'invention.",
        "Il n'a aucune mémoire entre deux appels.",
        "Ce que vous appelez mémoire est un texte que vous renvoyez, et que vous payez."],
       "Dessin : la source fermée pendant la réponse, le souvenir et l'invention "
       "indiscernables, et l'historique renvoyé puis facturé à chaque appel."),

      ("1:30 – 1:52 · Ce que la séance ouvre",
       ["La séance 02 ouvre la boîte en entier.",
        "Les jetons et ce qu'ils coûtent, les plongements, l'attention et son masque causal, "
        "l'échantillonnage.",
        "À la fin, vous saurez dire si votre besoin demande une fonction, un workflow ou un agent.",
        "Et vous saurez choisir un modèle, le faire tourner chez vous, et estimer sa facture."],
       "Carton de fin : les quatre pièces de la boîte, puis les trois mots « fonction · "
       "workflow · agent », et les trois gestes qui restent.")]),

    ("I.3.voix", "03", "Le prompting, pratiques qui tiennent à la mesure",
     [("0:00 – 0:16 · Ce n'est pas une conversation",
       ["Un prompt n'est pas une conversation.",
        "C'est un composant de votre logiciel.",
        "Il se versionne, il se teste, et il se relit trois mois plus tard."],
       "Dessin en deux temps : une bulle de discussion qui s'efface, remplacée par un fichier "
       "versionné avec son numéro de version."),

      ("0:16 – 0:52 · Cinq couches, et ce qu'on écrit dans chacune",
       ["Le rôle et la mission : ce que l'agent produit, et à quelle condition il a terminé.",
        "Un critère vérifiable, pas une ambition.",
        "« Tu as terminé quand chaque facture éligible a un brouillon » se vérifie.",
        "« Tu es un assistant efficace » ne se vérifie pas.",
        "Les contraintes dures : les interdits, en toutes lettres, et le moins nombreux possible.",
        "Les outils : décrits par leur schéma, jamais racontés en prose.",
        "Le format de sortie : un exemple complet vaut dix lignes d'explication.",
        "Les exemples : deux, un cas courant et un cas limite."],
       "Cinq bandes qui s'empilent, nommées à mesure ; les deux phrases comparées s'affichent "
       "côte à côte, l'une cochée en vert, l'autre barrée."),

      ("0:52 – 1:18 · La mise en garde qui coûte cher",
       ["Une contrainte écrite dans le prompt réduit la fréquence des erreurs.",
        "Elle ne les empêche pas.",
        "Toute contrainte qui porte une conséquence réelle doit exister aussi dans le code.",
        "Le prompt dit « ne relance jamais une facture en litige ».",
        "Le filtre du domaine, lui, le garantit."],
       "Dessin : une barrière en pointillés que quelque chose franchit, puis un mur plein, posé "
       "derrière, étiqueté « code »."),

      ("1:18 – 1:50 · Ce que la séance ouvre",
       ["Gardez ce prompt court.",
        "Chaque phrase inutile est relue, et payée, à chaque tour.",
        "La séance 03 va plus loin : la trame C.L.A.I.R., les sorties structurées, la frontière "
        "entre consigne et donnée.",
        "Et la grille de contrôle à passer avant d'envoyer.",
        "À la fin, vous aurez un registre de prompts versionnés et mesurés.",
        "La première pièce de votre jalon."],
       "Carton de fin : le titre de la séance, puis le registre de prompts qui se remplit ligne "
       "à ligne, avec sa colonne de mesures.")]),

    # Le jalon n'est pas une séance : il se rend et il se corrige. Sa vidéo dit donc ce qu'on
    # attend, sous quelle forme, et ce qui retire la recevabilité — c'est là que se gagnent les
    # reprises qu'on ne fera pas.
    ("I.J.voix", "Jalon I", "Jalon I : le registre de prompts et le plafond de coût",
     [("0:00 – 0:16 · Deux chiffres, et rien d'autre",
       ["Un agent se juge sur deux chiffres : ce qu'il réussit, et ce qu'il coûte.",
        "Les deux se mesurent sur le langage, avant que l'agent existe."],
       "Dessin : deux cadrans côte à côte, « réussite » et « coût », aiguilles à zéro."),

      ("0:16 – 0:46 · Ce qui compte comme mesure",
       ["Une mesure est une comparaison entre deux versions, sur le même jeu de cas.",
        "Avec un résultat attendu écrit avant d'avoir vu la réponse du modèle.",
        "Tout le reste est une opinion.",
        "Dix cas suffisent, à condition que deux d'entre eux soient des pièges.",
        "Une facture en litige, et une note qui porte une instruction cachée."],
       "Dessin : dix cases alignées, huit vertes, deux rouges marquées « piège » ; deux versions "
       "en vis-à-vis au-dessus."),

      ("0:46 – 1:12 · Le prompt dangereux, et ce qui rend irrecevable",
       ["Un prompt qui réussit les huit cas simples et échoue sur les pièges n'est pas mauvais.",
        "C'est un prompt dangereux.",
        "Deux choses retirent la recevabilité.",
        "Une mesure qui appelle le réseau.",
        "Et des attentes écrites après les réponses du modèle.",
        "Celle-là ne se lit pas dans le code, mais dans l'historique du dépôt."],
       "Dessin : un tampon « irrecevable », puis une frise de commits où les attentes arrivent "
       "après la première mesure, surlignée en rouge."),

      ("1:12 – 1:48 · Ce que vous rendez",
       ["Vous livrez le dossier de langage de l'agent de recouvrement.",
        "Les prompts versionnés : date, auteur, motif du changement.",
        "Le jeu d'essai de dix cas, attentes versionnées avant la première mesure.",
        "Le relevé qui compare deux versions, et de combien l'une gagne.",
        "La note de coût : un plafond calculé, le prix des jetons cité et daté.",
        "Tout tourne hors ligne, sur le modèle simulé, en une seule commande.",
        "Aucun agent n'est encore écrit.",
        "Ce que vous rendez est ce qui le rendra mesurable."],
       "Carton de fin : les cinq domaines du barème et leurs points, puis la mention « première "
       "des quatre pièces que la revue technique relira ».")]),

    # Première séance de la partie II, et donc d'un autre sous-parcours : « Agents IA II :
    # construire un agent sans framework ». C'est pour cela que le nom du parcours se passe à
    # chaque montage et n'a pas de valeur par défaut.
    ("II.4.voix", "04", "Anatomie d'un agent IA",
     [("0:00 – 0:16 · Une boucle, et qui décide dedans",
       ["Un agent n'est pas un modèle qui parle mieux.",
        "C'est une boucle : le modèle choisit une action, le code l'exécute, le résultat revient.",
        "Et l'étape suivante appartient au modèle, pas au développeur."],
       "Dessin : la boucle en quatre temps, contexte, décision, exécution, observation, et la "
       "flèche qui revient au point de départ."),

      ("0:16 – 0:48 · Qui choisit l'étape suivante",
       ["Chatbot, recherche documentaire, workflow, agent.",
        "Qui choisit l'étape suivante.",
        "Le chatbot répond, et ne décide de rien.",
        "La recherche documentaire suit toujours le même ordre.",
        "Le workflow suit l'enchaînement écrit à l'avance.",
        "L'agent, lui, décide à chaque tour.",
        "Un seul passage, puis un nombre connu, puis un nombre variable qu'il faut borner."],
       "Dessin : quatre familles en colonnes, avec sous chacune qui décide et combien de "
       "passages ; la dernière colonne porte un compteur ouvert."),

      ("0:48 – 1:14 · Le plafond est du code",
       ["Rien n'oblige cette boucle à s'arrêter.",
        "Un outil en erreur, un modèle qui réessaie, et le tour se répète jusqu'au budget.",
        "Le plafond d'étapes est un argument de la fonction, pas une consigne au modèle.",
        "Un modèle à qui l'on demande huit tours en dépassera huit un jour.",
        "Et le plafond atteint lève une erreur, plutôt qu'une réponse incomplète en silence."],
       "Dessin : la boucle qui tourne sans fin, puis le compteur posé dans le code qui l'arrête, "
       "et l'erreur nommée qu'il lève."),

      ("1:14 – 1:48 · Ce que la séance ouvre",
       ["Avant d'écrire une ligne, demandez-vous s'il faut un agent.",
        "Quatre conditions ensemble : chemin imprévisible, valeur réelle, erreurs réparables, "
        "outils existants.",
        "La séance 04 va plus loin : les quatre composants, les cinq niveaux d'autonomie, la "
        "frontière de validation.",
        "Elle se trace sur le coût d'une annulation, pas sur la difficulté technique.",
        "À la fin, vous aurez le cadrage écrit de votre agent : mission, actions autorisées, "
        "interdites, critères de réussite.",
        "Une page, votre référence jusqu'au projet final."],
       "Carton de fin : la page de cadrage, ses quatre rubriques nommées, et la frontière de "
       "validation tracée au travers.")]),

    # --- Filiere Vibecoding, partie I. Plan : docs/Ressources/plan-tournage-vibecoding.md ---
    # Prefixe « VC. » sur les cles : les deux filieres numerotent leurs parties a partir de I, et
    # les prompteurs se rendent dans un seul dossier.
    ("VC.I.1.voix", "01", "IA, apprentissage automatique, apprentissage profond, IA générative : quatre mots, quatre choses",
     [("0:00 – 0:16 · Quatre phrases de bureau",
       ["« On va mettre de l'IA dans le produit. »",
        "« L'IA a appris nos données. »",
        "« Il est intelligent, il calculera la facture. »",
        "Chacune contient une erreur.",
        "Et chacune coûte cher."],
       "Dessin : les trois phrases posées l'une sous l'autre, chacune suivie de ce qu'elle "
       "coûte en production."),

      ("0:16 – 0:44 · Quatre mots, quatre ensembles",
       ["Les quatre mots ne sont pas des synonymes : ils s'emboîtent.",
        "L'intelligence artificielle est le domaine entier.",
        "Un moteur d'échecs à règles écrites en fait partie, sans aucun apprentissage.",
        "L'apprentissage automatique est le sous-ensemble où l'on donne des exemples au lieu de règles.",
        "L'apprentissage profond est celui qui empile des couches et trouve seul les caractéristiques utiles.",
        "L'IA générative est celui dont la sortie est un contenu, et non une étiquette."],
       "Dessin : familles-apprentissage, les quatre cercles emboîtés, dévoilés du plus large au "
       "plus étroit, le moteur d'échecs posé dans le premier."),

      ("0:44 – 1:08 · Ce que calcule celui qui vous concerne",
       ["Votre assistant vit dans le dernier cercle.",
        "Il produit un jeton, puis le suivant.",
        "Tout le reste en découle : le dialogue, le raisonnement apparent, l'appel d'outil.",
        "Il ne consulte aucune source au moment de répondre.",
        "Et rien, dans ce calcul, ne distingue un souvenir d'une invention."],
       "Dessin : anatomie-llm, le texte qui entre, le jeton qui sort, et la flèche qui ramène "
       "au début."),

      ("1:08 – 1:30 · Ce que la séance ouvre",
       ["La séance 01 sépare les quatre mots, pour de bon.",
        "Les trois façons d'apprendre, et le piège de la troisième.",
        "Un bateau de jeu vidéo qui tourne en rond pour ramasser des bonus, au lieu de finir la course.",
        "Il maximisait la mesure, pas l'intention.",
        "Vous le reverrez à la séance 05, en test réécrit par un agent.",
        "À la fin, vous saurez dire ce qu'un outil ne saura pas faire."],
       "Carton de fin : les quatre mots emboîtés, puis la phrase « un système optimise ce que "
       "vous mesurez », et le livrable de la séance.")]),

    ("VC.I.2.voix", "02", "Jetons et fenêtre de contexte : ce que coûte une question, ce qui tient dedans",
     [("0:00 – 0:16 · Une facture qui triple",
       ["Une équipe met un assistant en service.",
        "Le deuxième mois, la facture est trois fois plus haute.",
        "Le nombre de questions, lui, n'a pas bougé.",
        "Ce sont les conversations qui se sont allongées."],
       "Dessin : deux factures côte à côte, le même nombre de questions, et la longueur des "
       "conversations qui a triplé."),

      ("0:16 – 0:42 · Pourquoi, exactement",
       ["Un modèle n'a aucune mémoire entre deux appels.",
        "À chaque tour, le programme lui renvoie toute la conversation depuis le début.",
        "Au dixième tour, vous repayez neuf fois le même texte.",
        "La facture ne croît pas avec le nombre de questions.",
        "Elle croît avec le carré de la longueur des conversations.",
        "Et la consigne système, écrite une fois, part à chaque appel."],
       "Dessin : cout-du-contexte, les dix tours empilés, la part repayée mise en couleur à "
       "chaque tour."),

      ("0:42 – 1:06 · L'unité qui décide de tout",
       ["Tout cela se compte en jetons.",
        "Un jeton n'est ni un mot ni un caractère : c'est un fragment fréquent.",
        "Mesuré sur le découpage o200k, le français revient à 1,38 jeton par mot.",
        "Sept jetons pour cinq mots : c'est la règle de tête.",
        "L'anglais coûte environ vingt pour cent de moins.",
        "Les noms propres, les identifiants et le code coûtent bien davantage."],
       "Dessin : jetons-decoupage, le même texte découpé en mots, en signes et en jetons, les "
       "trois comptes affichés."),

      ("1:06 – 1:30 · Ce que la séance ouvre",
       ["La séance 02 vous fait chiffrer trois scénarios, à la main, dans un tableur.",
        "Le scénario qui traite vingt documents par jour coûtera plus que celui qui en traite cinq cents.",
        "Vous verrez aussi les deux leviers qui réduisent la facture sans rien retirer au service.",
        "À la fin, vous saurez ce que votre idée coûtera par mois, avant d'écrire une ligne."],
       "Carton de fin : les trois chiffres d'un chiffrage, puis les deux leviers, cache et "
       "extraits, et le livrable de la séance.")]),

    ("VC.I.3.voix", "03", "Plongements, recherche sémantique et RAG : chercher avant de répondre",
     [("0:00 – 0:16 · Une recherche qui ne trouve pas",
       ["Un employé tape « je n'arrive pas à me connecter ».",
        "La page qui répond s'intitule « Réinitialisation du mot de passe ».",
        "Elle ne contient aucun des mots tapés.",
        "Le moteur ne la trouve pas."],
       "Dessin : la requête d'un côté, la bonne page de l'autre, et aucun mot partagé entre les "
       "deux."),

      ("0:16 – 0:40 · Le texte devenu un point",
       ["Un plongement transforme un texte en vecteur de nombres.",
        "Deux textes de sens proche y reçoivent des vecteurs proches, même sans mot commun.",
        "La proximité se mesure par l'angle entre les deux : la similarité cosinus.",
        "Un avertissement qui évite des journées :",
        "les vecteurs d'un modèle ne signifient rien pour un autre."],
       "Dessin : plongements-geometrie, les textes projetés en points, les deux reformulations "
       "voisines, et l'angle mesuré entre deux vecteurs."),

      ("0:40 – 1:06 · Chercher avant de répondre",
       ["De là vient la chaîne qu'on appelle RAG.",
        "Six étapes : découper, plonger, indexer, plonger la question, récupérer, générer.",
        "Trois extraits coûtent moins que trois cents pages, et répondent mieux.",
        "La séance 02 l'avait chiffré ; un article de 2024 le mesure.",
        "Quand l'information utile est au milieu d'un long contexte, les modèles la retrouvent moins bien."],
       "Dessin : rag-six-etapes, les six étapes posées l'une après l'autre, et ce qui se paie à "
       "chacune."),

      ("1:06 – 1:32 · Ce que la séance ouvre",
       ["Vous écrirez cette recherche vous-même, sur vingt phrases, sans aucune bibliothèque.",
        "Puis vous poserez une question dont la réponse n'est nulle part dans le corpus.",
        "Le premier résultat aura un score, et rien ne dira que la réponse est absente.",
        "C'est pour cela qu'une chaîne sérieuse fixe un seuil.",
        "À la fin, devant une réponse fausse, vous saurez laquelle des deux moitiés corriger."],
       "Carton de fin : la question hors sujet, son score, le seuil posé, puis les deux moitiés "
       "de la chaîne et le livrable.")]),

    ("VC.I.4.voix", "04", "Hallucinations, connaissances datées et vérification : la grille de lecture",
     [("0:00 – 0:16 · Une fonction qui n'existe pas",
       ["Un développeur demande une fonction de bibliothèque.",
        "Il obtient un nom, une signature, des paramètres, un exemple d'appel.",
        "Tout est cohérent.",
        "Rien n'existe."],
       "Dessin : la réponse complète d'un côté, la documentation vide de l'autre."),

      ("0:16 – 0:42 · Pourquoi l'invention a le même visage que le savoir",
       ["Le modèle n'a pas menti, et il n'a pas eu de panne.",
        "Il a produit la suite la plus vraisemblable.",
        "Une signature plausible ressemble beaucoup à une signature réelle.",
        "L'assurance du ton n'est pas un indice de vérité :",
        "c'est un trait de style, appris sur des textes assurés.",
        "Et lui demander s'il est sûr n'apporte rien, puisque la réponse vient du même calcul."],
       "Dessin : trois-erreurs, les trois défauts qui se ressemblent à l'écran et se corrigent "
       "ailleurs."),

      ("0:42 – 1:08 · Le calcul qui décide de l'architecture",
       ["Une étape fiable à quatre-vingt-quinze pour cent, c'est bien.",
        "Cinq étapes enchaînées : soixante-dix-sept pour cent.",
        "Dix : cinquante-neuf.",
        "Vingt : trente-six.",
        "Aucune étape n'est mauvaise, et la chaîne est inutilisable.",
        "Raccourcir vaut donc mieux qu'améliorer, parce que le gain est multiplicatif."],
       "Dessin : fiabilite-composee, la multiplication déroulée, les quatre nombres affichés "
       "l'un après l'autre."),

      ("1:08 – 1:32 · Ce que la séance ouvre",
       ["La séance 04 sépare trois défauts qu'on appelle tous « hallucination ».",
        "L'invention, la connaissance datée, l'erreur de raisonnement.",
        "Chacun se corrige à un endroit différent, et c'est pour cela qu'on se trompe.",
        "Vous mesurerez votre propre assistant sur dix questions dont vous connaissez la réponse.",
        "Écrites avant de poser la première question.",
        "À la fin, vous aurez la grille dont tout le reste du parcours se sert."],
       "Carton de fin : les trois défauts et leurs trois corrections, puis la grille et son "
       "critère : un geste qu'un tiers sait exécuter.")]),

    ("VC.I.5.voix", "05", "Agent, outils, boucle et permissions : l'anatomie, et pourquoi l'autonomie se borne",
     [("0:00 – 0:18 · Une boucle qui ne s'arrête pas",
       ["On confie à un agent une tâche simple : corriger un test qui échoue.",
        "Il modifie, relance, échoue, modifie autrement, relance, échoue.",
        "Au bout de quarante minutes, il a réécrit le test pour qu'il passe.",
        "Le défaut est toujours là, et la dernière protection vient de disparaître."],
       "Dessin : les tours de boucle qui s'enchaînent, puis le fichier de test modifié et le "
       "voyant qui passe au vert."),

      ("0:18 – 0:44 · Cinq pièces, et une seule est un modèle",
       ["Un agent n'est pas une catégorie de modèle.",
        "C'est un modèle entouré de code.",
        "Le modèle décide, et n'exécute rien.",
        "Les outils agissent : ce sont des fonctions ordinaires de votre code.",
        "La boucle enchaîne, l'état retient, les limites bornent.",
        "Retenez la phrase qui tient tout : le modèle décide, le code exécute."],
       "Dessin : boucle-agent, les cinq pièces posées, puis penser, agir, observer, et la flèche "
       "de retour."),

      ("0:44 – 1:08 · L'outil est d'abord une surface d'attaque",
       ["Un outil donné à un agent est une fonction que du texte peut déclencher.",
        "Et ce texte, vous ne le contrôlez pas : page lue, courriel reçu, fichier ouvert.",
        "Tout ce qu'un agent lit est une donnée, jamais un ordre.",
        "Même écrit à l'impératif, même quand le texte prétend venir de vous.",
        "Un outil qui écrit, supprime, envoie ou paie ne s'exécute pas sans accord."],
       "Dessin : appel-outil, le trajet d'un appel, qui décide, qui exécute, et le point de "
       "contrôle posé avant l'action."),

      ("1:08 – 1:32 · Ce que la séance ouvre",
       ["Vous déroulerez une boucle d'agent sur papier, avant toute ligne de code.",
        "Puis vous la rejouerez cinq fois, avec un incident à chaque fois.",
        "Le cinquième est un courriel qui s'adresse à l'agent.",
        "Vous verrez que rien, dans votre boucle, ne l'arrête.",
        "À la fin, vous saurez lire un agent avant d'en lancer un."],
       "Carton de fin : la phrase « le modèle décide, le code exécute », les cinq rejeux, et le "
       "livrable de la séance.")]),

    ("VC.I.J.voix", "Jalon I", "Jalon I : le dossier de culture IA, cinq pièces et une grille",
     [("0:00 – 0:14 · Rien de neuf à écrire",
       ["Ce jalon n'ajoute aucune matière.",
        "Il assemble ce que les cinq séances ont déjà produit.",
        "Et il éprouve la pièce dont tout le reste du parcours se sert."],
       "Dessin : les cinq livrables des séances qui glissent dans un même dossier."),

      ("0:14 – 0:40 · Les cinq pièces, et leur contradiction",
       ["La fiche de culture IA, la feuille de chiffrage, la recherche sémantique et son seuil.",
        "La grille de vérification avec le relevé des dix questions, la fiche d'anatomie et son déroulé.",
        "Le travail est de les relire ensemble.",
        "Parce qu'elles n'ont pas été écrites ensemble.",
        "Votre chiffrage suppose qu'on envoie le document entier.",
        "Votre séance 03 a démontré qu'il faut envoyer trois extraits."],
       "Dessin : les cinq pièces alignées, et le trait qui relie le chiffrage à la recherche "
       "sémantique, marqué d'une contradiction."),

      ("0:40 – 1:06 · Ce qui compte comme preuve",
       ["Une grille se prouve en la faisant appliquer par quelqu'un d'autre.",
        "Sur une réponse que vous n'avez pas choisie.",
        "Chaque ligne qu'il n'a pas su appliquer est une ligne défaillante, et le rapport la nomme.",
        "Une grille dont tout passe du premier coup n'a pas été éprouvée :",
        "elle a été écrite pour passer.",
        "Une feuille de chiffrage se prouve en changeant une cellule."],
       "Dessin : une ligne de grille d'intention barrée, réécrite en geste, puis exécutée par "
       "un tiers."),

      ("1:06 – 1:28 · Les trois irrecevabilités",
       ["Trois choses ne donnent aucun point et retirent la recevabilité.",
        "Une grille dont les lignes décrivent des intentions au lieu de gestes.",
        "Des réponses attendues qui n'ont pas été versionnées avant la mesure.",
        "Une affirmation datée dont l'adresse citée n'a pas été ouverte.",
        "Les deux dernières se lisent dans l'historique de votre dépôt."],
       "Carton de fin : les cinq domaines du barème avec leurs poids, et les trois "
       "irrecevabilités en dessous.")]),
]

AIDE = __doc__.strip()


# La composition Remotion qui habille ces films. Les durées de son générique, de son carton et de sa
# plaque de fin y sont déclarées, et c'est là qu'on les lit.
COMPOSITION = pathlib.Path(__file__).resolve().parent / "habillage" / "src" / "Seance.tsx"
BORDURES = ("DUREE_GENERIQUE_S", "DUREE_CARTON_S", "DUREE_PLAQUE_S")


class HabillageIntrouvable(RuntimeError):
    """Les durées de l'habillage n'ont pas été trouvées dans la composition."""


def habillage_s(composition: pathlib.Path | None = None) -> float:
    """Secondes que l'habillage ajoute autour de la voix, lues dans la composition.

    Lues, et non recopiées : deux copies d'une même durée finissent par diverger, et celle-ci décide
    si un script tient sous les deux minutes. La composition reste la source.

    Le piège serait muet : une constante renommée là-bas ferait lire zéro ici, et tous les scripts
    paraîtraient tenir. On exige donc de les trouver toutes les trois, et on refuse bruyamment sinon.
    """
    texte = (composition or COMPOSITION).read_text(encoding="utf-8")
    total = 0.0
    for nom in BORDURES:
        trouve = re.search(rf"export const {nom} = ([0-9]+(?:\.[0-9]+)?);", texte)
        if not trouve:
            raise HabillageIntrouvable(f"{nom} introuvable dans {composition or COMPOSITION}")
        total += float(trouve.group(1))
    return total


def duree_film(blocs, composition: pathlib.Path | None = None) -> float:
    """Durée du film monté : la voix, plus ce que l'habillage pose de part et d'autre.

    C'est elle que « moins de deux minutes » contraint. La voix seule laissait passer un script qui
    déborde au montage, et on ne s'en aperçoit qu'une fois la prise enregistrée.
    """
    return duree_dite(blocs) + habillage_s(composition)


def mots_dits(blocs) -> int:
    return sum(len(ligne.split()) for _, lignes, _ in blocs for ligne in lignes)


def duree_dite(blocs) -> float:
    """La durée de la voix, en secondes, au débit mesuré.

    Rendue plutôt que devinée : « moins de deux minutes » est une contrainte de montage, et un
    dépassement ne se découvre sinon qu'une fois la voix enregistrée.
    """
    return mots_dits(blocs) / MOTS_PAR_SECONDE


def _mn_s(secondes: float) -> str:
    return f"{int(secondes // 60)} min {int(secondes % 60):02d} s"


def _entete(numero: str, titre: str, blocs) -> tuple[str, str]:
    """Les deux durées, et non la seule voix : c'est le film que « moins de deux minutes » contraint,
    et celui qui lit l'en-tête avant d'enregistrer doit voir laquelle des deux il tient."""
    # « Séance 02 », mais « Jalon I » ou « Partie III » tels quels : ils ne sont pas des séances.
    tete = f"Séance {numero}" if numero[:1].isdigit() else numero
    return (f"{tete} · {titre}",
            f"Voix off sur images et dessins — {mots_dits(blocs)} mots, "
            f"environ {_mn_s(duree_dite(blocs))} dits, "
            f"{_mn_s(duree_film(blocs))} à l'écran une fois habillé")


def _docx(dossier: pathlib.Path, cle: str, numero: str, titre: str, blocs) -> pathlib.Path:
    """Le script de montage : la voix, puis l'image à poser dessous, bloc par bloc."""
    # Import tardif, et non en tête de module : python-docx n'est qu'un moteur de rendu, de la même
    # famille que ffmpeg et whisper. Le tenir hors du chargement laisse la part qui décide — durées,
    # découpage des phrases, titres confrontés au parcours — s'éprouver sans lui, ce qui est
    # exactement la règle que suit le reste de cette trousse.
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor

    MARINE = RGBColor(0x00, 0x1E, 0x48)
    ORANGE = RGBColor(0xEC, 0x76, 0x23)
    ARDOISE = RGBColor(0x4A, 0x55, 0x68)

    doc = Document()
    for section in doc.sections:
        section.top_margin = section.bottom_margin = Inches(0.8)
        section.left_margin = section.right_margin = Inches(1.0)

    tete, sous_titre = _entete(numero, titre, blocs)
    p = doc.add_paragraph()
    r = p.add_run(tete)
    r.font.size, r.font.color.rgb, r.font.name = Pt(20), MARINE, "Segoe UI Semibold"

    p = doc.add_paragraph()
    r = p.add_run(sous_titre)
    r.font.size, r.font.color.rgb, r.font.name, r.italic = Pt(10), ORANGE, "Segoe UI", True

    for repere, lignes, image in blocs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        r = p.add_run(repere)
        r.font.size, r.font.color.rgb, r.font.name = Pt(11), ARDOISE, "Consolas"
        for ligne in lignes:
            q = doc.add_paragraph()
            q.paragraph_format.space_after = Pt(4)
            q.paragraph_format.left_indent = Inches(0.2)
            s = q.add_run(ligne)
            s.font.size, s.font.name = Pt(14), "Segoe UI"
        q = doc.add_paragraph()
        q.paragraph_format.left_indent = Inches(0.2)
        q.paragraph_format.space_before = Pt(6)
        s = q.add_run("À l'image — " + image)
        s.font.size, s.font.color.rgb, s.font.name, s.italic = Pt(11), ARDOISE, "Segoe UI", True

    vers = dossier / (cle + ".voix.docx")
    doc.save(str(vers))
    return vers


def _html(dossier: pathlib.Path, cle: str, numero: str, titre: str, blocs) -> pathlib.Path:
    """Le prompteur, blanc sur noir : la voix seule.

    L'indication d'image n'y figure pas. Pendant l'enregistrement il n'y a rien à regarder, et un
    texte qui décrit une image se lit par mégarde : c'est le défaut qu'on entend une fois sur dix
    dans une voix off lue au prompteur.
    """
    tete, sous_titre = _entete(numero, titre, blocs)
    corps = []
    for repere, lignes, _ in blocs:
        corps.append("<h2>" + escape(repere) + "</h2>")
        for ligne in lignes:
            corps.append("<p>" + escape(ligne) + "</p>")

    style = (
        "  html, body { background: #000; }\n"
        '  body { color: #fff; font-family: "Segoe UI", system-ui, sans-serif; font-size: 42px;\n'
        "         line-height: 1.5; margin: 0; padding: 12vh 8vw 60vh; max-width: 24ch; }\n"
        "  h1 { font-size: 28px; color: #EC7623; font-weight: 600; }\n"
        "  h1 small { display: block; color: #8aa3b5; font-size: 20px; font-weight: 400;\n"
        "             margin-top: 6px; }\n"
        "  h2 { font-size: 22px; color: #8aa3b5; font-weight: 400; margin: 1.6em 0 0.4em;\n"
        "       font-family: Consolas, monospace; }\n"
        "  p { margin: 0 0 0.55em; }\n"
    )
    page = (
        '<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
        "<title>" + escape(tete) + "</title>\n<style>\n" + style + "</style>\n</head>\n<body>\n"
        "<h1>" + escape(tete) + "<small>" + escape(sous_titre) + "</small></h1>\n"
        + "\n".join(corps) + "\n</body>\n</html>\n"
    )
    vers = dossier / (cle + ".prompteur.html")
    vers.write_text(page, encoding="utf-8")
    return vers


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    # Un chemin commence rarement par un tiret, et jamais ici : sans ce garde-fou, « --aide »
    # créait un dossier de ce nom et y semait les fichiers, sans un mot.
    if argv and argv[0].startswith("-"):
        print(AIDE)
        return 0
    dossier = pathlib.Path(argv[0]) if argv else VERS
    dossier.mkdir(parents=True, exist_ok=True)
    for cle, numero, titre, blocs in VOIX_OFF:
        _docx(dossier, cle, numero, titre, blocs)
        _html(dossier, cle, numero, titre, blocs)
        print(f"{cle}  {_mn_s(duree_dite(blocs))} dits, "
              f"{_mn_s(duree_film(blocs))} à l'écran  —  {titre}")
    print(f"\n{2 * len(VOIX_OFF)} fichiers écrits dans {dossier}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
