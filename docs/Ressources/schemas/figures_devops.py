"""Les schémas de la filière DevOps, un par fonction.

Même règle que pour les autres parcours : une figure n'existe que là où une phrase ne suffit pas.
Ici, ce sont surtout des proportions — du temps d'attente contre du temps de travail, du risque
contre de la taille de lot — parce que c'est exactement ce que la culture DevOps demande de voir et
que le texte seul rend abstrait.
"""
from trousse import Dessin


def anatomie_incident() -> Dessin:
    """Séance 1 : où part le temps d'un incident, et la part minuscule du correctif."""
    d = Dessin(780, 330, "Les onze heures d'un incident, étape par étape")
    etapes = [("Panne non détectée", 95, "attention"),
              ("Détectée, mauvaise équipe alertée", 150, "serieux"),
              ("Recherche de qui sait", 185, "critique"),
              ("Diagnostic", 120, "s1"),
              ("Correctif", 4, "bon"),
              ("Vérification, retour normal", 106, "s3")]
    total = sum(m for _, m, _ in etapes)
    x, echelle = 230, 500 / total
    d.texte(390, 36, "Onze heures d'incident, dont quatre minutes de correctif",
            taille=15, gras=True)
    d.texte(390, 58, "Le temps ne part pas dans la technique : il part dans la circulation de l'information.",
            taille=12, couleur="encre2")
    y = 90
    for nom, minutes, teinte in etapes:
        largeur = minutes * echelle
        d.texte(220, y + 15, nom, taille=12, ancre="end")
        d.barre(x, y, max(largeur, 3), 20, teinte)
        d.texte(x + max(largeur, 3) + 8, y + 15,
                f"{minutes} min" if minutes >= 10 else f"{minutes} min", taille=11,
                ancre="start", couleur="encre2")
        y += 34
    d.ajouter('<path d="M 230 296 L 730 296" fill="none" stroke="var(--trait)" stroke-width="1.5"/>')
    d.texte(480, 316, "La barre verte est le travail technique. Tout le reste est du cloisonnement.",
            taille=12, couleur="encre2")
    return d


def trois_voies() -> Dessin:
    """Séance 1 : flux, retour, expérimentation — les trois voies de Gene Kim."""
    d = Dessin(780, 300, "Les trois voies : flux, retour, expérimentation")
    voies = [("Le flux", "s1", ["Rendre visible le chemin", "complet d'une idée", "jusqu'à l'utilisateur,",
                                "et le raccourcir."]),
             ("Le retour", "s2", ["Faire remonter", "l'information d'aval", "en amont, vite", "et sans punition."]),
             ("L'expérimentation", "s3", ["Apprendre par des erreurs", "petites et fréquentes",
                                          "plutôt que rares", "et énormes."])]
    d.texte(390, 36, "Trois règles d'organisation. Aucune ne nomme un logiciel.", taille=15, gras=True)
    for i, (nom, teinte, lignes) in enumerate(voies):
        x = 30 + i * 250
        d.boite(x, 62, 230, 150, teinte=teinte)
        d.texte(x + 115, 90, nom, taille=15, gras=True)
        d.lignes_de_texte(x + 115, 118, lignes, taille=12)
    d.fleche(265, 137, 275, 137, teinte="attenue")
    d.fleche(515, 137, 525, 137, teinte="attenue")
    d.texte(390, 248, "Les trois se renforcent : sans flux visible, pas de retour utile ;",
            taille=12, couleur="encre2")
    d.texte(390, 268, "sans retour sans punition, aucune expérimentation n'est tentée.",
            taille=12, couleur="encre2")
    return d


