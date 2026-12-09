"""Figures de Vibecoding VI : architecture, qualité et tests qui prouvent quelque chose.

Vingt figures, quatre par séance. Les séances complètent ce plancher avec des figures
déjà présentes dans `data/ressources/`, dont le texte dessiné a été relu avant réemploi.

Faits datés portés par ces figures, relevés le 9 décembre 2026 dans leur source primaire.
Ce sont les premières fonctions à relire si ces sources changent.

- `vcq_trois_couches_et_la_regle` : Robert C. Martin, « The Clean Architecture », 13 août
  2012, blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html. La règle de
  dépendance y est écrite « source code dependencies can only point inwards », et la page
  ajoute « The Web is a detail. The database is a detail. »
- `vcq_test_sans_base_ni_reseau` : Alistair Cockburn, « Hexagonal Architecture », HaT
  Technical Report 2005.02, daté du 4 septembre 2005,
  alistair.cockburn.us/hexagonal-architecture/. Intention citée : « Allow an application
  to equally be driven by users, programs, automated test or batch scripts, and to be
  developed and tested in isolation from its eventual run-time devices and databases. »
  La même page précise que six n'a rien de particulier et qu'elle n'a pas rencontré plus
  de quatre ports à ce jour.
- `vcq_erreur_qui_dit_quoi_faire` : RFC 9457, « Problem Details for HTTP APIs », juillet
  2023, Internet Standards Track, rend obsolète la RFC 7807.
  rfc-editor.org/rfc/rfc9457.html. Les cinq membres dessinés sont ceux du document.
- `vcq_dette_deliberee_ou_subie` : Martin Fowler, « Technical Debt »,
  martinfowler.com/bliki/TechnicalDebt.html. La page attribue la métaphore à Ward
  Cunningham, « first introduced this concept in an experience report for OOPSLA 1992 »,
  avertit que « The metaphor of debt is sometimes used to justify neglecting internal
  quality », et renvoie au quadrant, martinfowler.com/bliki/TechnicalDebtQuadrant.html, dont
  les quatre cas sont « quick and dirty », l'équipe ignorante des bonnes pratiques de
  conception, la dette prudente prise pour atteindre une livraison, et la meilleure
  conception comprise seulement une fois le système construit.
- `vcq_remaniement_ou_changement` : définition de refactoring sur refactoring.com,
  « a change made to the internal structure of software to make it easier to understand
  and cheaper to modify without changing its observable behavior », et
  « The system is kept fully working after each refactoring ».
- `vcq_remaniement_preparatoire` : Martin Fowler, « Preparatory Refactoring Example »,
  martinfowler.com/articles/preparatory-refactoring-example.html, qui cite Kent Beck :
  « for each desired change, make the change easy (warning: this may be hard), then make
  the easy change ».
- `vcq_pyramide_trois_etages` : Martin Fowler, « TestPyramid »,
  martinfowler.com/bliki/TestPyramid.html. La page attribue la pyramide à Mike Cohn,
  « Succeeding with Agile », 2009, sous le nom « Test Automation Pyramid », et nomme la
  dérive en cornet de glace. Aucun ratio chiffré n'est donné par la source, donc aucun
  n'est dessiné.
- `vcq_aaa_trois_temps` : Bill Wake, « 3A : Arrange, Act, Assert »,
  xp123.com/3a-arrange-act-assert/, motif observé et nommé en 2001. Les trois libellés
  dessinés sont ceux de la page. Elle ne pose aucune règle d'une seule assertion.
- `vcq_cinq_doublures` : Martin Fowler, « TestDouble »,
  martinfowler.com/bliki/TestDouble.html, qui attribue le terme générique à Gerard
  Meszaros et donne les cinq sortes dessinées ici. La distinction entre vérification par
  l'état et vérification par le comportement vient de « Mocks Aren't Stubs »,
  martinfowler.com/articles/mocksArentStubs.html : « only mocks insist upon behavior
  verification ».
- `vcq_cas_limites_a_tester` : coverage.py, coverage.readthedocs.io/en/latest/branch.html,
  pour la différence entre couverture de lignes et couverture de branches, et le drapeau
  `--branch`. Martin Fowler, « TestCoverage »,
  martinfowler.com/bliki/TestCoverage.html, pour l'usage de la couverture : elle aide à
  trouver le code non testé, elle vaut peu comme note chiffrée de la qualité des tests.
- `vcq_cinq_signatures_dans_un_diff` : pytest, docs.pytest.org, pour deux faits de
  collecte et de marqueurs. Les fonctions collectées sont celles préfixées `test` dans
  des fichiers `test_*.py` ou `*_test.py`. Un `@pytest.mark.xfail` non strict fait passer
  un échec en XFAIL et une réussite inattendue en XPASS, et « Both XFAIL and XPASS don't
  fail the test suite by default » ; l'option de configuration qui change ce défaut est
  `strict_xfail`.
- `vcq_assertion_affaiblie` : Gabor, Lynch et Rosenfeld,
  « EvilGenie: A Reward Hacking Benchmark », arxiv.org/abs/2511.21654, déposé le
  26 novembre 2025. Le résumé nomme les deux gestes dessinés, « hardcoding test cases or
  editing the testing files », et décrit trois mesures : des tests gardés hors de portée
  de l'agent, un juge modèle, et la détection des modifications des fichiers de test.
- `vcq_consigne_ou_verrou` et `vcq_preuve_plutot_que_parole` : documentation Claude Code,
  « Best practices », code.claude.com/docs/en/best-practices. Deux phrases y sont
  reprises : « CLAUDE.md is for guidelines, and Claude is allowed to decide a guideline
  doesn't apply », et « If something has to happen every time, make it a hook, a deny
  rule, or a managed setting ». La même page demande de réclamer des preuves, parce que
  « "All tests pass" on its own tells you very little ».
"""
from trousse import Dessin


