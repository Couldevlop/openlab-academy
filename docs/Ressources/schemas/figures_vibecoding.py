"""Les schémas du parcours Vibecoding, un par fonction.

Les parcours précédents ont leurs propres figures, et les réemployer ici ne marchait pas : un dessin
d'arborescence Linux sous une légende qui parle de fichiers d'instructions, ou un Dockerfile sous une
légende qui parle de bac à sable, dit autre chose que le texte. La légende est à moi, le dessin ne
l'était pas. Ce module dessine donc ce que les séances affirment, et rien d'autre.

Trois figures portent des faits datés, relevés dans la documentation de Claude Code le 8 décembre
2026 : l'ordre d'évaluation des règles de permission, la frontière du bac à sable, et les limites des
points de reprise. Si ces pages changent, ce sont ces trois fonctions qu'il faut relire.
"""
from figures_vibecoding_audits import _demande_et_verification
from trousse import Dessin


def vc_cinq_phases() -> Dessin:
    """Séance II.02 : cinq phases, et le critère qui autorise à passer à la suivante."""
    d = Dessin(900, 400, "Les cinq phases d'une tâche assistée et leurs critères de sortie")
    phases = [
        ("Explorer", "comprendre, ne rien changer", "le trajet d'une donnée", "s1"),
        ("Clarifier", "hypothèses et manques", "chacune tranchée par vous", "s1"),
        ("Planifier", "l'ordre, et les preuves", "vous savez quand ce sera faux", "s3"),
        ("Implémenter", "le plan, par pas", "les tests restent au vert", "s3"),
        ("Faire relire", "par qui n'a pas écrit", "vous savez ce que ça casse", "s2"),
    ]
    for i, (nom, quoi, critere, teinte) in enumerate(phases):
        x = 30 + i * 172
        d.boite(x, 110, 158, 112, teinte=teinte)
        d.texte(x + 79, 136, nom, taille=14, gras=True)
        d.texte(x + 79, 157, quoi, taille=11, couleur="encre2")
        d.ajouter(f'<line x1="{x + 16}" y1="172" x2="{x + 142}" y2="172"'
                  ' stroke="var(--grille)" stroke-width="1.5"/>')
        d.texte(x + 79, 191, "critère de sortie", taille=10, couleur="attenue")
        d.texte(x + 79, 210, critere, taille=10.5, couleur="encre2")
        if i < 4:
            d.fleche(x + 160, 166, x + 170, 166, teinte="attenue")
    d.texte(450, 44, "Comprendre, décider, écrire et faire relire sont quatre gestes.",
            taille=14, gras=True)
    d.texte(450, 66, "Demandés dans le même message, chaque erreur passe dans le geste suivant "
                     "sans que personne ne la voie.", taille=12, couleur="encre2")
    d.boite(230, 262, 440, 48, teinte="critique", tirets=True)
    d.texte(450, 282, "Celle qu'on saute : clarifier", taille=12.5, gras=True, couleur="critique")
    d.texte(450, 300, "elle ne rend aucun livrable, seulement des questions",
            taille=11, couleur="encre2")
    d.texte(450, 342, "Chaque « non, je voulais dire… » est une clarification non faite, "
                      "payée à l'historique complet.", taille=12, gras=True, couleur="encre2")
    d.texte(450, 364, "Un plan faux se corrige en une phrase ; une implémentation fausse se corrige "
                      "en relisant trois fichiers.", taille=11.5, couleur="encre2")
    return d


def vc_insister_ou_repartir() -> Dessin:
    """Séance II.02 : les signes qui séparent la convergence de la dérive."""
    d = Dessin(860, 360, "Insister ou repartir : les signes, et non la fatigue")
    d.texte(430, 40, "Au troisième essai raté, on choisit presque toujours à la fatigue.",
            taille=14, gras=True)
    d.texte(430, 62, "Ces six signes se lisent sans relire la session entière.",
            taille=12, couleur="encre2")
    d.boite(40, 92, 370, 170, teinte="s3")
    d.texte(225, 118, "Insister : les essais convergent", taille=13, gras=True, couleur="s3")
    d.lignes_de_texte(225, 146, [
        "la réponse se rapproche à chaque relance",
        "chaque correction porte sur un point précis",
        "rien de ce qui a été établi n'est contredit",
    ], taille=11.5, interligne=20)
    d.texte(225, 236, "coût d'une relance : quelques jetons", taille=11, couleur="attenue")
    d.boite(450, 92, 370, 170, teinte="critique")
    d.texte(635, 118, "Repartir : les essais tournent", taille=13, gras=True, couleur="critique")
    d.lignes_de_texte(635, 146, [
        "la réponse change de forme sans se rapprocher",
        "une piste déjà écartée revient",
        "l'agent affirme le contraire de tout à l'heure",
    ], taille=11.5, interligne=20)
    d.texte(635, 236, "le signe le plus fiable est le troisième", taille=11, couleur="critique")
    d.boite(170, 286, 520, 54, teinte="s1", tirets=True)
    d.texte(430, 306, "Repartir ne veut pas dire tout perdre", taille=12.5, gras=True, couleur="s1")
    d.texte(430, 326, "faire résumer · relire et corriger le résumé · rouvrir avec lui pour seul contexte",
            taille=11, couleur="encre2")
    return d