def scrum_ou_kanban() -> Dessin:
    """Séance 2 : réguler le temps, ou réguler le flux."""
    d = Dessin(780, 340, "Scrum régule le temps, Kanban régule le flux")
    d.texte(390, 36, "Deux régulations différentes, pour deux natures de travail", taille=15, gras=True)

    d.boite(30, 60, 350, 240, teinte="s1")
    d.texte(205, 88, "Scrum — réguler le temps", taille=14, gras=True)
    for i in range(3):
        x = 55 + i * 108
        d.boite(x, 108, 96, 54, teinte="s1", remplissage=None)
        d.texte(x + 48, 131, f"Sprint {i + 1}", taille=12, gras=True)
        d.texte(x + 48, 150, "2 semaines", taille=11, couleur="encre2")
    d.lignes_de_texte(205, 192, ["Durée fixe, contenu engagé,", "rien n'entre en cours de route.",
                                 "", "Convient quand le travail arrive",
                                 "par lots et se prévoit à deux semaines."], taille=12)

    d.boite(400, 60, 350, 240, teinte="s2")
    d.texte(575, 88, "Kanban — réguler le flux", taille=14, gras=True)
    colonnes = [("À faire", 3), ("En cours", 2), ("Fini", 4)]
    for i, (nom, n) in enumerate(colonnes):
        x = 425 + i * 108
        d.texte(x + 48, 108, nom, taille=12, gras=True)
        if nom == "En cours":
            d.texte(x + 48, 124, "max 2", taille=11, couleur="critique")
        for j in range(n):
            d.boite(x + 14, 130 + j * 18, 68, 14, teinte="s2", rayon=3)
    d.lignes_de_texte(575, 210, ["Pas de durée : on limite le nombre", "de tâches ouvertes à la fois.",
                                 "", "Convient quand le travail arrive",
                                 "en continu et sans prévenir."], taille=12)
    d.texte(390, 326, "Beaucoup d'équipes tiennent les deux : le temps sur les projets, le flux sur l'exploitation.",
            taille=12, couleur="encre2")
    return d


