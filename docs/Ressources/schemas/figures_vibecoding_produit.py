"""Figures du sous-parcours Vibecoding III : cadrage produit, récits, règles métier, écrans.

Pourquoi un module de plus plutôt qu'un emprunt aux parcours existants : les figures des
parcours Python, DevOps et Linux illustrent leurs propres sujets. Posée sous une légende qui
parle de brief produit, la méthode CLAIR raconte la rédaction d'une demande à un modèle, et le
lecteur voit un dessin qui dit autre chose que la phrase qui l'annonce. Les figures réutilisées
ici le sont après avoir relu le texte qu'elles portent, pas leur nom de fichier.

Trois fonctions portent des faits datés, relevés le 8 décembre 2026 dans leurs sources, et sont
les premières à relire si ces sources changent :

- `vcp_recit_invest`         : INVEST, article de Bill Wake, 2003 (Agile Alliance).
- `vcp_critere_executable`   : mots-clés Gherkin, référence Cucumber.
- `vcp_trois_limites_temps`  : 0,1 s / 1 s / 10 s, Nielsen, d'après Miller 1968 et Card 1991.
"""
from trousse import Dessin


# ---------------------------------------------------------------------------
# Séance 01 — Utilisateur, problème, valeur
# ---------------------------------------------------------------------------

def vcp_brief_contestable() -> Dessin:
    d = Dessin(900, 430, "Un brief se juge à ce qu'on peut lui opposer")
    d.texte(450, 30, "Un brief se juge à ce qu'on peut lui opposer", taille=16, gras=True)
    d.texte(450, 52, "Cinq lignes. Chacune doit pouvoir être contredite par un fait.",
            taille=12, couleur="encre2")
    lignes = [
        ("Qui", "Le caissier d'une pharmacie de quartier", "Pas « les utilisateurs »", "s1"),
        ("Quel problème", "Il recopie les prix à la main, et se trompe", "Pas « manque d'outil »", "s2"),
        ("Quelle valeur", "Moins d'erreurs de caisse en fin de journée", "Pas « gain de temps »", "s3"),
        ("Quel résultat", "Zéro écart de caisse sur dix jours", "Mesurable, ou rien", "bon"),
        ("Quoi hors champ", "La gestion des stocks, la fidélité client", "Écrit, pas supposé", "attention"),
    ]
    y = 78
    for intitule, contenu, contre, teinte in lignes:
        d.boite(30, y, 180, 56, teinte=teinte, rayon=6)
        d.texte(120, y + 33, intitule, taille=13, gras=True)
        d.boite(222, y, 390, 56, teinte="trait", rayon=6)
        d.texte(417, y + 33, contenu, taille=12, couleur="encre")
        d.boite(624, y, 246, 56, teinte="attenue", rayon=6, tirets=True)
        d.texte(747, y + 33, contre, taille=12, couleur="encre2")
        y += 68
    d.texte(450, 418, "Une ligne qu'aucun fait ne peut contredire n'est pas un cadrage : "
                      "c'est une intention.", taille=12, couleur="encre2")
    return d


def vcp_probleme_ou_solution() -> Dessin:
    d = Dessin(900, 330, "Un problème s'observe, une solution se choisit")
    d.texte(450, 30, "Un problème s'observe, une solution se choisit", taille=16, gras=True)
    d.texte(450, 52, "Écrire la solution dans le brief ferme la question avant de l'avoir posée.",
            taille=12, couleur="encre2")
    d.boite(30, 76, 400, 200, teinte="attention", rayon=8)
    d.texte(230, 100, "Énoncé de solution", taille=13, gras=True)
    d.lignes_de_texte(230, 128, [
        "« Il faut une application mobile",
        "avec un tableau de bord",
        "et des notifications. »",
        "",
        "Rien à vérifier, rien à refuser :",
        "on ne peut qu'exécuter.",
    ], taille=12)
    d.boite(470, 76, 400, 200, teinte="bon", rayon=8)
    d.texte(670, 100, "Énoncé de problème", taille=13, gras=True)
    d.lignes_de_texte(670, 128, [
        "« Le caissier découvre l'écart",
        "de caisse le lendemain matin,",
        "quand le client est parti. »",
        "",
        "Trois solutions au moins, et",
        "un critère pour les comparer.",
    ], taille=12)
    d.fleche(450, 290, 450, 300, teinte="attenue")
    d.texte(450, 318, "Le brief porte le second. Le premier est une hypothèse, "
                      "et elle se note ailleurs.", taille=12, couleur="encre2")
    return d