def vc_relire_sans_avoir_ecrit() -> Dessin:
    """Séance II.02 : pourquoi la revue demande un regard qui n'a pas produit le code."""
    d = Dessin(860, 340, "Faire relire par qui n'a pas écrit")
    d.texte(430, 40, "Un agent a produit chaque ligne comme la plus vraisemblable.", taille=14, gras=True)
    d.texte(430, 62, "Lui demander de la critiquer revient à lui demander de contredire son propre calcul.",
            taille=12, couleur="encre2")
    d.boite(50, 96, 340, 130, teinte="attenue")
    d.texte(220, 122, "La même session", taille=13, gras=True)
    d.lignes_de_texte(220, 150, [
        "elle a le code sous les yeux",
        "elle connaît l'intention qui l'a produit",
        "elle rattrape une partie des erreurs",
    ], taille=11.5, interligne=20)
    d.texte(220, 212, "une partie : c'est le mot à retenir", taille=11, couleur="critique")
    d.boite(470, 96, 340, 130, teinte="s3")
    d.texte(640, 122, "Une session neuve", taille=13, gras=True, couleur="s3")
    d.lignes_de_texte(640, 150, [
        "reçoit le diff, sans savoir qui l'a écrit",
        "ne connaît ni l'intention ni les essais",
        "répond à « qu'est-ce que ça casse »",
    ], taille=11.5, interligne=20)
    d.texte(640, 212, "trois minutes, et le fichier inattendu sort", taille=11, couleur="s3")
    d.fleche(392, 161, 466, 161, teinte="s3")
    d.texte(430, 272, "On ne demande pas si c'est bon : cela appelle une approbation.",
            taille=12.5, gras=True)
    d.texte(430, 294, "On demande ce que ça casse : cela appelle une recherche.",
            taille=12, couleur="encre2")
    d.texte(430, 320, "Et ce que l'agent déclare sans risque est exactement ce qu'un humain doit relire.",
            taille=11.5, couleur="attenue")
    return d


def vc_trois_natures_information() -> Dessin:
    """Séance II.03 : trois natures, trois endroits, trois durées de vie."""
    d = Dessin(900, 360, "Trois natures d'information, et la durée dont on se trompe")
    colonnes = [
        ("Règle durable", "la pile, les conventions,", "les interdits, les commandes",
         "un fichier d'instructions", "la vie du dépôt", "s1"),
        ("Contexte de tâche", "le symptôme cherché,", "la décision qu'on vient de prendre",
         "le fil de la session", "l'heure qui vient", "s2"),
        ("Document de référence", "une spécification,", "un contrat, une documentation",
         "sur le disque, lu à la demande", "jusqu'à sa prochaine version", "s3"),
    ]
    for i, (nom, l1, l2, ou, duree, teinte) in enumerate(colonnes):
        x = 36 + i * 290
        d.boite(x, 96, 270, 168, teinte=teinte)
        d.texte(x + 135, 122, nom, taille=13.5, gras=True)
        d.texte(x + 135, 146, l1, taille=11, couleur="encre2")
        d.texte(x + 135, 163, l2, taille=11, couleur="encre2")
        d.ajouter(f'<line x1="{x + 24}" y1="182" x2="{x + 246}" y2="182"'
                  ' stroke="var(--grille)" stroke-width="1.5"/>')
        d.texte(x + 135, 202, "où elle se range", taille=10, couleur="attenue")
        d.texte(x + 135, 220, ou, taille=11, couleur="encre")
        d.texte(x + 135, 244, duree, taille=11.5, gras=True, couleur=teinte)
    d.texte(450, 42, "Une information mal rangée est une information dont on s'est trompé de durée.",
            taille=14, gras=True)
    d.texte(450, 64, "Les confondre est l'erreur la plus coûteuse : elle est muette dans les deux sens.",
            taille=12, couleur="encre2")
    d.boite(120, 290, 660, 54, teinte="critique", tirets=True)
    d.texte(450, 310, "Les deux erreurs qui reviennent", taille=12, gras=True, couleur="critique")
    d.texte(450, 330, "un contexte de tâche posé dans les règles y survivra six mois · "
                      "une règle durable répétée à la main se paie à chaque appel",
            taille=10.5, couleur="encre2")
    return d


