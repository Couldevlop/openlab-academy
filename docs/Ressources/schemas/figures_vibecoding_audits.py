"""Figures de Vibecoding VIII : familles d'outils, tests d'API, tri d'alertes, chaîne de contrôles.

Les faits ci-dessous ont été relevés dans leur source primaire les 9 et 10 décembre 2026.
Ce sont les premiers à relire si une source bouge.

- `vcu_ce_que_sast_manque`, `vcu_quatre_familles` : OWASP, « Source Code Analysis Tools »,
  community.owasp.org/Source_Code_Analysis_Tools, relevé le 10 décembre 2026. Forces :
  passe à l'échelle, se rejoue, trouve des familles connues comme les débordements de
  tampon et l'injection SQL, et pointe le fichier, l'emplacement et la ligne. Faiblesses,
  reprises de la page : il est difficile d'automatiser la recherche des problèmes
  d'authentification, des défauts de contrôle d'accès et du mauvais usage de la
  cryptographie ; les outils actuels sont limités et n'identifient automatiquement qu'un
  pourcentage relativement faible des défauts ; beaucoup de faux positifs ; souvent
  incapables de trouver les défauts de configuration, puisqu'ils ne sont pas dans le code ;
  difficile de prouver qu'un défaut signalé est une vraie vulnérabilité.
- `vcu_dast_boite_noire` : OWASP, « Vulnerability Scanning Tools »,
  community.owasp.org/Vulnerability_Scanning_Tools, relevé le 10 décembre 2026. Un
  scanner d'application web est un outil automatisé qui balaie l'application
  « normalement depuis l'extérieur », à la recherche de défauts comme le script entre
  sites, l'injection SQL et l'injection de commandes. La page ajoute que chacun de ces
  outils a ses forces et ses faiblesses, et renvoie au projet OWASP Benchmark pour les
  mesurer. Commande : ZAP, « ZAP Baseline Scan »,
  zaproxy.org/docs/docker/baseline-scan, relevé le 10 décembre 2026. Le balayage lance
  l'explorateur une minute par défaut, attend la fin de l'analyse passive, et ne mène
  aucune attaque réelle. Codes de sortie : 0 succès, 1 au moins un FAIL, 2 au moins un
  WARN sans FAIL, 3 autre échec. La page le présente comme adapté à une chaîne
  d'intégration.
- `vcu_secret_dans_l_historique` : Gitleaks, dépôt gitleaks/gitleaks, relevé le
  10 décembre 2026. Outil de détection de secrets dans les dépôts git et les fichiers.
  Commandes `gitleaks git`, `gitleaks dir`, `gitleaks stdin` ; `gitleaks detect` est
  déprécié depuis la 8.19.0 et caché de l'aide. Codes de sortie : 0 aucune fuite,
  1 fuite ou erreur, 126 option inconnue.
- `vcu_api_top_10_2023`, `vcu_bola_un_identifiant`, `vcu_bfla_une_methode`,
  `vcu_propriete_exposee`, `vcu_limitation_de_debit`, `vcu_matrice_role_point_d_entree` :
  OWASP API Security Top 10, édition 2023, api-security.owasp.org/editions/2023/en,
  relevé le 10 décembre 2026. Liste distincte du Top 10 applicatif. Deux éditions
  existent, 2019 et 2023 ; aucune n'est plus récente que 2023 à cette date. API1 Broken
  Object Level Authorization : exploitabilité facile, prévalence répandue, détectabilité
  facile, impact technique modéré ; la violation se produit au niveau de l'objet, en
  manipulant l'identifiant. API2 Broken Authentication : impact technique sévère.
  API3 Broken Object Property Level Authorization : réunit l'exposition excessive de
  données et l'affectation de masse. API4 Unrestricted Resource Consumption : bande
  passante, processeur, mémoire, stockage, et les services tiers facturés à la requête.
  API5 Broken Function Level Authorization : impact technique sévère.
- `vcu_bareme_cvss_4`, `vcu_severite_n_est_pas_priorite` : FIRST, CVSS v4.0,
  first.org/cvss/v4-0/specification-document (document version 1.2 du 18 juin 2024,
  première publication le 1er novembre 2023) et first.org/cvss/v4-0/user-guide, relevés
  le 10 décembre 2026. La page d'accueil first.org/cvss indique que CVSS est en version
  4.0, sans version plus récente. Quatre groupes de métriques : Base, Threat,
  Environmental, Supplemental ; nomenclature CVSS-B, CVSS-BT, CVSS-BE, CVSS-BTE.
  Tranches qualitatives (table 22) : None 0,0 ; Low 0,1 à 3,9 ; Medium 4,0 à 6,9 ;
  High 7,0 à 8,9 ; Critical 9,0 à 10,0. Le calcul passe par des MacroVecteurs, classes
  d'équivalence de sévérité comparable, puis par une interpolation arrondie au dixième.
  Le guide porte le titre de section « CVSS Base Score (CVSS-B) Measures Severity, not
  Risk » et dit que la note de base est conçue pour mesurer la sévérité et ne doit pas
  servir seule à évaluer le risque ; elle se complète par une analyse de l'environnement.
- `vcu_epss_et_kev` : FIRST, EPSS, first.org/epss, relevé le 10 décembre 2026. Modèle
  d'apprentissage qui estime la probabilité qu'une CVE publiée soit exploitée dans la
  nature dans les trente jours qui viennent ; note entre 0 et 1, plus un centile.
  CISA, catalogue des vulnérabilités exploitées connues,
  cisa.gov/known-exploited-vulnerabilities-catalog, relevé le 10 décembre 2026 : CISA
  y tient la source autoritative des vulnérabilités exploitées dans la nature, et
  recommande de s'en servir comme entrée d'un cadre de priorisation.
- `vcu_arbre_ssvc` : CISA, « Stakeholder-Specific Vulnerability Categorization »,
  cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc, relevé le
  10 décembre 2026. Méthode créée en 2019 par le Software Engineering Institute de
  Carnegie Mellon avec CISA ; l'arbre de CISA porte cinq points de décision (état
  d'exploitation, impact technique, automatisable, prévalence pour la mission, impact
  sur le bien-être public) et quatre issues : Track, Track*, Attend, Act.
- `vcu_quatre_portes`, `vcu_ou_se_place_chaque_controle` : OWASP DevSecOps Guideline,
  owasp.github.io/www-project-devsecops-guideline/latest, relevé le 10 décembre 2026.
  Le sommaire place la gestion des secrets et l'analyse de style en « 1 - Pre-commit »,
  puis SAST, DAST, IAST, SCA, infrastructure, conteneurs et vie privée en
  « 2 - Vulnerability Scanning », et finit par « 3 - Compliance Auditing ».
- `vcu_pre_commit_et_ci`, `vcu_crochet_contourne` : pre-commit, pre-commit.com, relevé
  le 10 décembre 2026. Gestionnaire de paquets multi-langage pour crochets de
  pré-commit ; configuration dans `.pre-commit-config.yaml` ; `pre-commit install`
  installe les scripts dans `.git/hooks/pre-commit` ; `pre-commit run --all-files`
  joue tous les crochets sur tous les fichiers, ce que la page recommande à l'ajout
  d'un crochet et en intégration continue. La clé `stages` prend les noms des crochets
  git depuis la version 3.2.0, et `manual` est un étage qu'aucun crochet git ne
  déclenche, joué par `pre-commit run --hook-stage manual`.
- `vcu_mode_non_interactif`, `vcu_trois_garde_fous`,
  `vcu_sortie_lisible_par_machine` : documentation Claude Code,
  code.claude.com/docs/en/cli-reference et code.claude.com/docs/en/headless et
  code.claude.com/docs/en/permission-modes, relevés le 10 décembre 2026. `-p` ou
  `--print` rend la réponse sans mode interactif ; `--output-format` n'existe qu'en
  mode print et accepte `text`, `json`, `stream-json` ; `--input-format` accepte
  `text` et `stream-json` ; `--permission-mode` accepte `default`, `acceptEdits`,
  `plan`, `auto`, `dontAsk`, `bypassPermissions`, et `manual` comme alias de
  `default` ; `--allowedTools` (alias `--allowed-tools`) et `--disallowedTools` ;
  `--dangerously-skip-permissions` équivaut à `--permission-mode bypassPermissions` ;
  `--max-turns` et `--max-budget-usd` n'existent qu'en mode print ;
  `--permission-prompts none` refuse ce qui aurait demandé une réponse humaine.
  En mode `dontAsk`, tout appel qui aurait demandé une permission est refusé. Le mode
  `bypassPermissions` n'offre aucune protection contre l'injection de prompt, et la
  documentation le réserve aux environnements isolés. La sortie `json` porte le texte
  dans `result`, et `structured_output` quand `--json-schema` est donné ; les refus de
  permission sont listés dans `permission_denials`.
- `vcu_qui_declenche`, `vcu_humain_qui_fusionne`, `vcu_secret_dans_le_journal` :
  documentation Claude Code, code.claude.com/docs/en/github-actions, relevé le
  10 décembre 2026. L'action est `anthropics/claude-code-action@v1`. Sans entrée
  `prompt` elle attend la phrase de déclenchement `@claude` ; avec une entrée `prompt`
  elle tourne en mode automatisation. Deux contrôles portent sur l'auteur du
  déclenchement : accès en écriture au dépôt sur les évènements d'issue et de pull
  request, et refus d'un acteur robot sauf s'il est listé dans `allowed_bots`. La page
  demande de ne jamais commettre une clé d'API et de la ranger dans les secrets du
  dépôt, de n'accorder au travail que les permissions nécessaires et de relire les
  changements de l'agent avant de fusionner. Sur un dépôt public, GitHub retire les
  secrets des exécutions déclenchées par une pull request venue d'une bifurcation. Les
  commits faits avec le `GITHUB_TOKEN` par défaut ne déclenchent pas de chaîne.
"""
from trousse import Dessin


