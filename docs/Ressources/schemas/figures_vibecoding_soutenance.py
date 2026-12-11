"""Figures de la partie X du parcours Vibecoding : finalisation, preuves et soutenance.

Faits datés portés par ces dessins, relevés le 9 décembre 2026 :

- `vcf_quatre_familles_de_preuves` : les quatre familles sont celles que les parties VI et VIII
  ont instaurées dans ce parcours, et non une taxonomie empruntée. Le dessin ne les présente donc
  pas comme une norme.
- `vcf_entonnoir_d-une-anomalie` : l'ordre severite, exploitabilite, exposition, impact metier est
  celui de la seance 03 de la partie VIII. La severite d'un bareme n'est pas une priorite : le
  guide d'utilisation du CVSS le dit lui-meme, « CVSS Base Score ... does not take into account
  ... the mitigating effect of ... controls », https://www.first.org/cvss/v4.0/user-guide, releve
  le 9 decembre 2026. Le dessin ne chiffre rien et ne cite aucun seuil.
- `vcf_ce_que_le_depot_raconte` : les quatre endroits dessines (l'historique, le fichier
  d'instructions, la configuration des permissions, la chaine de controles) sont ceux que les
  parties II, V et VIII ont fait produire. Aucun n'est invente pour la soutenance.

Les autres dessins ne portent aucun fait exterieur : ils mettent en forme ce que les seances
disent, et leur legende le dit.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from trousse import Dessin  # noqa: E402


def vcf_trois_questions_de_la_soutenance() -> Dessin:
    d = Dessin(900, 420, "Les trois questions, et ce qui y repond")
    d.texte(450, 30, "Les trois questions d'une soutenance, et ce qui y repond", taille=15, gras=True)
    d.texte(450, 52, "Aucune ne se repond par une diapositive", taille=12, couleur="attenue")
    colonnes = [
        (40, "s1", "Qu'est-ce que", "ca fait ?",
         ["La demonstration,", "pas la capture.", "Un parcours reel,", "du debut a la fin."]),
        (320, "s2", "Pourquoi", "ce choix ?",
         ["Le dossier de produit,", "le journal des decisions,", "et ce que vous avez", "ecarte, avec le motif."]),
        (600, "s3", "Qu'est-ce qui", "reste ?",
         ["La fiche des limites", "connues, les anomalies", "qualifiees, et ce que", "vous feriez ensuite."]),
    ]
    for x, teinte, t1, t2, lignes in colonnes:
        d.boite(x, 80, 260, 290, teinte=teinte, rayon=12)
        d.texte(x + 130, 112, t1, taille=14, gras=True, couleur=teinte)
        d.texte(x + 130, 133, t2, taille=14, gras=True, couleur=teinte)
        d.fleche(x + 130, 150, x + 130, 182, teinte=teinte)
        d.lignes_de_texte(x + 130, 206, lignes, taille=12, interligne=17)
        d.boite(x + 20, 296, 220, 56, teinte="attenue", rayon=8, tirets=True)
    d.texte(170, 320, "Une preuve qui existe", taille=11, gras=True, couleur="bon")
    d.texte(170, 338, "avant la soutenance", taille=11, couleur="attenue")
    d.texte(450, 320, "Une trace ecrite", taille=11, gras=True, couleur="bon")
    d.texte(450, 338, "au moment du choix", taille=11, couleur="attenue")
    d.texte(730, 320, "Une liste assumee,", taille=11, gras=True, couleur="bon")
    d.texte(730, 338, "pas une liste vide", taille=11, couleur="attenue")
    d.texte(450, 395, "Ce qui ne se prepare pas la veille : les trois reponses se fabriquent pendant les neuf parties",
            taille=11, couleur="attenue")
    return d


def vcf_relire_un_diff_d_agent() -> Dessin:
    d = Dessin(880, 470, "L'ordre de lecture d'un diff")
    d.texte(440, 30, "Relire un diff d'agent : l'ordre qui fait gagner du temps", taille=15, gras=True)
    d.texte(440, 52, "De ce qui coute le plus cher a rater, vers ce qui se rattrape", taille=12, couleur="attenue")
    etapes = [
        ("critique", "1", "Les fichiers de test", "Une assertion diluee, un test saute,\nun fichier de test modifie : d'abord."),
        ("attention", "2", "Les dependances", "Un nom ajoute au verrou. Existe-t-il ?\nQui le publie ? Depuis quand ?"),
        ("s3", "3", "Les frontieres", "Une regle metier ecrite dans un ecran,\nou une requete partie de la mauvaise couche."),
        ("s2", "4", "Les droits", "Un acces elargi, un controle retire,\nun secret devenu une valeur par defaut."),
        ("s1", "5", "Le reste", "La logique, le nommage, la forme.\nC'est la que la relecture est la plus facile."),
    ]
    y = 84
    for teinte, num, titre, detail in etapes:
        d.boite(40, y, 800, 66, teinte=teinte, rayon=10)
        d.boite(54, y + 14, 38, 38, teinte=teinte, remplissage="surface", rayon=19)
        d.texte(73, y + 39, num, taille=17, gras=True, couleur=teinte)
        d.texte(112, y + 28, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        lignes = detail.split("\n")
        d.texte(112, y + 46, lignes[0], taille=11, ancre="start", couleur="encre2")
        if len(lignes) > 1:
            d.texte(112, y + 60, lignes[1], taille=11, ancre="start", couleur="encre2")
        y += 74
    d.texte(440, 452, "Lire dans l'ordre du fichier fait rater le premier point, parce qu'il arrive en dernier",
            taille=11, couleur="attenue")
    return d


def vcf_ce_que_le_depot_raconte() -> Dessin:
    d = Dessin(880, 440, "Quatre endroits qui parlent sans vous")
    d.texte(440, 30, "Quatre endroits du depot qui parlent de vous sans vous", taille=15, gras=True)
    d.texte(440, 52, "Un examinateur les ouvre avant de vous ecouter", taille=12, couleur="attenue")
    cases = [
        (40, 80, "s1", "L'historique", ["Des sujets qui disent le pourquoi,", "et non « corrections diverses ».",
                                        "Des commits qui tiennent dans", "une seule idee."]),
        (460, 80, "s2", "Le fichier d'instructions", ["Court, precis, verifiable.", "Ce qu'il dit vaut pour l'agent",
                                                      "comme pour la personne qui", "arrive demain."]),
        (40, 250, "s3", "La configuration des droits", ["Chaque autorisation a une raison.",
                                                        "Un droit large sans motif ecrit", "est une question certaine", "le jour de la soutenance."]),
        (460, 250, "bon", "La chaine de controles", ["Elle tourne, elle est verte,", "et son dernier passage est",
                                                     "date. Un controle desactive", "se voit, lui aussi."]),
    ]
    for x, y, teinte, titre, lignes in cases:
        d.boite(x, y, 380, 150, teinte=teinte, rayon=12)
        d.texte(x + 20, y + 30, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        d.lignes_de_texte(x + 20, y + 54, lignes, taille=11, interligne=16, ancre="start")
    d.texte(440, 424, "Rien de tout cela ne se fabrique la veille : c'est le depot tel que les neuf parties l'ont laisse",
            taille=11, couleur="attenue")
    return d


def vcf_rejouer_sans_rien_croire() -> Dessin:
    d = Dessin(900, 400, "Rejouer, et savoir ce que ca rend")
    d.texte(450, 30, "Rejouer la chaine : le seul resultat qui compte est celui d'aujourd'hui", taille=15, gras=True)
    etapes = [("Construire", "s1"), ("Tests", "s2"), ("Scans", "s3"), ("Demarrer", "bon")]
    x = 60
    for titre, teinte in etapes:
        d.boite(x, 90, 170, 80, teinte=teinte, rayon=10)
        d.texte(x + 85, 124, titre, taille=14, gras=True, couleur=teinte)
        d.texte(x + 85, 146, "date du passage", taille=10, couleur="attenue")
        if x < 600:
            d.fleche(x + 172, 130, x + 196, 130, teinte=teinte)
        x += 200
    d.boite(60, 210, 780, 110, teinte="attenue", rayon=12, tirets=True)
    d.texte(80, 240, "Ce qui ne compte pas", taille=13, gras=True, ancre="start", couleur="critique")
    d.lignes_de_texte(80, 264, [
        "« La suite passait hier. »  Hier n'est pas une preuve : rejouez devant.",
        "« L'agent a dit que c'etait vert. »  La parole n'est pas une sortie de programme.",
        "« Ca marche chez moi. »  Si personne d'autre ne peut le rejouer, rien n'est prouve.",
    ], taille=11, interligne=17, ancre="start")
    d.texte(450, 376, "Connaitre ses resultats veut dire : savoir lesquels, de quand, et obtenus comment",
            taille=11, couleur="attenue")
    return d


def vcf_quatre_familles_de_preuves() -> Dessin:
    d = Dessin(880, 430, "Quatre familles, quatre questions")
    d.texte(440, 30, "Quatre familles de preuves, et la question a laquelle chacune repond", taille=15, gras=True)
    d.texte(440, 52, "Aucune ne repond a la place d'une autre", taille=12, couleur="attenue")
    familles = [
        ("s1", "Les tests", "La regle tient-elle ?", "Ils ne disent rien de ce qui n'est pas teste."),
        ("s2", "Les scans", "Le code expose-t-il ?", "Ils signalent, ils ne qualifient pas."),
        ("s3", "La construction", "Est-ce reproductible ?", "Elle ne dit rien de la justesse."),
        ("bon", "La demonstration", "Est-ce utilisable ?", "Elle ne prouve que le chemin montre."),
    ]
    y = 86
    for teinte, titre, question, limite in familles:
        d.boite(40, y, 800, 72, teinte=teinte, rayon=10)
        d.texte(60, y + 30, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        d.texte(290, y + 30, question, taille=12, gras=True, ancre="start")
        d.texte(60, y + 54, "ce qu'elle ne dit pas :", taille=10, ancre="start", couleur="attenue")
        d.texte(195, y + 54, limite, taille=11, ancre="start", couleur="encre2")
        y += 82
    d.texte(440, 414, "Une soutenance qui n'apporte qu'une famille laisse trois questions ouvertes",
            taille=11, couleur="attenue")
    return d


def vcf_entonnoir_d_une_anomalie() -> Dessin:
    d = Dessin(860, 450, "De l'alerte a la decision")
    d.texte(430, 30, "De l'alerte a la decision : quatre filtres, dans cet ordre", taille=15, gras=True)
    d.texte(430, 52, "La severite entre en premier, et ne decide jamais seule", taille=12, couleur="attenue")
    niveaux = [
        (80, "critique", "Severite", "Ce que le bareme annonce, hors de votre contexte"),
        (170, "attention", "Exploitabilite", "Faut-il un acces, un droit, une condition rare ?"),
        (260, "s3", "Exposition", "Le chemin atteint est-il joignable chez vous ?"),
        (350, "bon", "Impact metier", "Qui perd quoi, et combien de temps ?"),
    ]
    largeur = 700
    for y, teinte, titre, detail in niveaux:
        marge = (700 - largeur) / 2
        d.boite(80 + marge, y, largeur, 66, teinte=teinte, rayon=10)
        d.texte(80 + marge + 24, y + 28, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        d.texte(80 + marge + 24, y + 50, detail, taille=11, ancre="start", couleur="encre2")
        largeur -= 110
    d.texte(430, 430, "Une alerte qui sort a la fin est une anomalie qualifiee : elle se corrige, ou elle s'ecrit dans les limites",
            taille=11, couleur="attenue")
    return d


def vcf_fiche_de_limite_connue() -> Dessin:
    d = Dessin(860, 430, "Ce que porte une limite ecrite")
    d.texte(430, 30, "Une limite connue, telle qu'elle s'ecrit", taille=15, gras=True)
    d.boite(60, 64, 740, 300, teinte="s2", rayon=12)
    champs = [
        ("Ce qui ne marche pas", "L'export d'un mois entier echoue au dela de 4 000 lignes."),
        ("Qui le rencontre", "La gerante, une fois par mois, a la cloture."),
        ("Ce que ca lui coute", "Elle exporte semaine par semaine : quatre fois la manipulation."),
        ("Pourquoi ce n'est pas corrige", "La cause est une requete a reecrire, et le lot est ferme."),
        ("Ce qui serait fait ensuite", "Paginer la requete, puis remettre l'export d'un mois."),
    ]
    y = 100
    for titre, exemple in champs:
        d.texte(84, y, titre, taille=12, gras=True, ancre="start", couleur="s2")
        d.texte(84, y + 19, exemple, taille=11, ancre="start", couleur="encre2")
        y += 54
    d.boite(60, 380, 740, 34, teinte="bon", rayon=8, tirets=True)
    d.texte(430, 402, "Une limite ecrite ainsi se discute. Une limite tue se decouvre, et c'est l'utilisateur qui la trouve.",
            taille=11, couleur="encre2")
    return d


def vcf_assumee_ou_cachee() -> Dessin:
    d = Dessin(860, 380, "Deux dettes, deux issues")
    d.texte(430, 30, "La meme dette, selon qu'elle est ecrite ou tue", taille=15, gras=True)
    d.boite(50, 70, 370, 240, teinte="bon", rayon=12)
    d.texte(235, 100, "Assumee", taille=14, gras=True, couleur="bon")
    d.lignes_de_texte(235, 130, [
        "Elle est dans la fiche.",
        "Elle a un cout chiffre.",
        "Elle a une suite proposee.",
        "",
        "Resultat : elle devient",
        "une ligne de travail,",
        "et quelqu'un la prend.",
    ], taille=11, interligne=18)
    d.boite(440, 70, 370, 240, teinte="critique", rayon=12)
    d.texte(625, 100, "Cachee", taille=14, gras=True, couleur="critique")
    d.lignes_de_texte(625, 130, [
        "Elle n'est nulle part.",
        "Personne n'en connait le cout.",
        "Aucune suite n'est prevue.",
        "",
        "Resultat : elle devient",
        "un incident, un jour,",
        "chez un utilisateur.",
    ], taille=11, interligne=18)
    d.texte(430, 352, "Ecrire une limite ne la corrige pas. Cela change qui la decouvre, et quand.",
            taille=11, couleur="attenue")
    return d


def vcf_plan_de_demonstration() -> Dessin:
    d = Dessin(900, 400, "L'ordre d'une demonstration qui tient")
    d.texte(450, 30, "Une demonstration qui ne tombe pas : l'ordre et le repli", taille=15, gras=True)
    etapes = [
        ("s1", "Le probleme", "Trente secondes.\nQui, et quoi."),
        ("s2", "Le chemin reel", "Un parcours entier,\nsans raccourci."),
        ("s3", "Un etat qui n'est\npas le succes", "L'erreur, ou le vide.\nC'est ce qui convainc."),
        ("bon", "La preuve", "La suite rejouee,\ndevant."),
    ]
    x = 40
    for teinte, titre, detail in etapes:
        d.boite(x, 80, 195, 130, teinte=teinte, rayon=10)
        lignes_t = titre.split("\n")
        d.texte(x + 97, 112, lignes_t[0], taille=13, gras=True, couleur=teinte)
        if len(lignes_t) > 1:
            d.texte(x + 97, 130, lignes_t[1], taille=13, gras=True, couleur=teinte)
        d.lignes_de_texte(x + 97, 160, detail.split("\n"), taille=11, interligne=16)
        if x < 650:
            d.fleche(x + 197, 145, x + 218, 145, teinte=teinte)
        x += 220
    d.boite(40, 240, 820, 100, teinte="attention", rayon=12, tirets=True)
    d.texte(60, 268, "Le repli, prepare avant", taille=13, gras=True, ancre="start", couleur="attention")
    d.lignes_de_texte(60, 292, [
        "Un jeu de donnees pose a l'avance, et verifie le matin meme.",
        "Une capture de chaque ecran, au cas ou le reseau tombe : elle ne remplace pas la demonstration, elle la sauve.",
        "Une phrase prete quand quelque chose casse : dire ce qui casse et pourquoi vaut mieux que de cliquer plus vite.",
    ], taille=11, interligne=17, ancre="start")
    d.texte(450, 378, "Ce qui est note est la preuve, pas la diapositive", taille=11, couleur="attenue")
    return d


def vcf_justifier_un_droit_accorde() -> Dessin:
    d = Dessin(880, 400, "Un droit accorde se justifie")
    d.texte(440, 30, "Chaque droit accorde a l'agent, et la phrase qui le justifie", taille=15, gras=True)
    d.texte(440, 52, "Un droit sans motif ecrit est une question certaine", taille=12, couleur="attenue")
    lignes = [
        ("bon", "Lire les fichiers du projet", "Sans cela il ne peut rien relire. Portee : ce depot."),
        ("s2", "Lancer la suite de tests", "La commande est nommee, et elle ne touche pas au reseau."),
        ("attention", "Modifier les fichiers du code", "Accorde, mais chaque diff est relu avant d'etre garde."),
        ("critique", "Pousser sur la branche principale", "Refuse. Un crochet le refuse aussi, pour que l'oubli ne suffise pas."),
    ]
    y = 86
    for teinte, droit, motif in lignes:
        d.boite(40, y, 800, 66, teinte=teinte, rayon=10)
        d.texte(60, y + 28, droit, taille=13, gras=True, ancre="start", couleur=teinte)
        d.texte(60, y + 50, motif, taille=11, ancre="start", couleur="encre2")
        y += 76
    d.texte(440, 384, "La question posee en soutenance n'est pas « avez-vous restreint ? », mais « pourquoi celui-la ? »",
            taille=11, couleur="attenue")
    return d


def vcf_expliquer_le_code_qu_on_livre() -> Dessin:
    d = Dessin(880, 420, "Expliquer, ce n'est pas reciter")
    d.texte(440, 30, "Expliquer une partie du code qu'on livre", taille=15, gras=True)
    d.boite(40, 64, 390, 300, teinte="critique", rayon=12)
    d.texte(235, 94, "Reciter", taille=14, gras=True, couleur="critique")
    d.lignes_de_texte(235, 126, [
        "« Cette fonction calcule",
        "le total de la vente. »",
        "",
        "C'est le nom de la fonction,",
        "relu a voix haute.",
        "",
        "La question suivante tombe,",
        "et il n'y a plus rien a dire.",
    ], taille=11, interligne=18)
    d.boite(470, 64, 370, 300, teinte="bon", rayon=12)
    d.texte(655, 94, "Expliquer", taille=14, gras=True, couleur="bon")
    d.lignes_de_texte(655, 126, [
        "« Le total se calcule ici,",
        "et nulle part ailleurs,",
        "pour que l'ecran et l'export",
        "ne puissent pas diverger.",
        "",
        "Le cas de la remise a zero",
        "est le seul que l'agent",
        "avait traite autrement. »",
    ], taille=11, interligne=18)
    d.texte(440, 400, "La difference tient en un mot : pourquoi", taille=11, couleur="attenue")
    return d


def vcf_ce_qui_se_note() -> Dessin:
    d = Dessin(880, 400, "Ce qui se note, et ce qui ne se note pas")
    d.texte(440, 30, "Ce qui se note a la soutenance", taille=15, gras=True)
    d.boite(40, 64, 390, 280, teinte="bon", rayon=12)
    d.texte(235, 94, "Note", taille=14, gras=True, couleur="bon")
    d.lignes_de_texte(235, 124, [
        "La demonstration qui va au bout.",
        "Les choix justifies, avec leur trace.",
        "Les droits de l'agent, et leur motif.",
        "Les resultats rejoues devant.",
        "Les limites ecrites et qualifiees.",
        "Ce que vous feriez ensuite.",
    ], taille=11, interligne=20)
    d.boite(470, 64, 370, 280, teinte="attenue", rayon=12, tirets=True)
    d.texte(655, 94, "Pas note", taille=14, gras=True, couleur="attenue")
    d.lignes_de_texte(655, 124, [
        "Le nombre de diapositives.",
        "Le soin graphique de la presentation.",
        "Le nombre de lignes ecrites.",
        "Le nom des outils employes.",
        "Une liste de limites vide.",
        "La promesse de corriger plus tard.",
    ], taille=11, interligne=20)
    d.texte(440, 380, "Une liste de limites vide n'est pas une bonne note : c'est une relecture qui n'a pas eu lieu",
            taille=11, couleur="attenue")
    return d


FIGURES_VIBECODING_SOUTENANCE = {
    "vcf-trois-questions-de-la-soutenance.svg": vcf_trois_questions_de_la_soutenance,
    "vcf-relire-un-diff-d-agent.svg": vcf_relire_un_diff_d_agent,
    "vcf-ce-que-le-depot-raconte.svg": vcf_ce_que_le_depot_raconte,
    "vcf-rejouer-sans-rien-croire.svg": vcf_rejouer_sans_rien_croire,
    "vcf-quatre-familles-de-preuves.svg": vcf_quatre_familles_de_preuves,
    "vcf-entonnoir-d-une-anomalie.svg": vcf_entonnoir_d_une_anomalie,
    "vcf-fiche-de-limite-connue.svg": vcf_fiche_de_limite_connue,
    "vcf-assumee-ou-cachee.svg": vcf_assumee_ou_cachee,
    "vcf-plan-de-demonstration.svg": vcf_plan_de_demonstration,
    "vcf-justifier-un-droit-accorde.svg": vcf_justifier_un_droit_accorde,
    "vcf-expliquer-le-code-qu-on-livre.svg": vcf_expliquer_le_code_qu_on_livre,
    "vcf-ce-qui-se-note.svg": vcf_ce_qui_se_note,
}