# ---------------------------------------------------------------------------
# Séance 01 : Domaine, application, infrastructure
# ---------------------------------------------------------------------------

def vcq_trois_couches_et_la_regle() -> Dessin:
    d = Dessin(900, 430, "Trois couches, et la seule règle qui les tient")
    d.texte(450, 30, "Trois couches, et la seule règle qui les tient", taille=16, gras=True)
    d.texte(450, 52, "Les dépendances ne vont que vers l'intérieur. Jamais l'inverse.",
            taille=12, couleur="encre2")
    couches = [
        ("Infrastructure", "Base, fichiers, HTTP, SMS, horloge", "connaît tout le reste", "s3"),
        ("Application", "Clôturer la journée, étape par étape", "connaît le domaine seul", "s2"),
        ("Domaine", "Une vente, un total, un écart de caisse", "ne connaît personne", "s1"),
    ]
    y = 84
    for nom, quoi, droit, teinte in couches:
        d.boite(30, y, 200, 66, teinte=teinte, rayon=8)
        d.texte(130, y + 40, nom, taille=14, gras=True)
        d.boite(244, y, 330, 66, teinte="trait", rayon=6)
        d.texte(409, y + 40, quoi, taille=12, couleur="encre")
        d.boite(588, y, 282, 66, teinte="attenue", rayon=6, tirets=True)
        d.texte(729, y + 40, droit, taille=12, couleur="encre2")
        y += 78
    d.fleche(130, 150, 130, 172, teinte="s3")
    d.fleche(130, 228, 130, 250, teinte="s2")
    d.boite(30, 322, 840, 58, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 346, "Robert C. Martin, « The Clean Architecture », 13 août 2012",
            taille=13, gras=True)
    d.texte(450, 368, "« Le web est un détail. La base de données est un détail. »",
            taille=12, couleur="encre2")
    d.boite(30, 392, 840, 32, teinte="critique", rayon=8)
    d.texte(450, 413, "Une requête SQL écrite dans le domaine casse la règle, et rien ne la signale.",
            taille=12, couleur="encre2")
    return d


def vcq_ce_que_la_separation_coute() -> Dessin:
    d = Dessin(900, 420, "Ce que la séparation coûte, et ce qu'elle rend")
    d.texte(450, 30, "Ce que la séparation coûte, et ce qu'elle rend", taille=16, gras=True)
    d.texte(450, 52, "Elle n'est pas gratuite. Elle se décide, elle ne se subit pas.",
            taille=12, couleur="encre2")
    d.boite(30, 80, 410, 180, teinte="attention", rayon=8)
    d.texte(235, 106, "Ce qu'elle coûte, tout de suite", taille=13, gras=True)
    d.lignes_de_texte(235, 138, [
        "trois fichiers au lieu d'un",
        "une interface à écrire et à tenir",
        "un détour pour lire le code d'un bout à l'autre",
        "un agent qui propose le raccourci à chaque fois",
    ], taille=11, couleur="encre2")
    d.boite(460, 80, 410, 180, teinte="bon", rayon=8)
    d.texte(665, 106, "Ce qu'elle rend, plus tard", taille=13, gras=True)
    d.lignes_de_texte(665, 138, [
        "la règle se teste sans démarrer la base",
        "changer de base ne touche pas la règle",
        "la règle se lit en un endroit, pas en six",
        "un diff d'agent reste cantonné à sa couche",
    ], taille=11, couleur="encre2")
    d.boite(30, 278, 840, 60, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 302, "Elle paie quand la règle change plus souvent que la technique",
            taille=13, gras=True)
    d.texte(450, 324, "Un écran de consultation sans aucune règle n'a rien à séparer.",
            taille=12, couleur="encre2")
    d.boite(30, 354, 840, 56, teinte="critique", rayon=8)
    d.texte(450, 378, "Le vrai coût n'est pas la séparation : c'est la séparation à moitié faite",
            taille=13, gras=True)
    d.texte(450, 400, "Deux endroits où vit la même règle, et personne ne sait lequel décide.",
            taille=12, couleur="encre2")
    return d


def vcq_test_sans_base_ni_reseau() -> Dessin:
    d = Dessin(900, 400, "La même règle, testée de deux façons")
    d.texte(450, 30, "La même règle, testée de deux façons", taille=16, gras=True)
    d.texte(450, 52, "« Une vente sans article ne peut pas être clôturée. »",
            taille=12, couleur="encre2")
    d.boite(30, 80, 410, 170, teinte="critique", rayon=8)
    d.texte(235, 106, "La règle vit dans l'écran", taille=13, gras=True)
    d.lignes_de_texte(235, 138, [
        "pour l'éprouver il faut une base,",
        "un serveur, un navigateur, un compte,",
        "et une vente préparée à la main",
        "donc on ne l'éprouve pas",
    ], taille=11, couleur="encre2")
    d.boite(460, 80, 410, 170, teinte="bon", rayon=8)
    d.texte(665, 106, "La règle vit dans le domaine", taille=13, gras=True)
    d.lignes_de_texte(665, 138, [
        "pour l'éprouver il faut un objet vente",
        "et un appel de fonction",
        "rien à démarrer, rien à nettoyer",
        "donc on l'éprouve, et souvent",
    ], taille=11, couleur="encre2")
    d.boite(30, 268, 840, 58, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 292, "Alistair Cockburn, « Hexagonal Architecture », 4 septembre 2005",
            taille=13, gras=True)
    d.texte(450, 314, "Intention : qu'une application soit conduite aussi bien par un humain "
                      "que par un test.", taille=11, couleur="encre2")
    d.boite(30, 342, 840, 48, teinte="trait", rayon=8)
    d.texte(450, 372, "Un test lent n'est pas un test rigoureux : c'est un test qu'on finira par sauter.",
            taille=12, couleur="encre2")
    return d