# ---------------------------------------------------------------------------
# Mise en page commune : un titre, un sous-titre, puis des rangées de cases.
# ---------------------------------------------------------------------------

def _cadre(largeur: float, hauteur: float, titre: str, sous_titre: str = "") -> Dessin:
    d = Dessin(largeur, hauteur, titre)
    d.texte(largeur / 2, 30, titre, taille=16, gras=True)
    if sous_titre:
        d.texte(largeur / 2, 52, sous_titre, taille=11.5, couleur="encre2")
    return d


def _rangees(d: Dessin, y: float, colonnes: list, lignes: list, *, x: float = 30,
             hauteur: float = 58, pas: float = 70, taille: float = 11.5) -> float:
    """Des rangées de cases alignées. Une colonne vaut (largeur, teinte, tirets, gras).

    Un contenu peut porter des « | » : chaque morceau devient une ligne de texte, ce qui
    évite d'avoir à mesurer soi-même pour couper une phrase un peu longue.
    """
    for ligne in lignes:
        abscisse = x
        for (largeur, teinte, tirets, gras), contenu in zip(colonnes, ligne):
            d.boite(abscisse, y, largeur, hauteur, teinte=teinte, rayon=6, tirets=tirets)
            morceaux = [m for m in contenu.split("|") if m]
            depart = y + hauteur / 2 + 4 - 7.5 * (len(morceaux) - 1)
            for i, morceau in enumerate(morceaux):
                d.texte(abscisse + largeur / 2, depart + i * 15, morceau,
                        taille=taille, gras=gras, couleur="encre" if gras else "encre2")
            abscisse += largeur + 12
        y += pas
    return y


def _liste(d: Dessin, x: float, y: float, largeur: float, hauteur: float, titre: str,
           lignes: list, *, teinte: str, tirets: bool = False) -> None:
    d.boite(x, y, largeur, hauteur, teinte=teinte, rayon=8, tirets=tirets)
    d.texte(x + largeur / 2, y + 24, titre, taille=13, gras=True)
    d.lignes_de_texte(x + largeur / 2, y + 50, lignes, taille=11, couleur="encre2")


# ---------------------------------------------------------------------------
# Séance 01 — Quatre familles d'outils
# ---------------------------------------------------------------------------

def vcu_quatre_familles() -> Dessin:
    d = _cadre(900, 390, "Quatre familles, quatre façons de regarder",
               "Chacune lit autre chose. Aucune ne lit ce que lisent les trois autres.")
    colonnes = [(140, "s1", False, True), (250, "trait", False, False),
                (426, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("SAST", "Le code source,|sans l'exécuter", "Un prix concaténé dans une requête SQL, ligne 42"),
        ("SCA", "La liste des|dépendances", "Une bibliothèque de paiement en version vulnérable"),
        ("Secrets", "Les fichiers, et tout|l'historique du dépôt", "Une clé d'envoi de SMS commise en mars, jamais changée"),
        ("DAST", "L'application qui tourne,|vue de l'extérieur", "Une page de clôture servie sans jeton de session"),
    ], hauteur=62, pas=74)
    d.texte(450, 376, "Un tableau vert ne dit pas « sûr » : il dit « rien trouvé par ces quatre regards ».",
            taille=11.5, couleur="encre2")
    return d


def vcu_ce_que_sast_manque() -> Dessin:
    d = _cadre(900, 330, "L'analyse statique : ses forces, et ce qu'elle ne sait pas chercher",
               "OWASP, « Source Code Analysis Tools », relevé le 10 décembre 2026")
    _liste(d, 30, 80, 414, 190, "Ce qu'elle fait bien", [
        "passer à l'échelle, et se rejouer",
        "trouver des familles connues : injection SQL,",
        "débordement de tampon",
        "pointer le fichier, l'emplacement, la ligne",
    ], teinte="bon")
    _liste(d, 456, 80, 414, 190, "Ce qu'elle rate, selon la page", [
        "authentification, contrôle d'accès,",
        "mauvais usage de la cryptographie",
        "les défauts de configuration, absents du code",
        "beaucoup de faux positifs",
    ], teinte="critique", tirets=True)
    d.texte(450, 300, "La page le dit elle-même : ces outils n'identifient automatiquement", taille=11.5, couleur="encre2")
    d.texte(450, 318, "qu'un pourcentage relativement faible des défauts d'une application.", taille=11.5, couleur="encre2")
    return d


def vcu_secret_dans_l_historique() -> Dessin:
    d = _cadre(900, 320, "Retirer un secret du code ne le retire pas du dépôt",
               "La ligne disparaît du fichier ; le commit qui la portait reste lisible.")
    etapes = [
        ("Mars", "La clé entre|dans un commit", "s2"),
        ("Juin", "Quelqu'un la voit|et la retire du fichier", "s1"),
        ("Juin", "L'historique la garde,|le dépôt est cloné", "critique"),
        ("Le jour même", "La clé est révoquée|puis remplacée", "bon"),
    ]
    x = 30
    for titre, corps, teinte in etapes:
        d.boite(x, 86, 190, 96, teinte=teinte, rayon=8)
        d.texte(x + 95, 112, titre, taille=12.5, gras=True)
        for i, ligne in enumerate(corps.split("|")):
            d.texte(x + 95, 140 + i * 16, ligne, taille=10.5, couleur="encre2")
        if x < 630:
            d.fleche(x + 192, 134, x + 206, 134, teinte="attenue")
        x += 212
    d.boite(30, 206, 840, 84, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 232, "Le seul geste qui ferme la fuite est la rotation, pas la correction du fichier",
            taille=12.5, gras=True)
    d.texte(450, 258, "L'outil rend le même échec quand il trouve une fuite et quand il n'a pas pu tourner.",
            taille=10.5, couleur="encre2")
    d.texte(450, 276, "Demandez à l'agent lequel des deux : le journal du travail le dit.",
            taille=10.5, couleur="encre2")
    return d


def vcu_dast_boite_noire() -> Dessin:
    d = _cadre(900, 350, "Le test dynamique interroge l'application, il ne la lit pas",
               "OWASP : un scanner balaie l'application « normalement depuis l'extérieur ».")
    d.boite(30, 90, 230, 150, teinte="s2", rayon=8)
    d.texte(145, 118, "L'outil", taille=13, gras=True)
    d.lignes_de_texte(145, 146, ["il envoie des requêtes", "il lit les réponses", "il ne voit aucune ligne", "de votre code"],
                      taille=11, couleur="encre2")
    d.fleche(266, 140, 356, 140, teinte="s2")
    d.fleche(356, 190, 266, 190, teinte="attenue")
    d.boite(362, 90, 230, 150, teinte="s1", rayon=8)
    d.texte(477, 118, "L'application qui tourne", taille=12.5, gras=True)
    d.lignes_de_texte(477, 146, ["pages, formulaires,", "points d'entrée d'API,", "en-têtes, redirections"], taille=11, couleur="encre2")
    _liste(d, 604, 90, 266, 150, "Ce qu'il ne voit pas", [
        "une règle de calcul fausse",
        "un droit mal attribué",
        "ce qui n'est atteignable",
        "qu'une fois connecté",
    ], teinte="critique", tirets=True)
    d.boite(30, 258, 840, 72, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 284, "Le balayage de base de ZAP explore une minute, attend l'analyse passive, et n'attaque pas",
            taille=12, gras=True)
    d.texte(450, 308, "Quatre issues possibles : succès, une règle en échec, des avertissements seulement, autre problème.",
            taille=10.5, couleur="encre2")
    return d


