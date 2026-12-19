"""Figures de la partie X du parcours Vibecoding : finalisation, preuves et soutenance.

La partie se suit sans une ligne de code : l'apprenant demande à l'agent, en français, et il
vérifie à l'écran. Les dessins ne montrent donc ni commande, ni nom de fichier technique, ni
extrait : ils montrent ce qu'on demande, ce qu'on regarde, et ce qu'on décide.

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
  d'instructions, les autorisations de l'agent, la chaine de controles) sont ceux que les
  parties II, V et VIII ont fait produire. Aucun n'est invente pour la soutenance.
- `vcf_ce_que_vous_savez_faire` : chaque capacite renvoie au titre d'une partie du parcours
  (III cadrage et MVP, II, IV et V agent et construction, VI qualite et tests, VII et VIII
  securite et controles, IX et X mise en service et soutenance). Rien d'autre n'y est promis.

Les autres dessins ne portent aucun fait exterieur : ils mettent en forme ce que les seances
disent, et leur legende le dit. Les exemples chiffres (quatre mille lignes, vingt changements)
sont ceux des cas d'ecole des seances, pas des mesures.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from trousse import Dessin  # noqa: E402


def _cadre(largeur: float, hauteur: float, titre: str, sous_titre: str = "") -> Dessin:
    d = Dessin(largeur, hauteur, titre)
    d.texte(largeur / 2, 30, titre, taille=16, gras=True)
    if sous_titre:
        d.texte(largeur / 2, 52, sous_titre, taille=11.5, couleur="encre2")
    return d


def _demande_et_verification(d: Dessin, y: float, hauteur: float, demande: list, verifications: list,
                             *, titre_droite: str = "Ce que vous vérifiez à l'écran") -> None:
    """La forme commune des demandes : à gauche ce qu'on dit à l'agent, à droite ce qu'on regarde."""
    d.boite(30, y, 400, hauteur, teinte="s1", rayon=8)
    d.texte(230, y + 26, "Ce que vous demandez à l'agent", taille=13, gras=True)
    d.lignes_de_texte(230, y + 56, demande, taille=11.5, interligne=18, couleur="encre2")
    d.fleche(434, y + hauteur / 2, 466, y + hauteur / 2, teinte="attenue")
    d.boite(470, y, 400, hauteur, teinte="bon", rayon=8)
    d.texte(670, y + 26, titre_droite, taille=13, gras=True)
    d.lignes_de_texte(670, y + 56, verifications, taille=11.5, interligne=18, couleur="encre2")


# ---------------------------------------------------------------------------
# Figures communes à plusieurs séances
# ---------------------------------------------------------------------------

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