def vc_trois_signes_de_derive() -> Dessin:
    """Séance II.03 : reconnaître une dérive avant qu'elle ne coûte une session."""
    d = Dessin(880, 330, "Trois signes de dérive, et le geste qui coupe")
    signes = [
        ("1 · Contradiction", "il affirme le contraire de", "tout à l'heure, sans", "information nouvelle"),
        ("2 · Régression", "il revient sur une piste", "écartée, ou réintroduit", "un code supprimé"),
        ("3 · Version périmée", "il modifie le fichier dans", "l'état où il l'a lu la", "première fois"),
    ]
    for i, (nom, a, b, c) in enumerate(signes):
        x = 40 + i * 270
        d.boite(x, 94, 250, 124, teinte="critique")
        d.texte(x + 125, 120, nom, taille=13, gras=True, couleur="critique")
        d.lignes_de_texte(x + 125, 146, [a, b, c], taille=11, interligne=19)
    d.texte(440, 40, "Tout est encore dans la fenêtre, et rien n'y est marqué comme périmé.",
            taille=14, gras=True)
    d.texte(440, 62, "Le troisième signe est le plus visible, et celui qui coûte le plus cher "
                     "quand on le manque.", taille=12, couleur="encre2")
    etapes = [("Faire résumer", "décisions prises, écartées,", "état réel, prochaine étape", "s1"),
              ("Relire et corriger", "la seule étape qui compte :", "une session qui dérive", "s3"),
              ("Rouvrir", "une session neuve, ce résumé", "pour seul contexte", "s1")]
    for i, (nom, a, b, teinte) in enumerate(etapes):
        x = 60 + i * 262
        d.boite(x, 244, 232, 68, teinte=teinte)
        d.texte(x + 116, 266, nom, taille=12, gras=True)
        d.texte(x + 116, 284, a, taille=10.5, couleur="encre2")
        d.texte(x + 116, 300, b, taille=10.5, couleur="encre2")
        if i < 2:
            d.fleche(x + 234, 278, x + 258, 278, teinte="attenue")
    d.texte(440, 234, "produit un résumé qui dérive", taille=10.5, couleur="critique")
    return d


def vc_resume_de_reprise() -> Dessin:
    """Séance II.03 : ce qu'un résumé de reprise doit porter pour que rien ne reparte de zéro."""
    d = Dessin(820, 360, "Ce qu'un résumé de reprise doit porter")
    champs = [
        ("Décisions prises", "et ce qui les a tranchées", "s3"),
        ("Décisions écartées", "avec leur raison, sinon la session neuve y retourne", "critique"),
        ("État réel des fichiers", "pas celui du début de session", "s1"),
        ("Prochaine étape", "une seule, et son critère de sortie", "s1"),
        ("Ce qu'il ne faut pas refaire", "les essais qui ont coûté du temps pour rien", "s2"),
    ]
    for i, (nom, quoi, teinte) in enumerate(champs):
        y = 100 + i * 46
        d.boite(60, y, 700, 38, teinte=teinte)
        d.texte(84, y + 24, nom, taille=12.5, gras=True, ancre="start")
        d.texte(330, y + 24, quoi, taille=11, ancre="start", couleur="encre2")
    d.texte(410, 42, "Un résumé de reprise est le texte minimal qui rouvre une session sans rien perdre.",
            taille=14, gras=True)
    d.texte(410, 64, "La deuxième ligne est celle que personne n'écrit, et c'est elle qui empêche "
                     "la piste morte.", taille=12, couleur="encre2")
    d.texte(410, 356, "L'épreuve : un camarade reprend la tâche avec ce seul texte. "
                      "Chaque question qu'il pose est un champ à ajouter.",
            taille=11.5, gras=True, couleur="encre2")
    return d


def vc_portees_des_instructions() -> Dessin:
    """Séance II.04 : quatre portées qui s'additionnent, et personne ne vous prévient."""
    d = Dessin(880, 390, "Les portées des fichiers d'instructions, et leur ordre de chargement")
    portees = [
        ("Politique gérée", "posée par l'organisation", "tous les postes", "attenue"),
        ("Préférences personnelles", "vos habitudes, tous projets", "vous, partout", "s1"),
        ("Instructions de projet", "versionnées, partagées", "l'équipe, par le dépôt", "s3"),
        ("Fichier local", "non versionné", "vous, sur ce projet", "s2"),
    ]
    for i, (nom, quoi, qui, teinte) in enumerate(portees):
        y = 104 + i * 58
        d.boite(70, y, 620, 48, teinte=teinte)
        d.texte(94, y + 22, nom, taille=12.5, gras=True, ancre="start")
        d.texte(94, y + 39, quoi, taille=10.5, ancre="start", couleur="encre2")
        d.texte(666, y + 30, qui, taille=11, ancre="end", couleur="encre2")
        d.texte(716, y + 30, f"{i + 1}", taille=12, gras=True, ancre="start", couleur="attenue")
    d.ajouter('<path d="M 744 112 L 744 320" fill="none" stroke="var(--attenue)" stroke-width="2"'
              ' marker-end="url(#pointe-attenue)"/>')
    d.texte(790, 200, "ordre de", taille=10.5, couleur="attenue")
    d.texte(790, 216, "chargement", taille=10.5, couleur="attenue")
    d.texte(440, 42, "Ces fichiers ne s'écrasent pas : ils s'additionnent dans le contexte.",
            taille=14, gras=True)
    d.texte(440, 64, "Des répertoires parents vers le répertoire de travail, donc le plus proche "
                     "parle en dernier.", taille=12, couleur="encre2")
    d.boite(120, 342, 640, 42, teinte="critique", tirets=True)
    d.texte(440, 368, "Deux instructions contradictoires ne produisent aucune erreur : "
                      "l'agent en choisit une, et vous ne saurez pas laquelle.",
            taille=11.5, gras=True, couleur="critique")
    return d