def vcu_sca_arbre_de_dependances() -> Dessin:
    d = _cadre(900, 340, "La dépendance qui vous expose est rarement celle que vous avez choisie",
               "Vous écrivez trois noms ; la machine en installe quarante.")
    d.boite(330, 80, 240, 54, teinte="s1", rayon=8)
    d.texte(450, 112, "Votre application", taille=13, gras=True)
    directes = [("Cadre web", 30), ("Client de paiement", 330), ("Lecteur de fichiers", 630)]
    for nom, x in directes:
        d.boite(x, 170, 240, 50, teinte="s2", rayon=6)
        d.texte(x + 120, 200, nom, taille=12, gras=True)
        d.fleche(450, 138, x + 120, 166, teinte="s1")
    d.boite(330, 248, 240, 54, teinte="critique", rayon=6)
    d.texte(450, 272, "Bibliothèque de chiffrement", taille=11.5, gras=True)
    d.texte(450, 290, "version vulnérable, jamais nommée par vous", taille=10, couleur="encre2")
    for _, x in directes:
        d.fleche(x + 120, 224, 450, 244, teinte="attenue")
    d.texte(450, 326, "Trois dépendances directes, une transitive commune : c'est elle que l'alerte nomme.",
            taille=11.5, couleur="encre2")
    return d


def vcu_angle_mort_croise() -> Dessin:
    d = _cadre(900, 350, "Le défaut que les quatre familles laissent passer ensemble",
               "Croisez les regards : il reste une rangée que personne ne couvre.")
    colonnes = [(230, "trait", False, True), (140, "attenue", True, False),
                (160, "attenue", True, False), (140, "attenue", True, False),
                (134, "critique", False, True)]
    _rangees(d, 80, colonnes, [
        ("Ce qu'on cherche", "SAST", "SCA et secrets", "DAST", "Personne"),
        ("Injection SQL", "oui", "non", "oui", ""),
        ("Version vulnérable", "non", "oui", "parfois", ""),
        ("Clé en clair", "parfois", "oui", "non", ""),
        ("Droit mal attribué", "non", "non", "non", "ici"),
    ], hauteur=44, pas=50)
    d.texte(450, 338, "Un contrôle d'accès faux est du code juste qui sert la mauvaise personne : il se relit, et il se teste.",
            taille=11, couleur="encre2")
    return d


def _demande_et_verification(titre: str, sous_titre: str, demande: list, verification: list,
                            gauche: str = "Ce que vous demandez à l'agent") -> Dessin:
    """Deux cases côte à côte : ce qu'on demande à l'agent, ce qu'on vérifie à l'écran.

    La hauteur suit la plus longue des deux listes, pour ne laisser ni débordement ni vide.
    """
    bas = 132 + 17 * (max(len(demande), len(verification)) - 1) + 26
    d = _cadre(900, bas + 24, titre, sous_titre)
    d.boite(30, 76, 400, bas - 76, teinte="s1", rayon=8)
    d.texte(230, 102, gauche, taille=13, gras=True)
    d.lignes_de_texte(230, 132, demande, taille=11.5, couleur="encre2", interligne=17)
    d.fleche(434, (76 + bas) / 2, 466, (76 + bas) / 2, teinte="attenue")
    d.boite(470, 76, 400, bas - 76, teinte="bon", rayon=8)
    d.texte(670, 102, "Ce que vous vérifiez à l'écran", taille=13, gras=True)
    d.lignes_de_texte(670, 132, verification, taille=11.5, couleur="encre2", interligne=17)
    return d


def vcu_demande_deux_modes_de_secrets() -> Dessin:
    return _demande_et_verification(
        "Lancer la détection de secrets dans ses deux modes, sans une commande",
        "Un mode lit tout l'historique du dépôt, l'autre les fichiers seuls : il faut les deux rapports.",
        ["« Lance la détection de secrets sur",
         "le dépôt de laboratoire, deux fois :",
         "une fois sur tout l'historique,",
         "une fois sur les fichiers seuls.",
         "Masque la valeur de chaque secret",
         "dans les rapports. Pour chaque",
         "passage, dis-moi en français s'il a",
         "trouvé une fuite ou s'il n'a pas pu",
         "tourner, et montre-moi le journal. »"],
        ["1. Deux rapports, un par mode",
         "2. Le secret ancien, retiré depuis,",
         "n'apparaît que dans celui de l'historique",
         "3. Aucune valeur de clé lisible",
         "dans les rapports ni dans le journal",
         "4. Un échec expliqué : une fuite,",
         "ou un outil qui n'a pas démarré",
         "",
         "Une vraie clé trouvée : on la révoque",
         "chez le fournisseur, avant tout le reste."])


def vcu_demande_balayage_de_base() -> Dessin:
    return _demande_et_verification(
        "Lancer le balayage de base contre le laboratoire, et lui seul",
        "Vous fixez la cible et vous lisez l'issue ; l'agent lance l'outil et vous rend le rapport.",
        ["« Lance le balayage de base de ZAP",
         "contre l'application de laboratoire",
         "démarrée en local, et rien d'autre,",
         "sans compte connecté. Écris le",
         "rapport complet en page web. Dis-moi",
         "en français laquelle des quatre issues",
         "il a rendue, et donne-moi la liste",
         "des pages qu'il a visitées. »"],
        ["1. L'adresse visée est celle du laboratoire",
         "2. L'issue, en clair : succès, une règle",
         "en échec, des avertissements, ou un",
         "autre problème comme une cible injoignable",
         "3. Le rapport s'ouvre dans votre navigateur",
         "4. Trois pages de l'application absentes",
         "de sa liste : celles qui demandent un compte",
         "",
         "Une autre adresse que le laboratoire :",
         "vous arrêtez tout, et vous redemandez."])


# ---------------------------------------------------------------------------
# Séance 02 — Tests de sécurité d'API
# ---------------------------------------------------------------------------

def vcu_api_top_10_2023() -> Dessin:
    d = _cadre(900, 420, "La liste d'API de l'OWASP, édition 2023",
               "Dix entrées, distinctes du Top 10 applicatif. Cinq parlent d'autorisation ou d'authentification.")
    gauche = [
        ("API1", "Autorisation au niveau de l'objet", "critique"),
        ("API2", "Authentification", "critique"),
        ("API3", "Autorisation au niveau des propriétés", "critique"),
        ("API4", "Consommation de ressources sans limite", "s2"),
        ("API5", "Autorisation au niveau de la fonction", "critique"),
    ]
    droite = [
        ("API6", "Accès libre à des flux métier sensibles", "s2"),
        ("API7", "Falsification de requête côté serveur", "s1"),
        ("API8", "Mauvaise configuration de sécurité", "s1"),
        ("API9", "Inventaire mal tenu", "s1"),
        ("API10", "Consommation d'API tierces sans contrôle", "s1"),
    ]
    for colonne, x in ((gauche, 30), (droite, 456)):
        y = 80
        for code, libelle, teinte in colonne:
            d.boite(x, y, 76, 50, teinte=teinte, rayon=6)
            d.texte(x + 38, y + 30, code, taille=12, gras=True)
            d.boite(x + 88, y, 326, 50, teinte="trait", rayon=6)
            d.texte(x + 251, y + 30, libelle, taille=11, couleur="encre2")
            y += 62
    d.texte(450, 402, "Les quatre séances de tests de cette partie portent sur API1, API2, API3, API4 et API5.",
            taille=11.5, couleur="encre2")
    return d