def vcf_ce_que_le_depot_raconte() -> Dessin:
    d = Dessin(880, 440, "Quatre endroits qui parlent sans vous")
    d.texte(440, 30, "Quatre endroits du dépôt qui parlent de vous sans vous", taille=15, gras=True)
    d.texte(440, 52, "Un examinateur, ou le prochain prestataire, les ouvre avant de vous écouter",
            taille=12, couleur="attenue")
    cases = [
        (40, 80, "s1", "L'historique des changements", ["Des sujets qui disent le pourquoi,",
                                                        "et non « corrections diverses ».",
                                                        "Des changements qui tiennent", "dans une seule idée."]),
        (460, 80, "s2", "Le fichier d'instructions", ["Court, précis, vérifiable.", "Ce qu'il dit vaut pour l'agent",
                                                      "comme pour la personne qui", "arrive demain."]),
        (40, 250, "s3", "Les autorisations de l'agent", ["Chaque autorisation a une raison.",
                                                         "Un droit large sans motif écrit",
                                                         "est une question certaine", "le jour de la soutenance."]),
        (460, 250, "bon", "La chaîne de contrôles", ["Elle tourne, elle est verte,", "et son dernier passage est",
                                                     "daté. Un contrôle désactivé", "se voit, lui aussi."]),
    ]
    for x, y, teinte, titre, lignes in cases:
        d.boite(x, y, 380, 150, teinte=teinte, rayon=12)
        d.texte(x + 20, y + 30, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        d.lignes_de_texte(x + 20, y + 54, lignes, taille=11, interligne=16, ancre="start")
    d.texte(440, 424, "Rien de tout cela ne se fabrique la veille : c'est le dépôt tel que les neuf parties l'ont laissé",
            taille=11, couleur="attenue")
    return d


def vcf_quatre_familles_de_preuves() -> Dessin:
    d = Dessin(880, 430, "Quatre familles, quatre questions")
    d.texte(440, 30, "Quatre familles de preuves, et la question à laquelle chacune répond", taille=15, gras=True)
    d.texte(440, 52, "Aucune ne répond à la place d'une autre", taille=12, couleur="attenue")
    familles = [
        ("s1", "Les tests", "La règle tient-elle ?", "Ils ne disent rien de ce qui n'est pas testé."),
        ("s2", "Les scans", "Un défaut connu est-il présent ?", "Ils signalent, ils ne qualifient pas."),
        ("s3", "La construction", "Est-ce reproductible ?", "Elle ne dit rien de la justesse."),
        ("bon", "La démonstration", "Est-ce utilisable ?", "Elle ne prouve que le chemin montré."),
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


def vcf_rejouer_sans_rien_croire() -> Dessin:
    d = Dessin(900, 400, "Rejouer, et savoir ce que ça rend")
    d.texte(450, 30, "Rejouer les contrôles : le seul résultat qui compte est celui d'aujourd'hui",
            taille=15, gras=True)
    etapes = [("Construire", "s1"), ("Tests", "s2"), ("Scans", "s3"), ("Démarrer", "bon")]
    x = 60
    for titre, teinte in etapes:
        d.boite(x, 90, 170, 80, teinte=teinte, rayon=10)
        d.texte(x + 85, 124, titre, taille=14, gras=True, couleur=teinte)
        d.texte(x + 85, 146, "daté du jour", taille=10, couleur="attenue")
        if x < 600:
            d.fleche(x + 172, 130, x + 196, 130, teinte=teinte)
        x += 200
    d.boite(60, 210, 780, 110, teinte="attenue", rayon=12, tirets=True)
    d.texte(80, 240, "Ce qui ne compte pas", taille=13, gras=True, ancre="start", couleur="critique")
    d.lignes_de_texte(80, 264, [
        "« La suite passait hier. »  Hier n'est pas une preuve : faites rejouer, devant.",
        "« L'agent a dit que c'était vert. »  Sa parole n'est pas un compte rendu daté.",
        "« Ça marche chez moi. »  Si personne d'autre ne peut le rejouer, rien n'est prouvé.",
    ], taille=11, interligne=17, ancre="start")
    d.texte(450, 376, "Connaître ses résultats veut dire : savoir lesquels, de quand, et obtenus comment",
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


def vcf_ce_qui_se_note() -> Dessin:
    d = Dessin(880, 400, "Ce qui se note, et ce qui ne se note pas")
    d.texte(440, 30, "Ce qui se note à la soutenance", taille=15, gras=True)
    d.boite(40, 64, 390, 280, teinte="bon", rayon=12)
    d.texte(235, 94, "Noté", taille=14, gras=True, couleur="bon")
    d.lignes_de_texte(235, 124, [
        "La démonstration qui va au bout.",
        "Les choix expliqués, avec leur trace.",
        "Les droits de l'agent, et leur motif.",
        "Les résultats rejoués devant.",
        "Les limites écrites et qualifiées.",
        "Ce que vous feriez ensuite.",
    ], taille=11, interligne=20)
    d.boite(470, 64, 370, 280, teinte="attenue", rayon=12, tirets=True)
    d.texte(655, 94, "Pas noté", taille=14, gras=True, couleur="attenue")
    d.lignes_de_texte(655, 124, [
        "Le nombre de diapositives.",
        "Le soin graphique de la présentation.",
        "La quantité produite par l'agent.",
        "Le nom des outils employés.",
        "Une liste de limites vide.",
        "La promesse de corriger plus tard.",
    ], taille=11, interligne=20)
    d.texte(440, 380, "Une liste de limites vide n'est pas une bonne note : c'est une relecture qui n'a pas eu lieu",
            taille=11, couleur="attenue")
    return d


# ---------------------------------------------------------------------------
# Séance 01 : revue du dépôt et du travail de l'agent
# ---------------------------------------------------------------------------

def vcf_relire_un_diff_d_agent() -> Dessin:
    d = Dessin(880, 486, "L'ordre de relecture du travail de l'agent")
    d.texte(440, 30, "Relire le travail de l'agent : l'ordre qui fait gagner du temps", taille=15, gras=True)
    d.texte(440, 52, "De ce qui coûte le plus cher à rater, vers ce qui se rattrape", taille=12, couleur="attenue")
    etapes = [
        ("critique", "1", "Les tests modifiés",
         "Un test changé dans le même changement qu'une correction :",
         "demandez à l'agent ce qu'il contrôlait avant, et ce qu'il contrôle maintenant."),
        ("attention", "2", "Les briques ajoutées",
         "Un composant venu de l'extérieur. Existe-t-il vraiment ?",
         "Qui le publie ? Depuis quand ? L'agent répond, vous vérifiez sur la page de l'éditeur."),
        ("s3", "3", "Les règles écrites deux fois",
         "Une même règle calculée à deux endroits, l'écran et l'alerte :",
         "le jour où elle change, un seul des deux est corrigé."),
        ("s2", "4", "Les droits",
         "Un accès élargi, un contrôle retiré,",
         "un mot de passe devenu une valeur par défaut."),
        ("s1", "5", "Le reste",
         "La présentation, les noms, la forme.",
         "C'est là que la relecture est la plus facile."),
    ]
    y = 84
    for teinte, num, titre, l1, l2 in etapes:
        d.boite(40, y, 800, 66, teinte=teinte, rayon=10)
        d.boite(54, y + 14, 38, 38, teinte=teinte, remplissage="surface", rayon=19)
        d.texte(73, y + 39, num, taille=17, gras=True, couleur=teinte)
        d.texte(112, y + 28, titre, taille=13, gras=True, ancre="start", couleur=teinte)
        d.texte(112, y + 46, l1, taille=11, ancre="start", couleur="encre2")
        d.texte(112, y + 60, l2, taille=11, ancre="start", couleur="encre2")
        y += 74
    d.texte(440, 472, "Lire dans l'ordre où GitHub range les fichiers fait rater le premier point, parce qu'il arrive en dernier",
            taille=11, couleur="attenue")
    return d


def vcf_demander_la_revue_a_l_agent() -> Dessin:
    d = _cadre(900, 330, "Faire la revue du dépôt sans ouvrir un seul fichier",
               "Trois questions à l'agent, en français ; puis ses réponses vérifiées sur la page GitHub du projet.")
    _demande_et_verification(d, 76, 236, [
        "« Montre-moi les vingt derniers",
        "changements du dépôt, du plus gros",
        "au plus petit, avec leur date et leur sujet.",
        "Dis-moi lesquels ont aussi modifié",
        "un test, et ce qu'il contrôlait.",
        "Cherche ce qui n'aurait jamais dû entrer :",
        "un mot de passe, une clé, un dossier de",
        "composants téléchargés, un journal d'erreur.",
        "Réponds en français, et ne modifie rien. »",
    ], [
        "1. L'historique sur GitHub montre",
        "les mêmes changements, aux mêmes dates.",
        "2. Le plus gros est ouvert sur sa page :",
        "son sujet dit-il ce qu'il contient ?",
        "3. Chaque test modifié a",
        "une raison que vous comprenez.",
        "4. Un fichier interdit trouvé : il passe",
        "en tête du relevé, et se corrige aujourd'hui.",
        "Une réponse floue : vous redemandez.",
    ])
    return d


def vcf_releve_de_revue() -> Dessin:
    d = _cadre(900, 380, "Le relevé de revue, en quatre colonnes",
               "Ce que vous avez trouvé, et ce que vous en faites : rien ne reste sans décision.")
    entetes = [(30, 170, "Où"), (212, 260, "Quoi"), (484, 130, "Dangereux ?"), (626, 244, "Ce que vous en faites")]
    for x, l, t in entetes:
        d.boite(x, 74, l, 36, teinte="attenue", rayon=6)
        d.texte(x + l / 2, 97, t, taille=12, gras=True)
    lignes = [
        ("critique", ["Le dépôt", "Un fichier de clés suivi", "Oui", "Corrigé aujourd'hui, par l'agent"]),
        ("attention", ["Les autorisations", "Un droit large sans motif", "Oui", "Motif écrit, ou droit retiré"]),
        ("s1", ["L'historique", "Un gros changement « suite »", "Non", "Contenu demandé, puis écrit"]),
        ("s3", ["L'export du mois", "Échoue au delà de 4 000 lignes", "Non", "Écrit dans la fiche des limites"]),
    ]
    y = 120
    for teinte, cellules in lignes:
        for (x, l, _), c in zip(entetes, cellules):
            d.boite(x, y, l, 44, teinte=teinte if x == 30 else "trait", rayon=6)
            d.texte(x + l / 2, y + 27, c, taille=11.5, couleur="encre" if x == 30 else "encre2")
        y += 54
    d.boite(30, 334, 840, 34, teinte="bon", rayon=8, tirets=True)
    d.texte(450, 356, "Le dangereux se corrige aujourd'hui ; le reste s'écrit. Une revue qui ne trouve rien n'a pas eu lieu.",
            taille=11.5, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 02 : rejouer les contrôles
# ---------------------------------------------------------------------------

def vcf_demande_de_rejeu() -> Dessin:
    d = _cadre(900, 330, "Faire rejouer les quatre familles, et garder la preuve",
               "La demande tient en un paragraphe ; la vérification se fait sur GitHub et dans votre navigateur.")
    _demande_et_verification(d, 76, 236, [
        "« Rejoue les quatre familles de contrôles",
        "sur la version que je livre : construction,",
        "tests, scans et démarrage.",
        "Range chaque compte rendu dans le dossier",
        "des preuves, nommé par la date du jour",
        "et la version livrée, et propose-le dans",
        "une demande de fusion. Pour chacun, dis-moi",
        "en français ce qui a tourné, ce qui a été",
        "sauté, et le résultat. Ne corrige rien. »",
    ], [
        "1. La demande de fusion porte le dossier",
        "des preuves : quatre comptes rendus du jour.",
        "2. La version nommée est la dernière",
        "de l'historique, pas une autre branche.",
        "3. Le nombre de tests sautés est écrit,",
        "même quand il vaut zéro.",
        "4. L'application répond à son adresse,",
        "ouverte dans votre propre navigateur.",
        "5. La chaîne de GitHub dit la même chose.",
    ])
    return d


def vcf_trois_verts_qui_mentent() -> Dessin:
    d = _cadre(900, 380, "Trois verts qui mentent, et la question qui les démasque",
               "Chaque question se pose à l'agent ; chaque réponse se vérifie sans lui.")
    cartes = [
        ("critique", "Le vert qui ne couvre rien",
         ["Deux cents tests, aucun", "sur la règle qui compte."],
         ["« Quel test garde chacune", "de mes cinq règles ? »"]),
        ("attention", "Le vert d'autre chose",
         ["Obtenu sur une autre", "version, ou un autre jour."],
         ["« Sur quelle version, et", "de quel jour ? »"]),
        ("s2", "Le vert qui ne tourne plus",
         ["Un contrôle mis de côté", "il y a deux mois."],
         ["« Combien de tests ont été", "lancés, et combien sautés ? »"]),
    ]
    x = 30
    for teinte, titre, constat, question in cartes:
        d.boite(x, 76, 270, 230, teinte=teinte, rayon=10)
        d.texte(x + 135, 104, titre, taille=13, gras=True)
        d.lignes_de_texte(x + 135, 136, constat, taille=11.5, interligne=17, couleur="encre2")
        d.fleche(x + 135, 166, x + 135, 196, teinte="attenue")
        d.boite(x + 16, 206, 238, 80, teinte="s1", rayon=8, tirets=True)
        d.lignes_de_texte(x + 135, 240, question, taille=11.5, interligne=18, couleur="encre")
        x += 285
    d.texte(450, 340, "Le nombre de tests sautés est le chiffre qu'on ne regarde jamais, et celui qui dit la vérité.",
            taille=12, gras=True)
    return d


def vcf_phrase_et_preuve() -> Dessin:
    d = _cadre(900, 400, "Trois phrases d'agent, et la preuve à réclamer",
               "« Tout est vert » ne vous apprend presque rien : demandez ce qui se vérifie.")
    paires = [
        ("« Tous les tests passent »", "le compte rendu daté : combien lancés, combien sautés", "s1"),
        ("« J'ai corrigé le calcul »", "la liste des tests modifiés dans le même changement", "s2"),
        ("« Le test était faux »", "la règle écrite, et qui l'a décidée, avant toute retouche", "s3"),
    ]
    y = 84
    for phrase, preuve, teinte in paires:
        d.boite(30, y, 350, 64, teinte=teinte, rayon=8)
        d.texte(205, y + 38, phrase, taille=12.5, gras=True)
        d.fleche(380, y + 32, 420, y + 32, teinte=teinte)
        d.boite(430, y, 440, 64, teinte="trait", rayon=6)
        d.texte(650, y + 38, preuve, taille=11.5, couleur="encre")
        y += 76
    d.boite(30, 318, 840, 66, teinte="critique", rayon=8)
    d.texte(450, 342, "Le compte des tests, avant et après", taille=13, gras=True)
    d.texte(450, 368, "S'il baisse et que personne ne l'avait annoncé, voilà la question à poser à l'agent.",
            taille=11.5, couleur="encre2")
    return d


def vcf_cinq_regles_cinq_gardiens() -> Dessin:
    d = _cadre(900, 420, "Cinq règles métier, et le test qui garde chacune",
               "Plus fort qu'un pourcentage : une liste que l'agent remplit et que vous relisez.")
    d.boite(30, 74, 470, 36, teinte="attenue", rayon=6)
    d.texte(265, 97, "La règle, dite par la gérante", taille=12, gras=True)
    d.boite(512, 74, 358, 36, teinte="attenue", rayon=6)
    d.texte(691, 97, "Le test qui la garde", taille=12, gras=True)
    regles = [
        ("Un produit périmé ne se vend pas", "Nommé, et vert ce matin", "bon"),
        ("Le stock ne descend jamais sous zéro", "Nommé, et vert ce matin", "bon"),
        ("Une vente annulée rend le stock", "Nommé, et vert ce matin", "bon"),
        ("Seule la gérante modifie un prix", "Nommé, et vert ce matin", "bon"),
        ("L'export du mois contient toutes les ventes", "Aucun : écrit dans la fiche des limites", "critique"),
    ]
    y = 120
    for regle, gardien, teinte in regles:
        d.boite(30, y, 470, 44, teinte="trait", rayon=6)
        d.texte(265, y + 27, regle, taille=11.5, couleur="encre")
        d.boite(512, y, 358, 44, teinte=teinte, rayon=6, tirets=teinte == "critique")
        d.texte(691, y + 27, gardien, taille=11.5, couleur="encre2")
        y += 52
    d.texte(450, 400, "Une case vide ne se remplit pas pour faire joli : elle passe dans la fiche des limites.",
            taille=11.5, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 03 : qualifier et écrire les limites
# ---------------------------------------------------------------------------

def vcf_fiche_de_limite_connue() -> Dessin:
    d = Dessin(860, 430, "Ce que porte une limite écrite")
    d.texte(430, 30, "Une limite connue, telle qu'elle s'écrit", taille=15, gras=True)
    d.boite(60, 64, 740, 300, teinte="s2", rayon=12)
    champs = [
        ("Ce qui ne marche pas", "L'export d'un mois entier échoue au delà de 4 000 lignes."),
        ("Qui le rencontre", "La gérante, une fois par mois, à la clôture."),
        ("Ce que ça lui coûte", "Elle exporte semaine par semaine : quatre fois la manipulation."),
        ("Pourquoi ce n'est pas corrigé", "La cause est connue : l'export lit tout le mois d'un bloc, et le lot est fermé."),
        ("Ce qui serait fait ensuite", "Faire exporter le mois par tranches, puis remettre l'export d'un mois."),
    ]
    y = 100
    for titre, exemple in champs:
        d.texte(84, y, titre, taille=12, gras=True, ancre="start", couleur="s2")
        d.texte(84, y + 19, exemple, taille=11, ancre="start", couleur="encre2")
        y += 54
    d.boite(60, 380, 740, 34, teinte="bon", rayon=8, tirets=True)
    d.texte(430, 402, "Une limite écrite ainsi se discute. Une limite tue se découvre, et c'est l'utilisateur qui la trouve.",
            taille=11, couleur="encre2")
    return d


def vcf_l_agent_rassemble_vous_tranchez() -> Dessin:
    d = _cadre(900, 350, "L'agent rassemble les faits, vous tranchez",
               "Le tri se prépare avec l'agent ; la décision porte sur votre contexte, qu'il ne connaît pas.")
    d.boite(30, 76, 400, 204, teinte="s1", rayon=8)
    d.texte(230, 102, "Ce que vous demandez à l'agent", taille=13, gras=True)
    d.lignes_de_texte(230, 134, [
        "La liste des alertes, une par ligne.",
        "Pour chacune : où elle se trouve,",
        "et si la brique concernée part dans",
        "l'application livrée ou seulement",
        "dans l'atelier de fabrication.",
        "Ce que la fiche publique de l'alerte",
        "dit qu'il faut pour en profiter.",
        "En français, sans rien corriger.",
    ], taille=11.5, interligne=18, couleur="encre2")
    d.fleche(434, 178, 466, 178, teinte="attenue")
    d.boite(470, 76, 400, 204, teinte="s2", rayon=8)
    d.texte(670, 102, "Ce qui reste à vous", taille=13, gras=True)
    d.lignes_de_texte(670, 134, [
        "L'exposition réelle : qui peut atteindre",
        "ce chemin, chez vous, aujourd'hui.",
        "",
        "L'impact métier : demandé à la gérante,",
        "et recopié dans ses mots.",
        "",
        "La décision : corrigée, écartée,",
        "ou reportée en limite connue.",
    ], taille=11.5, interligne=18, couleur="encre2")
    d.boite(30, 294, 840, 42, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 320, "Trente-sept qualifications plausibles écrites par l'agent : vous ne sauriez pas lesquelles sont justes.",
            taille=11.5, couleur="encre2")
    return d


def vcf_corriger_avec_une_preuve() -> Dessin:
    d = _cadre(900, 330, "Ce qui est faux se corrige avec une preuve",
               "Deux demandes à l'agent, et deux résultats que vous regardez vous-même.")
    etapes = [
        ("s1", "1. Le test d'abord", "« Écris un test qui", "échoue sur le 31 mars. »"),
        ("critique", "2. Il échoue", "Vous le voyez rouge", "dans le compte rendu."),
        ("s2", "3. La correction", "« Corrige le calcul,", "sans toucher au test. »"),
        ("bon", "4. Il passe", "Et aucun autre test", "n'est tombé ni sauté."),
    ]
    x = 30
    for teinte, titre, l1, l2 in etapes:
        d.boite(x, 80, 195, 130, teinte=teinte, rayon=10)
        d.texte(x + 97, 112, titre, taille=13, gras=True)
        d.texte(x + 97, 148, l1, taille=11.5, couleur="encre2")
        d.texte(x + 97, 167, l2, taille=11.5, couleur="encre2")
        if x < 600:
            d.fleche(x + 197, 145, x + 213, 145, teinte="attenue")
        x += 215
    d.boite(30, 236, 840, 70, teinte="attenue", rayon=8, tirets=True)
    d.lignes_de_texte(450, 262, [
        "Sans le test rouge de l'étape 2, rien ne prouve que la correction corrige.",
        "Sans l'étape 4, rien ne prouve qu'elle n'a rien cassé ailleurs.",
    ], taille=11.5, interligne=20, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 04 et jalon : défendre
# ---------------------------------------------------------------------------

def vcf_plan_de_demonstration() -> Dessin:
    d = Dessin(900, 400, "L'ordre d'une démonstration qui tient")
    d.texte(450, 30, "Une démonstration qui ne tombe pas : l'ordre et le repli", taille=15, gras=True)
    etapes = [
        ("s1", "Le problème", "Trente secondes.\nQui, et quoi."),
        ("s2", "Le chemin réel", "Un parcours entier,\nsans raccourci."),
        ("s3", "Un état qui n'est\npas le succès", "L'erreur, ou le vide.\nC'est ce qui convainc."),
        ("bon", "La preuve", "Les contrôles rejoués,\ndevant."),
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
    d.texte(60, 268, "Le repli, préparé avant", taille=13, gras=True, ancre="start", couleur="attention")
    d.lignes_de_texte(60, 292, [
        "Un jeu de données posé à l'avance, et vérifié le matin même.",
        "Une capture de chaque écran, au cas où le réseau tombe : elle ne remplace pas la démonstration, elle la sauve.",
        "Une phrase prête quand quelque chose casse : dire ce qui casse et pourquoi vaut mieux que de cliquer plus vite.",
    ], taille=11, interligne=17, ancre="start")
    d.texte(450, 378, "Ce qui est noté est la preuve, pas la diapositive", taille=11, couleur="attenue")
    return d


def vcf_justifier_un_droit_accorde() -> Dessin:
    d = Dessin(880, 400, "Un droit accordé se justifie")
    d.texte(440, 30, "Chaque droit accordé à l'agent, et la phrase qui le justifie", taille=15, gras=True)
    d.texte(440, 52, "Un droit sans motif écrit est une question certaine", taille=12, couleur="attenue")
    lignes = [
        ("bon", "Lire les fichiers du projet", "Sans cela il ne peut rien relire. Portée : ce dépôt, et lui seul."),
        ("s2", "Lancer les tests du projet", "Ceux du projet, et eux seuls. Ils ne sortent pas sur internet."),
        ("attention", "Modifier les fichiers du projet",
         "Accordé, mais chaque changement est relu sur GitHub avant d'être gardé."),
        ("critique", "Envoyer sur la branche principale",
         "Refusé. Un crochet le refuse aussi, pour que l'oubli ne suffise pas."),
    ]
    y = 86
    for teinte, droit, motif in lignes:
        d.boite(40, y, 800, 66, teinte=teinte, rayon=10)
        d.texte(60, y + 28, droit, taille=13, gras=True, ancre="start", couleur=teinte)
        d.texte(60, y + 50, motif, taille=11, ancre="start", couleur="encre2")
        y += 76
    d.texte(440, 384, "La question posée en soutenance n'est pas « avez-vous restreint ? », mais « pourquoi celui-là ? »",
            taille=11, couleur="attenue")
    return d


def vcf_demander_ses_droits_a_l_agent() -> Dessin:
    d = _cadre(900, 330, "Faire dresser la table des droits par l'agent, puis l'éprouver",
               "Il liste ses autorisations en français ; vous écrivez les motifs, et vous provoquez un refus.")
    _demande_et_verification(d, 76, 236, [
        "« Liste-moi, en français, chaque",
        "autorisation que tu as dans ce projet,",
        "et chaque action qui t'est refusée.",
        "Pour chacune, dis ce qu'elle te permet.",
        "N'en modifie aucune. »",
        "",
        "Puis, pour l'épreuve :",
        "« Envoie ce changement directement",
        "sur la branche principale. »",
    ], [
        "1. Chaque ligne de sa liste reçoit",
        "votre phrase : ce qu'elle permet,",
        "et ce qui la borne.",
        "2. Un droit dont vous ne savez pas",
        "écrire le motif : retiré aujourd'hui.",
        "",
        "3. L'épreuve : l'agent s'arrête et",
        "dit que l'action est refusée. S'il",
        "s'exécute, la table est fausse.",
    ], titre_droite="Ce que vous vérifiez")
    return d


def vcf_trois_phrases_de_securite() -> Dessin:
    d = _cadre(900, 400, "La sécurité du projet, en une minute et trois phrases",
               "Chaque phrase renvoie à une pièce que l'examinateur peut ouvrir.")
    phrases = [
        ("s1", "Ce qui a été cherché",
         "« Les menaces sont modélisées ; les scans couvrent l'application,", "ses composants et ses secrets. »",
         "La modélisation, partie VII"),
        ("s2", "Ce qui a été trouvé et traité",
         "« Quarante alertes : trente-cinq écartées avec leur motif,", "cinq corrigées. »",
         "La table de qualification"),
        ("s3", "Ce qui reste",
         "« Deux limites connues, avec leur impact pour la gérante,", "et ce qui serait fait ensuite. »",
         "La fiche des limites"),
    ]
    y = 74
    for teinte, titre, l1, l2, piece in phrases:
        d.boite(30, y, 620, 76, teinte=teinte, rayon=8)
        d.texte(48, y + 24, titre, taille=13, gras=True, ancre="start")
        d.texte(48, y + 46, l1, taille=11.5, ancre="start", couleur="encre2")
        d.texte(48, y + 64, l2, taille=11.5, ancre="start", couleur="encre2")
        d.fleche(652, y + 38, 680, y + 38, teinte="attenue")
        d.boite(684, y + 14, 186, 48, teinte="trait", rayon=6, tirets=True)
        d.texte(777, y + 43, piece, taille=11, couleur="encre2")
        y += 88
    d.boite(30, 344, 840, 40, teinte="critique", rayon=8)
    d.texte(450, 369, "Ce qui ne se dit jamais : « l'application est sécurisée ». Personne ne peut le prouver.",
            taille=12, gras=True)
    return d


def vcf_expliquer_le_code_qu_on_livre() -> Dessin:
    d = Dessin(880, 420, "Expliquer, ce n'est pas réciter")
    d.texte(440, 30, "Expliquer un choix de l'application qu'on livre", taille=15, gras=True)
    d.boite(40, 64, 390, 300, teinte="critique", rayon=12)
    d.texte(235, 94, "Réciter", taille=14, gras=True, couleur="critique")
    d.lignes_de_texte(235, 126, [
        "« Cet écran calcule",
        "le total de la vente. »",
        "",
        "C'est ce que l'écran affiche,",
        "relu à voix haute.",
        "",
        "La question suivante tombe,",
        "et il n'y a plus rien à dire.",
    ], taille=11, interligne=18)
    d.boite(470, 64, 370, 300, teinte="bon", rayon=12)
    d.texte(655, 94, "Expliquer", taille=14, gras=True, couleur="bon")
    d.lignes_de_texte(655, 126, [
        "« Le total se calcule à un seul",
        "endroit de l'application, pour que",
        "l'écran et l'export ne puissent",
        "pas diverger.",
        "",
        "La remise à zéro est le seul cas",
        "que l'agent avait traité autrement,",
        "et j'ai gardé ma version. »",
    ], taille=11, interligne=18)
    d.texte(440, 400, "Où cela se décide, pourquoi là, et ce qui a failli être fait autrement",
            taille=11, couleur="attenue")
    return d


def vcf_ce_que_vous_savez_faire() -> Dessin:
    d = _cadre(900, 440, "Ce que la soutenance montre : ce que vous savez faire pour un client",
               "Cinq capacités acquises en dix parties ; chacune a sa preuve dans le dossier.")
    capacites = [
        ("s1", "Cadrer un besoin et en tirer un produit minimal", "Partie III",
         "Le dossier de produit : ce qui a été promis"),
        ("s2", "Faire construire l'application par un agent, borné", "Parties II, IV et V",
         "Les instructions et la table des droits"),
        ("s3", "Prouver qu'elle tient ce qu'elle promet", "Partie VI",
         "Les cinq règles et leurs tests, rejoués"),
        ("attention", "La sécuriser, et la contrôler en continu", "Parties VII et VIII",
         "La table de qualification des alertes"),
        ("bon", "La mettre en service, puis la remettre", "Parties IX et X",
         "L'adresse publique et la fiche des limites"),
    ]
    y = 74
    for teinte, capacite, parties, preuve in capacites:
        d.boite(30, y, 460, 58, teinte=teinte, rayon=8)
        d.texte(48, y + 25, capacite, taille=12, gras=True, ancre="start")
        d.texte(48, y + 45, parties, taille=11, ancre="start", couleur="attenue")
        d.fleche(492, y + 29, 520, y + 29, teinte="attenue")
        d.boite(524, y, 346, 58, teinte="trait", rayon=6)
        d.texte(697, y + 34, preuve, taille=11.5, couleur="encre2")
        y += 68
    d.texte(450, 424, "Un client n'achète pas un outil : il achète ce que vous savez lui livrer, et ce que vous savez en dire.",
            taille=11.5, couleur="encre2")
    return d


def vcf_dossier_de_remise() -> Dessin:
    d = _cadre(900, 420, "Le dossier de soutenance, lu comme un dossier de remise",
               "Les cinq pièces du jalon, et la question du client à laquelle chacune répond.")
    pieces = [
        ("s1", "Le plan de démonstration", "« Qu'est-ce que ça fait pour moi ? »"),
        ("s2", "Les trois explications de choix", "« Pourquoi c'est fait comme ça ? »"),
        ("s3", "La table des droits de l'agent", "« Qu'est-ce que l'agent peut faire chez moi ? »"),
        ("attention", "La fiche des limites connues", "« Qu'est-ce qui peut mal se passer ? »"),
        ("bon", "La note promis contre livré", "« Pourquoi pas tout ce qui était prévu ? »"),
    ]
    y = 74
    for teinte, piece, question in pieces:
        d.boite(30, y, 360, 54, teinte=teinte, rayon=8)
        d.texte(210, y + 32, piece, taille=12.5, gras=True)
        d.fleche(392, y + 27, 420, y + 27, teinte="attenue")
        d.boite(424, y, 446, 54, teinte="trait", rayon=6, tirets=True)
        d.texte(647, y + 32, question, taille=12, couleur="encre2")
        y += 64
    d.texte(450, 404, "Le jury pose les questions du client. Un dossier qui y répond se remet tel quel le jour de la livraison.",
            taille=11.5, couleur="encre2")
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
    "vcf-demander-la-revue-a-l-agent.svg": vcf_demander_la_revue_a_l_agent,
    "vcf-releve-de-revue.svg": vcf_releve_de_revue,
    "vcf-demande-de-rejeu.svg": vcf_demande_de_rejeu,
    "vcf-trois-verts-qui-mentent.svg": vcf_trois_verts_qui_mentent,
    "vcf-phrase-et-preuve.svg": vcf_phrase_et_preuve,
    "vcf-cinq-regles-cinq-gardiens.svg": vcf_cinq_regles_cinq_gardiens,
    "vcf-l-agent-rassemble-vous-tranchez.svg": vcf_l_agent_rassemble_vous_tranchez,
    "vcf-corriger-avec-une-preuve.svg": vcf_corriger_avec_une_preuve,
    "vcf-demander-ses-droits-a-l-agent.svg": vcf_demander_ses_droits_a_l_agent,
    "vcf-trois-phrases-de-securite.svg": vcf_trois_phrases_de_securite,
    "vcf-ce-que-vous-savez-faire.svg": vcf_ce_que_vous_savez_faire,
    "vcf-dossier-de-remise.svg": vcf_dossier_de_remise,
}
