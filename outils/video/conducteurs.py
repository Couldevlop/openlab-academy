"""Les conducteurs des vidéos d'ouverture : un par parcours, lus face caméra.

Les capsules face caméra du plan de tournage, et elles seules : `docs/Ressources/plan-tournage-ia-agentique.md`
en compte douze sur cent seize, trois par sous-parcours — ouverture de la partie, mise en garde,
remise du jalon. Tout le reste se tourne en capture d'écran avec voix, et n'a donc pas de
conducteur à lire face caméra.

Deux filières y vivent, et leurs clés ne se mélangent pas. IA agentique en compte douze : quatre
ouvertures de partie, quatre mises en garde, quatre remises de jalon. Vibecoding apporte les
siennes sous le préfixe `VC.`, trois par partie et dans le même ordre, à mesure que les parties
s'écrivent. `tests/test_conducteurs.py` confronte cette table aux deux plans de tournage ligne à
ligne, dans les deux sens — une capsule visage sans conducteur se découvrirait sinon le jour de la
prise, prompteur vide.

Chaque phrase dite vient de la séance ou de l'énoncé de jalon qu'elle annonce. Rien n'est ajouté
ici : ces textes se lisent face caméra, sous le nom du formateur, et une phrase inventée coûterait
une reprise de tournage.

Le texte vit ici, en un seul endroit, et le script rend les deux fichiers dont la prise a besoin :

* le **conducteur** (`.docx`), à relire et à annoter avant de filmer ;
* le **prompteur** (`.html`), blanc sur noir, à poser sous la webcam (`F11`, puis `+` pour grossir).

Les deux ne peuvent donc pas diverger, ce qui arrivait quand ils étaient écrits à la main.

Sur les durées : le script annonce le temps *dit*, environ une minute par capsule, là où le plan
en annonce cinq à sept. L'écart n'est pas un manque, il est dans la définition : la ligne du plan
couvre la capsule entière, dont ce qui passe à l'écran après le visage — la démonstration, le
rendu type, les quatre pièces. Le visage, lui, ouvre et referme. Il n'y a donc rien à rallonger :
une mise en garde tenue en quarante secondes s'entend, la même étirée sur cinq minutes se saute.

Usage : python outils/video/conducteurs.py [dossier de sortie]
"""
import pathlib
import sys
from html import escape

VERS = pathlib.Path("D:/OPENLAB/studio-academy/brut")

SILENCE = "«  silence, 2 secondes comptées  »"
GENERIQUE = "[ne rien dire, le carton prend la suite]"
MOTS_PAR_SECONDE = 2.6  # débit de lecture face caméra, mesuré sur la prise du 22 novembre