def limite_travail_en_cours() -> Dessin:
    """Séance 2 : dix choses commencées livrent moins que trois choses finies."""
    d = Dessin(780, 310, "L'effet d'une limite de travail en cours")
    d.texte(390, 34, "Commencer n'est pas livrer", taille=15, gras=True)
    d.texte(390, 56, "Même capacité, même durée : seule la limite de tâches ouvertes change.",
            taille=12, couleur="encre2")

    d.boite(30, 78, 350, 190, teinte="critique", tirets=True)
    d.texte(205, 104, "Sans limite — 10 ouvertes", taille=13, gras=True, couleur="critique")
    for i in range(10):
        x, y = 55 + (i % 5) * 62, 122 + (i // 5) * 30
        d.boite(x, y, 52, 20, teinte="attention", rayon=3)
    d.texte(205, 210, "0 terminée", taille=14, gras=True, couleur="critique")
    d.texte(205, 234, "Dix travaux payés,", taille=12, couleur="encre2")
    d.texte(205, 250, "aucune valeur livrée.", taille=12, couleur="encre2")

    d.boite(400, 78, 350, 190, teinte="bon")
    d.texte(575, 104, "Limite à 3 — 3 ouvertes", taille=13, gras=True, couleur="bon")
    for i in range(3):
        d.boite(425 + i * 62, 122, 52, 20, teinte="attention", rayon=3)
    for i in range(7):
        x, y = 425 + (i % 5) * 62, 152 + (i // 5) * 30
        d.boite(x, y, 52, 20, teinte="bon", rayon=3)
    d.texte(575, 210, "7 terminées", taille=14, gras=True, couleur="bon")
    d.texte(575, 234, "Le même effort,", taille=12, couleur="encre2")
    d.texte(575, 250, "sept fois de la valeur.", taille=12, couleur="encre2")
    d.texte(390, 294, "Chaque tâche ouverte immobilise du travail déjà payé qui ne rapporte rien tant qu'il n'est pas fini.",
            taille=12, couleur="encre2")
    return d


def carte_flux_valeur() -> Dessin:
    """Séance 3 : vingt-six jours de traversée pour quatre jours de travail."""
    d = Dessin(820, 360, "Carte de flux de valeur : traitement contre attente")
    etapes = [("Expression\ndu besoin", 0.0, 2.0), ("Spécification", 1.0, 6.0),
              ("Développement", 3.0, 0.0), ("Revue", 0.05, 2.0),
              ("Tests", 0.01, 0.0), ("Validation\nmétier", 0.0, 11.0),
              ("Mise en\nproduction", 0.25, 1.0)]
    x0, echelle = 40, 24.0
    d.texte(410, 32, "Vingt-six jours de traversée, quatre jours de travail", taille=15, gras=True)
    d.texte(410, 54, "Efficacité du flux : 16 %. La contrainte est la validation métier, pas la compilation.",
            taille=12, couleur="encre2")
    x = x0
    for nom, travail, attente in etapes:
        lt, la = max(travail * echelle, 4), max(attente * echelle, 3)
        d.boite(x, 100, lt + la, 46, teinte="trait", rayon=4)
        if travail:
            d.ajouter(f'<rect x="{x}" y="100" width="{lt}" height="46" rx="4" fill="var(--s3)"/>')
        if attente:
            teinte = "critique" if attente >= 11 else "attention"
            d.ajouter(f'<rect x="{x + lt}" y="100" width="{la}" height="46" rx="4" fill="var(--{teinte})"/>')
        for i, ligne in enumerate(nom.split("\n")):
            d.texte(x + (lt + la) / 2, 168 + i * 14, ligne, taille=11, couleur="encre2")
        if attente >= 11:
            d.texte(x + (lt + la) / 2, 88, "11 j", taille=12, gras=True, couleur="critique")
        x += lt + la + 6
    d.ajouter('<path d="M 40 232 L 740 232" fill="none" stroke="var(--trait)" stroke-width="1.5"/>')
    legende = [("s3", "temps de travail — 4 jours"), ("attention", "attente — 11 jours"),
               ("critique", "la contrainte — 11 jours à elle seule")]
    for i, (teinte, texte) in enumerate(legende):
        y = 258 + i * 26
        d.ajouter(f'<rect x="200" y="{y - 11}" width="26" height="14" rx="3" fill="var(--{teinte})"/>')
        d.texte(238, y, texte, taille=12, ancre="start", couleur="encre2")
    d.texte(410, 346, "Doubler la vitesse de compilation ferait gagner quatre minutes sur vingt-six jours.",
            taille=12, couleur="encre2")
    return d


def piliers_calms() -> Dessin:
    """Séance 4 : les cinq piliers, et celui par lequel presque tout le monde commence."""
    d = Dessin(820, 320, "Les cinq piliers CALMS")
    piliers = [("C", "Culture", "s1", ["Responsabilité", "partagée du", "service rendu"]),
               ("A", "Automatisation", "s2", ["Supprimer le", "geste répété", "et faillible"]),
               ("L", "Lean", "s3", ["Petits lots,", "flux tiré,", "moins d'attente"]),
               ("M", "Mesure", "attention", ["Décider sur", "des chiffres,", "pas des avis"]),
               ("S", "Partage", "bon", ["Le savoir circule,", "les incidents", "s'écrivent"])]
    d.texte(410, 34, "Cinq piliers, et un seul ordre qui marche", taille=15, gras=True)
    d.texte(410, 56, "Presque toutes les transformations commencent par le A, et échouent faute de C.",
            taille=12, couleur="encre2")
    for i, (lettre, nom, teinte, lignes) in enumerate(piliers):
        x = 28 + i * 157
        d.boite(x, 80, 145, 165, teinte=teinte)
        d.ajouter(f'<circle cx="{x + 72.5}" cy="113" r="20" fill="var(--{teinte})"/>')
        d.texte(x + 72.5, 119, lettre, taille=19, gras=True, couleur="surface")
        d.texte(x + 72.5, 155, nom, taille=13, gras=True)
        d.lignes_de_texte(x + 72.5, 180, lignes, taille=11)
    d.boite(28, 258, 145, 34, teinte="bon", tirets=True)
    d.texte(100, 280, "commencer ici", taille=12, gras=True, couleur="bon")
    d.boite(185, 258, 145, 34, teinte="critique", tirets=True)
    d.texte(257, 280, "pas ici", taille=12, gras=True, couleur="critique")
    d.texte(560, 280, "Automatiser un processus cassé ne fait qu'accélérer la casse.",
            taille=12, couleur="encre2")
    return d


def quatre_indicateurs_dora() -> Dessin:
    """Séance 5 : rythme et stabilité ne s'opposent pas."""
    d = Dessin(820, 350, "Les quatre indicateurs DORA par niveau de performance")
    lignes = [("Fréquence de déploiement", "2 / an", "1 / mois", "1 / semaine", "à la demande"),
              ("Délai de livraison", "> 6 mois", "1 à 6 mois", "1 sem. à 1 mois", "< 1 jour"),
              ("Taux d'échec des changements", "40 à 70 %", "20 à 30 %", "10 à 15 %", "0 à 5 %"),
              ("Temps de rétablissement", "> 6 mois", "1 sem. à 1 mois", "< 1 jour", "< 1 heure")]
    colonnes = [("Faible", "critique", 300), ("Moyen", "serieux", 428),
                ("Élevé", "attention", 556), ("Très élevé", "bon", 684)]
    d.texte(410, 34, "Les équipes les plus rapides sont aussi les plus stables", taille=15, gras=True)
    d.texte(410, 56, "Deux mesures de rythme, deux de stabilité — et aucun arbitrage à faire entre elles.",
            taille=12, couleur="encre2")
    for nom, teinte, x in colonnes:
        d.ajouter(f'<rect x="{x - 60}" y="76" width="120" height="26" rx="4" fill="var(--{teinte})"/>')
        d.texte(x, 94, nom, taille=12, gras=True, couleur="surface")
    y = 126
    for i, (nom, *valeurs) in enumerate(lignes):
        if i == 2:
            d.ajouter('<path d="M 30 {} L 750 {}" fill="none" stroke="var(--trait)"'
                      ' stroke-width="1.5" stroke-dasharray="5 4"/>'.format(y - 18, y - 18))
            d.texte(30, y - 26, "stabilité", taille=11, ancre="start", couleur="attenue")
        d.texte(30, y + 4, nom, taille=12, ancre="start")
        for (_, teinte, x), valeur in zip(colonnes, valeurs):
            d.boite(x - 60, y - 14, 120, 28, teinte=teinte, rayon=4)
            d.texte(x, y + 4, valeur, taille=11, couleur="encre2")
        y += 46
    d.texte(30, 112, "rythme", taille=11, ancre="start", couleur="attenue")
    d.texte(410, 332, "Le petit lot explique tout : un changement minuscule se diagnostique et s'annule en minutes.",
            taille=12, couleur="encre2")
    return d


def cause_et_conditions() -> Dessin:
    """Séance 6 : la cause immédiate se reproduira, les conditions se corrigent."""
    d = Dessin(800, 340, "Cause immédiate et conditions favorables")
    d.texte(400, 34, "Là où l'analyse s'arrête, et là où elle devrait continuer", taille=15, gras=True)
    d.boite(290, 62, 220, 56, teinte="critique")
    d.texte(400, 85, "« Erreur humaine »", taille=14, gras=True, couleur="critique")
    d.texte(400, 104, "la cause immédiate", taille=11, couleur="encre2")
    d.texte(560, 92, "l'enquête s'arrête ici", taille=12, ancre="start", couleur="critique")
    conditions = ["Deux environnements\nidentiques à l'écran",
                  "Commande destructrice\nsans confirmation",
                  "Sauvegarde jamais\ntestée en restauration",
                  "Astreinte tenue\npar quelqu'un d'épuisé"]
    for i, texte in enumerate(conditions):
        x = 30 + i * 192
        d.fleche(400, 118, x + 86, 158, teinte="s1", courbe=0)
        d.boite(x, 162, 172, 70, teinte="s1")
        for j, ligne in enumerate(texte.split("\n")):
            d.texte(x + 86, 190 + j * 17, ligne, taille=11)
    d.texte(400, 262, "les conditions favorables", taille=13, gras=True, couleur="s1")
    d.texte(400, 294, "La cause immédiate est humaine : elle se reproduira.", taille=12, couleur="encre2")
    d.texte(400, 314, "Les conditions, elles, se corrigent une fois pour toutes.", taille=12, couleur="encre2")
    return d


def taille_du_lot() -> Dessin:
    """Séance 7 : le risque croît plus vite que la taille du lot."""
    d = Dessin(780, 330, "Le risque d'un lot croît plus vite que sa taille")
    x0, y0, larg, haut = 90, 260, 520, 180
    d.ajouter(f'<path d="M {x0} {y0} L {x0 + larg} {y0}" fill="none" stroke="var(--trait)" stroke-width="1.5"/>')
    d.ajouter(f'<path d="M {x0} {y0} L {x0} {y0 - haut}" fill="none" stroke="var(--trait)" stroke-width="1.5"/>')
    d.texte(400, 34, "Deux fois plus de changements, bien plus que deux fois plus de risque", taille=15, gras=True)
    d.texte(400, 56, "Ce sont les interactions entre changements qui coûtent, et leur nombre explose.",
            taille=12, couleur="encre2")
    points = []
    for i in range(11):
        t = i / 10
        x = x0 + t * larg
        y = y0 - (t ** 2) * haut
        points.append(f"{x:.2f} {y:.2f}")
    d.ajouter('<path d="M ' + " L ".join(points) + '" fill="none" stroke="var(--critique)" stroke-width="2.5"/>')
    d.ajouter(f'<path d="M {x0} {y0} L {x0 + larg} {y0 - haut}" fill="none" stroke="var(--attenue)"'
              ' stroke-width="1.5" stroke-dasharray="5 4"/>')
    d.texte(x0 + larg + 10, y0 - haut + 4, "risque réel", taille=12, ancre="start", couleur="critique")
    d.texte(x0 + larg + 10, y0 - haut + 26, "proportionnel", taille=12, ancre="start", couleur="attenue")
    for t, etiquette, teinte in ((0.15, "1 jour", "bon"), (0.5, "2 semaines", "attention"),
                                 (0.92, "11 semaines", "critique")):
        x, y = x0 + t * larg, y0 - (t ** 2) * haut
        d.ajouter(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="var(--{teinte})"/>')
        d.texte(x, y0 + 20, etiquette, taille=11, couleur="encre2")
    d.texte(x0 + larg / 2, y0 + 46, "taille du lot fusionné", taille=12, couleur="encre2")
    d.ajouter(f'<text x="34" y="{y0 - haut / 2}" text-anchor="middle" font-size="12"'
              f' fill="var(--encre2)" transform="rotate(-90 34 {y0 - haut / 2})">risque de panne</text>')
    return d


def tronc_contre_branches() -> Dessin:
    """Séance 7 : onze semaines de divergence contre une intégration quotidienne."""
    d = Dessin(800, 320, "Branche longue et intégration quotidienne")
    d.texte(400, 34, "Le même travail, deux trajectoires", taille=15, gras=True)

    d.texte(400, 68, "Branche de onze semaines", taille=13, gras=True, couleur="critique")
    d.ajouter('<path d="M 60 110 L 700 110" fill="none" stroke="var(--trait)" stroke-width="2"/>')
    d.texte(46, 114, "tronc", taille=11, ancre="end", couleur="encre2")
    d.ajouter('<path d="M 110 110 q 40 -34 90 -34 L 620 76 q 50 0 80 34" fill="none"'
              ' stroke="var(--critique)" stroke-width="2.5"/>')
    for i in range(9):
        d.ajouter(f'<circle cx="{150 + i * 60}" cy="110" r="4" fill="var(--trait)"/>')
    d.texte(380, 66, "le tronc bouge 200 fois pendant ce temps", taille=11, couleur="encre2")
    d.boite(640, 124, 130, 34, teinte="critique", tirets=True)
    d.texte(705, 146, "4 jours de conflits", taille=11, gras=True, couleur="critique")

    d.texte(400, 196, "Intégration quotidienne", taille=13, gras=True, couleur="bon")
    d.ajouter('<path d="M 60 240 L 700 240" fill="none" stroke="var(--trait)" stroke-width="2"/>')
    d.texte(46, 244, "tronc", taille=11, ancre="end", couleur="encre2")
    for i in range(9):
        x = 110 + i * 62
        d.ajouter(f'<path d="M {x} 240 q 14 -24 31 -24 q 17 0 31 24" fill="none"'
                  ' stroke="var(--bon)" stroke-width="2"/>')
        d.ajouter(f'<circle cx="{x + 62}" cy="240" r="4" fill="var(--bon)"/>')
    d.boite(640, 254, 130, 34, teinte="bon", tirets=True)
    d.texte(705, 276, "conflits : minutes", taille=11, gras=True, couleur="bon")
    d.texte(400, 308, "Même quantité de code. Ce qui change, c'est la quantité qui voyage ensemble.",
            taille=12, couleur="encre2")
    return d


def deployer_ou_mettre_a_disposition() -> Dessin:
    """Séance 7 : deux gestes que presque tout le monde confond."""
    d = Dessin(780, 280, "Déployer n'est pas mettre à disposition")
    d.texte(390, 34, "Deux gestes, deux décisions, deux responsables", taille=15, gras=True)
    d.boite(50, 70, 300, 120, teinte="s1")
    d.texte(200, 100, "Déployer", taille=15, gras=True, couleur="s1")
    d.lignes_de_texte(200, 126, ["Le code arrive sur les serveurs.", "Décision technique, automatisable,",
                                 "réversible en minutes."], taille=12)
    d.fleche(360, 130, 420, 130, teinte="attenue")
    d.texte(390, 118, "bascule", taille=11, couleur="encre2")
    d.boite(430, 70, 300, 120, teinte="s2")
    d.texte(580, 100, "Mettre à disposition", taille=15, gras=True, couleur="s2")
    d.lignes_de_texte(580, 126, ["Les utilisateurs le voient.", "Décision produit, prise quand",
                                 "le métier le décide."], taille=12)
    d.texte(390, 218, "C'est cette séparation qui permet de verser du code incomplet sur le tronc",
            taille=12, couleur="encre2")
    d.texte(390, 238, "sans rien montrer à personne — et donc d'intégrer tous les jours.",
            taille=12, couleur="encre2")
    d.texte(390, 266, "Une bascule est faite pour être retirée : passé un trimestre, c'est une dette.",
            taille=11, couleur="critique")
    return d


def adoption_du_changement() -> Dessin:
    """Séance 8 : par qui commencer, et qui ne jamais tenter de convaincre en premier."""
    d = Dessin(800, 320, "Par où commence une transformation qui tient")
    groupes = [("Volontaires", 14, "bon", ["demandent", "déjà"]),
               ("Curieux", 20, "s3", ["suivent si", "ça marche"]),
               ("Attentistes", 36, "attention", ["attendent", "la preuve"]),
               ("Réticents", 20, "serieux", ["suivent la", "majorité"]),
               ("Opposants", 10, "critique", ["convaincus", "du contraire"])]
    d.texte(400, 34, "Commencez par ceux qui le demandent déjà", taille=15, gras=True)
    d.texte(400, 56, "Une transformation ne se gagne pas sur les opposants : elle se gagne sur les attentistes,",
            taille=12, couleur="encre2")
    d.texte(400, 76, "et les attentistes ne bougent que devant une preuve chiffrée.", taille=12, couleur="encre2")
    x = 40
    for nom, part, teinte, lignes in groupes:
        largeur = part * 7
        d.ajouter(f'<rect x="{x}" y="110" width="{largeur}" height="62" rx="5" fill="var(--{teinte})"/>')
        d.texte(x + largeur / 2, 148, f"{part} %", taille=14, gras=True, couleur="surface")
        d.texte(x + largeur / 2, 192, nom, taille=12, gras=True)
        d.lignes_de_texte(x + largeur / 2, 210, lignes, taille=11)
        x += largeur + 6
    d.boite(40, 248, 244, 40, teinte="bon", tirets=True)
    d.texte(162, 273, "l'équipe pilote se recrute ici", taille=12, gras=True, couleur="bon")
    d.boite(654, 248, 106, 40, teinte="critique", tirets=True)
    d.texte(707, 273, "pas ici", taille=12, gras=True, couleur="critique")
    d.texte(470, 273, "Une réussite visible convainc mieux qu'un argumentaire.",
            taille=12, couleur="encre2")
    return d


FIGURES_DEVOPS = {
    "devops-anatomie-incident.svg": anatomie_incident,
    "devops-trois-voies.svg": trois_voies,
    "devops-scrum-ou-kanban.svg": scrum_ou_kanban,
    "devops-limite-travail-en-cours.svg": limite_travail_en_cours,
    "devops-carte-flux-valeur.svg": carte_flux_valeur,
    "devops-piliers-calms.svg": piliers_calms,
    "devops-quatre-indicateurs-dora.svg": quatre_indicateurs_dora,
    "devops-cause-et-conditions.svg": cause_et_conditions,
    "devops-taille-du-lot.svg": taille_du_lot,
    "devops-tronc-contre-branches.svg": tronc_contre_branches,
    "devops-deployer-ou-disposer.svg": deployer_ou_mettre_a_disposition,
    "devops-adoption-du-changement.svg": adoption_du_changement,
}