def vc_regles_par_chemin() -> Dessin:
    """Séance II.04 : une règle attachée à un chemin ne pèse que lorsqu'elle sert."""
    d = Dessin(860, 330, "Un fichier par sujet, et des règles attachées à des chemins")
    d.texte(430, 40, "Un gros projet n'a pas une convention mais dix, et chacune ne concerne "
                     "qu'une partie du projet.", taille=14, gras=True)
    d.texte(430, 62, "Toutes dans un seul fichier : on paie les dix à chaque session, et on noie "
                     "celle qui comptait.", taille=12, couleur="encre2")
    d.boite(60, 96, 330, 172, teinte="critique")
    d.texte(225, 122, "Un seul fichier, dix sujets", taille=13, gras=True, couleur="critique")
    d.lignes_de_texte(225, 150, [
        "chargé en entier à chaque session",
        "la règle utile pèse un dixième",
        "au-delà de deux cents lignes,",
        "les consignes sont moins bien suivies",
    ], taille=11, interligne=19)
    d.boite(470, 96, 330, 172, teinte="s3")
    d.texte(635, 122, "Un fichier par sujet", taille=13, gras=True, couleur="s3")
    d.lignes_de_texte(635, 150, [
        "un nom qui dit le sujet",
        "une règle attachée à des chemins",
        "chargée quand l'agent touche",
        "un fichier correspondant",
    ], taille=11, interligne=19)
    d.fleche(394, 182, 464, 182, teinte="s3")
    d.texte(430, 300, "Une règle sur la caisse ne pèse rien tant que personne ne touche "
                      "à la caisse.", taille=12.5, gras=True)
    d.texte(430, 322, "Les importations organisent un fichier long, elles ne réduisent pas "
                      "son coût en contexte.", taille=11.5, couleur="attenue")
    return d


def vc_orienter_interdire_garantir() -> Dessin:
    """Séance II.04 : trois niveaux qu'on confond, et ce que chacun tient réellement."""
    d = Dessin(900, 350, "Orienter, interdire, garantir")
    niveaux = [
        ("Orienter", "un fichier d'instructions", "lu et pondéré, d'autant moins",
         "que la fenêtre se remplit", "s3"),
        ("Interdire", "un refus de permission", "dans le périmètre où",
         "ce refus s'applique", "s2"),
        ("Garantir", "un mécanisme avant l'appel", "il refuse, quoi que",
         "l'agent décide", "s1"),
    ]
    for i, (nom, porte, a, b, teinte) in enumerate(niveaux):
        x = 36 + i * 290
        d.boite(x, 100, 270, 150, teinte=teinte)
        d.texte(x + 135, 128, nom, taille=15, gras=True)
        d.texte(x + 135, 152, porte, taille=11.5, couleur="encre")
        d.ajouter(f'<line x1="{x + 30}" y1="168" x2="{x + 240}" y2="168"'
                  ' stroke="var(--grille)" stroke-width="1.5"/>')
        d.texte(x + 135, 192, a, taille=11, couleur="encre2")
        d.texte(x + 135, 210, b, taille=11, couleur="encre2")
        d.texte(x + 135, 236, ("partie II, séance 04" if i == 0 else
                               "partie II, séance 05" if i == 1 else "partie V"),
                taille=10.5, couleur="attenue")
        if i < 2:
            d.fleche(x + 272, 175, x + 288, 175, teinte="attenue")
    d.texte(450, 42, "Un fichier d'instructions est du contexte, pas de la configuration appliquée.",
            taille=14, gras=True)
    d.texte(450, 64, "Pour empêcher une action quoi que l'agent décide, il faut un mécanisme qui "
                     "s'exécute avant l'outil.", taille=12, couleur="encre2")
    d.boite(150, 276, 600, 50, teinte="critique", tirets=True)
    d.texte(450, 296, "La faute qui coûte le plus cher", taille=12, gras=True, couleur="critique")
    d.texte(450, 316, "ranger une règle dans « garantir » alors qu'une phrase dans un fichier "
                      "la porte seule", taille=11, couleur="encre2")
    d.texte(450, 346, "Elle ne casse rien tout de suite : elle donne le sentiment d'être protégé.",
            taille=11.5, gras=True, couleur="encre2")
    return d