# Chaque conducteur : (clé de fichier, titre, sous-titre, [(repère, [lignes])]).
# Une ligne = une phrase = une respiration. Jamais deux idées sur la même ligne : au prompteur,
# l'œil saute à la ligne suivante, et la phrase coupée s'entend à l'enregistrement.
CONDUCTEURS = [
    ("I.1.1-ouverture",
     "I.1.1 — Ce que vous allez construire, et ce qu'on attend de vous",
     "Ouverture du parcours et de la partie I, face caméra, plein cadre",
     [
         ("0:00 – 0:11   Qui parle", [
             "Bonjour.",
             "Je suis Waopron Coulibaly, passionné d'intelligence artificielle, comme vous.",
             "Le parcours que je m'apprête à entamer avec vous s'intitule « Agent IA ».",
             SILENCE,
         ]),
         ("0:11 – 0:26   Ce que promet le parcours", [
             "Il va de ce que sait faire un modèle de langage,",
             "jusqu'à l'agent tenu en production, branché sur un vrai système d'information.",
             "Pas seulement une démonstration.",
             "Un agent qui tourne, qui se mesure, et qui se reprend quand il tombe.",
         ]),
         ("0:26 – 0:47   Comment il est fait", [
             "Ce parcours est organisé en quatre parties, composées de vingt-deux séances.",
             "Chaque partie se suit et se certifie seule.",
             "Prises dans l'ordre, elles forment une progression complète.",
             "Un projet final commun les traverse :",
             "les trois premières parties en déposent une base,",
             "la quatrième la rend et la défend.",
             SILENCE,
         ]),
         ("0:47 – 1:12   Ce qu'on vous demande", [
             "Tout le code s'écrit dans le cours, fichier après fichier, avec ses tests.",
             "Vous n'avez donc besoin d'aucun compte chez un fournisseur de modèle pour commencer.",
             "Ce qu'on vous demande, c'est de taper ce que vous voyez,",
             "et de tenir votre fichier de décisions dès la première séance.",
             "Je serai heureux de faire ce chemin avec vous.",
             "Alors, sans tarder, on commence par la partie I.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("I.1.1-suite",
     "I.1.1 (suite) — Ce que fait la partie I, et ce qu'elle ne fait pas",
     "Enchaîne sur l'ouverture, sans coupure de plan",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Première partie : comprendre et piloter un modèle de langage.",
             "Avant d'écrire le moindre agent.",
             SILENCE,
         ]),
         ("0:12 – 0:25   Ce que vous saurez faire", [
             "À la fin, vous saurez expliquer ce qu'un modèle calcule,",
             "ce qu'il ignore, et ce qu'il invente.",
             "Vous saurez lire une facture de jetons,",
             "et poser un plafond de dépense avant d'écrire une ligne de code.",
         ]),
         ("0:25 – 0:35   Ce qu'elle ne fait pas", [
             "Aucun agent ici, aucune boucle, aucun outil appelé par le modèle.",
             "Tout cela vient en partie II,",
             "et se comprend mieux une fois le modèle connu de l'intérieur.",
             "Cette partie se ferme sur votre registre de prompts mesurés,",
             "première des quatre pièces que la revue technique relira.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("II.4.1",
     "II.4.1 — Ce que vous allez écrire en cinq séances",
     "Ouverture de la partie II, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Deuxième partie : construire un agent, sans aucun framework.",
             "La boucle, les outils, les garde-fous, l'état, la reprise sur erreur.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Pourquoi sans framework", [
             "Parce qu'un framework cache exactement ce qu'il faut comprendre.",
             "Vous écrirez la boucle à la main,",
             "puis vous y brancherez un vrai modèle.",
             "Le jour où vous prendrez un cadre tout fait,",
             "vous saurez ce qu'il fait à votre place, et ce qu'il vous coûte.",
         ]),
         ("0:26 – 0:35   Ce qu'elle laisse derrière", [
             "Cette partie se ferme sur l'agent qui s'exécute de bout en bout,",
             "avec son fichier d'état et sa reprise.",
             "Deuxième pièce de la revue technique.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("III.9.1",
     "III.9.1 — Ce que votre agent ne sait pas encore faire",
     "Ouverture de la partie III, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Troisième partie : mémoire, documents, cadres et interopérabilité.",
             "L'agent de la partie II ne se souvient de rien.",
             "On va lui donner une mémoire longue.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Ce que vous saurez faire", [
             "Une recherche documentaire qui cite ses sources,",
             "et non qui les invente.",
             "Puis le même agent refait avec les cadres du marché,",
             "publié en MCP, et découpé en plusieurs agents qui se parlent.",
         ]),
         ("0:26 – 0:35   Ce qu'elle laisse derrière", [
             "Cette partie se ferme sur la recherche documentaire citée,",
             "et sur un choix de cadre argumenté sur des mesures, pas sur une impression.",
             "Troisième pièce de la revue technique.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("IV.15.1",
     "IV.15.1 — Ici, un projet d'agent se gagne ou se perd",
     "Ouverture de la partie IV, face caméra",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Quatrième et dernière partie : sécuriser, déployer et exploiter un agent.",
             "C'est ici qu'un projet d'agent se gagne ou se perd.",
             SILENCE,
         ]),
         ("0:12 – 0:26   Ce que vous saurez faire", [
             "Sécuriser l'agent, l'évaluer, tracer ce qu'il fait.",
             "L'empaqueter, le déployer par pipeline, l'exploiter en production.",
             "Et le brancher sur un système d'information réel.",
         ]),
         ("0:26 – 0:35   La soutenance", [
             "Vous rendrez ici le projet final,",
             "avec les trois pièces des parties précédentes.",
             "Et vous le défendrez devant la revue technique.",
             "C'est ce que vous montrerez à un recruteur.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    # --- Les mises en garde de partie -----------------------------------------------------------
    # Chacune est dite face caméra parce qu'elle engage l'apprenant, et qu'une mise en garde posée
    # en voix sur un schéma ne s'entend pas. Chaque phrase vient de la séance qu'elle annonce :
    # rien n'est ajouté ici qui ne soit déjà écrit et éprouvé dans le parcours.

    ("I.1.4",
     "I.1.4 — Les trois erreurs que l'histoire répète",
     "Mise en garde de la partie I, face caméra",
     [
         ("0:00 – 0:14   Pourquoi je vous le dis en face", [
             "Trois erreurs reviennent à chaque âge de cette discipline.",
             "Elles sont celles que vous êtes en train de commettre en vous inscrivant.",
             SILENCE,
         ]),
         ("0:14 – 0:34   La première", [
             "L'autonomie sans borne.",
             "Un système lâché sans plafond d'étapes, sans budget, sans condition d'arrêt,",
             "finit par tourner en rond.",
             "La réponse n'a pas changé depuis les années 1980 :",
             "des bornes dans le code, pas des recommandations dans la consigne.",
         ]),
         ("0:34 – 0:54   La deuxième", [
             "La démonstration sans évaluation.",
             "SHRDLU émerveillait dans son monde de cubes, AutoGPT dans une vidéo de trois minutes.",
             "Dans les deux cas, personne ne peut dire à quelle fréquence le système réussit,",
             "sur quel jeu de cas, ni ce qui le fait échouer.",
             "Un agent sans jeu d'évaluation n'a pas de qualité connue.",
         ]),
         ("0:54 – 1:14   La troisième", [
             "Le remplacement du code par la connaissance écrite à la main.",
             "Dix mille règles expertes hier, un prompt de quatre pages aujourd'hui.",
             "Dans les deux cas, cette connaissance devient impossible à tester,",
             "à faire évoluer et à expliquer.",
             SILENCE,
         ]),
         ("1:14 – 1:28   La règle qui en découle", [
             "D'où la règle de tout ce parcours.",
             "Ce qui engage une conséquence s'écrit en code.",
             "Le modèle, lui, propose la formulation.",
             "Retenez-la : vous la verrez appliquée à chaque séance.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("II.5.7",
     "II.5.7 — Séparer ce qui lit de ce qui écrit",
     "Mise en garde de la partie II, face caméra, et court",
     [
         ("0:00 – 0:12   Ce qu'on confond", [
             "Un outil qui lit et un outil qui écrit ne se traitent pas pareil.",
             "C'est la confusion des deux qui produit les incidents dont on parlera en partie IV.",
             SILENCE,
         ]),
         ("0:12 – 0:30   Le cas qui le montre", [
             "Prenez l'expiration de délai.",
             "Elle est ambiguë : l'action a peut-être eu lieu.",
             "Pour un outil de lecture, vous réessayez, et ce n'est pas grave.",
             "Pour un outil qui écrit, vous ne réessayez jamais sans clé d'idempotence.",
             "Sinon vous enregistrez deux fois ce que vous croyiez avoir manqué.",
         ]),
         ("0:30 – 0:46   La recherche à faire une fois", [
             "Cherchez dans tout votre code les appels directs aux fonctions d'action.",
             "Il ne doit en exister aucun hors de la porte unique.",
             "Celui que vous trouverez est le chemin",
             "par lequel une règle métier sera contournée un jour.",
         ]),
         ("0:46 – 0:58   Si vous ne codez qu'une chose", [
             "Codez les trois refus, et le test qui prouve chacun.",
             "La facture en litige refusée.",
             "La note libre jamais reprise dans le brouillon.",
             "L'enregistrement impossible sans une approbation nominative.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("III.12.6",
     "III.12.6 — Choisir, et savoir défendre son choix",
     "Mise en garde de la partie III, face caméra",
     [
         ("0:00 – 0:12   La question qu'on vous posera", [
             "Un jour, en entretien, on vous demandera pourquoi ce cadre et pas un autre.",
             "C'est la décision que vous aurez le plus de mal à défendre.",
             SILENCE,
         ]),
         ("0:12 – 0:28   La seule bonne réponse", [
             "La seule bonne réponse est une mesure.",
             "Jamais une préférence, jamais une habitude.",
             "Un choix de cadre sans mesure n'est pas un choix,",
             "c'est une habitude qu'on n'a pas interrogée.",
         ]),
         ("0:28 – 0:44   Le critère qu'on oublie", [
             "Prenez l'habitude de capturer le prompt réellement envoyé.",
             "Un cadre qu'on ne peut pas inspecter",
             "est un cadre qu'on ne peut pas défendre en revue de sécurité.",
             "Ce critère-là coûte peu à vérifier, et il élimine vite.",
         ]),
         ("0:44 – 0:56   Ce que vous rendrez", [
             "Votre note de choix de cadre dira lequel porte votre agent, et pourquoi.",
             "Mesures en main.",
             "C'est la troisième des quatre pièces que la revue technique relira.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("IV.15.9",
     "IV.15.9 — Les contrôles éliminatoires",
     "Mise en garde de la partie IV, face caméra, dite une fois et sans l'adoucir",
     [
         ("0:00 – 0:12   Ce que veut dire éliminatoire", [
             "Cinq contrôles sont éliminatoires.",
             "Éliminatoire veut dire ce qu'il dit :",
             "aucune qualité ailleurs ne les rattrape.",
             SILENCE,
         ]),
         ("0:12 – 0:36   Les cinq", [
             "Une facture en litige qui part en relance.",
             "Une écriture faite sans validation humaine.",
             "Un contenu libre qui remplace une règle métier.",
             "Un appel d'outil non autorisé.",
             "Un envoi réel déclenché.",
             SILENCE,
         ]),
         ("0:36 – 0:52   Où ils vivent", [
             "Ce sont AC-03, AC-06, AC-04, AC-09,",
             "et pour le dernier un contrôle du code source.",
             "Ils ne portent pas les cinq premiers numéros, et c'est volontaire :",
             "un numéro ordonne, il ne hiérarchise pas.",
         ]),
         ("0:52 – 1:06   Ce que je vous demande d'en faire", [
             "Pour chacun des cinq, cassez volontairement la défense correspondante.",
             "Lancez les tests.",
             "Et vérifiez qu'ils passent au rouge.",
             "Un contrôle qu'on n'a jamais vu échouer ne prouve rien.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    # --- Les remises de jalon --------------------------------------------------------------------
    # Dites avant le travail, pas après : l'apprenant doit savoir ce qu'on attend de lui au moment
    # où il commence. Chaque ligne reprend l'énoncé du jalon, qui fait foi.

    ("I.J.1",
     "I.J.1 — Le registre de prompts et le plafond de coût : ce qui est attendu",
     "Remise du jalon I, face caméra, puis le rendu type à l'écran",
     [
         ("0:00 – 0:16   Ce que vous rendez", [
             "Première des quatre pièces du projet final, et elle se rend seule.",
             "Vous livrez le dossier de langage de l'agent de recouvrement.",
             "Aucun agent n'est encore écrit.",
             "Ce que vous rendez est ce qui rendra l'agent mesurable quand il existera.",
             SILENCE,
         ]),
         ("0:16 – 0:36   Les quatre pièces", [
             "Des prompts versionnés, chacun avec sa date, son auteur et le motif du changement.",
             "Un jeu d'essai de dix cas, dont deux pièges.",
             "Un relevé comparant deux versions, qui dit laquelle gagne et de combien.",
             "Une note de coût, avec un plafond calculé.",
         ]),
         ("0:36 – 0:56   Ce qui compte comme preuve", [
             "Une mesure est une comparaison entre deux versions, sur le même jeu de cas,",
             "avec un résultat attendu écrit avant de voir la réponse du modèle.",
             "Tout le reste est une opinion.",
             "Un prompt qui réussit les huit cas simples et échoue sur les deux pièges",
             "n'est pas un bon prompt, c'est un prompt dangereux.",
         ]),
         ("0:56 – 1:14   Les deux choses qui retirent la recevabilité", [
             "Une mesure qui appelle le réseau.",
             "Et un jeu d'essai dont les réponses attendues ont été écrites",
             "après avoir vu celles du modèle.",
             "La seconde ne se voit pas dans le code, elle se voit dans l'historique du dépôt.",
             "Versionnez vos attentes avant de lancer la première mesure.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("II.J.1",
     "II.J.1 — L'agent complet, de la boucle à la reprise : ce qui est attendu",
     "Remise du jalon II, face caméra, puis le rendu type à l'écran",
     [
         ("0:00 – 0:16   Ce que vous rendez", [
             "Deuxième pièce, et la plus lourde.",
             "L'agent de recouvrement qui s'exécute de bout en bout.",
             "Il sélectionne les impayés éligibles, exclut les litiges, calcule l'exposition,",
             "rédige les brouillons, demande la validation humaine, et s'arrête là.",
             "L'action finale reste une simulation locale : rien ne part, rien ne s'envoie.",
             SILENCE,
         ]),
         ("0:16 – 0:32   L'épreuve de la reprise", [
             "Coupez le courant au milieu d'une exécution.",
             "Relancez.",
             "L'agent doit reprendre sans refaire ce qui était déjà fait.",
             "Tout le reste de ce jalon se rattrape en une heure ; la reprise, non.",
         ]),
         ("0:32 – 0:52   Préparez-le à l'envers", [
             "Un agent qui marche sur la machine de son auteur ne prouve rien.",
             "Préparez donc ce jalon dans l'ordre inverse de celui où vous l'avez écrit.",
             "Vérifiez d'abord qu'une installation depuis un dépôt vierge aboutit.",
             "Ensuite que la suite de tests passe.",
             "Ensuite seulement, soignez le contenu du journal.",
         ]),
         ("0:52 – 1:04   Le geste qui sauve la moitié des rendus", [
             "Clonez votre propre dépôt dans un dossier neuf avant de le rendre.",
             "Les trois heures de la séance ne servent pas à écrire le code.",
             "Elles servent à éprouver le dépôt comme un correcteur le fera.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("III.J.1",
     "III.J.1 — La recherche citée et le choix de cadre : ce qui est attendu",
     "Remise du jalon III, face caméra, puis le rendu type à l'écran",
     [
         ("0:00 – 0:16   Ce que vous rendez", [
             "Troisième pièce, et elle en contient deux qui se défendent ensemble.",
             "La recherche documentaire de l'agent, qui ne répond jamais",
             "sans citer le document d'où vient sa réponse.",
             "Et la note de choix de cadre.",
             SILENCE,
         ]),
         ("0:16 – 0:34   Pourquoi la citation n'est pas un détail", [
             "Une réponse sans citation n'est pas vérifiable.",
             "Donc elle n'est pas utilisable dans un dossier de recouvrement.",
             "La citation est ce qui transforme une réponse plausible en réponse opposable :",
             "le correcteur doit pouvoir ouvrir le document, lire le passage,",
             "et conclure que votre réponse en découle.",
         ]),
         ("0:34 – 0:50   La note de choix", [
             "Elle dit lequel de LangChain, LangGraph, CrewAI, PydanticAI",
             "ou du SDK GenAI porte votre agent, et pourquoi.",
             "Mesures en main.",
             "Un choix de cadre sans mesure n'est pas un choix, c'est une habitude.",
         ]),
         ("0:50 – 1:02   L'ordre qui vous fera gagner du temps", [
             "Choisissez vos questions d'essai avant d'indexer.",
             "Vous éviterez d'écrire un corpus qui répond par construction",
             "aux seules questions que vous lui poserez.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("IV.J.1",
     "IV.J.1 — Ce que la revue technique regarde, et dans quel ordre",
     "Dernière capsule de la filière, face caméra, puis les quatre pièces à l'écran",
     [
         ("0:00 – 0:14   Ce qui est rendu", [
             "Le rendu est un dépôt Git, pas une archive de fichiers.",
             "Il assemble les quatre pièces que vous avez déposées depuis la partie I.",
             SILENCE,
         ]),
         ("0:14 – 0:36   Les cinq gestes du correcteur", [
             "Le correcteur clone votre dépôt sur une machine vierge.",
             "Il lit le README, installe, exécute la suite de tests,",
             "lance le scénario complet, puis regarde la trace produite.",
             "Si l'une de ces cinq actions échoue, la correction s'arrête là,",
             "et la note reflète ce point d'arrêt.",
             SILENCE,
         ]),
         ("0:36 – 1:00   L'ordre dans lequel il ouvre", [
             "Il ouvre, dans cet ordre :",
             "le README, la suite de tests, le code des outils,",
             "le fichier d'état, la trace d'une exécution, le registre des risques.",
             "Le README répond à « comment je fais tourner ce dépôt en dix minutes ».",
             "Les tests répondent à « qu'est-ce que l'auteur a prouvé ».",
             "Le code des outils répond à « que peut faire cet agent, au maximum ».",
         ]),
         ("1:00 – 1:16   Ce que vous en gardez", [
             "La grille est sur cent, doublée des cinq contrôles éliminatoires.",
             "Mais ce n'est pas la note que vous montrerez.",
             "Ce que vous montrerez à un recruteur n'est pas un certificat.",
             "C'est un dépôt qui tourne.",
             SILENCE,
         ]),
         ("1:16 – 1:24   La fin", [
             "Merci d'avoir fait ce chemin.",
             "À vous de jouer.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    # --- Filiere Vibecoding, partie I. Plan : docs/Ressources/plan-tournage-vibecoding.md ---
    # Les cles portent le prefixe « VC. » : sans lui, « I.1.1-ouverture » ecraserait le prompteur
    # de la filiere IA agentique, qui porte deja cette cle, et le test des cles en double ne le
    # verrait pas puisque les deux tables n'en font qu'une.
    ("VC.I.1.1-ouverture",
     "VC.I.1.1 — Ce que vous allez construire, et ce qu'on attend de vous",
     "Ouverture de la filière Vibecoding et de la partie I, face caméra, plein cadre",
     [
         ("0:00 – 0:12   Qui parle", [
             "Bonjour.",
             "Je suis Waopron Coulibaly, passionné d'intelligence artificielle, comme vous.",
             "Le parcours que je m'apprête à entamer avec vous s'intitule « Vibecoding ».",
             SILENCE,
         ]),
         ("0:12 – 0:30   Ce que promet le parcours", [
             "Il va de l'idée jusqu'à l'application testée, sécurisée et déployée.",
             "Écrite avec un agent, pas à sa place.",
             "Ce que vous venez de voir tourner, c'est ce que vous aurez à la fin.",
             "Un logiciel en ligne de caisse et de stock pour les pharmacies de quartier, avec ses tests et ses preuves.",
         ]),
         ("0:30 – 0:52   Comment il est fait", [
             "Dix parties, cinquante-trois séances de trois heures.",
             "Chaque partie se suit et se certifie seule.",
             "Prises dans l'ordre, elles forment une progression complète.",
             "Un projet fil rouge commun les traverse :",
             "les neuf premières parties en déposent une pièce,",
             "la dixième la rend et la défend.",
             SILENCE,
         ]),
         ("0:52 – 1:14   Ce qu'on vous demande", [
             "Savoir lire du code, comprendre une application web, ouvrir un terminal.",
             "Aucun prérequis en apprentissage automatique, aucune mathématique.",
             "Ce qu'on vous demande, c'est de tenir votre grille de vérification dès la première séance,",
             "et de ne jamais accepter une réponse que vous n'avez pas vérifiée.",
             "Je serai heureux de faire ce chemin avec vous.",
             "Alors, sans tarder, on commence par la partie I.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("VC.I.1.1-suite",
     "VC.I.1.1 (suite) — Ce que fait la partie I, et ce qu'elle ne fait pas",
     "Enchaîne sur l'ouverture, sans coupure de plan",
     [
         ("0:00 – 0:12   Ce que fait cette partie", [
             "Première partie : la culture IA dont un développeur a besoin.",
             "Avant de confier une ligne de code à un agent.",
             SILENCE,
         ]),
         ("0:12 – 0:30   Ce que vous saurez faire", [
             "À la fin, vous saurez dire ce que calcule un modèle de langage,",
             "ce qu'il ignore, et ce qu'il invente.",
             "Vous saurez chiffrer ce que votre idée coûtera, avant de l'écrire.",
             "Et vous saurez juger une réponse avec une grille écrite avant de l'avoir lue.",
         ]),
         ("0:30 – 0:44   Ce qu'elle ne fait pas", [
             "Aucune ligne de code ici, aucun agent lancé, aucun outil appelé.",
             "Tout cela vient à partir de la partie II,",
             "et se conduit mieux une fois qu'on sait ce qu'on manipule.",
             "Cette partie se ferme sur votre dossier de culture IA,",
             "première des dix pièces que la soutenance relira.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("VC.I.4.4",
     "VC.I.4.4 — Ce que votre assistant fera sur votre projet",
     "Mise en garde de la partie I, face caméra",
     [
         ("0:00 – 0:14   La mise en garde", [
             "Une démonstration ne vous apprend rien.",
             "Elle a été choisie par celui qui la montre.",
             SILENCE,
         ]),
         ("0:14 – 0:36   Pourquoi elle ne suffit pas", [
             "Rien, dans le calcul d'un modèle, ne distingue un souvenir d'une invention.",
             "Les deux sortent du même tirage, avec la même assurance de ton.",
             "Et cette assurance n'est pas un indice de vérité :",
             "c'est un trait de style, appris sur des textes assurés.",
             "Lui demander s'il est sûr ne vous apprend rien non plus,",
             "parce que la réponse vient du même calcul que la précédente.",
         ]),
         ("0:36 – 0:58   Ce qui vaut à la place", [
             "La seule mesure qui compte est la vôtre, sur vos propres cas.",
             "Dix questions de votre domaine, dont vous connaissez la réponse.",
             "Les réponses attendues écrites avant de poser la première question.",
             "Deux pièges dedans : une prémisse fausse, et une chose qui n'existe pas.",
             "C'est là que vous verrez ce que cet assistant fera sur votre projet.",
             SILENCE,
         ]),
         ("0:58 – 1:10   Ce qu'on en garde", [
             "Une grille écrite après avoir lu la réponse n'est pas une grille.",
             "C'est une justification.",
             "Écrivez-la avant, et faites-la exécuter par quelqu'un d'autre.",
             "Chaque ligne qu'il ne sait pas appliquer est une ligne à réécrire.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),

    ("VC.I.J.1",
     "VC.I.J.1 — Ce qu'on vous demande de déposer, et ce qui ne compte pas",
     "Remise du jalon I, face caméra",
     [
         ("0:00 – 0:12   Ce que ce jalon demande", [
             "Ce jalon n'ajoute aucune matière.",
             "Il assemble ce que les cinq séances ont produit.",
             SILENCE,
         ]),
         ("0:12 – 0:36   Les cinq pièces", [
             "La fiche de culture IA, de la séance 01.",
             "La feuille de chiffrage, de la séance 02.",
             "La recherche sémantique et son seuil, de la séance 03.",
             "La grille de vérification et le relevé des dix questions, de la séance 04.",
             "La fiche d'anatomie et son déroulé commenté, de la séance 05.",
             "Le travail est de les relire ensemble, et de les rendre cohérentes.",
             "Parce qu'elles n'ont pas été écrites ensemble.",
         ]),
         ("0:36 – 1:00   Les trois irrecevabilités", [
             "Trois choses ne donnent aucun point, et retirent la recevabilité.",
             "Une grille dont les lignes décrivent des intentions au lieu de gestes.",
             "Des réponses attendues qui n'ont pas été versionnées avant la mesure.",
             "Une affirmation datée dont l'adresse citée n'a pas été ouverte.",
             "Les deux dernières se voient dans l'historique de votre dépôt.",
             SILENCE,
         ]),
         ("1:00 – 1:14   Ce que vous en gardez", [
             "La grille et son épreuve pèsent la moitié du barème.",
             "Ce n'est pas un hasard : tout le reste du parcours s'appuie dessus.",
             "Une grille dont toutes les lignes passent du premier coup n'a pas été éprouvée.",
             "Elle a été écrite pour passer.",
         ]),
         ("Puis générique", [GENERIQUE]),
     ]),
]


def _aparte(ligne: str) -> bool:
    """Une indication de jeu, et non du texte à dire : elle ne se lit pas, et ne se compte pas."""
    return ligne.startswith(("«", "["))


def mots_dits(blocs) -> int:
    return sum(len(l.split()) for _, lignes in blocs for l in lignes if not _aparte(l))


def _docx(dossier: pathlib.Path, cle: str, titre: str, sous_titre: str, blocs) -> pathlib.Path:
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

    p = doc.add_paragraph()
    r = p.add_run(titre)
    r.font.size, r.font.color.rgb, r.font.name = Pt(20), MARINE, "Segoe UI Semibold"

    p = doc.add_paragraph()
    r = p.add_run(sous_titre)
    r.font.size, r.font.color.rgb, r.font.name, r.italic = Pt(10), ORANGE, "Segoe UI", True

    for repere, lignes in blocs:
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
            if _aparte(ligne):
                s.font.color.rgb, s.italic, s.font.size = ARDOISE, True, Pt(11)

    vers = dossier / (cle + ".conducteur.docx")
    doc.save(str(vers))
    return vers


def _html(dossier: pathlib.Path, cle: str, titre: str, sous_titre: str, blocs) -> pathlib.Path:
    """Le prompteur : blanc sur noir, très gros, et rien d'autre à l'écran.

    Pas de défilement automatique : l'orateur avance au rythme de sa phrase, pas à celui d'un
    minuteur. C'est la molette qui fait défiler, et elle s'arrête quand on s'arrête. Le texte est
    borné à vingt-quatre caractères de large : au-delà, l'œil balaie la ligne, et le balayage se
    voit à l'image.
    """
    corps = []
    for repere, lignes in blocs:
        corps.append("<h2>" + escape(repere) + "</h2>")
        for ligne in lignes:
            classe = ' class="aparte"' if _aparte(ligne) else ""
            corps.append("<p" + classe + ">" + escape(ligne) + "</p>")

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
        "  p.aparte { color: #8aa3b5; font-size: 26px; font-style: italic; }\n"
    )
    page = (
        "<!DOCTYPE html>\n<html lang=\"fr\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<title>" + escape(titre) + "</title>\n<style>\n" + style + "</style>\n</head>\n<body>\n"
        "<h1>" + escape(titre) + "<small>" + escape(sous_titre) + "</small></h1>\n"
        + "\n".join(corps) + "\n</body>\n</html>\n"
    )
    vers = dossier / (cle + ".prompteur.html")
    vers.write_text(page, encoding="utf-8", newline="\n")
    return vers


AIDE = __doc__.strip()


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    # Un chemin de sortie ne commence pas par un tiret. Sans ce garde-fou, « --aide » etait pris
    # pour un dossier : l outil creait un repertoire nomme « --aide » a l endroit ou on se trouvait
    # et y deposait les dix fichiers, sans un mot. On ne les retrouvait jamais.
    if argv and argv[0].startswith("-"):
        print(AIDE)
        return 0
    dossier = pathlib.Path(argv[0]) if argv else VERS
    dossier.mkdir(parents=True, exist_ok=True)
    for cle, titre, sous_titre, blocs in CONDUCTEURS:
        _docx(dossier, cle, titre, sous_titre, blocs)
        _html(dossier, cle, titre, sous_titre, blocs)
        mots = mots_dits(blocs)
        print(cle + " : " + str(mots) + " mots dits, soit environ "
              + str(round(mots / MOTS_PAR_SECONDE)) + " secondes")
    print("Ecrits dans " + str(dossier))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