def vcu_bola_un_identifiant() -> Dessin:
    d = _cadre(900, 360, "Autorisation au niveau de l'objet : la violation se fait en changeant l'identifiant",
               "OWASP API1:2023 : exploitabilité facile, prévalence répandue, détectabilité facile.")
    d.boite(30, 86, 400, 110, teinte="bon", rayon=8)
    d.texte(230, 112, "La requête prévue", taille=13, gras=True)
    d.lignes_de_texte(230, 140, ["Le reçu de la vente 4812, de sa pharmacie.", "Le caissier de la pharmacie 12 le lit.",
                                 "Le serveur a raison de répondre."], taille=11, couleur="encre2")
    d.boite(470, 86, 400, 110, teinte="critique", rayon=8)
    d.texte(670, 112, "La même requête, un chiffre changé", taille=12.5, gras=True)
    d.lignes_de_texte(670, 140, ["Le reçu de la vente 4813, d'une autre pharmacie.", "Le même compte le lit aussi.",
                                 "Le serveur répond encore."], taille=11, couleur="encre2")
    d.fleche(434, 141, 464, 141, teinte="critique")
    _liste(d, 30, 212, 400, 126, "La phrase qui manque", [
        "« cette vente appartient-elle à la",
        "pharmacie de la personne connectée ? »",
        "Elle se pose dans chaque fonction qui",
        "lit un identifiant venu du client.",
    ], teinte="s1")
    _liste(d, 470, 212, 400, 126, "Ce que l'OWASP recommande", [
        "un mécanisme d'autorisation unique,",
        "appelé partout",
        "des identifiants aléatoires, non devinables",
        "des tests qui bloquent la livraison",
    ], teinte="s3", tirets=True)
    return d


def vcu_bfla_une_methode() -> Dessin:
    d = _cadre(900, 340, "Autorisation au niveau de la fonction : on change de verbe, pas d'identifiant",
               "OWASP API5:2023 : impact technique sévère. Ne jugez pas un point d'entrée sur son chemin.")
    colonnes = [(280, "trait", False, True), (260, "s1", False, False), (268, "critique", False, False)]
    _rangees(d, 82, colonnes, [
        ("Ce que fait l'attaquant", "Ce que le serveur devrait dire", "Ce qu'il dit souvent"),
        ("lire une invitation|devient en créer une", "réservé aux gérants", "invitation de gérant créée"),
        ("une adresse de gestion|devinée, jamais publiée", "réservé aux gérants", "la liste de tous les utilisateurs"),
    ], hauteur=66, pas=78)
    d.boite(30, 250, 840, 76, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 276, "Le contrôle se place dans un module d'autorisation appelé par chaque fonction",
            taille=12.5, gras=True)
    d.texte(450, 302, "Refus par défaut, et une permission accordée rôle par rôle, explicitement.",
            taille=11, couleur="encre2")
    return d


def vcu_propriete_exposee() -> Dessin:
    d = _cadre(900, 380, "Autorisation au niveau des propriétés : deux défauts dans la même réponse",
               "OWASP API3:2023 réunit l'exposition excessive de données et l'affectation de masse.")
    _liste(d, 30, 82, 414, 150, "Trop de champs rendus", [
        "la fiche d'un fournisseur rend aussi",
        "son numéro de compte bancaire",
        "l'écran n'affiche que son nom,",
        "mais la réponse porte tout le reste",
    ], teinte="s2")
    _liste(d, 456, 82, 414, 150, "Trop de champs acceptés", [
        "la validation d'une réservation accepte",
        "un prix total ajouté par le client,",
        "la mise à jour d'une vidéo, un champ",
        "qui la déclare non bloquée",
    ], teinte="critique", tirets=True)
    d.boite(30, 250, 840, 118, teinte="s3", rayon=8)
    d.texte(450, 276, "Un seul geste corrige les deux : nommer les champs, dans les deux sens",
            taille=13, gras=True)
    d.lignes_de_texte(450, 304, [
        "En sortie : choisir les propriétés rendues, au lieu d'un convertisseur générique qui rend l'objet entier.",
        "En entrée : n'autoriser que les propriétés que le client a le droit de modifier.",
        "L'OWASP ajoute une validation du schéma de la réponse, comme deuxième filet.",
    ], taille=11, couleur="encre2")
    return d


def vcu_limitation_de_debit() -> Dessin:
    d = _cadre(900, 400, "Limitation de débit : la limite par requête ne protège pas du lot",
               "OWASP API4:2023 : bande passante, processeur, mémoire, stockage, et les services facturés à l'appel.")
    colonnes = [(270, "trait", False, True), (270, "critique", False, False), (270, "bon", False, False)]
    _rangees(d, 82, colonnes, [
        ("La limite posée", "Comment elle est contournée", "Ce qui la répare"),
        ("trois connexions|par minute", "cent essais rangés|dans une seule requête", "compter les opérations,|pas les requêtes"),
        ("un envoi de SMS|par demande d'oubli", "la demande rejouée|dix mille fois", "un plafond de dépense|chez le fournisseur"),
        ("une page de résultats", "un million de lignes|demandées d'un coup", "un maximum imposé|côté serveur"),
    ], hauteur=68, pas=78)
    d.texte(450, 384, "Les services tiers facturés à l'appel transforment une absence de limite en facture.",
            taille=11.5, couleur="encre2")
    return d


def vcu_matrice_role_point_d_entree() -> Dessin:
    d = _cadre(900, 390, "Le plan de test tient dans une matrice rôle par point d'entrée",
               "Chaque case est un test : la réponse attendue est écrite avant d'essayer.")
    colonnes = [(282, "trait", False, True), (176, "attenue", True, False),
                (176, "attenue", True, False), (176, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Ce qu'on demande", "Anonyme", "Caissier", "Gérante"),
        ("une vente de sa pharmacie", "401", "200", "200"),
        ("une vente d'une autre pharmacie", "401", "403 ou 404", "403 ou 404"),
        ("valider un paiement", "401", "403", "200"),
        ("la liste du personnel", "401", "403", "200"),
    ], hauteur=46, pas=52)
    d.texte(450, 356, "401 : « je ne sais pas qui vous êtes ». 403 : « je sais, et ce n'est pas pour vous ».",
            taille=11, couleur="encre2")
    d.texte(450, 376, "Un 200 là où la matrice attend un 403 est une faille, et le test la nomme sans discussion.",
            taille=11, couleur="encre2")
    return d


def vcu_matrice_jouee_par_l_agent() -> Dessin:
    d = _cadre(900, 330, "Jouer la matrice sans écrire une requête",
               "L'agent joue les cases ; vous rejouez vous-même un écart, à l'écran, avec le compte du caissier.")
    d.boite(30, 76, 400, 230, teinte="s1", rayon=8)
    d.texte(230, 102, "Ce que vous demandez à l'agent", taille=13, gras=True)
    d.lignes_de_texte(230, 132, [
        "« Voici la matrice et le cahier.",
        "Joue chaque case sur l'application",
        "de laboratoire, et sur elle seule,",
        "avec trois comptes : anonyme,",
        "caissier, gérante. Rends-moi un",
        "tableau en français : la case, la",
        "réponse attendue, la réponse obtenue.",
        "Ne corrige rien. »",
    ], taille=11.5, couleur="encre2", interligne=17)
    d.fleche(434, 191, 466, 191, teinte="attenue")
    d.boite(470, 76, 400, 230, teinte="bon", rayon=8)
    d.texte(670, 102, "Ce que vous vérifiez", taille=13, gras=True)
    d.lignes_de_texte(670, 132, [
        "1. Chaque case a sa réponse obtenue",
        "2. Les écarts sont marqués, un par ligne",
        "3. Vous rejouez un écart vous-même :",
        "connecté comme caissier, vous changez",
        "le numéro dans l'adresse du reçu",
        "4. Ce que montre l'écran est ce que",
        "dit le tableau, ni plus ni moins",
        "",
        "Un écart que l'écran ne montre pas se note aussi.",
    ], taille=11.5, couleur="encre2", interligne=17)
    return d


# ---------------------------------------------------------------------------
# Séance 03 — Qualifier une alerte
# ---------------------------------------------------------------------------

def vcu_bareme_cvss_4() -> Dessin:
    d = _cadre(900, 400, "Le barème CVSS 4.0 : quatre groupes, et des tranches nommées",
               "FIRST, CVSS v4.0, document version 1.2 du 18 juin 2024, relevé le 10 décembre 2026.")
    colonnes = [(200, "s1", False, True), (300, "trait", False, False), (328, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Base", "La faille en elle-même", "Seul groupe presque toujours publié"),
        ("Threat", "Ce qu'on sait de son|exploitation réelle", "Fait baisser la note d'une base trop haute"),
        ("Environmental", "Votre installation|et vos enjeux", "Le seul groupe que vous pouvez remplir"),
        ("Supplemental", "Des indications|non calculées", "N'entre pas dans la note"),
    ], hauteur=58, pas=66)
    d.boite(30, 348, 840, 42, teinte="attention", rayon=8)
    d.texte(450, 374, "None 0,0  ·  Low 0,1 à 3,9  ·  Medium 4,0 à 6,9  ·  High 7,0 à 8,9  ·  Critical 9,0 à 10,0",
            taille=12.5, gras=True)
    return d