def vcp_utilisateur_nomme() -> Dessin:
    d = Dessin(900, 350, "« L'utilisateur » n'existe pas")
    d.texte(450, 30, "« L'utilisateur » n'existe pas", taille=16, gras=True)
    d.texte(450, 52, "Deux personnes au même écran n'ont ni le même geste, ni la même urgence.",
            taille=12, couleur="encre2")
    colonnes = [
        ("Le caissier", "s1", ["20 fois par jour", "debout, pressé",
                               "un client attend", "veut deux gestes, pas six"]),
        ("La gérante", "s2", ["deux fois par semaine", "assise, le soir",
                              "veut comprendre un écart", "accepte dix clics pour voir"]),
        ("Le comptable", "s3", ["une fois par mois", "depuis un autre bureau",
                                "veut un export qui s'ouvre", "ne verra jamais l'écran"]),
    ]
    x = 30
    for titre, teinte, points in colonnes:
        d.boite(x, 76, 270, 200, teinte=teinte, rayon=8)
        d.texte(x + 135, 102, titre, taille=14, gras=True)
        d.lignes_de_texte(x + 135, 132, points, taille=12, interligne=20)
        x += 290
    d.texte(450, 304, "Le même écran les sert tous les trois, ou n'en sert qu'un : "
                      "c'est une décision, pas un détail.", taille=12, couleur="encre2")
    d.texte(450, 328, "Le brief nomme celui pour qui on arbitre quand leurs besoins "
                      "s'opposent.", taille=12, gras=True)
    return d


def vcp_valeur_et_resultat() -> Dessin:
    d = Dessin(900, 320, "Une fonctionnalité n'est pas une valeur")
    d.texte(450, 30, "Une fonctionnalité n'est pas une valeur", taille=16, gras=True)
    d.texte(450, 52, "La chaîne tient en trois maillons, et le dernier seul se mesure.",
            taille=12, couleur="encre2")
    etapes = [
        ("Ce qu'on construit", "un écran de saisie\nqui calcule le total", "attenue"),
        ("Ce que ça change", "le caissier ne recopie\nplus les prix", "s2"),
        ("Ce qu'on mesure", "zéro écart de caisse\nsur dix jours ouvrés", "bon"),
    ]
    x = 40
    for titre, corps, teinte in etapes:
        d.boite(x, 86, 240, 120, teinte=teinte, rayon=8)
        d.texte(x + 120, 112, titre, taille=13, gras=True)
        d.lignes_de_texte(x + 120, 142, corps.split("\n"), taille=12, interligne=19)
        if x < 500:
            d.fleche(x + 248, 146, x + 302, 146, teinte="s1")
        x += 290
    d.texte(450, 240, "Sans le troisième maillon, personne ne peut dire si le premier a servi.",
            taille=12, couleur="encre2")
    d.boite(170, 258, 560, 44, teinte="attention", rayon=6, tirets=True)
    d.texte(450, 285, "« Améliorer l'expérience » n'est pas un résultat : "
                      "rien ne le contredit jamais.", taille=12)
    return d


def vcp_agent_qui_conteste() -> Dessin:
    d = Dessin(900, 360, "Faire contester le besoin, sans céder l'arbitrage")
    d.texte(450, 30, "Faire contester le besoin, sans céder l'arbitrage", taille=16, gras=True)
    d.texte(450, 52, "On demande des objections, pas une décision : la question "
                     "le dit explicitement.", taille=12, couleur="encre2")
    d.boite(30, 78, 400, 240, teinte="s1", rayon=8)
    d.texte(230, 104, "Ce qu'on lui demande", taille=13, gras=True)
    d.lignes_de_texte(230, 134, [
        "« Liste les hypothèses de ce brief",
        "qu'aucun fait ne soutient. »",
        "",
        "« Quels utilisateurs ce périmètre",
        "exclut-il sans le dire ? »",
        "",
        "« Quel résultat de ce brief",
        "ne se mesure pas ? »",
    ], taille=12, interligne=19)
    d.boite(470, 78, 400, 240, teinte="attention", rayon=8)
    d.texte(670, 104, "Ce qu'on ne lui demande pas", taille=13, gras=True)
    d.lignes_de_texte(670, 134, [
        "« Ce périmètre te semble-t-il bon ? »",
        "",
        "« Choisis les trois priorités. »",
        "",
        "« Écris le brief à ma place. »",
        "",
        "Il répondra, et de façon plausible.",
        "Personne n'en sera responsable.",
    ], taille=12, interligne=19)
    d.texte(450, 344, "Une objection se vérifie contre un fait. Un arbitrage, "
                      "non : il s'assume.", taille=12, gras=True)
    return d