def vc_ecrire_ses_instructions() -> Dessin:
    """Séance II.04 : ce qui mérite d'être écrit, et ce qui n'a rien à faire là."""
    d = Dessin(880, 360, "Ce qu'on écrit dans un fichier d'instructions, et ce qu'on en retire")
    dedans = [
        "Ce que fait l'application, et pour qui",
        "Les règles que rien dans le projet ne révèle",
        "Les interdits, en sachant qu'ils orientent sans garantir",
        "Les décisions déjà prises, et les idées écartées",
    ]
    dehors = [
        "Le contexte de tâche, qui périme en une heure",
        "Ce que l'agent lit déjà dans le projet",
        "Les règles de politesse, qui ne décrivent aucun geste",
        "Tout ce dont un tiers ne saurait dire si c'est respecté",
    ]
    d.boite(40, 96, 390, 176, teinte="s3")
    d.texte(235, 122, "Ce qui mérite d'y être", taille=13, gras=True, couleur="s3")
    d.lignes_de_texte(235, 152, dedans, taille=10.5, interligne=26)
    d.boite(460, 96, 390, 176, teinte="critique")
    d.texte(655, 122, "Ce qui n'a rien à y faire", taille=13, gras=True, couleur="critique")
    d.lignes_de_texte(655, 152, dehors, taille=10.5, interligne=26)
    d.texte(440, 42, "Une instruction utile est concrète et vérifiable par un tiers.", taille=14, gras=True)
    d.texte(440, 64, "« Fais des écrans propres » ne change rien ; « les montants sont en francs "
                     "CFA » change tout.", taille=12, couleur="encre2")
    d.texte(440, 302, "La mesure : dix tâches, chacune éprouvant une règle, les attendus écrits "
                      "avant la première.", taille=12.5, gras=True)
    d.texte(440, 324, "Si les dix règles passent, les tâches d'épreuve étaient trop faciles.",
            taille=11.5, couleur="encre2")
    d.texte(440, 350, "Un fichier d'instructions se relit comme un règlement, parce que c'en est un.",
            taille=11.5, gras=True, couleur="attenue")
    return d


def vc_ordre_des_regles() -> Dessin:
    """Séance II.05 : refus, puis demande, puis autorisation, et la première qui matche décide.

    Fait daté : documentation Claude Code, page des permissions, consultée le 8 décembre 2026.
    Les règles de tous les niveaux de réglages sont combinées, puis évaluées dans cet ordre ;
    la précision d'une règle ne change pas l'ordre.
    """
    d = Dessin(900, 390, "L'ordre d'évaluation des règles de permission")
    etapes = [("Refus", "l'outil ne part pas", "critique"),
              ("Demande", "la session s'arrête et attend", "attention"),
              ("Autorisation", "l'outil part sans demander", "s3")]
    for i, (nom, quoi, teinte) in enumerate(etapes):
        x = 90 + i * 250
        d.boite(x, 118, 210, 76, teinte=teinte)
        d.texte(x + 105, 146, nom, taille=15, gras=True)
        d.texte(x + 105, 170, quoi, taille=11, couleur="encre2")
        d.texte(x + 105, 108, f"{i + 1}", taille=11, gras=True, couleur="attenue")
        if i < 2:
            d.fleche(x + 212, 156, x + 246, 156, teinte="attenue")
    d.texte(450, 42, "Les règles de tous les niveaux de réglages sont réunies, puis évaluées "
                     "dans cet ordre.", taille=14, gras=True)
    d.texte(450, 64, "La première qui correspond décide, et la précision d'une règle ne change "
                     "pas l'ordre.", taille=12, couleur="encre2")
    d.texte(450, 220, "Deux conséquences qu'on découvre en se cognant dedans",
            taille=12.5, gras=True)
    d.boite(70, 240, 370, 78, teinte="critique", tirets=True)
    d.texte(255, 262, "Une autorisation ne découpe pas", taille=12, gras=True, couleur="critique")
    d.texte(255, 282, "d'exception dans un refus", taille=12, gras=True, couleur="critique")
    d.texte(255, 306, "un refus large bloque tout ce qu'il couvre", taille=10.5, couleur="encre2")
    d.boite(470, 240, 370, 78, teinte="attention", tirets=True)
    d.texte(655, 262, "Une demande l'emporte sur une", taille=12, gras=True)
    d.texte(655, 282, "autorisation plus précise", taille=12, gras=True)
    d.texte(655, 306, "d'où le « j'ai pourtant cliqué sur ne plus demander »",
            taille=10.5, couleur="encre2")
    d.texte(450, 350, "Ce n'est donc pas la précédence des fichiers qui tranche, mais l'ordre "
                      "des trois décisions.", taille=12, gras=True, couleur="encre2")
    d.texte(450, 376, "Refus et demandes s'appliquent tout de suite ; les autorisations attendent "
                      "que le dossier soit de confiance.", taille=11, couleur="attenue")
    return d