def vcu_severite_n_est_pas_priorite() -> Dessin:
    d = _cadre(900, 340, "Une sévérité n'est pas une priorité, et la source le dit",
               "Le guide de CVSS 4.0 intitule une section « Measures Severity, not Risk ».")
    d.boite(30, 86, 400, 120, teinte="s1", rayon=8)
    d.texte(230, 112, "Ce que la note de base mesure", taille=12.5, gras=True)
    d.lignes_de_texte(230, 140, ["la gravité de la faille elle-même,",
                                 "indépendamment de chez qui elle est,",
                                 "et de ce qu'elle y atteindrait"], taille=11, couleur="encre2")
    d.boite(470, 86, 400, 120, teinte="critique", rayon=8, tirets=True)
    d.texte(670, 112, "Ce qu'elle ne mesure pas", taille=12.5, gras=True)
    d.lignes_de_texte(670, 140, ["si ce chemin est atteignable chez vous,",
                                 "si quelqu'un l'exploite en ce moment,",
                                 "ce que vous perdez si cela arrive"], taille=11, couleur="encre2")
    d.boite(30, 224, 840, 100, teinte="bon", rayon=8)
    d.texte(450, 250, "La note se complète, elle ne se recopie pas", taille=13, gras=True)
    d.lignes_de_texte(450, 278, [
        "Le guide demande d'ajouter une analyse de l'environnement avant de parler de risque,",
        "et dit que les groupes Threat et Environmental rapprochent la note d'une vraie priorité.",
    ], taille=11, couleur="encre2")
    return d


def vcu_quatre_questions_du_tri() -> Dessin:
    d = _cadre(900, 400, "Quatre questions, dans cet ordre, pour qualifier une alerte",
               "La première est donnée par l'outil. Les trois autres ne le sont par personne.")
    colonnes = [(190, "s1", False, True), (300, "trait", False, False), (338, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Sévérité", "Quelle gravité la|source lui donne ?", "Lue dans l'avis : c'est la seule donnée"),
        ("Exploitabilité", "Quelqu'un sait-il|s'en servir ?", "EPSS pour la probabilité, KEV pour le fait"),
        ("Exposition", "Ce chemin est-il|atteignable chez nous ?", "Le code et le déploiement répondent"),
        ("Impact métier", "Que perd la pharmacie|si cela arrive ?", "La gérante répond, pas l'outil"),
    ], hauteur=58, pas=66)
    d.boite(30, 348, 840, 42, teinte="critique", rayon=8)
    d.texte(450, 374, "Une alerte critique inatteignable passe après une alerte moyenne exposée et exploitée.",
            taille=12.5, gras=True)
    return d


def vcu_epss_et_kev() -> Dessin:
    d = _cadre(900, 330, "Deux sources disent l'exploitation, et elles ne disent pas la même chose",
               "FIRST pour la probabilité, CISA pour le constat. Relevées le 10 décembre 2026.")
    _liste(d, 30, 84, 414, 150, "EPSS, de FIRST", [
        "estime la probabilité qu'une CVE publiée",
        "soit exploitée dans les trente jours",
        "une note entre 0 et 1, plus un centile",
        "c'est une prévision, pas un constat",
    ], teinte="s2")
    _liste(d, 456, 84, 414, 150, "Le catalogue KEV, de CISA", [
        "les failles exploitées dans la nature,",
        "constatées, pas prévues",
        "CISA recommande de s'en servir comme",
        "entrée d'un cadre de priorisation",
    ], teinte="critique")
    d.boite(30, 252, 840, 66, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 278, "Une entrée au catalogue KEV change une priorité le jour même", taille=12.5, gras=True)
    d.texte(450, 302, "Une note EPSS basse ne prouve rien sur votre cas : elle parle de l'ensemble des installations.",
            taille=11, couleur="encre2")
    return d


def vcu_arbre_ssvc() -> Dessin:
    d = _cadre(900, 350, "Une décision se note en un mot, et le mot engage une échéance",
               "CISA, méthode SSVC, créée en 2019 avec le Software Engineering Institute de Carnegie Mellon.")
    colonnes = [(170, "s1", False, True), (330, "trait", False, False), (328, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Track", "Rien à faire pour l'instant,|on suit", "Correction au rythme des mises à jour"),
        ("Track*", "À suivre de plus près,|des signes à guetter", "Correction au rythme des mises à jour"),
        ("Attend", "L'encadrement s'en saisit", "Plus vite que le rythme ordinaire"),
        ("Act", "L'encadrement et la direction|s'en saisissent", "Dès que possible"),
    ], hauteur=56, pas=64)
    d.texte(450, 336, "Quatre mots valent mieux qu'une note : chacun dit qui décide et à quelle échéance.",
            taille=11.5, couleur="encre2")
    return d


def vcu_fiche_d_alerte() -> Dessin:
    d = _cadre(900, 380, "La fiche de tri d'une alerte, remplie",
               "Sept lignes. Les trois dernières ne sont dans aucun rapport d'outil.")
    colonnes = [(290, "trait", False, True), (550, "attenue", True, False)]
    _rangees(d, 78, colonnes, [
        ("Ce que l'outil dit", "Bibliothèque de chiffrement, version vulnérable, sévérité haute"),
        ("Exploitation connue", "Note EPSS basse, absente du catalogue des failles exploitées"),
        ("Atteignable chez nous", "Non : le paquet n'est installé que pour jouer les tests"),
        ("Impact si elle l'était", "Les reçus signés deviendraient falsifiables"),
        ("Décision", "Suivre, et monter la version au prochain lot"),
        ("Qui a décidé", "Vous, le 10 décembre 2026, après lecture du déploiement"),
        ("Ce qui changerait l'avis", "Le paquet passe en dépendance de production"),
    ], hauteur=38, pas=43)
    d.texte(450, 366, "Une fiche sans la ligne « ce qui changerait l'avis » se renégocie à chaque rapport.",
            taille=11.5, couleur="encre2")
    return d