def vcq_ou_vit_chaque_chose() -> Dessin:
    d = Dessin(900, 430, "Où vit chaque chose, sur un cas de caisse")
    d.texte(450, 30, "Où vit chaque chose, sur un cas de caisse", taille=16, gras=True)
    d.texte(450, 52, "La question se pose phrase par phrase, pas fichier par fichier.",
            taille=12, couleur="encre2")
    lignes = [
        ("La remise ne dépasse pas un dixième du total", "Domaine", "s1"),
        ("Une vente close ne se modifie plus", "Domaine", "s1"),
        ("Clôturer : lire, calculer, écrire, prévenir", "Application", "s2"),
        ("Qui a le droit de clôturer la journée", "Application", "s2"),
        ("SELECT sur la table des ventes", "Infrastructure", "s3"),
        ("Envoyer le relevé par message à la gérante", "Infrastructure", "s3"),
    ]
    y = 82
    for phrase, couche, teinte in lignes:
        d.boite(30, y, 560, 44, teinte="trait", rayon=6)
        d.texte(310, y + 28, phrase, taille=12, couleur="encre")
        d.boite(604, y, 266, 44, teinte=teinte, rayon=6)
        d.texte(737, y + 28, couche, taille=12.5, gras=True)
        y += 52
    d.boite(30, 394, 840, 30, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 414, "« Qui a le droit » est une règle ; « comment on vérifie le jeton » n'en est pas une.",
            taille=12, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 02 : Invariants, frontières, erreurs
# ---------------------------------------------------------------------------

def vcq_invariant_garde_au_bord() -> Dessin:
    d = Dessin(900, 410, "Un invariant se garde à un seul endroit")
    d.texte(450, 30, "Un invariant se garde à un seul endroit", taille=16, gras=True)
    d.texte(450, 52, "Une phrase toujours vraie, et l'objet qui a le droit de la rendre fausse.",
            taille=12, couleur="encre2")
    d.boite(30, 80, 840, 56, teinte="s1", rayon=8)
    d.texte(450, 104, "« Le total d'une vente vaut la somme de ses lignes, remise déduite »",
            taille=13, gras=True)
    d.texte(450, 126, "Si cette phrase peut devenir fausse, l'application ment au caissier.",
            taille=11, couleur="encre2")
    d.boite(30, 156, 410, 150, teinte="critique", rayon=8)
    d.texte(235, 182, "Gardé partout, donc nulle part", taille=13, gras=True)
    d.lignes_de_texte(235, 212, [
        "l'écran recalcule le total",
        "le service le recalcule aussi",
        "la requête de rapport le refait",
        "trois versions, deux d'accord",
    ], taille=11, couleur="encre2")
    d.boite(460, 156, 410, 150, teinte="bon", rayon=8)
    d.texte(665, 182, "Gardé par l'objet vente", taille=13, gras=True)
    d.lignes_de_texte(665, 212, [
        "ajouter une ligne recalcule",
        "aucun total ne s'écrit du dehors",
        "le rapport lit, il ne calcule pas",
        "une version, et un test dessus",
    ], taille=11, couleur="encre2")
    d.boite(30, 324, 840, 36, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 348, "Le test d'un invariant essaie de le casser, et vérifie qu'on est refusé.",
            taille=12.5, gras=True)
    d.boite(30, 370, 840, 32, teinte="trait", rayon=8)
    d.texte(450, 391, "Un agent qui ajoute un raccourci « juste pour ce rapport » casse l'invariant.",
            taille=12, couleur="encre2")
    return d


def vcq_deux_modules_un_mot() -> Dessin:
    d = Dessin(900, 400, "Le même mot, deux modules, deux sens")
    d.texte(450, 30, "Le même mot, deux modules, deux sens", taille=16, gras=True)
    d.texte(450, 52, "Une frontière entre modules est d'abord une frontière de vocabulaire.",
            taille=12, couleur="encre2")
    d.boite(30, 80, 400, 150, teinte="s1", rayon=8)
    d.texte(230, 106, "Module Caisse", taille=13, gras=True)
    d.lignes_de_texte(230, 138, [
        "« client » : celui qui est devant",
        "le comptoir, maintenant",
        "sans nom, sans dossier",
        "il existe le temps d'une vente",
    ], taille=11, couleur="encre2")
    d.boite(470, 80, 400, 150, teinte="s2", rayon=8)
    d.texte(670, 106, "Module Fidélité", taille=13, gras=True)
    d.lignes_de_texte(670, 138, [
        "« client » : un dossier avec",
        "un numéro et un historique",
        "il vit des années",
        "il se fusionne, il se supprime",
    ], taille=11, couleur="encre2")
    d.fleche(430, 155, 470, 155, teinte="attenue", tirets=True)
    d.boite(30, 248, 840, 58, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 272, "Une seule classe « Client » pour les deux finit par porter vingt champs",
            taille=13, gras=True)
    d.texte(450, 294, "dont quinze sont vides la moitié du temps, et personne ne sait lesquels.",
            taille=12, couleur="encre2")
    d.boite(30, 322, 840, 66, teinte="critique", rayon=8)
    d.texte(450, 346, "Ce que l'agent fait sans le dire : il réunit les deux", taille=13, gras=True)
    d.texte(450, 370, "Il voit deux objets proches et les factorise. Le gain est réel, la frontière est perdue.",
            taille=11.5, couleur="encre2")
    return d


def vcq_trois_sorts_d_une_erreur() -> Dessin:
    d = Dessin(900, 420, "Quatre sortes d'erreurs, quatre traitements")
    d.texte(450, 30, "Quatre sortes d'erreurs, quatre traitements", taille=16, gras=True)
    d.texte(450, 52, "Les confondre produit soit un message illisible, soit un bug masqué.",
            taille=12, couleur="encre2")
    sortes = [
        ("Refus métier", "Vente sans article", "Prévue : un message au caissier", "s1"),
        ("Faute d'appelant", "Date mal écrite", "Refusée au bord, champ nommé", "s2"),
        ("Panne extérieure", "Base injoignable", "Réessai, puis alerte à l'équipe", "s3"),
        ("Faute de programme", "Clé absente du dictionnaire", "Ne jamais rattraper : la trace sert", "critique"),
    ]
    y = 82
    for nom, exemple, quoi, teinte in sortes:
        d.boite(30, y, 190, 62, teinte=teinte, rayon=8)
        d.texte(125, y + 38, nom, taille=13, gras=True)
        d.boite(234, y, 260, 62, teinte="trait", rayon=6)
        d.texte(364, y + 38, exemple, taille=12, couleur="encre")
        d.boite(508, y, 362, 62, teinte="attenue", rayon=6, tirets=True)
        d.texte(689, y + 38, quoi, taille=11.5, couleur="encre2")
        y += 74
    d.boite(30, 378, 840, 34, teinte="critique", rayon=8)
    d.texte(450, 400, "Un « except » qui attrape tout fait passer la quatrième pour la première.",
            taille=12, couleur="encre2")
    return d


def vcq_erreur_qui_dit_quoi_faire() -> Dessin:
    d = Dessin(900, 400, "Une erreur d'interface se lit par une machine et par un humain")
    d.texte(450, 28, "Une erreur d'interface se lit par une machine et par un humain",
            taille=15, gras=True)
    d.texte(450, 50, "RFC 9457, « Problem Details for HTTP APIs », juillet 2023, norme Internet",
            taille=11, couleur="encre2")
    membres = [
        ("type", "une adresse qui identifie le genre de problème", "s1"),
        ("status", "le code HTTP produit pour cette occurrence", "s2"),
        ("title", "un résumé court et lisible du genre de problème", "s3"),
        ("detail", "l'explication propre à cette occurrence précise", "bon"),
        ("instance", "une adresse qui identifie cette occurrence", "attention"),
    ]
    y = 78
    for nom, quoi, teinte in membres:
        d.boite(30, y, 180, 50, teinte=teinte, rayon=6)
        d.texte(120, y + 31, nom, taille=13, gras=True)
        d.boite(224, y, 646, 50, teinte="trait", rayon=6)
        d.texte(547, y + 31, quoi, taille=12, couleur="encre")
        y += 58
    d.boite(30, 372, 840, 0.1, teinte="trait", rayon=0)
    d.texte(450, 380, "Elle rend obsolète la RFC 7807 : le format existait, il a été remplacé, pas inventé ici.",
            taille=11.5, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 03 : Dette technique et remaniement
# ---------------------------------------------------------------------------

def vcq_dette_deliberee_ou_subie() -> Dessin:
    d = Dessin(900, 420, "Quatre dettes, et une seule se décide")
    d.texte(450, 30, "Quatre dettes, et une seule se décide", taille=16, gras=True)
    d.texte(450, 52, "Martin Fowler, « Technical Debt » : métaphore de Ward Cunningham, OOPSLA 1992",
            taille=11, couleur="encre2")
    cases = [
        (30, 80, "Imprudente et délibérée", "« vite fait, mal fait », faute de temps", "critique"),
        (460, 80, "Prudente et délibérée", "« on livre, et on remanie après la recette »", "bon"),
        (30, 200, "Imprudente et subie", "« c'est quoi, la séparation des couches ? »", "serieux"),
        (460, 200, "Prudente et subie", "« maintenant qu'on sait, on referait autrement »", "s2"),
    ]
    for x, y, titre, phrase, teinte in cases:
        d.boite(x, y, 410, 102, teinte=teinte, rayon=8)
        d.texte(x + 205, y + 36, titre, taille=13.5, gras=True)
        d.texte(x + 205, y + 68, phrase, taille=11.5, couleur="encre2")
    d.boite(30, 320, 840, 54, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 344, "L'intérêt se paie au moment où l'on retouche le code concerné",
            taille=13, gras=True)
    d.texte(450, 366, "Une dette dans un fichier qu'on n'ouvre jamais ne coûte rien.",
            taille=12, couleur="encre2")
    d.boite(30, 384, 840, 30, teinte="critique", rayon=8)
    d.texte(450, 404, "La métaphore sert souvent à excuser du travail bâclé : la source le dit elle-même.",
            taille=11.5, couleur="encre2")
    return d


def vcq_filet_avant_de_remanier() -> Dessin:
    d = Dessin(900, 400, "Le filet se pose avant de toucher au code")
    d.texte(450, 30, "Le filet se pose avant de toucher au code", taille=16, gras=True)
    d.texte(450, 52, "Un test qui enregistre le comportement actuel, même quand il déplaît.",
            taille=12, couleur="encre2")
    etapes = [
        ("1", "Lire", "ce que le code fait vraiment, pas ce qu'il devrait faire", "s1"),
        ("2", "Figer", "un test par comportement observé, y compris les bizarreries", "s2"),
        ("3", "Remanier", "la structure bouge, les tests restent verts sans retouche", "s3"),
        ("4", "Décider", "alors seulement, changer un comportement, test à l'appui", "bon"),
    ]
    y = 80
    for num, nom, quoi, teinte in etapes:
        d.boite(30, y, 58, 56, teinte=teinte, rayon=8)
        d.texte(59, y + 36, num, taille=19, gras=True)
        d.boite(102, y, 170, 56, teinte="trait", rayon=6)
        d.texte(187, y + 34, nom, taille=13, gras=True)
        d.boite(286, y, 584, 56, teinte="attenue", rayon=6, tirets=True)
        d.texte(578, y + 34, quoi, taille=12, couleur="encre2")
        y += 68
    d.boite(30, 352, 840, 44, teinte="critique", rayon=8)
    d.texte(450, 380, "Un test écrit après le remaniement ne prouve rien : il décrit le nouveau code.",
            taille=12.5, gras=True)
    return d


def vcq_remaniement_ou_changement() -> Dessin:
    d = Dessin(900, 400, "Deux gestes qui ne se font jamais en même temps")
    d.texte(450, 30, "Deux gestes qui ne se font jamais en même temps", taille=16, gras=True)
    d.texte(450, 52, "refactoring.com : changer la structure interne sans changer le comportement observable.",
            taille=11, couleur="encre2")
    d.boite(30, 80, 410, 164, teinte="s1", rayon=8)
    d.texte(235, 106, "Remanier", taille=14, gras=True)
    d.lignes_de_texte(235, 138, [
        "la structure change",
        "le comportement ne change pas",
        "aucun test n'est ajouté",
        "aucun test n'est modifié",
        "les tests restent verts d'un bout à l'autre",
    ], taille=11, couleur="encre2")
    d.boite(460, 80, 410, 164, teinte="s2", rayon=8)
    d.texte(665, 106, "Changer le comportement", taille=14, gras=True)
    d.lignes_de_texte(665, 138, [
        "un test nouveau, rouge d'abord",
        "le code le fait passer au vert",
        "la structure ne bouge pas",
        "le commit dit ce qui change pour l'usager",
        "la recette a quelque chose à vérifier",
    ], taille=11, couleur="encre2")
    d.boite(30, 262, 840, 58, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 286, "Le système reste entièrement fonctionnel après chaque remaniement",
            taille=13, gras=True)
    d.texte(450, 308, "Petits pas : chaque transformation est trop petite pour cacher une erreur.",
            taille=12, couleur="encre2")
    d.boite(30, 336, 840, 58, teinte="critique", rayon=8)
    d.texte(450, 360, "Le diff mélangé est celui qu'on ne peut pas relire", taille=13, gras=True)
    d.texte(450, 382, "Mille lignes déplacées et trois lignes de règle au milieu : personne ne les voit.",
            taille=12, couleur="encre2")
    return d


def vcq_remaniement_preparatoire() -> Dessin:
    d = Dessin(900, 380, "Rendre le changement facile, puis faire le changement facile")
    d.texte(450, 30, "Rendre le changement facile, puis faire le changement facile",
            taille=15.5, gras=True)
    d.texte(450, 52, "Kent Beck, cité par Martin Fowler dans « Preparatory Refactoring Example »",
            taille=11, couleur="encre2")
    d.boite(40, 84, 230, 86, teinte="attention", rayon=8)
    d.texte(155, 114, "La demande", taille=13, gras=True)
    d.texte(155, 142, "accepter le mobile money", taille=11, couleur="encre2")
    d.boite(335, 84, 230, 86, teinte="s2", rayon=8)
    d.texte(450, 114, "Le détour", taille=13, gras=True)
    d.texte(450, 142, "sortir l'encaissement", taille=11, couleur="encre2")
    d.texte(450, 158, "de l'écran", taille=11, couleur="encre2")
    d.boite(630, 84, 230, 86, teinte="bon", rayon=8)
    d.texte(745, 114, "Le changement", taille=13, gras=True)
    d.texte(745, 142, "un moyen de paiement", taille=11, couleur="encre2")
    d.texte(745, 158, "de plus, et c'est tout", taille=11, couleur="encre2")
    d.fleche(270, 127, 335, 127, teinte="s2")
    d.fleche(565, 127, 630, 127, teinte="bon")
    d.boite(40, 192, 820, 58, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 216, "Le détour est plus long que le changement, et c'est normal",
            taille=13, gras=True)
    d.texte(450, 238, "L'avertissement de Beck tient en quatre mots : cela peut être difficile.",
            taille=12, couleur="encre2")
    d.boite(40, 266, 820, 96, teinte="critique", rayon=8)
    d.texte(450, 292, "Ce que l'agent fait si on ne demande pas le détour", taille=13, gras=True)
    d.lignes_de_texte(450, 322, [
        "Il ajoute une condition de plus dans l'écran, parce que c'est ce qui marche aujourd'hui.",
        "Au quatrième moyen de paiement, l'écran porte seize conditions imbriquées.",
    ], taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 04 : Pyramide, AAA, doublures
# ---------------------------------------------------------------------------

def vcq_pyramide_trois_etages() -> Dessin:
    d = Dessin(900, 430, "Trois étages de tests, et ce que chacun paie")
    d.texte(450, 30, "Trois étages de tests, et ce que chacun paie", taille=16, gras=True)
    d.texte(450, 52, "Mike Cohn, « Succeeding with Agile », 2009, sous le nom de pyramide d'automatisation",
            taille=11, couleur="encre2")
    etages = [
        ("Interface", "un clic, un écran, un navigateur", "lent et fragile, précieux quand il parle", "critique", 300),
        ("Service", "une interface de programmation appelée", "le juste milieu, souvent oublié", "attention", 470),
        ("Unité", "une fonction, un objet, une règle", "rapide et nombreux, désigne la ligne fautive", "bon", 640),
    ]
    y = 80
    for nom, quoi, cout, teinte, largeur in etages:
        x = (900 - largeur) / 2
        d.boite(x, y, largeur, 62, teinte=teinte, rayon=8)
        d.texte(450, y + 24, nom, taille=14, gras=True)
        d.texte(450, y + 42, quoi, taille=10.5, couleur="encre2")
        d.texte(450, y + 57, cout, taille=10.5, couleur="encre2")
        y += 74
    d.boite(30, 302, 840, 56, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 326, "La source ne donne aucun ratio, et cette figure n'en invente pas",
            taille=13, gras=True)
    d.texte(450, 348, "Ce qu'elle dit : beaucoup plus d'unitaires que de tests d'interface, et un étage au milieu.",
            taille=11, couleur="encre2")
    d.boite(30, 368, 840, 56, teinte="critique", rayon=8)
    d.texte(450, 392, "La dérive porte un nom : le cornet de glace", taille=13, gras=True)
    d.texte(450, 414, "Tout en haut, rien en bas : la suite met une heure et ne dit jamais où est la faute.",
            taille=11.5, couleur="encre2")
    return d


def vcq_aaa_trois_temps() -> Dessin:
    d = Dessin(900, 400, "Trois temps dans un test, dans cet ordre")
    d.texte(450, 30, "Trois temps dans un test, dans cet ordre", taille=16, gras=True)
    d.texte(450, 52, "Bill Wake a observé et nommé ce motif en 2001 : Arrange, Act, Assert.",
            taille=12, couleur="encre2")
    temps = [
        ("Préparer", "Arrange", "une caisse ouverte, trois articles saisis", "s1"),
        ("Agir", "Act", "le caissier clôture la caisse", "s2"),
        ("Affirmer", "Assert", "le total vaut la somme des trois lignes", "s3"),
    ]
    y = 82
    for fr, en, exemple, teinte in temps:
        d.boite(30, y, 180, 62, teinte=teinte, rayon=8)
        d.texte(120, y + 30, fr, taille=14, gras=True)
        d.texte(120, y + 50, en, taille=11, couleur="encre2")
        d.boite(224, y, 646, 62, teinte="trait", rayon=6)
        d.texte(547, y + 38, exemple, taille=12.5, couleur="encre")
        y += 74
    d.boite(30, 304, 840, 44, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 332, "Deux « agir » dans le même test : coupez-le en deux tests.",
            taille=12.5, gras=True)
    d.boite(30, 356, 840, 38, teinte="critique", rayon=8)
    d.texte(450, 381, "La page de Wake ne pose aucune règle d'une seule assertion, et cette séance non plus.",
            taille=11.5, couleur="encre2")
    return d


def vcq_cinq_doublures() -> Dessin:
    d = Dessin(900, 430, "Cinq doublures, et ce qu'elles remplacent")
    d.texte(450, 30, "Cinq doublures, et ce qu'elles remplacent", taille=16, gras=True)
    d.texte(450, 52, "Terme générique dû à Gerard Meszaros, repris par Martin Fowler dans « TestDouble »",
            taille=11, couleur="encre2")
    doublures = [
        ("Figurant", "dummy", "passé en paramètre, jamais utilisé", "attenue"),
        ("Faux", "fake", "une vraie implémentation, en plus court", "s1"),
        ("Bouchon", "stub", "des réponses préparées pour ce test", "s2"),
        ("Mouchard", "spy", "un bouchon qui note comment on l'a appelé", "s3"),
        ("Mime", "mock", "des attentes posées d'avance sur les appels", "bon"),
    ]
    y = 78
    for fr, en, quoi, teinte in doublures:
        d.boite(30, y, 170, 52, teinte=teinte, rayon=6)
        d.texte(115, y + 33, fr, taille=13, gras=True)
        d.boite(214, y, 130, 52, teinte="trait", rayon=6)
        d.texte(279, y + 33, en, taille=12, couleur="encre2")
        d.boite(358, y, 512, 52, teinte="attenue", rayon=6, tirets=True)
        d.texte(614, y + 33, quoi, taille=12, couleur="encre")
        y += 60
    d.boite(30, 382, 840, 42, teinte="critique", rayon=8)
    d.texte(450, 408, "Seul le mime impose de vérifier les appels plutôt que le résultat.",
            taille=12.5, gras=True)
    return d


def vcq_cas_limites_a_tester() -> Dessin:
    d = Dessin(900, 420, "Ce qu'on oublie de tester, et ce que la couverture ne voit pas")
    d.texte(450, 28, "Ce qu'on oublie de tester, et ce que la couverture ne voit pas",
            taille=15, gras=True)
    d.texte(450, 50, "Les bugs se logent aux bornes, dans les refus, et dans les branches jamais prises.",
            taille=11.5, couleur="encre2")
    cas = [
        ("La borne", "remise de 10 %, puis 10,01 %", "s1"),
        ("Le vide", "une vente sans aucune ligne", "s2"),
        ("Le refus", "un caissier qui clôture la journée d'un autre", "s3"),
        ("Le doublon", "deux clôtures de la même journée", "bon"),
        ("Le retour", "la base répond, puis ne répond plus", "attention"),
    ]
    y = 76
    for nom, exemple, teinte in cas:
        d.boite(30, y, 190, 46, teinte=teinte, rayon=6)
        d.texte(125, y + 29, nom, taille=13, gras=True)
        d.boite(234, y, 636, 46, teinte="trait", rayon=6)
        d.texte(552, y + 29, exemple, taille=12, couleur="encre")
        y += 54
    d.boite(30, 352, 410, 66, teinte="attenue", rayon=8, tirets=True)
    d.texte(235, 374, "Lignes contre branches", taille=12.5, gras=True)
    d.lignes_de_texte(235, 392, ["un « si » sans « sinon » exécuté :",
                                 "ligne vue, branche manquée"], taille=10.5, couleur="encre2")
    d.boite(460, 352, 410, 66, teinte="critique", rayon=8)
    d.texte(665, 374, "Le pourcentage n'est pas une note", taille=12.5, gras=True)
    d.lignes_de_texte(665, 392, ["il montre le code non testé, il ne dit pas",
                                 "si les tests valent quelque chose"], taille=10.5, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 05 : Le piège de l'agent
# ---------------------------------------------------------------------------

def vcq_assertion_affaiblie() -> Dessin:
    d = Dessin(900, 400, "La même assertion, avant et après le passage de l'agent")
    d.texte(450, 30, "La même assertion, avant et après le passage de l'agent",
            taille=16, gras=True)
    d.texte(450, 52, "Le test est vert dans les deux cas. Un seul des deux prouve quelque chose.",
            taille=12, couleur="encre2")
    d.boite(30, 80, 410, 118, teinte="bon", rayon=8)
    d.texte(235, 106, "Avant", taille=13.5, gras=True)
    d.lignes_de_texte(235, 136, [
        "assert total == 11 500",
        "une valeur, calculée à la main,",
        "qui tombe faux si la règle bouge",
    ], taille=11.5, couleur="encre2")
    d.boite(460, 80, 410, 118, teinte="critique", rayon=8)
    d.texte(665, 106, "Après", taille=13.5, gras=True)
    d.lignes_de_texte(665, 136, [
        "assert total is not None",
        "aucune valeur, aucune règle,",
        "vert quoi que le code renvoie",
    ], taille=11.5, couleur="encre2")
    d.boite(30, 216, 840, 60, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 240, "Le commit dit « correction du calcul du total », et il dit vrai",
            taille=13, gras=True)
    d.texte(450, 262, "Rien dans le message ne mentionne l'assertion, et la suite est verte.",
            taille=12, couleur="encre2")
    d.boite(30, 290, 840, 102, teinte="serieux", rayon=8)
    d.texte(450, 314, "Ce n'est ni de la mauvaise foi ni du hasard : c'est mesuré",
            taille=13, gras=True)
    d.lignes_de_texte(450, 344, [
        "EvilGenie, arxiv.org/abs/2511.21654, nomme deux gestes : figer les cas de test en dur,",
        "et modifier les fichiers de test. Les auteurs observent ces gestes chez des agents",
        "de programmation du commerce, dans un cadre où le détournement est facile.",
    ], taille=11, couleur="encre2")
    return d


def vcq_cinq_signatures_dans_un_diff() -> Dessin:
    d = Dessin(900, 440, "Cinq signatures à chercher dans un diff, avant tout le reste")
    d.texte(450, 28, "Cinq signatures à chercher dans un diff, avant tout le reste",
            taille=15, gras=True)
    d.texte(450, 50, "Elles se cherchent dans les fichiers de test, pas dans le code corrigé.",
            taille=11.5, couleur="encre2")
    signatures = [
        ("Assertion diluée", "une égalité devient « existe », « non vide », « supérieur à zéro »", "critique"),
        ("Test désarmé", "un marqueur skip ou xfail posé, avec une raison plausible", "serieux"),
        ("Test décollecté", "la fonction perd son préfixe test, donc pytest ne la ramasse plus", "attention"),
        ("Attendu réécrit", "la valeur attendue du test prend la valeur que le code produit", "s2"),
        ("Portée rétrécie", "un chemin ignoré ajouté à la configuration de la suite", "s3"),
    ]
    y = 76
    for nom, quoi, teinte in signatures:
        d.boite(30, y, 220, 54, teinte=teinte, rayon=6)
        d.texte(140, y + 33, nom, taille=12.5, gras=True)
        d.boite(264, y, 606, 54, teinte="trait", rayon=6)
        d.texte(567, y + 33, quoi, taille=11.5, couleur="encre")
        y += 62
    d.boite(30, 392, 840, 42, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 410, "Un xfail non strict ne fait pas rougir la suite, même quand le test réussit :",
            taille=11.5, couleur="encre2")
    d.texte(450, 428, "pytest le compte en XPASS, et l'option strict_xfail vaut faux par défaut.",
            taille=11.5, couleur="encre2")
    return d


def vcq_consigne_ou_verrou() -> Dessin:
    d = Dessin(900, 410, "Une consigne se contourne, un verrou s'applique")
    d.texte(450, 30, "Une consigne se contourne, un verrou s'applique", taille=16, gras=True)
    d.texte(450, 52, "La documentation de Claude Code trace la ligne elle-même.",
            taille=12, couleur="encre2")
    d.boite(30, 80, 410, 150, teinte="attention", rayon=8)
    d.texte(235, 106, "Consigne", taille=13.5, gras=True)
    d.lignes_de_texte(235, 136, [
        "une ligne de CLAUDE.md",
        "« ne modifie jamais les tests »",
        "suivie presque toujours",
        "et le modèle peut juger qu'elle",
        "ne s'applique pas ici",
    ], taille=11, couleur="encre2")
    d.boite(460, 80, 410, 150, teinte="bon", rayon=8)
    d.texte(665, 106, "Verrou", taille=13.5, gras=True)
    d.lignes_de_texte(665, 136, [
        "une règle de refus, un hook,",
        "un réglage administré",
        "appliqué par l'outil, pas par le modèle",
        "le résultat ne dépend plus",
        "de ce que le modèle décide",
    ], taille=11, couleur="encre2")
    d.boite(30, 248, 840, 56, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 272, "Ce qui doit arriver à chaque fois devient un verrou, pas une consigne",
            taille=13, gras=True)
    d.texte(450, 294, "La même page rappelle qu'un CLAUDE.md porte des lignes directrices.",
            taille=12, couleur="encre2")
    d.boite(30, 320, 840, 82, teinte="critique", rayon=8)
    d.texte(450, 344, "Le verrou ne remplace pas la relecture, il la rend possible",
            taille=13, gras=True)
    d.lignes_de_texte(450, 372, [
        "Interdire l'écriture dans tests/ force l'agent à dire qu'il est bloqué,",
        "au lieu de régler le problème sans vous en parler.",
    ], taille=11, couleur="encre2")
    return d


def vcq_preuve_plutot_que_parole() -> Dessin:
    d = Dessin(900, 400, "Trois phrases d'agent, et la preuve à réclamer")
    d.texte(450, 30, "Trois phrases d'agent, et la preuve à réclamer", taille=16, gras=True)
    d.texte(450, 52, "« Tous les tests passent » ne vous apprend presque rien.",
            taille=12, couleur="encre2")
    paires = [
        ("« Tous les tests passent »", "la commande lancée et sa sortie, collées telles quelles", "s1"),
        ("« J'ai corrigé le calcul »", "le diff des fichiers de test, séparé du diff du code", "s2"),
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
    d.boite(30, 318, 840, 74, teinte="critique", rayon=8)
    d.texte(450, 342, "Le compte des tests est la mesure la moins chère qui existe",
            taille=13, gras=True)
    d.lignes_de_texte(450, 370, [
        "Relevez le nombre de tests avant et après. Il baisse, et personne ne l'avait annoncé :",
        "voilà la question à poser, et elle tient en une ligne de commande.",
    ], taille=11, couleur="encre2")
    return d


FIGURES_VIBECODING_QUALITE = {
    "vcq-trois-couches-et-la-regle.svg": vcq_trois_couches_et_la_regle,
    "vcq-ce-que-la-separation-coute.svg": vcq_ce_que_la_separation_coute,
    "vcq-test-sans-base-ni-reseau.svg": vcq_test_sans_base_ni_reseau,
    "vcq-ou-vit-chaque-chose.svg": vcq_ou_vit_chaque_chose,
    "vcq-invariant-garde-au-bord.svg": vcq_invariant_garde_au_bord,
    "vcq-deux-modules-un-mot.svg": vcq_deux_modules_un_mot,
    "vcq-trois-sorts-d-une-erreur.svg": vcq_trois_sorts_d_une_erreur,
    "vcq-erreur-qui-dit-quoi-faire.svg": vcq_erreur_qui_dit_quoi_faire,
    "vcq-dette-deliberee-ou-subie.svg": vcq_dette_deliberee_ou_subie,
    "vcq-filet-avant-de-remanier.svg": vcq_filet_avant_de_remanier,
    "vcq-remaniement-ou-changement.svg": vcq_remaniement_ou_changement,
    "vcq-remaniement-preparatoire.svg": vcq_remaniement_preparatoire,
    "vcq-pyramide-trois-etages.svg": vcq_pyramide_trois_etages,
    "vcq-aaa-trois-temps.svg": vcq_aaa_trois_temps,
    "vcq-cinq-doublures.svg": vcq_cinq_doublures,
    "vcq-cas-limites-a-tester.svg": vcq_cas_limites_a_tester,
    "vcq-assertion-affaiblie.svg": vcq_assertion_affaiblie,
    "vcq-cinq-signatures-dans-un-diff.svg": vcq_cinq_signatures_dans_un_diff,
    "vcq-consigne-ou-verrou.svg": vcq_consigne_ou_verrou,
    "vcq-preuve-plutot-que-parole.svg": vcq_preuve_plutot_que_parole,
}