def vc_ecrire_les_permissions() -> Dessin:
    """Séance II.05 : du gros grain vers le fin, et la règle du troisième oui."""
    d = Dessin(860, 350, "Écrire une configuration de permissions")
    etapes = [
        ("1 · Refuser large", "ce dont l'erreur ne se répare pas :", "commandes destructrices,",
         "chemins hors projet, secrets", "critique"),
        ("2 · Autoriser étroit", "seulement un geste vu trois fois,", "dont l'erreur se voit",
         "et se répare", "s3"),
        ("3 · Ne rien écrire", "tout le reste reste en demande,", "et c'est le réglage",
         "par défaut", "s1"),
    ]
    for i, (nom, a, b, c, teinte) in enumerate(etapes):
        x = 36 + i * 268
        d.boite(x, 100, 248, 142, teinte=teinte)
        d.texte(x + 124, 126, nom, taille=13, gras=True)
        d.lignes_de_texte(x + 124, 152, [a, b, c], taille=10.5, interligne=19)
        d.texte(x + 124, 230, ("large, pas élégant" if i == 0 else
                               "la règle du troisième oui" if i == 1 else
                               "moins de dix demandes par heure"),
                taille=10.5, couleur=teinte)
    d.texte(430, 42, "Le but n'est pas de couvrir tous les cas : c'est de réduire les demandes "
                     "à celles qui seront lues.", taille=14, gras=True)
    d.texte(430, 64, "Trois demandes par heure se lisent. Trente ne se lisent pas, et la "
                     "trente et unième comptait.", taille=12, couleur="encre2")
    d.boite(110, 266, 640, 48, teinte="attention", tirets=True)
    d.texte(430, 286, "Le danger n'est pas le refus manquant, c'est l'autorisation large",
            taille=12, gras=True)
    d.texte(430, 304, "elle supprime une lecture, et elle vaut aussi pour une reprise hors "
                      "du bac à sable", taille=10.5, couleur="encre2")
    d.texte(430, 342, "Un motif qui couvre un interpréteur ou un fichier du projet laisse l'agent "
                      "l'écrire, puis le faire exécuter.", taille=11.5, couleur="attenue")
    return d


def vc_frontiere_du_bac_a_sable() -> Dessin:
    """Séance II.05 : ce que le bac à sable couvre, et tout ce qui tourne en dehors.

    Fait daté : documentation Claude Code, page du bac à sable, consultée le 8 décembre 2026.
    Le bac à sable couvre les commandes de terminal ; les outils de fichiers, la récupération de
    pages, les serveurs d'outils, les hooks et la ligne d'état tournent dehors, avec votre accès.
    """
    d = Dessin(880, 390, "La frontière du bac à sable")
    d.boite(50, 100, 350, 180, teinte="s3")
    d.texte(225, 126, "Dedans", taille=15, gras=True, couleur="s3")
    d.texte(225, 148, "les commandes de terminal", taille=12, couleur="encre")
    d.lignes_de_texte(225, 176, [
        "écritures limitées à certains chemins",
        "réseau filtré",
        "approuvées sans demande, puisqu'elles",
        "ne peuvent pas sortir du périmètre",
    ], taille=10.5, interligne=19)
    d.boite(480, 100, 350, 180, teinte="critique")
    d.texte(655, 126, "Dehors, avec votre accès", taille=15, gras=True, couleur="critique")
    d.lignes_de_texte(655, 152, [
        "les outils de fichiers de l'agent",
        "la récupération de pages web",
        "les serveurs d'outils externes",
        "les hooks et la ligne d'état",
        "une commande reprise hors périmètre",
    ], taille=10.5, interligne=22)
    d.ajouter('<line x1="440" y1="92" x2="440" y2="292" stroke="var(--trait)" stroke-width="2"'
              ' stroke-dasharray="6 5"/>')
    d.texte(440, 42, "Le bac à sable couvre le terminal, pas l'agent.", taille=14, gras=True)
    d.texte(440, 64, "Un refus de lecture posé ici n'empêche pas l'outil de lecture de lire, et une "
                     "liste de domaines ne limite pas la récupération de pages.",
            taille=11.5, couleur="encre2")
    d.boite(60, 304, 760, 54, teinte="attention", tirets=True)
    d.texte(440, 326, "Quand la plateforme ne le supporte pas, le comportement par défaut",
            taille=11, gras=True)
    d.texte(440, 346, "est d'exécuter sans bac à sable : un réglage existe pour refuser de démarrer.",
            taille=11, gras=True)
    d.texte(440, 378, "Le test ne vaut que si l'agent exécute la commande : ce que vous tapez "
                      "vous-même tourne généralement dehors.", taille=11.5, couleur="attenue")
    return d


def vc_limites_des_quatre_filets() -> Dessin:
    """Séance II.06 : quatre filets, quatre trous, et le seul qui porte sur l'état du dépôt.

    Fait daté : documentation Claude Code, pages du bac à sable et des points de reprise,
    consultées le 8 décembre 2026. Chacune renvoie au contrôle de version pour ses limites.
    """
    d = Dessin(900, 400, "Les quatre filets, et ce que chacun laisse passer")
    filets = [
        ("Permissions", "avant l'outil, sur ce que vous", "avez pensé à nommer",
         "ce que vous n'avez pas nommé passe", "s1"),
        ("Bac à sable", "sur les commandes de terminal,", "et elles seules",
         "outils de fichiers, hooks, serveurs", "s2"),
        ("Points de reprise", "sur ce que l'agent a écrit", "pendant cette session",
         "terminal seul, liens, sous-agents", "attention"),
        ("Contrôle de version", "sur l'état du dépôt, quel que", "soit ce qui l'a modifié",
         "rien, si vous validez assez souvent", "s3"),
    ]
    for i, (nom, a, b, trou, teinte) in enumerate(filets):
        y = 102 + i * 70
        d.boite(50, y, 800, 60, teinte=teinte)
        d.texte(76, y + 25, nom, taille=13, gras=True, ancre="start")
        d.texte(76, y + 45, f"{a} {b}", taille=10.5, ancre="start", couleur="encre2")
        d.texte(824, y + 24, "ce qui passe", taille=9.5, ancre="end", couleur="attenue")
        d.texte(824, y + 42, trou, taille=10.5, ancre="end",
                couleur="critique" if i < 3 else "s3")
    d.texte(450, 42, "Les quatre couches s'empilent au lieu de se remplacer.", taille=14, gras=True)
    d.texte(450, 64, "En supprimer une ne fait pas disparaître son travail : elle le reporte "
                     "sur la plus lente.", taille=12, couleur="encre2")
    d.texte(450, 400, "La propriété qui manque aux trois premiers : le contrôle de version ne se "
                      "soucie ni du mécanisme, ni de la session.",
            taille=11.5, gras=True, couleur="encre2")
    return d