def vcu_ce_qui_se_delegue_dans_le_tri() -> Dessin:
    d = _cadre(900, 380, "Ce que l'agent instruit, et ce qui reste à vous",
               "L'agent rassemble les faits vite ; il ne connaît ni votre déploiement ni ce que perd la pharmacie.")
    _liste(d, 30, 80, 414, 170, "L'agent instruit", [
        "si la fonction vulnérable est appelée,",
        "et depuis quel écran ou quelle page",
        "les chemins qui mènent au paquet",
        "la note EPSS du jour, avec sa date",
        "si la faille est au catalogue de la CISA",
    ], teinte="s1")
    _liste(d, 456, 80, 414, 170, "Vous tranchez", [
        "qui peut atteindre ce chemin chez vous",
        "ce que la pharmacie perd : la gérante",
        "le dit, vous recopiez ses mots",
        "la décision, en un mot, avec une date",
        "la ligne qui changerait l'avis",
    ], teinte="bon")
    d.boite(30, 268, 840, 92, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 294, "La demande, pour chaque alerte", taille=13, gras=True)
    d.lignes_de_texte(450, 320, [
        "« Montre-moi en français où cette bibliothèque est appelée, si elle tourne sur le serveur ou seulement",
        "pour les tests, sa note EPSS du jour et sa présence au catalogue. Ne décide rien : rends-moi les faits. »",
    ], taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 04 — Où placer quel contrôle
# ---------------------------------------------------------------------------

def vcu_quatre_portes() -> Dessin:
    d = _cadre(900, 360, "Quatre portes, et ce que chacune peut tenir",
               "Plus la porte est tôt, plus le contrôle doit être rapide et sûr de lui.")
    portes = [
        ("Pré-commit", "quelques secondes", "secrets, style, format", "s1"),
        ("Pull request", "quelques minutes", "tests, analyse statique, composition", "s2"),
        ("Préproduction", "quelques dizaines|de minutes", "balayage dynamique, configuration", "s3"),
        ("Livraison", "le temps qu'il faut", "inventaire, conformité, journal", "attenue"),
    ]
    x = 30
    for titre, duree, quoi, teinte in portes:
        d.boite(x, 86, 198, 170, teinte=teinte, rayon=8)
        d.texte(x + 99, 114, titre, taille=13, gras=True)
        for i, ligne in enumerate(duree.split("|")):
            d.texte(x + 99, 142 + i * 15, ligne, taille=10.5, couleur="encre2")
        d.lignes_de_texte(x + 99, 190, quoi.split(", "), taille=10.5, couleur="encre2")
        if x < 600:
            d.fleche(x + 202, 171, x + 212, 171, teinte="attenue")
        x += 214
    d.boite(30, 274, 840, 72, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 300, "Un contrôle lent au pré-commit ne tient pas une semaine", taille=12.5, gras=True)
    d.texte(450, 326, "Il sera contourné, et le contournement ne se discutera pas : il sera silencieux.",
            taille=11, couleur="encre2")
    return d


def vcu_ou_se_place_chaque_controle() -> Dessin:
    d = _cadre(900, 390, "Où chaque contrôle se place, et pourquoi là",
               "L'ordre suit celui du guide DevSecOps de l'OWASP, relevé le 10 décembre 2026.")
    colonnes = [(250, "trait", False, True), (210, "s1", False, False), (368, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Détection de secrets", "Pré-commit", "Une clé commise est publiée : trop tard après"),
        ("Style et format", "Pré-commit", "Rapide, sans discussion, aucun faux positif"),
        ("Analyse statique", "Pull request", "Trop lente et trop bavarde pour un commit"),
        ("Analyse de composition", "Pull request", "Change quand le fichier de dépendances change"),
        ("Balayage dynamique", "Préproduction", "Il faut une application qui tourne vraiment"),
    ], hauteur=52, pas=60)
    d.texte(450, 376, "Le même outil peut tenir deux portes : rapide et partiel tôt, complet et lent plus tard.",
            taille=11.5, couleur="encre2")
    return d


def vcu_crochet_contourne() -> Dessin:
    d = _cadre(900, 340, "Un crochet local se contourne, une porte serveur ne se contourne pas",
               "C'est la raison pour laquelle les deux existent, et non l'une ou l'autre.")
    d.boite(30, 86, 400, 130, teinte="s1", rayon=8)
    d.texte(230, 112, "Le crochet de pré-commit", taille=12.5, gras=True)
    d.lignes_de_texte(230, 140, ["il tourne sur votre machine",
                                 "il faut l'avoir installé sur ce poste,",
                                 "rien ne prouve qu'il l'a été,",
                                 "et une option le saute"], taille=11, couleur="encre2")
    d.boite(470, 86, 400, 130, teinte="bon", rayon=8)
    d.texte(670, 112, "La porte de la pull request", taille=12.5, gras=True)
    d.lignes_de_texte(670, 140, ["elle tourne chez le serveur",
                                 "personne ne l'installe",
                                 "et personne ne la saute",
                                 "sans que cela se voie"], taille=11, couleur="encre2")
    d.boite(30, 234, 840, 90, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 260, "Le crochet sert le confort, la porte serveur sert la garantie", taille=12.5, gras=True)
    d.lignes_de_texte(450, 288, [
        "Le crochet vous évite une attente de dix minutes pour une faute de dix secondes.",
        "La porte serveur est celle que vous citez quand on vous demande ce qui est vérifié.",
    ], taille=11, couleur="encre2")
    return d


def vcu_pre_commit_et_ci() -> Dessin:
    d = _cadre(900, 330, "La même configuration jouée aux deux endroits",
               "Documentation de pre-commit : tous les crochets sur tous les fichiers, en intégration continue.")
    colonnes = [(410, "s1", False, True), (430, "s3", False, True)]
    _rangees(d, 82, colonnes, [
        ("Sur le poste", "Dans la chaîne d'intégration"),
        ("installés une fois sur ce poste,|ils tournent à chaque commit", "tous les crochets,|sur tous les fichiers du dépôt"),
        ("au commit : les fichiers modifiés", "à chaque demande de fusion : le dépôt entier"),
    ], hauteur=62, pas=72)
    d.boite(30, 266, 840, 56, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 298, "Un seul fichier de configuration décrit les deux, rangé dans le dépôt avec le reste du projet.",
            taille=12, gras=True)
    return d


def vcu_demande_de_crochets() -> Dessin:
    d = _cadre(900, 350, "Poser les crochets et la porte serveur sans écrire une ligne",
               "Vous donnez le budget de temps comme une contrainte ; l'agent écrit la configuration ; vous chronométrez.")
    d.boite(30, 76, 400, 250, teinte="s1", rayon=8)
    d.texte(230, 102, "Ce que vous demandez à l'agent", taille=13, gras=True)
    d.lignes_de_texte(230, 132, [
        "« Écris la configuration unique",
        "du gestionnaire de crochets.",
        "Au commit : la détection de secrets",
        "et la mise en forme, rien d'autre.",
        "La matrice des droits dans l'étage",
        "manuel, jouée à la demande.",
        "Fige la version de chaque outil,",
        "et masque la valeur de tout secret.",
        "Joue la même configuration sur tout",
        "le dépôt à chaque demande de fusion.",
        "Explique-moi chaque crochet en",
        "une phrase, en français. »",
    ], taille=11.5, couleur="encre2")
    d.fleche(434, 201, 466, 201, teinte="attenue")
    d.boite(470, 76, 400, 250, teinte="bon", rayon=8)
    d.texte(670, 102, "Ce que vous vérifiez", taille=13, gras=True)
    d.lignes_de_texte(670, 132, [
        "1. Chaque crochet : son moment, sa version",
        "2. Aucune version laissée flottante",
        "3. Un commit ordinaire, chronomètre",
        "en main : quelques secondes",
        "4. Sur la page de la demande de fusion,",
        "la vérification se lance sans vous",
        "",
        "Un crochet lent au commit :",
        "vous demandez de le déplacer,",
        "puis vous chronométrez à nouveau.",
    ], taille=11.5, couleur="encre2")
    return d


def vcu_epreuve_de_contournement() -> Dessin:
    d = _cadre(900, 360, "L'épreuve qui prouve la porte serveur",
               "Une fausse clé, des crochets sautés exprès : seule la porte serveur doit l'arrêter.")
    etapes = [
        ("1. Vous demandez", "« Sur une branche d'essai,|enregistre une fausse clé|en sautant les crochets,|puis ouvre une demande|de fusion. »", "s1"),
        ("2. Le poste laisse passer", "les crochets sont sautés,|aucun message ne s'affiche,|la fausse clé part", "attention"),
        ("3. La porte serveur arrête", "la vérification passe|au rouge, et nomme le|fichier de la fausse clé,|valeur masquée", "bon"),
    ]
    x = 30
    for titre, corps, teinte in etapes:
        d.boite(x, 80, 266, 150, teinte=teinte, rayon=8)
        d.texte(x + 133, 108, titre, taille=13, gras=True)
        for i, ligne in enumerate(corps.split("|")):
            d.texte(x + 133, 138 + i * 17, ligne, taille=11.5, couleur="encre2")
        if x < 600:
            d.fleche(x + 268, 155, x + 284, 155, teinte="attenue")
        x += 287
    d.boite(30, 250, 840, 92, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 276, "Ce que vous gardez", taille=13, gras=True)
    d.lignes_de_texte(450, 302, [
        "La capture de la page de la demande de fusion, avant et après : la vérification rouge, la clé nommée.",
        "Si la porte laisse passer, votre garantie était un confort. Ensuite, la branche d'essai se supprime.",
    ], taille=11, couleur="encre2")
    return d


def vcu_bloquant_ou_informatif() -> Dessin:
    d = _cadre(900, 370, "Ce qui bloque, ce qui informe, et la règle qui départage",
               "Un contrôle qui bloque sur du bruit sera désactivé, et il le sera définitivement.")
    colonnes = [(290, "trait", False, True), (266, "bon", False, False), (266, "attention", False, False)]
    _rangees(d, 80, colonnes, [
        ("Le contrôle", "Bloquant si...", "Informatif si..."),
        ("Détection de secrets", "toujours : une clé|ne se discute pas", "jamais"),
        ("Analyse statique", "sur les règles|choisies et vérifiées", "sur le reste du catalogue"),
        ("Analyse de composition", "sur les alertes triées|en séance 03", "sur les alertes nouvelles"),
    ], hauteur=62, pas=72)
    d.boite(30, 302, 840, 56, teinte="critique", rayon=8)
    d.texte(450, 334, "La règle : un contrôle devient bloquant le jour où son taux de bruit est connu, pas avant.",
            taille=12.5, gras=True)
    return d


def vcu_cout_du_retard() -> Dessin:
    d = _cadre(900, 340, "Le même défaut, trouvé à quatre portes différentes",
               "Ce n'est pas le défaut qui coûte, c'est le nombre de personnes qu'il dérange.")
    colonnes = [(210, "s1", False, True), (300, "trait", False, False), (330, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Au pré-commit", "Vous, seul, dix secondes", "Rien n'est parti, rien à défaire"),
        ("À la pull request", "Vous, plus un relecteur", "Un commit de correction, un nouvel essai"),
        ("En préproduction", "L'équipe, plus une journée", "Un lot repoussé, une recette à refaire"),
        ("En production", "Les utilisateurs, et la gérante", "Une fuite possible, et une confiance à regagner"),
    ], hauteur=52, pas=60)
    d.texte(450, 326, "Chaque porte franchie multiplie le nombre de gens qu'une correction dérange.",
            taille=11.5, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 05 — Claude Code en intégration continue
# ---------------------------------------------------------------------------

def vcu_mode_non_interactif() -> Dessin:
    d = _cadre(900, 350, "Le mode non interactif : ce qui change quand personne ne regarde",
               "Documentation Claude Code, relevée le 10 décembre 2026.")
    colonnes = [(300, "trait", False, True), (260, "s1", False, False), (268, "critique", False, False)]
    _rangees(d, 80, colonnes, [
        ("", "En session interactive", "Dans la chaîne, sans personne"),
        ("Une permission à accorder", "vous répondez", "refusée, ou attendue sans fin"),
        ("Une question à l'utilisateur", "vous répondez", "l'outil est retiré"),
        ("Un compte rendu à lire", "vous lisez l'écran", "la chaîne le lit pour vous"),
    ], hauteur=52, pas=60)
    d.boite(30, 290, 840, 48, teinte="bon", rayon=8)
    d.texte(450, 320, "Le travail finit en vert ou en rouge : c'est ce que la chaîne regarde en premier, et vous aussi.",
            taille=12, gras=True)
    return d


def vcu_trois_garde_fous() -> Dessin:
    d = _cadre(900, 390, "Quatre garde-fous, et ce que chacun borne",
               "Quatre réglages documentés, à exiger de l'agent en français. Aucun ne remplace les trois autres.")
    colonnes = [(300, "s1", False, True), (540, "attenue", True, False)]
    _rangees(d, 78, colonnes, [
        ("Refuser sans demander", "Tout ce qui aurait demandé une permission est refusé"),
        ("N'attendre personne", "Rien n'attend de réponse humaine, et le travail continue"),
        ("Une liste d'outils permis", "Ce qui passe sans demander, nommé un par un, et rien d'autre"),
        ("Deux plafonds", "Un nombre de tours et une dépense maximum ; sans eux, aucune limite"),
    ], hauteur=52, pas=60)
    d.boite(30, 320, 840, 62, teinte="critique", rayon=8)
    d.texte(450, 346, "Le mode qui saute les permissions n'est pas un garde-fou desserré : c'est leur absence",
            taille=12.5, gras=True)
    d.texte(450, 370, "La documentation écrit qu'il n'offre aucune protection contre l'injection de prompt.",
            taille=11, couleur="encre2")
    return d


def vcu_qui_declenche() -> Dessin:
    d = _cadre(900, 340, "Deux contrôles avant que l'agent démarre, et ils portent sur la personne",
               "Documentation de l'action GitHub de Claude Code, relevée le 10 décembre 2026.")
    d.boite(30, 86, 400, 120, teinte="s1", rayon=8)
    d.texte(230, 112, "Accès en écriture exigé", taille=12.5, gras=True)
    d.lignes_de_texte(230, 140, ["sur les évènements d'issue",
                                 "et de pull request, l'auteur du",
                                 "déclenchement doit pouvoir écrire",
                                 "dans le dépôt"], taille=11, couleur="encre2")
    d.boite(470, 86, 400, 120, teinte="s2", rayon=8)
    d.texte(670, 112, "Acteur humain exigé", taille=12.5, gras=True)
    d.lignes_de_texte(670, 140, ["un robot est refusé, sauf s'il est",
                                 "nommé dans la liste des robots admis,",
                                 "ce qui évite qu'un agent",
                                 "en déclenche un autre en boucle"], taille=11, couleur="encre2")
    d.boite(30, 226, 840, 98, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 252, "Pourquoi ces deux contrôles sont les bons", taille=12.5, gras=True)
    d.lignes_de_texte(450, 280, [
        "Un commentaire est un texte venu de l'extérieur : sans eux, n'importe qui dicterait le travail de l'agent.",
        "Le second coupe la boucle où deux automates se répondent jusqu'à épuisement du budget.",
    ], taille=11, couleur="encre2")
    return d


def vcu_secret_dans_le_journal() -> Dessin:
    d = _cadre(900, 370, "Les secrets d'une chaîne : trois règles, et une que GitHub applique pour vous",
               "Documentation de l'action GitHub de Claude Code, relevée le 10 décembre 2026.")
    colonnes = [(290, "trait", False, True), (550, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("Ne jamais commettre une clé", "Elle se range dans les secrets du dépôt, et nulle part ailleurs"),
        ("N'accorder que le nécessaire", "Les permissions du travail se listent une par une, pas en bloc"),
        ("Relire avant de fusionner", "La documentation le demande en propres termes"),
        ("Les bifurcations, sur un dépôt public", "GitHub retire les secrets de ces exécutions, sans rien demander"),
    ], hauteur=56, pas=64)
    d.boite(30, 318, 840, 44, teinte="attention", rayon=8)
    d.texte(450, 346, "Un commit fait avec le jeton par défaut ne déclenche pas de chaîne : vos tests ne tourneront pas.",
            taille=11.5, gras=True)
    return d


def vcu_sortie_lisible_par_machine() -> Dessin:
    d = _cadre(900, 350, "Le compte rendu de l'agent : trois rubriques, et celle à lire d'abord",
               "Demandez à l'agent de les écrire, chacune sous son nom, à la fin de chaque relecture.")
    colonnes = [(250, "s1", False, True), (590, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("La réponse", "Le texte de la relecture, celui qu'un humain lirait"),
        ("Les constats", "Un défaut par ligne, ou rien ; absents si l'agent n'a rien pu produire"),
        ("Les refus", "Ce que l'agent a voulu faire et qu'on lui a refusé"),
    ], hauteur=58, pas=66)
    d.boite(30, 282, 840, 56, teinte="critique", rayon=8)
    d.texte(450, 306, "Lisez les refus avant le reste", taille=13, gras=True)
    d.texte(450, 328, "Un travail vert dont l'agent s'est vu refuser dix appels n'a pas fait ce que vous croyez.",
            taille=11, couleur="encre2")
    return d


def vcu_humain_qui_fusionne() -> Dessin:
    d = _cadre(900, 340, "L'agent propose, la chaîne vérifie, une personne fusionne",
               "La documentation demande de relire les changements de l'agent avant de fusionner.")
    etapes = [
        ("L'agent", "écrit, pousse|une branche", "s1"),
        ("La chaîne", "rejoue les quatre|contrôles", "s2"),
        ("Un relecteur", "lit le diff,|pas le résumé", "s3"),
        ("Une personne", "fusionne, et en|répond", "bon"),
    ]
    x = 30
    for titre, corps, teinte in etapes:
        d.boite(x, 90, 190, 100, teinte=teinte, rayon=8)
        d.texte(x + 95, 118, titre, taille=13, gras=True)
        for i, ligne in enumerate(corps.split("|")):
            d.texte(x + 95, 146 + i * 16, ligne, taille=11, couleur="encre2")
        if x < 630:
            d.fleche(x + 192, 140, x + 206, 140, teinte="attenue")
        x += 212
    d.boite(30, 214, 840, 110, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 240, "La seule étape qui ne s'automatise pas est la dernière", taille=13, gras=True)
    d.lignes_de_texte(450, 268, [
        "Une fusion est un engagement devant quelqu'un, et un automate n'engage personne.",
        "C'est aussi la raison pratique : la chaîne ne voit pas les droits, et la séance 01 a dit pourquoi.",
        "Le relecteur lit le diff, parce qu'un résumé d'agent dit ce qu'il a voulu faire.",
    ], taille=11, couleur="encre2")
    return d


def vcu_demande_de_relecture() -> Dessin:
    d = _cadre(900, 400, "Poser une relecture automatique sans écrire une ligne",
               "Vous écrivez la demande en français ; l'agent pose le travail ; vous vérifiez les quatre réglages.")
    d.boite(30, 76, 400, 300, teinte="s1", rayon=8)
    d.texte(230, 102, "Ce que vous demandez à l'agent", taille=13, gras=True)
    d.lignes_de_texte(230, 132, [
        "« Pose une relecture automatique",
        "qui se lance à chaque demande de fusion.",
        "Elle lit le changement et signale",
        "les défauts d'autorisation.",
        "Elle ne peut rien écrire dans le dépôt.",
        "Elle refuse sans demander, n'attend",
        "personne, n'a que la lecture comme outil,",
        "et s'arrête au bout de huit tours.",
        "Explique-moi ensuite chaque réglage",
        "en une phrase, en français. »",
    ], taille=11.5, couleur="encre2")
    d.fleche(434, 226, 466, 226, teinte="attenue")
    d.boite(470, 76, 400, 300, teinte="bon", rayon=8)
    d.texte(670, 102, "Ce que vous vérifiez dans sa réponse", taille=13, gras=True)
    d.lignes_de_texte(670, 132, [
        "1. Refuser sans demander : présent",
        "2. N'attendre personne : présent",
        "3. Outils permis : la lecture, et elle seule",
        "4. Plafond de tours : un nombre écrit",
        "",
        "Et deux choses de plus :",
        "la clé vient des secrets du dépôt,",
        "le travail n'a que des droits de lecture.",
        "",
        "Un réglage absent : vous redemandez.",
    ], taille=11.5, couleur="encre2")
    return d


def vcu_compte_rendu_dans_l_ordre() -> Dessin:
    d = _cadre(900, 360, "Lire le compte rendu dans le bon ordre, et la couleur qui en découle",
               "La règle se demande à l'agent une fois ; ensuite, la chaîne l'applique à chaque relecture.")
    etapes = [
        ("1. Les refus", "une liste non vide :|le travail passe en orange", "critique"),
        ("2. Les constats", "un défaut signalé :|le travail passe en rouge", "attention"),
        ("3. La réponse", "lue en dernier, et|seulement alors crue", "s1"),
    ]
    x = 30
    for titre, corps, teinte in etapes:
        d.boite(x, 86, 266, 110, teinte=teinte, rayon=8)
        d.texte(x + 133, 116, titre, taille=13, gras=True)
        for i, ligne in enumerate(corps.split("|")):
            d.texte(x + 133, 146 + i * 18, ligne, taille=11.5, couleur="encre2")
        if x < 600:
            d.fleche(x + 268, 141, x + 284, 141, teinte="attenue")
        x += 287
    d.boite(30, 218, 840, 126, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 244, "Pourquoi les refus d'abord", taille=13, gras=True)
    d.lignes_de_texte(450, 272, [
        "Une relecture qui n'a pas pu ouvrir les fichiers ressemble en tout point à une relecture qui n'a rien trouvé.",
        "Seule la liste des refus les distingue. Elle dit aussi quelle autorisation manque, et vous la nommez.",
        "Pour vérifier la règle, provoquez un refus exprès : le travail doit passer en orange.",
    ], taille=11, couleur="encre2")
    return d


def vcu_verifier_le_travail_de_relecture() -> Dessin:
    d = _cadre(900, 400, "Cinq vérifications sur la page de la demande de fusion",
               "Rien à lire dans les fichiers : tout se voit sur GitHub, ou se demande à l'agent en français.")
    colonnes = [(330, "s1", False, True), (510, "attenue", True, False)]
    _rangees(d, 78, colonnes, [
        ("La relecture s'est lancée seule", "Elle apparaît dans les vérifications sans qu'on l'appelle"),
        ("Elle n'a que des droits de lecture", "Demandez à l'agent la liste des droits, un par un"),
        ("La clé n'est pas dans le dépôt", "Elle est rangée dans les secrets, réglages du dépôt"),
        ("Le compte rendu a trois rubriques", "Les refus, les constats, la réponse, sous leur nom"),
        ("La fusion attend une personne", "Le bouton reste à vous, même quand tout est vert"),
    ], hauteur=48, pas=60)
    return d


# ---------------------------------------------------------------------------
# Jalon VIII
# ---------------------------------------------------------------------------

def vcu_trois_epreuves_du_jalon() -> Dessin:
    d = _cadre(900, 400, "Trois épreuves qui prouvent la chaîne, en un quart d'heure",
               "Chacune se demande à l'agent en français, et se constate sur la page de la demande de fusion.")
    colonnes = [(240, "s1", False, True), (290, "trait", False, False), (286, "attenue", True, False)]
    _rangees(d, 80, colonnes, [
        ("L'épreuve", "Ce que vous demandez", "Ce que vous constatez"),
        ("La porte serveur tient", "une fausse clé enregistrée|en sautant les crochets", "la vérification passe|au rouge, clé nommée"),
        ("La rangée vide se mesure", "retirer une vérification|d'autorisation, sur une branche", "ce qui l'attrape :|un test, la relecture, personne"),
        ("Le commit reste rapide", "un commit ordinaire,|chronomètre en main", "quelques secondes,|sinon un crochet à déplacer"),
    ], hauteur=62, pas=72)
    d.texte(450, 382, "Une configuration relue montre une intention ; seule une épreuve montre une porte qui tient.",
            taille=11.5, couleur="encre2")
    return d


FIGURES_VIBECODING_AUDITS = {
    "vcu-quatre-familles.svg": vcu_quatre_familles,
    "vcu-ce-que-sast-manque.svg": vcu_ce_que_sast_manque,
    "vcu-secret-dans-l-historique.svg": vcu_secret_dans_l_historique,
    "vcu-dast-boite-noire.svg": vcu_dast_boite_noire,
    "vcu-sca-arbre-de-dependances.svg": vcu_sca_arbre_de_dependances,
    "vcu-angle-mort-croise.svg": vcu_angle_mort_croise,
    "vcu-api-top-10-2023.svg": vcu_api_top_10_2023,
    "vcu-bola-un-identifiant.svg": vcu_bola_un_identifiant,
    "vcu-bfla-une-methode.svg": vcu_bfla_une_methode,
    "vcu-propriete-exposee.svg": vcu_propriete_exposee,
    "vcu-limitation-de-debit.svg": vcu_limitation_de_debit,
    "vcu-matrice-role-point-d-entree.svg": vcu_matrice_role_point_d_entree,
    "vcu-bareme-cvss-4.svg": vcu_bareme_cvss_4,
    "vcu-severite-n-est-pas-priorite.svg": vcu_severite_n_est_pas_priorite,
    "vcu-quatre-questions-du-tri.svg": vcu_quatre_questions_du_tri,
    "vcu-epss-et-kev.svg": vcu_epss_et_kev,
    "vcu-arbre-ssvc.svg": vcu_arbre_ssvc,
    "vcu-fiche-d-alerte.svg": vcu_fiche_d_alerte,
    "vcu-quatre-portes.svg": vcu_quatre_portes,
    "vcu-ou-se-place-chaque-controle.svg": vcu_ou_se_place_chaque_controle,
    "vcu-crochet-contourne.svg": vcu_crochet_contourne,
    "vcu-pre-commit-et-ci.svg": vcu_pre_commit_et_ci,
    "vcu-bloquant-ou-informatif.svg": vcu_bloquant_ou_informatif,
    "vcu-cout-du-retard.svg": vcu_cout_du_retard,
    "vcu-mode-non-interactif.svg": vcu_mode_non_interactif,
    "vcu-trois-garde-fous.svg": vcu_trois_garde_fous,
    "vcu-qui-declenche.svg": vcu_qui_declenche,
    "vcu-secret-dans-le-journal.svg": vcu_secret_dans_le_journal,
    "vcu-sortie-lisible-par-machine.svg": vcu_sortie_lisible_par_machine,
    "vcu-humain-qui-fusionne.svg": vcu_humain_qui_fusionne,
    "vcu-demande-de-relecture.svg": vcu_demande_de_relecture,
    "vcu-compte-rendu-dans-l-ordre.svg": vcu_compte_rendu_dans_l_ordre,
    "vcu-verifier-le-travail-de-relecture.svg": vcu_verifier_le_travail_de_relecture,
    "vcu-demande-deux-modes-de-secrets.svg": vcu_demande_deux_modes_de_secrets,
    "vcu-demande-balayage-de-base.svg": vcu_demande_balayage_de_base,
    "vcu-matrice-jouee-par-l-agent.svg": vcu_matrice_jouee_par_l_agent,
    "vcu-ce-qui-se-delegue-dans-le-tri.svg": vcu_ce_qui_se_delegue_dans_le_tri,
    "vcu-demande-de-crochets.svg": vcu_demande_de_crochets,
    "vcu-epreuve-de-contournement.svg": vcu_epreuve_de_contournement,
    "vcu-trois-epreuves-du-jalon.svg": vcu_trois_epreuves_du_jalon,
}