def vcp_arbitrage_qui_reste() -> Dessin:
    d = Dessin(900, 330, "Trois décisions qui ne se délèguent pas")
    d.texte(450, 30, "Trois décisions qui ne se délèguent pas", taille=16, gras=True)
    d.texte(450, 52, "Non parce que l'agent les ferait mal, mais parce qu'elles "
                     "engagent quelqu'un.", taille=12, couleur="encre2")
    blocs = [
        ("Qui on sert d'abord", "critique", "quand le caissier et la\ngérante veulent l'inverse"),
        ("Ce qu'on ne fera pas", "critique", "une exclusion coûte un\nclient, et c'est assumé"),
        ("Le seuil d'acceptation", "critique", "ce qui rend le lot\nlivrable, ou pas"),
    ]
    x = 40
    for titre, teinte, corps in blocs:
        d.boite(x, 82, 240, 120, teinte=teinte, rayon=8)
        d.texte(x + 120, 110, titre, taille=13, gras=True)
        d.lignes_de_texte(x + 120, 140, corps.split("\n"), taille=12, interligne=19)
        x += 290
    d.boite(40, 222, 820, 84, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 248, "Ce que l'agent fait bien, en revanche", taille=13, gras=True)
    d.texte(450, 272, "chercher les contradictions, proposer des découpages, "
                      "trouver les cas oubliés,", taille=12, couleur="encre2")
    d.texte(450, 292, "rédiger un premier jet qu'on corrige : du travail "
                      "d'instruction, pas de verdict.", taille=12, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 02 — Périmètre, priorités, exclusions
# ---------------------------------------------------------------------------

def vcp_perimetre_minimal() -> Dessin:
    """« Minimal » au sens d'Eric Ries, relevé le 8 décembre 2026 dans le glossaire de l'Agile
    Alliance : la version qui apporte le plus d'apprentissage validé pour le moindre effort. La
    même page nomme l'erreur courante, qui est de retenir « le plus petit » sans le critère
    d'apprentissage. La figure porte les deux. À relire si la page change.
    """
    d = Dessin(900, 380, "Minimal veut dire : ce qui apprend le plus pour le moindre effort")
    d.texte(450, 30, "Minimal veut dire : ce qui apprend le plus pour le moindre effort",
            taille=16, gras=True)
    d.texte(450, 52, "Pas le plus petit à construire. « Le plus petit » sans le critère "
                     "d'apprentissage est l'erreur courante.", taille=12, couleur="encre2")
    d.boite(30, 80, 270, 230, teinte="attention", rayon=8)
    d.texte(165, 106, "Trop petit", taille=14, gras=True)
    d.lignes_de_texte(165, 136, [
        "saisir un prix,",
        "et rien d'autre",
        "",
        "Le caissier ne peut pas",
        "finir sa journée avec :",
        "le résultat visé",
        "ne se produit jamais.",
    ], taille=12, interligne=19)
    d.boite(315, 80, 270, 230, teinte="bon", rayon=8)
    d.texte(450, 106, "Minimal", taille=14, gras=True)
    d.lignes_de_texte(450, 136, [
        "saisir, totaliser,",
        "clôturer la caisse",
        "",
        "Une journée entière couverte,",
        "donc on apprend si l'écart",
        "de caisse venait bien",
        "de la recopie des prix.",
    ], taille=12, interligne=19)
    d.boite(600, 80, 270, 230, teinte="attenue", rayon=8, tirets=True)
    d.texte(735, 106, "Trop gros", taille=14, gras=True)
    d.lignes_de_texte(735, 136, [
        "saisir, totaliser, clôturer,",
        "stocks, fidélité, rapports",
        "",
        "Livré trois mois plus tard,",
        "donc on apprend trois mois",
        "plus tard que la saisie",
        "était le mauvais problème.",
    ], taille=12, interligne=19)
    d.texte(450, 338, "Le test est toujours le même : qu'est-ce que ce périmètre "
                      "permet d'apprendre, et quand ?", taille=12, gras=True)
    d.texte(450, 362, "S'il faut attendre le lot suivant pour l'apprendre, "
                      "le périmètre est mal coupé.", taille=12, couleur="encre2")
    return d


def vcp_quatre_sorts_du_backlog() -> Dessin:
    d = Dessin(900, 350, "Quatre sorts, et un seul qui engage")
    d.texte(450, 30, "Quatre sorts, et un seul qui engage", taille=16, gras=True)
    d.texte(450, 52, "Une liste où tout est prioritaire ne dit rien : "
                     "la contrainte est la part du premier sort.", taille=12, couleur="encre2")
    sorts = [
        ("Indispensable", "critique", "sans lui, le résultat\nne se produit pas", "60 % au plus"),
        ("Utile", "s2", "le lot reste livrable\nsans lui", "le reste"),
        ("Souhaité", "attenue", "noté, daté, non promis", "aucune place"),
        ("Exclu", "attention", "écrit noir sur blanc,\navec la raison", "le plus relu"),
    ]
    x = 24
    for titre, teinte, corps, part in sorts:
        d.boite(x, 80, 204, 160, teinte=teinte, rayon=8)
        d.texte(x + 102, 106, titre, taille=13, gras=True)
        d.lignes_de_texte(x + 102, 134, corps.split("\n"), taille=12, interligne=19)
        d.texte(x + 102, 196, part, taille=12, gras=True, couleur="encre2")
        x += 214
    d.boite(60, 258, 780, 76, teinte="trait", rayon=8)
    d.texte(450, 284, "Le sort se relit à chaque lot, et il se négocie à la baisse, "
                      "jamais à la hausse :", taille=12)
    d.texte(450, 308, "un indispensable qui glisse en utile est une décision ; "
                      "l'inverse est un périmètre qui fuit.", taille=12, couleur="encre2")
    return d


def vcp_tranche_verticale() -> Dessin:
    d = Dessin(900, 360, "Une tranche verticale, pas une couche")
    d.texte(450, 30, "Une tranche verticale, pas une couche", taille=16, gras=True)
    d.texte(450, 52, "Trois couches finies ne se montrent à personne. "
                     "Une tranche fine se montre tout de suite.", taille=12, couleur="encre2")
    d.texte(225, 82, "Par couches", taille=14, gras=True)
    couches = ["Tous les écrans", "Toute l'API", "Toute la base"]
    y = 100
    for i, nom in enumerate(couches):
        d.boite(40, y, 370, 46, teinte="attention", rayon=6)
        d.texte(225, y + 28, nom, taille=12)
        y += 54
    d.boite(40, 268, 370, 60, teinte="attenue", rayon=6, tirets=True)
    d.lignes_de_texte(225, 290, ["Rien d'utilisable avant la dernière.",
                                 "L'erreur de cadrage se découvre à la fin."], taille=12)
    d.texte(675, 82, "Par tranches", taille=14, gras=True)
    tranches = [("Saisir un prix", "bon"), ("Totaliser", "s2"), ("Clôturer", "attenue")]
    x = 490
    for nom, teinte in tranches:
        d.boite(x, 100, 118, 154, teinte=teinte, rayon=6)
        d.texte(x + 59, 124, nom, taille=12, gras=True)
        for j, etage in enumerate(["écran", "API", "base"]):
            d.boite(x + 14, 140 + j * 36, 90, 30, teinte="trait", rayon=4)
            d.texte(x + 59, 160 + j * 36, etage, taille=11, couleur="encre2")
        x += 128
    d.boite(490, 268, 374, 60, teinte="bon", rayon=6, tirets=True)
    d.lignes_de_texte(677, 290, ["La première tranche se montre au caissier.",
                                 "Ce qu'il en dit change les deux suivantes."], taille=12)
    d.texte(450, 350, "La découpe verticale n'est pas plus rapide : elle fait arriver "
                      "la mauvaise nouvelle plus tôt.", taille=12, gras=True)
    return d


def vcp_exclusions_ecrites() -> Dessin:
    d = Dessin(900, 320, "Une exclusion non écrite revient toujours")
    d.texte(450, 30, "Une exclusion non écrite revient toujours", taille=16, gras=True)
    d.texte(450, 52, "Et elle revient au pire moment : la veille de la livraison, "
                     "comme une évidence.", taille=12, couleur="encre2")
    d.boite(30, 78, 400, 180, teinte="attention", rayon=8)
    d.texte(230, 104, "Non écrite", taille=13, gras=True)
    d.lignes_de_texte(230, 134, [
        "« On n'avait pas prévu les",
        "retours clients. »",
        "",
        "— « Ah bon ? Je pensais",
        "que c'était inclus. »",
        "",
        "Personne n'a tort. Rien ne tranche.",
    ], taille=12, interligne=19)
    d.boite(470, 78, 400, 180, teinte="bon", rayon=8)
    d.texte(670, 104, "Écrite, avec sa raison", taille=13, gras=True)
    d.lignes_de_texte(670, 134, [
        "« Hors champ : les retours clients.",
        "Raison : trois cas par mois,",
        "traités à la main sans gêne.",
        "À revoir si le volume triple. »",
        "",
        "La raison est ce qui permet",
        "de rouvrir la décision plus tard.",
    ], taille=12, interligne=19)
    d.texte(450, 300, "Une exclusion sans sa raison est un oubli déguisé : "
                      "au lot suivant, plus personne ne sait pourquoi.",
            taille=12, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 03 — Récits, critères, règles métier
# ---------------------------------------------------------------------------

def vcp_recit_invest() -> Dessin:
    """INVEST : liste et libellés relevés le 8 décembre 2026 dans le glossaire de l'Agile
    Alliance, qui attribue la grille à un article de Bill Wake, 2003. À relire si la page change.
    """
    d = Dessin(900, 400, "INVEST : six questions posées à un récit")
    d.texte(450, 30, "INVEST : six questions posées à un récit", taille=16, gras=True)
    d.texte(450, 52, "Grille proposée par Bill Wake en 2003. Un récit qui "
                     "échoue à l'une se réécrit.", taille=12, couleur="encre2")
    criteres = [
        ("I", "Indépendant", "se livre sans attendre un autre récit", "s1"),
        ("N", "Négociable", "dit le besoin, pas la solution retenue", "s2"),
        ("V", "Porteur de valeur", "quelqu'un remarque qu'il est livré", "bon"),
        ("E", "Estimable", "assez clair pour qu'on ose un ordre de grandeur", "s3"),
        ("S", "Petit", "tient dans une itération", "s1"),
        ("T", "Testable", "un critère existe, même sans test écrit", "bon"),
    ]
    y = 78
    for lettre, nom, corps, teinte in criteres:
        d.boite(40, y, 46, 44, teinte=teinte, rayon=6)
        d.texte(63, y + 29, lettre, taille=17, gras=True)
        d.boite(98, y, 230, 44, teinte="trait", rayon=6)
        d.texte(213, y + 28, nom, taille=13, gras=True)
        d.boite(340, y, 520, 44, teinte="attenue", rayon=6, tirets=True)
        d.texte(600, y + 28, corps, taille=12, couleur="encre2")
        y += 52
    d.texte(450, 388, "La grille ne juge pas l'idée : elle dit si le récit est "
                      "prêt à être estimé et livré.", taille=12, gras=True)
    return d


def vcp_critere_executable() -> Dessin:
    """Mots-clés Gherkin relevés le 8 décembre 2026 dans la référence Cucumber, qui les présente
    comme la structure de spécifications exécutables et les donne traduits en plusieurs langues.
    """
    d = Dessin(900, 390, "Un critère d'acceptation se lit comme un scénario")
    d.texte(450, 30, "Un critère d'acceptation se lit comme un scénario", taille=16, gras=True)
    d.texte(450, 52, "Trois mots-clés, un état de départ, un geste, un résultat "
                     "observable.", taille=12, couleur="encre2")
    pas = [
        ("Étant donné", "l'état avant le geste", "une caisse ouverte, trois articles saisis", "s1"),
        ("Quand", "un seul geste de l'utilisateur", "le caissier clôture la caisse", "s2"),
        ("Alors", "ce qu'on peut observer", "le total affiché vaut la somme des trois", "bon"),
    ]
    y = 80
    for mot, role, exemple, teinte in pas:
        d.boite(40, y, 170, 70, teinte=teinte, rayon=6)
        d.texte(125, y + 30, mot, taille=14, gras=True)
        d.texte(125, y + 52, role, taille=11, couleur="encre2")
        d.boite(222, y, 638, 70, teinte="trait", rayon=6)
        d.texte(541, y + 40, exemple, taille=13)
        y += 82
    d.boite(40, 328, 820, 50, teinte="attention", rayon=6, tirets=True)
    d.texte(450, 350, "Deux « quand » dans le même scénario : c'est deux critères, "
                      "et l'un des deux échouera sans qu'on sache lequel.", taille=12)
    d.texte(450, 370, "Les mots-clés existent traduits : le critère se lit par "
                      "la gérante, pas seulement par vous.", taille=11, couleur="encre2")
    return d


def vcp_critere_ou_preference() -> Dessin:
    d = Dessin(900, 330, "Critère ou préférence : le test est la contradiction")
    d.texte(450, 30, "Critère ou préférence : le test est la contradiction",
            taille=16, gras=True)
    d.texte(450, 52, "Un critère peut échouer. Une préférence ne peut que déplaire.",
            taille=12, couleur="encre2")
    d.boite(30, 78, 400, 190, teinte="bon", rayon=8)
    d.texte(230, 104, "Critère", taille=13, gras=True)
    d.lignes_de_texte(230, 134, [
        "« Un article sans prix bloque",
        "la clôture, et le message nomme",
        "l'article. »",
        "",
        "Deux façons d'échouer, visibles :",
        "la clôture passe, ou le message",
        "ne nomme rien.",
    ], taille=12, interligne=19)
    d.boite(470, 78, 400, 190, teinte="attention", rayon=8)
    d.texte(670, 104, "Préférence", taille=13, gras=True)
    d.lignes_de_texte(670, 134, [
        "« L'écran doit être simple",
        "et agréable à utiliser. »",
        "",
        "Aucune façon d'échouer.",
        "Donc aucune façon de livrer,",
        "et une discussion sans fin",
        "à la recette.",
    ], taille=12, interligne=19)
    d.texte(450, 294, "Les préférences ne se jettent pas : elles se rangent "
                      "dans les règles de style,", taille=12, couleur="encre2")
    d.texte(450, 316, "d'où elles ne bloquent plus une livraison.", taille=12, gras=True)
    return d


def vcp_recit_trop_gros() -> Dessin:
    d = Dessin(900, 350, "Découper un récit : par le résultat, jamais par la couche")
    d.texte(450, 30, "Découper un récit : par le résultat, jamais par la couche",
            taille=16, gras=True)
    d.texte(450, 52, "Le découpage est bon quand chaque morceau se livre seul "
                     "et sert à quelqu'un.", taille=12, couleur="encre2")
    d.boite(300, 78, 300, 54, teinte="attenue", rayon=8)
    d.texte(450, 100, "« Gérer la caisse »", taille=13, gras=True)
    d.texte(450, 120, "deux semaines, rien à montrer avant la fin", taille=11, couleur="encre2")
    d.fleche(450, 136, 170, 176, teinte="s1", courbe=-30)
    d.fleche(450, 136, 450, 176, teinte="s2")
    d.fleche(450, 136, 730, 176, teinte="s3", courbe=30)
    morceaux = [
        (170, "Saisir et totaliser", "le caissier sert un client", "bon"),
        (450, "Clôturer la journée", "la gérante voit l'écart", "bon"),
        (730, "Exporter le mois", "le comptable reçoit un fichier", "bon"),
    ]
    for cx, titre, qui, teinte in morceaux:
        d.boite(cx - 130, 180, 260, 80, teinte=teinte, rayon=8)
        d.texte(cx, 206, titre, taille=13, gras=True)
        d.texte(cx, 232, qui, taille=11, couleur="encre2")
    d.boite(60, 278, 780, 56, teinte="attention", rayon=6, tirets=True)
    d.texte(450, 302, "Le découpage interdit : « l'écran », « l'API », "
                      "« la base ». Aucun des trois ne sert personne,", taille=12)
    d.texte(450, 322, "et les trois doivent être finis pour que le premier compte.",
            taille=12, couleur="encre2")
    return d


def vcp_ou_vivent_les_regles() -> Dessin:
    d = Dessin(900, 390, "Où vit une règle métier, et qui la relit")
    d.texte(450, 30, "Où vit une règle métier, et qui la relit", taille=16, gras=True)
    d.texte(450, 52, "Trois endroits, trois durées de vie. Une règle écrite au "
                     "mauvais endroit se perd.", taille=12, couleur="encre2")
    d.boite(30, 80, 250, 150, teinte="attention", rayon=8)
    d.texte(155, 106, "Dans le message", taille=13, gras=True)
    d.lignes_de_texte(155, 134, ["« N'oublie pas que la remise",
                                 "s'arrête à 20 %. »", "",
                                 "Vit le temps d'une session.",
                                 "Oubliée à la suivante."], taille=12, interligne=19)
    d.boite(325, 80, 250, 150, teinte="s2", rayon=8)
    d.texte(450, 106, "Dans CLAUDE.md", taille=13, gras=True)
    d.lignes_de_texte(450, 134, ["Chargé à chaque session,",
                                 "pour tout le dépôt.", "",
                                 "Donc court, sinon il",
                                 "cesse d'être lu."], taille=12, interligne=19)
    d.boite(620, 80, 250, 150, teinte="bon", rayon=8)
    d.texte(745, 106, "Dans un fichier de règles", taille=13, gras=True)
    d.lignes_de_texte(745, 134, ["docs/regles-metier.md,",
                                 "lié depuis CLAUDE.md.", "",
                                 "Relu par la gérante,",
                                 "versionné, daté."], taille=12, interligne=19)
    d.fleche(450, 236, 450, 256, teinte="s2")
    d.fleche(745, 236, 500, 258, teinte="bon", courbe=20)
    d.boite(120, 262, 660, 64, teinte="trait", rayon=8)
    d.texte(450, 286, "CLAUDE.md porte le lien et la consigne : "
                      "« les règles de remise sont dans docs/regles-metier.md ;", taille=12)
    d.texte(450, 308, "les appliquer, et signaler toute contradiction au lieu "
                      "de trancher ».", taille=12, couleur="encre2")
    d.texte(450, 352, "Le fichier de règles est le seul des trois qu'une personne "
                      "du métier accepte de relire.", taille=12, gras=True)
    d.texte(450, 376, "C'est pour cela qu'il existe, et pas pour économiser "
                      "des lignes dans CLAUDE.md.", taille=11, couleur="encre2")
    return d


FIGURES_VIBECODING_PRODUIT = {
    "vcp-brief-contestable.svg": vcp_brief_contestable,
    "vcp-probleme-ou-solution.svg": vcp_probleme_ou_solution,
    "vcp-utilisateur-nomme.svg": vcp_utilisateur_nomme,
    "vcp-valeur-et-resultat.svg": vcp_valeur_et_resultat,
    "vcp-agent-qui-conteste.svg": vcp_agent_qui_conteste,
    "vcp-arbitrage-qui-reste.svg": vcp_arbitrage_qui_reste,
    "vcp-perimetre-minimal.svg": vcp_perimetre_minimal,
    "vcp-quatre-sorts-du-backlog.svg": vcp_quatre_sorts_du_backlog,
    "vcp-tranche-verticale.svg": vcp_tranche_verticale,
    "vcp-exclusions-ecrites.svg": vcp_exclusions_ecrites,
    "vcp-recit-invest.svg": vcp_recit_invest,
    "vcp-critere-executable.svg": vcp_critere_executable,
    "vcp-critere-ou-preference.svg": vcp_critere_ou_preference,
    "vcp-recit-trop-gros.svg": vcp_recit_trop_gros,
    "vcp-ou-vivent-les-regles.svg": vcp_ou_vivent_les_regles,
}