def vc_relire_un_diff() -> Dessin:
    """Séance II.06 : par quoi commence une relecture, et la vitesse qui dicte la taille."""
    d = Dessin(860, 370, "Relire un diff produit par un agent")
    d.texte(430, 42, "Un diff d'agent est cohérent, formaté, commenté : il a toutes les apparences "
                     "du code relu.", taille=14, gras=True)
    d.texte(430, 64, "La méthode qui tient commence donc par l'inverse de l'instinct.",
            taille=12, couleur="encre2")
    etapes = [("1 · La liste des fichiers", "cherchez celui que vous", "n'attendiez pas", "s1"),
              ("2 · Les suppressions", "elles se lisent moins bien", "et coûtent plus cher", "s2"),
              ("3 · Les tests", "un test modifié pour passer", "n'est plus un test", "critique")]
    for i, (nom, a, b, teinte) in enumerate(etapes):
        x = 40 + i * 268
        d.boite(x, 98, 248, 104, teinte=teinte)
        d.texte(x + 124, 124, nom, taille=12.5, gras=True)
        d.texte(x + 124, 150, a, taille=11, couleur="encre2")
        d.texte(x + 124, 168, b, taille=11, couleur="encre2")
        if i < 2:
            d.fleche(x + 250, 150, x + 264, 150, teinte="attenue")
    d.texte(430, 192, "puis : qu'est-ce qui a été touché sans rapport avec la tâche ?",
            taille=10.5, couleur="attenue")
    d.boite(90, 226, 680, 86, teinte="s3", tirets=True)
    d.texte(430, 250, "Votre vitesse de relecture est un chiffre, et il dicte la taille des tâches",
            taille=12.5, gras=True, couleur="s3")
    d.texte(430, 272, "lignes acceptées sur une semaine, divisées par le temps passé à les lire",
            taille=11, couleur="encre2")
    d.texte(430, 298, "trois cents lignes par heure et une session qui en produit mille deux cents : "
                      "la tâche est quatre fois trop grosse", taille=10.5, couleur="encre2")
    d.texte(430, 344, "Ce n'est pas un problème de discipline, c'est un problème de découpage.",
            taille=12, gras=True)
    d.texte(430, 366, "Posez la limite avant de lancer : au-delà, on valide ce qui est relu et "
                      "on ouvre une nouvelle tâche.", taille=11, couleur="attenue")
    return d


def vc_premiere_session() -> Dessin:
    return _demande_et_verification(
        "Ouvrir sa première session, sans terminal",
        "L'application de bureau suffit. Relevé dans la documentation le 25 décembre 2026.",
        ["1. Télécharger depuis le site officiel",
         "2. Se connecter à son compte",
         "3. Ouvrir l'onglet Code",
         "4. Travailler en local, et désigner",
         "le dossier du projet",
         "5. Passer en mode Plan, puis écrire :",
         "« Décris-moi ce projet en dix lignes,",
         "pour quelqu'un qui n'est pas",
         "développeur. Ne modifie rien. »"],
        ["1. L'adresse est bien celle de Claude",
         "2. Votre abonnement est reconnu",
         "3. La zone de saisie s'affiche",
         "4. Le nom du dossier est le bon,",
         "et ce n'est pas tout votre disque",
         "5. Le mode affiché est Plan",
         "",
         "La description ressemble à votre projet,",
         "et aucun fichier n'a changé."],
        gauche="Ce que vous faites, dans l'ordre")


def vc_instructions_en_francais() -> Dessin:
    return _demande_et_verification(
        "Un fichier d'instructions en français courant",
        "Pour le logiciel de caisse des pharmacies. Rien qui se devine, rien de secret.",
        ["« Ce projet est une caisse pour",
         "pharmacies de quartier.",
         "",
         "Montants en francs CFA, sans décimales.",
         "Tous les textes à l'écran en français.",
         "",
         "Une journée clôturée ne se rouvre jamais :",
         "la correction s'enregistre le lendemain.",
         "Ne supprime aucune vente enregistrée.",
         "",
         "Décidé : pas de vente à crédit.",
         "Ne le propose plus. »"],
        ["Une vente s'affiche en francs CFA,",
         "sans virgule",
         "Aucun mot anglais sur les boutons",
         "",
         "Demandez de rouvrir hier :",
         "l'agent rappelle la règle",
         "",
         "Demandez une idée d'amélioration :",
         "la vente à crédit n'y est pas",
         "",
         "Une règle ignorée se reformule,",
         "une seule à la fois."])


def vc_demander_ses_permissions() -> Dessin:
    return _demande_et_verification(
        "Dicter ses permissions, puis les éprouver",
        "Refuser large, autoriser étroit, laisser le reste en demande.",
        ["« Inscris nos permissions de projet.",
         "",
         "Refuse toujours : lire un fichier de",
         "mots de passe, où qu'il soit rangé ;",
         "supprimer en masse ; effacer",
         "l'historique partagé ; modifier",
         "ces réglages eux-mêmes.",
         "",
         "Autorise : consulter la liste",
         "des changements.",
         "",
         "Demande-moi pour tout le reste, y compris",
         "lancer les tests et l'application. »"],
        ["1. Faites lire un faux fichier de mots",
         "de passe : l'agent est arrêté",
         "2. Même essai, fichier rangé dans",
         "un sous-dossier : arrêté aussi",
         "3. Faites lancer les tests :",
         "une demande s'affiche",
         "4. Consultez les changements :",
         "aucune demande",
         "",
         "Une épreuve ratée : la règle est",
         "à reprendre, pas à répéter."])


def vc_demander_une_tache() -> Dessin:
    return _demande_et_verification(
        "Conduire une tâche, du départ à l'enregistrement",
        "Git travaille en coulisses. Vous dites quoi enregistrer, et vous regardez avant de dire oui.",
        ["Au départ :",
         "« Ouvre une branche pour ajouter",
         "le filtre des ventes par paiement. »",
         "",
         "Après chaque pas :",
         "« Donne-moi la liste des fichiers",
         "touchés, ce que tu as supprimé, et ce",
         "qui n'a pas de rapport avec ma demande. »",
         "",
         "Une fois vérifié :",
         "« Enregistre ce pas : le caissier peut",
         "filtrer ses ventes par paiement. »"],
        ["Le nom de la branche dit la tâche",
         "",
         "La liste des changements est ouverte :",
         "aucun fichier inattendu",
         "Aucun test modifié pour passer",
         "",
         "Dans l'application, le filtre marche :",
         "espèces, puis mobile money",
         "",
         "L'historique montre un point de plus,",
         "avec votre phrase"])


def vc_demander_une_restauration() -> Dessin:
    return _demande_et_verification(
        "Revenir en arrière sans perdre par surprise",
        "Une restauration efface, elle aussi. On fait annoncer, on accepte, on vérifie.",
        ["« Je veux revenir au dernier point",
         "enregistré.",
         "Dis-moi d'abord ce que je vais perdre",
         "et ce que je vais garder,",
         "puis attends mon accord. »",
         "",
         "Pour un état disparu :",
         "« Retrouve le filtre enregistré",
         "il y a vingt minutes, puis jeté.",
         "Montre-le-moi dans une branche",
         "à part, sans toucher au reste. »"],
        ["1. L'annonce arrive avant le geste",
         "2. Rien d'inattendu parmi les pertes",
         "3. Après l'accord, l'écran",
         "est bien celui d'avant",
         "4. L'état retrouvé est à part,",
         "la version principale n'a pas bougé",
         "",
         "Ce qui n'a jamais été enregistré",
         "ne se retrouve pas ainsi."])


FIGURES_VIBECODING = {
    "vc-cinq-phases.svg": vc_cinq_phases,
    "vc-insister-ou-repartir.svg": vc_insister_ou_repartir,
    "vc-relire-sans-avoir-ecrit.svg": vc_relire_sans_avoir_ecrit,
    "vc-trois-natures-information.svg": vc_trois_natures_information,
    "vc-trois-signes-de-derive.svg": vc_trois_signes_de_derive,
    "vc-resume-de-reprise.svg": vc_resume_de_reprise,
    "vc-portees-des-instructions.svg": vc_portees_des_instructions,
    "vc-regles-par-chemin.svg": vc_regles_par_chemin,
    "vc-orienter-interdire-garantir.svg": vc_orienter_interdire_garantir,
    "vc-ecrire-ses-instructions.svg": vc_ecrire_ses_instructions,
    "vc-ordre-des-regles.svg": vc_ordre_des_regles,
    "vc-ecrire-les-permissions.svg": vc_ecrire_les_permissions,
    "vc-frontiere-du-bac-a-sable.svg": vc_frontiere_du_bac_a_sable,
    "vc-limites-des-quatre-filets.svg": vc_limites_des_quatre_filets,
    "vc-relire-un-diff.svg": vc_relire_un_diff,
    "vc-premiere-session.svg": vc_premiere_session,
    "vc-instructions-en-francais.svg": vc_instructions_en_francais,
    "vc-demander-ses-permissions.svg": vc_demander_ses_permissions,
    "vc-demander-une-tache.svg": vc_demander_une_tache,
    "vc-demander-une-restauration.svg": vc_demander_une_restauration,
}
