"""Figures de Vibecoding IV : construire l'application, du dépôt initialisé au serveur MCP.

Suite de `figures_vibecoding_ecrans`, qui porte le bloc 2 de la partie III. Séparées parce que
la partie IV n'avance plus des faits de littérature produit mais des faits d'outillage : une
norme HTTP, un manuel de base de données, une spécification de protocole. Ces sources portent
des numéros de version et des dates, et elles bougent.

Faits relevés le 9 décembre 2026 dans leurs sources primaires, à relire si ces sources changent :

- `vca_config_par_environnement` : The Twelve-Factor App, facteur III, 12factor.net/config.
  Trois éléments relevés sur la page : « The twelve-factor app stores config in environment
  variables » ; le test « whether the codebase could be made open source at any moment, without
  compromising any credentials » ; et, au sujet des fichiers de configuration, « it's easy to
  mistakenly check in a config file to the repo ». Le partage entre configuration et constantes du
  métier est une lecture de ce cours, et n'est pas présenté comme venant de la page.
- `vca_dependances_declarees` : The Twelve-Factor App, facteur II, 12factor.net/dependencies.
  « A twelve-factor app never relies on implicit existence of system-wide packages », et
  « One benefit of explicit dependency declaration is that it simplifies setup for developers
  new to the app », un nouvel arrivant n'ayant besoin que du langage et de son gestionnaire de
  dépendances pour tout installer par une commande de construction déterministe. Le fichier
  `pyproject.toml` et ses tables `[build-system]`, `[project]`, `[dependency-groups]` et `[tool]` :
  packaging.python.org/en/latest/guides/writing-pyproject-toml.
- `vca_par_domaine_ou_par_couche` et `vca_monolithe_modulaire` : Martin Fowler,
  martinfowler.com/bliki/PresentationDomainDataLayering.html, qui recommande de ne garder le
  découpage présentation / domaine / données qu'à petite granularité et, au delà, de
  « split your top level into domain oriented modules which are internally layered » ;
  martinfowler.com/bliki/MonolithFirst.html, où les microservices « only work well if you come
  up with good, stable boundaries between the services » et où « even experienced architects
  working in familiar domains have great difficulty getting boundaries right at the beginning ».
- `vca_sens_des_dependances` : Alistair Cockburn, alistair.cockburn.us/hexagonal-architecture.
  Intention déclarée : « Allow an application to equally be driven by users, programs, automated
  test or batch scripts, and to be developed and tested in isolation from its eventual run-time
  devices and databases ». « A port identifies a purposeful conversation ».
- `vca_quatre_contraintes` : PostgreSQL, documentation courante, postgresql.org/docs/current/ddl-constraints.html.
  « Data types are a way to limit the kind of data that can be stored in a table. For many
  applications, however, the constraint they provide is too coarse ». Une contrainte unique
  laisse passer les doublons sur colonne nulle, sauf `NULLS NOT DISTINCT`. Une clé étrangère
  « maintains the referential integrity between two related tables ».
- `vca_montant_exact` : PostgreSQL, postgresql.org/docs/current/datatype-numeric.html. Le type
  `numeric` « is especially recommended for storing monetary amounts and other quantities where
  exactness is required » ; `real` et `double precision` « are inexact, variable-precision
  numeric types » et « Comparing two floating-point values for equality might not always work
  as expected ».
- `vca_cles_etrangeres_eteintes` : SQLite, sqlite.org/foreignkeys.html. « Foreign key constraints
  are disabled by default (for backwards compatibility), so must be enabled separately for each
  database connection », par `PRAGMA foreign_keys = ON`.
- `vca_migration_en_trois_temps` : PostgreSQL, postgresql.org/docs/current/sql-altertable.html.
  `ALTER TABLE` prend un verrou `ACCESS EXCLUSIVE` sauf mention contraire ; « If no column
  constraints are specified, NULL is used as the DEFAULT » ; « SET NOT NULL may only be applied to
  a column provided none of the records in the table contain a NULL value for the column » ;
  « Adding a CHECK or NOT NULL constraint requires scanning the table to verify that existing rows
  meet the constraint, but does not require a table rewrite » ; ajouter une colonne avec un défaut
  non volatil ne réécrit pas la table, un défaut volatil la réécrit. La page ne décrit pas le
  comportement de `ADD COLUMN ... NOT NULL` sur une table non vide, et la séance ne l'affirme donc
  pas. Journal versionné des migrations :
  docs.djangoproject.com/en/stable/topics/migrations, « You should think of migrations as a
  version control system for your database schema ».
- `vca_codes_qui_tranchent` : RFC 9110, rfc-editor.org/rfc/rfc9110.html, section 15.5.
  400 : « the server cannot or will not process the request due to something that is perceived
  to be a client error ». 403 : « the server understood the request but refuses to fulfill it ».
  404 : « the origin server did not find a current representation [...] or is not willing to
  disclose that one exists » ; un serveur qui veut cacher l'existence d'une ressource interdite
  « MAY instead respond with a status code of 404 ». 409 : « a conflict with the current state
  of the target resource », et « the server SHOULD generate content that includes enough
  information for a user to recognize the source of the conflict ». 422 : « the server
  understands the content type of the request content [...] and the syntax of the request
  content is correct, but it was unable to process the contained instructions ».
- `vca_erreur_en_contrat` : RFC 9457, « Problem Details for HTTP APIs », juillet 2023, qui rend
  obsolète la RFC 7807. Membres : `type`, `status`, `title`, `detail`, `instance`. Section 3.2 :
  « Problem type definitions MAY extend the problem details object with additional members that are
  specific to that problem type », et « Clients consuming problem details MUST ignore any such
  extensions that they don't recognize ».
- `vca_contrat_openapi` : OpenAPI Specification 3.2.1, publiée le 10 septembre 2026,
  spec.openapis.org/oas/latest.html. Elle « defines a standard, language-agnostic interface to
  HTTP APIs » que l'on peut comprendre « without access to source code, documentation, or
  through network traffic inspection ».
- `vca_droit_a_chaque_requete` : OWASP, Authorization Cheat Sheet. « Permission should be
  validated correctly on every request » ; « Validating permissions correctly on just the
  majority of requests is insufficient » ; « Developers must never rely on client-side access
  control checks » ; « For security purposes an application should be configured to deny access
  by default ». OWASP, Input Validation Cheat Sheet, dont la séance reprend le sens et non la
  lettre : la validation côté client est contournable et sert au retour immédiat, la validation se
  fait sur le serveur même quand le navigateur contrôle les mêmes champs, et l'on définit ce que
  l'application accepte plutôt que de chercher à reconnaître toute chaîne malveillante.
- `vca_formulaire_qui_dit_l_erreur`, `vca_message_d_etat`, `vca_saisie_conservee` : WCAG 2.2,
  w3.org/TR/WCAG22. 3.3.2 Labels or Instructions, niveau A, « Labels or instructions are provided
  when content requires user input ». 3.3.1 Error Identification, niveau A : l'élément fautif est
  identifié et « the error is described to the user in text ». 4.1.3 Status Messages, niveau AA :
  les messages d'état sont déterminables par programme « such that they can be presented to the
  user by assistive technologies without receiving focus ». 3.3.3 Error Suggestion, niveau AA :
  « If an input error is automatically detected and suggestions for correction are known », alors
  « the suggestions are provided to the user, unless it would jeopardize the security or purpose of
  the content ».
- `vca_bouton_envoyer` : Nielsen Norman Group, « Response Times: The 3 Important Limits »,
  nngroup.com/articles/response-times-3-important-limits. 0,1 s « about the limit for having the
  user feel that the system is reacting instantaneously » ; 1 s « the limit for the user's flow
  of thought to stay uninterrupted » ; 10 s « the limit for keeping the user's attention focused
  on the dialogue ».
- `vca_mcp_revision_et_transports` : Model Context Protocol, modelcontextprotocol.io, révision
  2026-07-28. Deux transports normalisés : stdio, « newline-delimited messages over the standard
  streams of a client-launched subprocess », et Streamable HTTP, « each message is an HTTP POST
  to a single MCP endpoint ». Messages JSON-RPC 2.0, encodés en UTF-8. Le cycle de vie du
  sous-processus n'est pas décrit par cette page, et la figure ne l'affirme donc pas.
- `vca_trois_portees_mcp` : documentation de Claude Code, code.claude.com/docs/en/mcp. Trois
  portées : `local` (défaut, stockée dans `~/.claude.json`), `project` (fichier `.mcp.json` à la
  racine, partagé par le dépôt), `user` (tous les projets). Transport `sse` donné pour déprécié,
  « Use HTTP servers instead, where available ».
- `vca_avant_d_installer_un_serveur` et `vca_ce_qu_un_serveur_ajoute` : spécification MCP,
  section Security and Trust & Safety : « descriptions of tool behavior such as annotations
  should be considered untrusted, unless obtained from a trusted server », et « Hosts must obtain
  explicit user consent before invoking any tool ». Documentation de Claude Code,
  code.claude.com/docs/en/security : « Anthropic reviews connectors against its listing criteria
  [...] but does not security-audit or manage any MCP server » ; code.claude.com/docs/en/mcp :
  « Verify you trust each server before connecting it. Servers that fetch external content can
  expose you to prompt injection risk ».
"""
from trousse import Dessin


# ---------------------------------------------------------------------------
# Séance 01 — Initialiser le dépôt, les scripts et la configuration
# ---------------------------------------------------------------------------

def vca_premiere_heure_du_depot() -> Dessin:
    d = Dessin(900, 420, "La première heure décide de toutes les suivantes")
    d.texte(450, 30, "La première heure décide de toutes les suivantes", taille=16, gras=True)
    d.texte(450, 52, "Ce qui est posé avant le premier fichier de code ne se repose jamais ensuite.",
            taille=12, couleur="encre2")
    rangs = [
        ("Avant", "le dépôt, le fichier d'instructions, les scripts", "une heure", "s1"),
        ("Pendant", "l'agent écrit, vous relisez chaque lot", "des jours", "s2"),
        ("Après", "remettre de l'ordre dans ce qui a grossi", "des semaines", "critique"),
    ]
    y = 84
    for quand, quoi, duree, teinte in rangs:
        d.boite(30, y, 160, 66, teinte=teinte, rayon=8)
        d.texte(110, y + 40, quand, taille=15, gras=True)
        d.boite(204, y, 460, 66, teinte="trait", rayon=6)
        d.texte(434, y + 40, quoi, taille=12, couleur="encre")
        d.boite(678, y, 192, 66, teinte="attenue", rayon=6, tirets=True)
        d.texte(774, y + 40, duree, taille=12, couleur="encre2")
        y += 80
    d.boite(30, 326, 840, 64, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 350, "Un dépôt vide ne reste vide qu'une fois", taille=13, gras=True)
    d.texte(450, 374, "Le premier squelette que l'agent produit devient la norme de tous les suivants.",
            taille=12, couleur="encre2")
    d.texte(450, 410, "Vous payez l'heure maintenant, ou les semaines plus tard.",
            taille=12, couleur="encre2")
    return d


def vca_config_par_environnement() -> Dessin:
    d = Dessin(900, 430, "La configuration vit dans l'environnement, pas dans le code")
    d.texte(450, 30, "La configuration vit dans l'environnement, pas dans le code",
            taille=16, gras=True)
    d.texte(450, 52, "The Twelve-Factor App, facteur III : « stores config in environment variables »",
            taille=11, couleur="encre2")
    d.boite(30, 82, 400, 170, teinte="bon", rayon=8)
    d.texte(230, 108, "Ce qui change d'un poste à l'autre", taille=13, gras=True)
    d.lignes_de_texte(230, 140, [
        "l'adresse de la base de données",
        "les identifiants et les clés",
        "l'adresse du service de paiement",
        "le niveau de journalisation",
    ], taille=11, couleur="encre2")
    d.boite(470, 82, 400, 170, teinte="s1", rayon=8)
    d.texte(670, 108, "Ce qui reste dans le dépôt", taille=13, gras=True)
    d.lignes_de_texte(670, 140, [
        "le code, identique partout",
        "un fichier d'exemple sans valeur",
        "la liste des variables attendues",
        "le refus de démarrer si l'une manque",
    ], taille=11, couleur="encre2")
    d.boite(30, 268, 840, 66, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 292, "Le test que la page propose, et qui tranche seul", taille=13, gras=True)
    d.texte(450, 316, "Le dépôt pourrait-il devenir public à l'instant sans livrer un seul identifiant ?",
            taille=12, couleur="encre2")
    d.boite(30, 348, 840, 70, teinte="critique", rayon=8)
    d.texte(450, 372, "Le piège que l'agent fait vraiment", taille=13, gras=True)
    d.texte(450, 396, "Il écrit une valeur de repli dans le code pour que la commande marche tout de suite.",
            taille=12, couleur="encre2")
    return d


def vca_trois_scripts() -> Dessin:
    d = Dessin(900, 400, "Trois commandes nommées, et l'agent cesse d'en inventer")
    d.texte(450, 30, "Trois commandes nommées, et l'agent cesse d'en inventer", taille=16, gras=True)
    d.texte(450, 52, "Elles s'écrivent une fois, elles se lisent dans le fichier d'instructions.",
            taille=12, couleur="encre2")
    scripts = [
        ("Installer", "une seule commande, depuis un poste neuf", "s1"),
        ("Lancer", "l'application démarre, ou dit pourquoi non", "s2"),
        ("Tester", "la suite tourne, et le code de sortie compte", "s3"),
    ]
    y = 84
    for nom, quoi, teinte in scripts:
        d.boite(30, y, 190, 62, teinte=teinte, rayon=8)
        d.texte(125, y + 38, nom, taille=15, gras=True)
        d.boite(234, y, 636, 62, teinte="trait", rayon=6)
        d.texte(552, y + 38, quoi, taille=12, couleur="encre")
        y += 76
    d.boite(30, 316, 840, 70, teinte="critique", rayon=8)
    d.texte(450, 340, "Sans ces trois lignes, l'agent devine à chaque session", taille=13, gras=True)
    d.texte(450, 364, "Il essaie une commande, puis une autre, et finit par en inventer une qui passe.",
            taille=12, couleur="encre2")
    return d


def vca_dependances_declarees() -> Dessin:
    d = Dessin(900, 410, "Une dépendance se déclare, sinon elle se découvre en production")
    d.texte(450, 30, "Une dépendance se déclare, sinon elle se découvre en production",
            taille=16, gras=True)
    d.texte(450, 52, "Facteur II : « never relies on implicit existence of system-wide packages »",
            taille=11, couleur="encre2")
    d.boite(30, 82, 270, 120, teinte="s1", rayon=8)
    d.texte(165, 108, "Déclarer", taille=14, gras=True)
    d.lignes_de_texte(165, 136, ["un fichier liste tout,", "exactement, sans rien", "supposer du poste"],
                      taille=11, couleur="encre2")
    d.boite(315, 82, 270, 120, teinte="s2", rayon=8)
    d.texte(450, 108, "Isoler", taille=14, gras=True)
    d.lignes_de_texte(450, 136, ["rien du système ne", "rentre par hasard dans", "l'exécution"],
                      taille=11, couleur="encre2")
    d.boite(600, 82, 270, 120, teinte="s3", rayon=8)
    d.texte(735, 108, "Reproduire", taille=14, gras=True)
    d.lignes_de_texte(735, 136, ["une commande de", "construction déterministe,", "et rien d'autre à savoir"],
                      taille=11, couleur="encre2")
    d.boite(30, 218, 840, 76, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 242, "En Python, un seul fichier porte la déclaration", taille=13, gras=True)
    d.texte(450, 266, "pyproject.toml, et ses tables build-system, project, dependency-groups et tool.",
            taille=12, couleur="encre2")
    d.texte(450, 286, "Un outil tiers y range sa propre configuration sous tool, au lieu d'un fichier de plus.",
            taille=11, couleur="encre2")
    d.boite(30, 308, 840, 88, teinte="critique", rayon=8)
    d.texte(450, 332, "Le piège que l'agent fait vraiment", taille=13, gras=True)
    d.lignes_de_texte(450, 358, [
        "Il importe une bibliothèque sans l'ajouter nulle part, parce qu'elle est déjà sur votre poste.",
        "Le prochain poste, et la chaîne d'intégration, tombent sur un import introuvable.",
    ], taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 02 — Une architecture proportionnée
# ---------------------------------------------------------------------------

def vca_par_domaine_ou_par_couche() -> Dessin:
    d = Dessin(900, 430, "Ranger par couche, ou ranger par domaine")
    d.texte(450, 30, "Ranger par couche, ou ranger par domaine", taille=16, gras=True)
    d.texte(450, 52, "La même application, deux arborescences, et deux façons de la lire.",
            taille=12, couleur="encre2")
    d.boite(30, 82, 400, 200, teinte="attention", rayon=8, tirets=True)
    d.texte(230, 108, "Par couche", taille=14, gras=True)
    d.lignes_de_texte(230, 138, [
        "ecrans/ : tous les écrans",
        "api/ : toutes les routes",
        "base/ : toutes les tables",
    ], taille=11, couleur="encre2")
    d.texte(230, 206, "Une seule fonctionnalité", taille=12, gras=True)
    d.texte(230, 228, "touche les trois dossiers,", taille=11, couleur="encre2")
    d.texte(230, 246, "et chacun grossit sans fin.", taille=11, couleur="encre2")
    d.boite(470, 82, 400, 200, teinte="bon", rayon=8)
    d.texte(670, 108, "Par domaine", taille=14, gras=True)
    d.lignes_de_texte(670, 138, [
        "ventes/ : écran, route, table",
        "cloture/ : écran, route, table",
        "comptes/ : écran, route, table",
    ], taille=11, couleur="encre2")
    d.texte(670, 206, "Une fonctionnalité tient", taille=12, gras=True)
    d.texte(670, 228, "dans un dossier, et le", taille=11, couleur="encre2")
    d.texte(670, 246, "dossier se lit en entier.", taille=11, couleur="encre2")
    d.boite(30, 298, 840, 60, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 322, "Le découpage par couche n'est pas une faute, c'est une échelle",
            taille=13, gras=True)
    d.texte(450, 344, "Il tient tant que le dossier se lit d'un coup. Au delà, le domaine passe devant.",
            taille=11, couleur="encre2")
    d.boite(30, 370, 840, 56, teinte="critique", rayon=8)
    d.texte(450, 394, "L'agent range par couche par défaut, parce que c'est ce qu'il a le plus vu.",
            taille=12, gras=True)
    d.texte(450, 416, "Si vous ne dites rien, vous obtiendrez trois dossiers qui grossissent ensemble.",
            taille=11, couleur="encre2")
    return d


def vca_sens_des_dependances() -> Dessin:
    d = Dessin(900, 400, "Le sens des flèches, et la seule règle qui tient")
    d.texte(450, 30, "Le sens des flèches, et la seule règle qui tient", taille=16, gras=True)
    d.texte(450, 52, "Les bords dépendent du centre. Le centre ne connaît aucun bord.",
            taille=12, couleur="encre2")
    d.boite(40, 92, 200, 76, teinte="s1", rayon=8)
    d.texte(140, 122, "Écran", taille=14, gras=True)
    d.texte(140, 146, "recueille et affiche", taille=11, couleur="encre2")
    d.boite(350, 92, 200, 76, teinte="bon", rayon=8)
    d.texte(450, 122, "Domaine", taille=14, gras=True)
    d.texte(450, 146, "décide et refuse", taille=11, couleur="encre2")
    d.boite(660, 92, 200, 76, teinte="s3", rayon=8)
    d.texte(760, 122, "Base", taille=14, gras=True)
    d.texte(760, 146, "garde et retrouve", taille=11, couleur="encre2")
    d.fleche(240, 130, 350, 130, teinte="s1")
    d.fleche(660, 130, 550, 130, teinte="s3")
    d.boite(30, 190, 840, 70, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 214, "L'intention du patron des ports et adaptateurs, telle qu'elle est écrite",
            taille=13, gras=True)
    d.texte(450, 238, "Mener l'application par un humain, un programme, un test ou un script, sans la changer.",
            taille=11, couleur="encre2")
    d.boite(30, 274, 840, 56, teinte="s2", rayon=8)
    d.texte(450, 298, "Le contrôle qui ne demande aucun outil", taille=13, gras=True)
    d.texte(450, 320, "Cherchez le nom de votre base dans le dossier du domaine. S'il y est, la règle est rompue.",
            taille=11, couleur="encre2")
    d.boite(30, 342, 840, 50, teinte="critique", rayon=8)
    d.texte(450, 372, "Une flèche qui part du domaine rend le domaine intestable sans base.",
            taille=12, gras=True)
    return d


def vca_separation_qui_paie() -> Dessin:
    d = Dessin(900, 390, "Quand la séparation paie son coût, et quand elle le fait perdre")
    d.texte(450, 30, "Quand la séparation paie son coût, et quand elle le fait perdre",
            taille=16, gras=True)
    d.texte(450, 52, "Chaque frontière coûte un fichier, un appel et une relecture de plus.",
            taille=12, couleur="encre2")
    cas = [
        ("Elle paie", "la règle est appelée par deux portes différentes", "bon"),
        ("Elle paie", "le métier doit se tester sans base ni réseau", "bon"),
        ("Elle paie", "la pièce extérieure changera, et on le sait déjà", "bon"),
        ("Elle coûte", "une seule porte, un seul usage, aucun test en attente", "critique"),
    ]
    y = 84
    for verdict, quoi, teinte in cas:
        d.boite(30, y, 160, 54, teinte=teinte, rayon=6)
        d.texte(110, y + 32, verdict, taille=13, gras=True)
        d.boite(204, y, 666, 54, teinte="trait", rayon=6)
        d.texte(537, y + 32, quoi, taille=12, couleur="encre")
        y += 66
    d.boite(30, 348, 840, 36, teinte="attenue", rayon=6, tirets=True)
    d.texte(450, 371, "Une couche ajoutée « au cas où » est une dette payée d'avance pour un besoin incertain.",
            taille=12, couleur="encre2")
    return d


def vca_monolithe_modulaire() -> Dessin:
    d = Dessin(900, 400, "Un seul programme, des modules nets : ce que ce cours construit")
    d.texte(450, 30, "Un seul programme, des modules nets : ce que ce cours construit",
            taille=16, gras=True)
    d.texte(450, 52, "Le découpage en services se décide après, quand les frontières sont connues.",
            taille=12, couleur="encre2")
    d.boite(30, 84, 400, 150, teinte="bon", rayon=8)
    d.texte(230, 110, "Monolithe modulaire", taille=14, gras=True)
    d.lignes_de_texte(230, 140, [
        "un déploiement, une base",
        "des modules aux bords écrits",
        "un déplacement de code suffit",
        "à corriger une frontière fausse",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 150, teinte="attention", rayon=8, tirets=True)
    d.texte(670, 110, "Services séparés d'emblée", taille=14, gras=True)
    d.lignes_de_texte(670, 140, [
        "autant de déploiements",
        "des bords figés dans le réseau",
        "corriger une frontière fausse",
        "devient un chantier",
    ], taille=11, couleur="encre2")
    d.boite(30, 252, 840, 64, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 276, "Le constat publié, et qui vaut pour vous", taille=13, gras=True)
    d.texte(450, 300, "Même des architectes chevronnés, en domaine connu, placent mal les frontières au début.",
            taille=11, couleur="encre2")
    d.boite(30, 330, 840, 60, teinte="critique", rayon=8)
    d.texte(450, 354, "Demandez une architecture à un agent et il proposera volontiers des services",
            taille=13, gras=True)
    d.texte(450, 378, "Elle est plausible, elle est documentée partout, et elle est hors de proportion ici.",
            taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 03 — Modèle de données, contraintes et migrations
# ---------------------------------------------------------------------------

def vca_quatre_contraintes() -> Dessin:
    d = Dessin(900, 420, "Quatre contraintes, et la règle qu'aucune ne remplace")
    d.texte(450, 30, "Quatre contraintes, et la règle qu'aucune ne remplace", taille=16, gras=True)
    d.texte(450, 52, "Un type dit la forme de la donnée ; une contrainte dit ce qui est permis.",
            taille=12, couleur="encre2")
    lignes = [
        ("NOT NULL", "la valeur est obligatoire", "un article sans prix n'entre pas", "s1"),
        ("UNIQUE", "pas deux fois la même", "un code article ne se répète pas", "s2"),
        ("CHECK", "une condition à respecter", "une quantité vendue reste positive", "s3"),
        ("REFERENCES", "la ligne visée existe", "une vente pointe un article réel", "bon"),
    ]
    y = 82
    for nom, quoi, exemple, teinte in lignes:
        d.boite(30, y, 160, 56, teinte=teinte, rayon=6)
        d.texte(110, y + 33, nom, taille=13, gras=True)
        d.boite(204, y, 250, 56, teinte="trait", rayon=6)
        d.texte(329, y + 33, quoi, taille=12, couleur="encre")
        d.boite(468, y, 402, 56, teinte="attenue", rayon=6, tirets=True)
        d.texte(669, y + 33, exemple, taille=12, couleur="encre2")
        y += 68
    d.boite(30, 356, 840, 58, teinte="critique", rayon=8)
    d.texte(450, 380, "Une contrainte unique laisse passer les doublons sur colonne nulle",
            taille=13, gras=True)
    d.texte(450, 402, "Deux valeurs nulles ne sont pas comparées égales : le doublon entre sans un mot.",
            taille=11, couleur="encre2")
    return d


def vca_montant_exact() -> Dessin:
    d = Dessin(900, 390, "Un montant ne se range pas dans un flottant")
    d.texte(450, 30, "Un montant ne se range pas dans un flottant", taille=16, gras=True)
    d.texte(450, 52, "Le manuel de PostgreSQL le dit en une phrase, et il nomme le type à prendre.",
            taille=12, couleur="encre2")
    d.boite(30, 84, 400, 140, teinte="critique", rayon=8)
    d.texte(230, 110, "double precision", taille=14, gras=True)
    d.lignes_de_texte(230, 140, [
        "« inexact, variable-precision »",
        "certaines valeurs sont stockées",
        "approchées, et l'égalité de deux",
        "nombres peut ne pas tenir",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 140, teinte="bon", rayon=8)
    d.texte(670, 110, "numeric", taille=14, gras=True)
    d.lignes_de_texte(670, 140, [
        "« especially recommended for",
        "storing monetary amounts »",
        "les additions et soustractions",
        "rendent un résultat exact",
    ], taille=11, couleur="encre2")
    d.boite(30, 242, 840, 64, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 266, "Ce que cela change à la caisse de la pharmacie", taille=13, gras=True)
    d.texte(450, 290, "Un écart d'un franc par clôture, invisible au test, et constaté au cahier du soir.",
            taille=11, couleur="encre2")
    d.boite(30, 320, 840, 62, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 344, "Le piège que l'agent fait vraiment", taille=13, gras=True)
    d.texte(450, 368, "Il choisit un flottant pour un prix, parce que c'est le type que le langage offre d'abord.",
            taille=11, couleur="encre2")
    return d


def vca_cles_etrangeres_eteintes() -> Dessin:
    d = Dessin(900, 400, "Sur SQLite, les clés étrangères sont éteintes au démarrage")
    d.texte(450, 30, "Sur SQLite, les clés étrangères sont éteintes au démarrage",
            taille=16, gras=True)
    d.texte(450, 52, "Le manuel l'écrit : désactivées par défaut, pour compatibilité ascendante.",
            taille=12, couleur="encre2")
    etapes = [
        ("Vous écrivez", "REFERENCES dans la table", "la contrainte est déclarée", "s1"),
        ("La base accepte", "la déclaration est valide", "et elle ne vérifie rien", "attention"),
        ("Vous insérez", "une vente sans article", "elle passe sans erreur", "critique"),
        ("La parade", "PRAGMA foreign_keys = ON", "sur chaque connexion ouverte", "bon"),
    ]
    y = 84
    for quand, quoi, effet, teinte in etapes:
        d.boite(30, y, 180, 58, teinte=teinte, rayon=6)
        d.texte(120, y + 34, quand, taille=13, gras=True)
        d.boite(224, y, 290, 58, teinte="trait", rayon=6)
        d.texte(369, y + 34, quoi, taille=12, couleur="encre")
        d.boite(528, y, 342, 58, teinte="attenue", rayon=6, tirets=True)
        d.texte(699, y + 34, effet, taille=12, couleur="encre2")
        y += 70
    d.boite(30, 364, 840, 32, teinte="critique", rayon=6)
    d.texte(450, 385, "Le réglage vaut par connexion : il se repose à chaque ouverture, sans exception.",
            taille=12, gras=True)
    return d


def vca_migration_en_trois_temps() -> Dessin:
    d = Dessin(900, 420, "Ajouter une colonne obligatoire se fait en trois temps")
    d.texte(450, 30, "Ajouter une colonne obligatoire se fait en trois temps", taille=16, gras=True)
    d.texte(450, 52, "Sans défaut, les lignes existantes reçoivent NULL, et la contrainte est alors refusée.",
            taille=11, couleur="encre2")
    temps = [
        ("1", "Ajouter la colonne, nullable", "aucune ligne existante n'est fautive", "s1"),
        ("2", "Remplir les lignes anciennes", "le code écrit déjà la valeur pour les neuves", "s2"),
        ("3", "Poser la contrainte NOT NULL", "la table est parcourue, pas réécrite", "bon"),
    ]
    y = 84
    for num, quoi, pourquoi, teinte in temps:
        d.boite(30, y, 70, 68, teinte=teinte, rayon=8)
        d.texte(65, y + 44, num, taille=22, gras=True)
        d.boite(114, y, 330, 68, teinte="trait", rayon=6)
        d.texte(279, y + 42, quoi, taille=12, couleur="encre")
        d.boite(458, y, 412, 68, teinte="attenue", rayon=6, tirets=True)
        d.texte(664, y + 42, pourquoi, taille=12, couleur="encre2")
        y += 82
    d.boite(30, 332, 840, 58, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 356, "Une migration prend un verrou exclusif sur la table", taille=13, gras=True)
    d.texte(450, 378, "Elle se mesure donc en secondes de blocage, pas seulement en lignes de code.",
            taille=11, couleur="encre2")
    d.texte(450, 410, "Une migration est un journal versionné du schéma, relu comme du code.",
            taille=12, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 04 — API, validation côté serveur, erreurs et contrats
# ---------------------------------------------------------------------------

def vca_codes_qui_tranchent() -> Dessin:
    d = Dessin(900, 450, "Cinq codes de refus, et ce que la norme leur fait dire")
    d.texte(450, 30, "Cinq codes de refus, et ce que la norme leur fait dire", taille=16, gras=True)
    d.texte(450, 52, "RFC 9110, section 15.5 : les définitions sont courtes et elles départagent.",
            taille=11, couleur="encre2")
    codes = [
        ("400", "Requête mal formée", "une faute perçue du côté de l'appelant", "s1"),
        ("403", "Compris, mais refusé", "le serveur a compris et ne le fera pas", "s2"),
        ("404", "Rien à cette adresse", "ou rien qu'il accepte de reconnaître", "s3"),
        ("409", "Conflit avec l'état", "et le corps doit dire d'où vient le conflit", "attention"),
        ("422", "Syntaxe bonne, sens faux", "il comprend le format, pas la demande", "critique"),
    ]
    y = 80
    for code, quoi, norme, teinte in codes:
        d.boite(30, y, 110, 58, teinte=teinte, rayon=8)
        d.texte(85, y + 36, code, taille=18, gras=True)
        d.boite(154, y, 260, 58, teinte="trait", rayon=6)
        d.texte(284, y + 35, quoi, taille=12, couleur="encre")
        d.boite(428, y, 442, 58, teinte="attenue", rayon=6, tirets=True)
        d.texte(649, y + 35, norme, taille=12, couleur="encre2")
        y += 70
    d.texte(450, 440, "Un serveur qui veut cacher l'existence d'une ressource interdite peut répondre 404.",
            taille=12, couleur="encre2")
    return d


def vca_erreur_en_contrat() -> Dessin:
    d = Dessin(900, 410, "Une erreur d'API est un contrat, et il existe déjà")
    d.texte(450, 30, "Une erreur d'API est un contrat, et il existe déjà", taille=16, gras=True)
    d.texte(450, 52, "RFC 9457, « Problem Details for HTTP APIs », juillet 2023, qui remplace la RFC 7807",
            taille=11, couleur="encre2")
    membres = [
        ("type", "une adresse qui identifie le type de problème", "s1"),
        ("status", "le code HTTP produit pour cette occurrence", "s2"),
        ("title", "un résumé court et lisible du type", "s3"),
        ("detail", "l'explication propre à cette occurrence", "bon"),
        ("instance", "une adresse qui identifie cette occurrence", "attenue"),
    ]
    y = 82
    for nom, quoi, teinte in membres:
        d.boite(30, y, 180, 48, teinte=teinte, rayon=6)
        d.texte(120, y + 30, nom, taille=13, gras=True)
        d.boite(224, y, 646, 48, teinte="trait", rayon=6)
        d.texte(547, y + 30, quoi, taille=12, couleur="encre")
        y += 58
    d.boite(30, 374, 840, 32, teinte="critique", rayon=6)
    d.texte(450, 395, "Sans contrat, chaque erreur a sa forme, et l'écran les traite une par une.",
            taille=12, gras=True)
    return d


def vca_contrat_openapi() -> Dessin:
    d = Dessin(900, 400, "Le contrat se lit sans ouvrir le code")
    d.texte(450, 30, "Le contrat se lit sans ouvrir le code", taille=16, gras=True)
    d.texte(450, 52, "OpenAPI 3.2.1, publiée le 10 septembre 2026", taille=11, couleur="encre2")
    d.boite(30, 84, 400, 150, teinte="bon", rayon=8)
    d.texte(230, 110, "Ce que le contrat porte", taille=14, gras=True)
    d.lignes_de_texte(230, 140, [
        "les chemins et les méthodes",
        "la forme de chaque entrée",
        "la forme de chaque réponse",
        "les codes de refus possibles",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 150, teinte="attention", rayon=8, tirets=True)
    d.texte(670, 110, "Ce qu'il ne porte pas", taille=14, gras=True)
    d.lignes_de_texte(670, 140, [
        "les règles métier appliquées",
        "qui a le droit d'appeler quoi",
        "ce qui se passe en cas de panne",
        "la vraie durée d'une réponse",
    ], taille=11, couleur="encre2")
    d.boite(30, 252, 840, 62, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 276, "Ce que la spécification revendique, et qui est son seul intérêt",
            taille=13, gras=True)
    d.texte(450, 298, "Comprendre un service sans son code source, sa documentation, ni l'écoute du réseau.",
            taille=11, couleur="encre2")
    d.boite(30, 328, 840, 62, teinte="critique", rayon=8)
    d.texte(450, 352, "Un contrat écrit après coup ne sert à rien", taille=13, gras=True)
    d.texte(450, 374, "Il recopie alors ce que le code fait, défauts compris, et ne dément plus rien.",
            taille=11, couleur="encre2")
    return d


def vca_droit_a_chaque_requete() -> Dessin:
    d = Dessin(900, 410, "Le droit se vérifie à chaque requête, et du côté serveur")
    d.texte(450, 30, "Le droit se vérifie à chaque requête, et du côté serveur", taille=16, gras=True)
    d.texte(450, 52, "OWASP : valider la permission sur la majorité des requêtes ne suffit pas.",
            taille=12, couleur="encre2")
    d.boite(30, 84, 400, 152, teinte="critique", rayon=8)
    d.texte(230, 110, "Ce qui ne protège rien", taille=14, gras=True)
    d.lignes_de_texte(230, 140, [
        "un bouton caché dans la page",
        "une adresse qu'on ne publie pas",
        "un identifiant difficile à deviner",
        "un contrôle fait au chargement",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 152, teinte="bon", rayon=8)
    d.texte(670, 110, "Ce qui protège", taille=14, gras=True)
    d.lignes_de_texte(670, 140, [
        "refus par défaut, permission à part",
        "le contrôle à l'endroit qui sert",
        "la donnée, sur chaque appel",
        "et il porte sur l'objet demandé",
    ], taille=11, couleur="encre2")
    d.boite(30, 254, 840, 66, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 278, "L'épreuve qui tient en deux minutes", taille=13, gras=True)
    d.texte(450, 302, "Changez le numéro dans l'adresse pour celui d'un autre compte, et regardez la réponse.",
            taille=11, couleur="encre2")
    d.boite(30, 334, 840, 70, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 358, "Le piège que l'agent fait vraiment", taille=13, gras=True)
    d.texte(450, 382, "Il filtre la liste par compte, puis sert la fiche sans refaire le contrôle au détail.",
            taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 05 — Interface, formulaires, navigation et états
# ---------------------------------------------------------------------------

def vca_formulaire_qui_dit_l_erreur() -> Dessin:
    d = Dessin(900, 420, "Un formulaire qui dit l'erreur, et où la norme l'exige")
    d.texte(450, 30, "Un formulaire qui dit l'erreur, et où la norme l'exige", taille=16, gras=True)
    d.texte(450, 52, "WCAG 2.2 : trois critères portent sur la saisie, et deux sont de niveau A.",
            taille=12, couleur="encre2")
    criteres = [
        ("3.3.2", "A", "Un libellé ou une consigne accompagne tout champ à remplir", "s1"),
        ("3.3.1", "A", "Le champ fautif est désigné, et l'erreur est décrite en texte", "s2"),
        ("3.3.3", "AA", "Quand une correction est connue, elle est proposée", "s3"),
    ]
    y = 84
    for num, niveau, quoi, teinte in criteres:
        d.boite(30, y, 120, 62, teinte=teinte, rayon=8)
        d.texte(90, y + 38, num, taille=16, gras=True)
        d.boite(164, y, 90, 62, teinte="trait", rayon=6)
        d.texte(209, y + 38, niveau, taille=14, gras=True)
        d.boite(268, y, 602, 62, teinte="attenue", rayon=6, tirets=True)
        d.texte(569, y + 38, quoi, taille=12, couleur="encre2")
        y += 74
    d.boite(30, 310, 840, 54, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 334, "« Erreur de saisie » ne désigne rien et ne décrit rien", taille=13, gras=True)
    d.texte(450, 356, "Le message nomme le champ, dit la règle, et laisse la valeur saisie à l'écran.",
            taille=11, couleur="encre2")
    d.boite(30, 374, 840, 42, teinte="critique", rayon=8)
    d.texte(450, 400, "Un agent dessine le champ et le bouton ; il oublie le texte du refus.",
            taille=12, gras=True)
    return d


def vca_message_d_etat() -> Dessin:
    d = Dessin(900, 390, "Ce qui change à l'écran sans que rien ne bouge")
    d.texte(450, 30, "Ce qui change à l'écran sans que rien ne bouge", taille=16, gras=True)
    d.texte(450, 52, "WCAG 2.2, critère 4.1.3 Status Messages, niveau AA", taille=11, couleur="encre2")
    d.boite(30, 82, 840, 72, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 106, "Ce que le critère demande, mot pour mot", taille=13, gras=True)
    d.lignes_de_texte(450, 130, [
        "Un message d'état est déterminable par programme, par un rôle ou une propriété,",
        "pour être présenté par une aide technique sans recevoir le focus.",
    ], taille=11, couleur="encre2")
    exemples = [
        ("« 3 articles ajoutés »", "une liste s'est allongée", "s1"),
        ("« Enregistré »", "l'action a réussi, sans page neuve", "bon"),
        ("« 2 erreurs à corriger »", "le compte des refus a changé", "critique"),
    ]
    y = 170
    for message, quand, teinte in exemples:
        d.boite(30, y, 300, 52, teinte=teinte, rayon=6)
        d.texte(180, y + 32, message, taille=13, gras=True)
        d.boite(344, y, 526, 52, teinte="trait", rayon=6)
        d.texte(607, y + 32, quand, taille=12, couleur="encre")
        y += 64
    d.boite(30, 356, 840, 30, teinte="s2", rayon=6)
    d.texte(450, 376, "Un texte qui apparaît sans être annoncé n'existe que pour qui regarde l'écran.",
            taille=12, gras=True)
    return d


def vca_saisie_conservee() -> Dessin:
    d = Dessin(900, 400, "Faire resaisir est un défaut, pas une sévérité")
    d.texte(450, 30, "Faire resaisir est un défaut, pas une sévérité", taille=16, gras=True)
    d.texte(450, 52, "Le refus revient, et la moitié du formulaire est repartie avec lui.",
            taille=12, couleur="encre2")
    d.boite(30, 84, 400, 142, teinte="critique", rayon=8)
    d.texte(230, 110, "Ce que produit un agent pressé", taille=13, gras=True)
    d.lignes_de_texte(230, 140, [
        "la page revient vierge",
        "le message est en haut, loin du champ",
        "la liste déroulante a perdu son choix",
        "le caissier recommence, client présent",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 142, teinte="bon", rayon=8)
    d.texte(670, 110, "Ce qu'on demande par écrit", taille=13, gras=True)
    d.lignes_de_texte(670, 140, [
        "chaque valeur saisie est réaffichée",
        "le message est posé contre son champ",
        "le focus va au premier champ fautif",
        "rien de déjà fourni n'est redemandé",
    ], taille=11, couleur="encre2")
    d.boite(30, 244, 840, 64, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 268, "La mesure, et elle se fait au chronomètre", taille=13, gras=True)
    d.texte(450, 292, "Comptez les champs à retaper après un refus. Au dessus de zéro, le lot n'est pas fini.",
            taille=11, couleur="encre2")
    d.boite(30, 322, 840, 64, teinte="s2", rayon=8)
    d.texte(450, 346, "Le refus du serveur ne dispense pas l'écran de son travail", taille=13, gras=True)
    d.texte(450, 370, "Valider deux fois est normal ; faire resaisir deux fois ne l'est jamais.",
            taille=11, couleur="encre2")
    return d


def vca_bouton_envoyer() -> Dessin:
    d = Dessin(900, 400, "Le bouton d'envoi a quatre états, et l'agent n'en dessine qu'un")
    d.texte(450, 30, "Le bouton d'envoi a quatre états, et l'agent n'en dessine qu'un",
            taille=16, gras=True)
    d.texte(450, 52, "Les seuils de perception sont mesurés depuis des décennies : 0,1 s, 1 s, 10 s.",
            taille=12, couleur="encre2")
    etats = [
        ("Prêt", "la saisie est complète", "le clic part", "s1"),
        ("En cours", "la demande est partie", "le bouton ne repart pas deux fois", "s2"),
        ("Réussi", "le serveur a répondu", "on dit quoi, et où l'on va ensuite", "bon"),
        ("Refusé", "le serveur a refusé", "le message vit à côté du champ", "critique"),
    ]
    y = 84
    for nom, quand, quoi, teinte in etats:
        d.boite(30, y, 150, 56, teinte=teinte, rayon=6)
        d.texte(105, y + 34, nom, taille=13, gras=True)
        d.boite(194, y, 270, 56, teinte="trait", rayon=6)
        d.texte(329, y + 34, quand, taille=12, couleur="encre")
        d.boite(478, y, 392, 56, teinte="attenue", rayon=6, tirets=True)
        d.texte(674, y + 34, quoi, taille=12, couleur="encre2")
        y += 68
    d.boite(30, 356, 840, 38, teinte="attention", rayon=6, tirets=True)
    d.texte(450, 380, "Sans l'état « en cours », un double clic crée deux ventes, et personne ne le voit.",
            taille=12, gras=True)
    return d


# ---------------------------------------------------------------------------
# Séance 06 — Serveurs MCP utiles au développement, et la règle qui les borne
# ---------------------------------------------------------------------------

def vca_mcp_revision_et_transports() -> Dessin:
    d = Dessin(900, 400, "Deux transports normalisés, et ce qu'ils changent pour vous")
    d.texte(450, 30, "Deux transports normalisés, et ce qu'ils changent pour vous",
            taille=16, gras=True)
    d.texte(450, 52, "Spécification du Model Context Protocol, révision 2026-07-28",
            taille=11, couleur="encre2")
    d.boite(30, 84, 400, 160, teinte="s1", rayon=8)
    d.texte(230, 110, "stdio", taille=15, gras=True)
    d.lignes_de_texte(230, 140, [
        "un sous-processus lancé par",
        "le client, messages séparés",
        "par des retours à la ligne",
        "c'est le client qui le lance",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 160, teinte="s2", rayon=8)
    d.texte(670, 110, "Streamable HTTP", taille=15, gras=True)
    d.lignes_de_texte(670, 140, [
        "chaque message est un POST",
        "vers une adresse unique",
        "la réponse arrive en JSON",
        "ou en flux sur la requête",
    ], taille=11, couleur="encre2")
    d.boite(30, 260, 840, 60, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 284, "Le sens du protocole est le même partout", taille=13, gras=True)
    d.texte(450, 306, "Le transport dit comment les messages voyagent, jamais ce qu'ils veulent dire.",
            taille=11, couleur="encre2")
    d.boite(30, 334, 840, 60, teinte="critique", rayon=8)
    d.texte(450, 358, "Un serveur local reste un programme qui tourne avec vos droits",
            taille=13, gras=True)
    d.texte(450, 380, "Il lit ce que vous lisez, et il écrit où vous écrivez.", taille=11, couleur="encre2")
    return d


def vca_trois_portees_mcp() -> Dessin:
    d = Dessin(900, 400, "Trois portées, et celle qui engage toute l'équipe")
    d.texte(450, 30, "Trois portées, et celle qui engage toute l'équipe", taille=16, gras=True)
    d.texte(450, 52, "Documentation de Claude Code : le choix de portée décide qui hérite du serveur.",
            taille=12, couleur="encre2")
    portees = [
        ("local", "ce projet, vous seul", "le défaut, et le bon choix pour essayer", "s1"),
        ("project", "ce projet, toute l'équipe", "fichier .mcp.json, versionné avec le code", "critique"),
        ("user", "tous vos projets, vous seul", "pratique, et invisible depuis le dépôt", "attention"),
    ]
    y = 84
    for nom, qui, quoi, teinte in portees:
        d.boite(30, y, 160, 62, teinte=teinte, rayon=8)
        d.texte(110, y + 38, nom, taille=15, gras=True)
        d.boite(204, y, 290, 62, teinte="trait", rayon=6)
        d.texte(349, y + 38, qui, taille=12, couleur="encre")
        d.boite(508, y, 362, 62, teinte="attenue", rayon=6, tirets=True)
        d.texte(689, y + 38, quoi, taille=12, couleur="encre2")
        y += 74
    d.boite(30, 310, 840, 62, teinte="s3", rayon=8)
    d.texte(450, 334, "Une portée projet se relit comme une dépendance", taille=13, gras=True)
    d.texte(450, 356, "Elle entre dans le dépôt, donc elle passe par une relecture, comme tout le reste.",
            taille=11, couleur="encre2")
    d.texte(450, 390, "Lire le fichier versionné ne montre pas tous les serveurs qu'une session peut charger.",
            taille=12, couleur="encre2")
    return d


def vca_avant_d_installer_un_serveur() -> Dessin:
    d = Dessin(900, 420, "Quatre questions avant d'installer un serveur d'outils")
    d.texte(450, 30, "Quatre questions avant d'installer un serveur d'outils", taille=16, gras=True)
    d.texte(450, 52, "Aucune ne demande de compétence rare, et aucune ne se délègue à l'agent.",
            taille=12, couleur="encre2")
    questions = [
        ("Qui le publie", "un nom, un dépôt, un historique lisible", "s1"),
        ("Ce qu'il touche", "lecture seule, ou écriture sur vos fichiers", "s2"),
        ("Ce qu'il lit dehors", "tout contenu rapporté est une donnée, pas une consigne", "critique"),
        ("Ce qu'il remplace", "si une commande suffit, le serveur ne se justifie pas", "attenue"),
    ]
    y = 84
    for quoi, pourquoi, teinte in questions:
        d.boite(30, y, 210, 58, teinte=teinte, rayon=6)
        d.texte(135, y + 35, quoi, taille=13, gras=True)
        d.boite(254, y, 616, 58, teinte="trait", rayon=6)
        d.texte(562, y + 35, pourquoi, taille=12, couleur="encre")
        y += 70
    d.boite(30, 364, 840, 52, teinte="attention", rayon=8, tirets=True)
    d.texte(450, 388, "Un annuaire vérifie une candidature, il n'audite pas la sécurité d'un serveur.",
            taille=12, gras=True)
    d.texte(450, 410, "La relecture reste à vous, à l'installation puis à chaque montée de version.",
            taille=11, couleur="encre2")
    return d


def vca_ce_qu_un_serveur_ajoute() -> Dessin:
    d = Dessin(900, 400, "Ce qu'un serveur d'outils ajoute, et ce qu'il coûte")
    d.texte(450, 30, "Ce qu'un serveur d'outils ajoute, et ce qu'il coûte", taille=16, gras=True)
    d.texte(450, 52, "Chaque outil publié occupe de la place dans le contexte, à chaque message.",
            taille=12, couleur="encre2")
    d.boite(30, 84, 400, 146, teinte="bon", rayon=8)
    d.texte(230, 110, "Ce qu'il apporte", taille=14, gras=True)
    d.lignes_de_texte(230, 140, [
        "un geste précis, décrit une fois",
        "des arguments bornés d'avance",
        "une erreur rendue au lieu d'un texte",
        "le même geste pour toute l'équipe",
    ], taille=11, couleur="encre2")
    d.boite(470, 84, 400, 146, teinte="attention", rayon=8, tirets=True)
    d.texte(670, 110, "Ce qu'il coûte", taille=14, gras=True)
    d.lignes_de_texte(670, 140, [
        "une description de plus à relire",
        "un choix de plus à chaque décision",
        "une surface d'attaque qui s'ajoute",
        "une version à suivre de plus",
    ], taille=11, couleur="encre2")
    d.boite(30, 248, 840, 64, teinte="attenue", rayon=8, tirets=True)
    d.texte(450, 272, "La règle qui borne, et qui tient en une phrase", taille=13, gras=True)
    d.texte(450, 296, "Un serveur entre quand il fait ce qu'une commande du dépôt ne sait pas faire.",
            taille=11, couleur="encre2")
    d.boite(30, 326, 840, 64, teinte="critique", rayon=8)
    d.texte(450, 350, "Un serveur branché est un programme qui tourne avec vos droits",
            taille=13, gras=True)
    d.texte(450, 374, "Vingt serveurs, ce sont vingt jeux de descriptions à relire à chaque montée de version.",
            taille=11, couleur="encre2")
    return d


FIGURES_VIBECODING_APP = {
    "vca-premiere-heure-du-depot.svg": vca_premiere_heure_du_depot,
    "vca-config-par-environnement.svg": vca_config_par_environnement,
    "vca-trois-scripts.svg": vca_trois_scripts,
    "vca-dependances-declarees.svg": vca_dependances_declarees,
    "vca-par-domaine-ou-par-couche.svg": vca_par_domaine_ou_par_couche,
    "vca-sens-des-dependances.svg": vca_sens_des_dependances,
    "vca-separation-qui-paie.svg": vca_separation_qui_paie,
    "vca-monolithe-modulaire.svg": vca_monolithe_modulaire,
    "vca-quatre-contraintes.svg": vca_quatre_contraintes,
    "vca-montant-exact.svg": vca_montant_exact,
    "vca-cles-etrangeres-eteintes.svg": vca_cles_etrangeres_eteintes,
    "vca-migration-en-trois-temps.svg": vca_migration_en_trois_temps,
    "vca-codes-qui-tranchent.svg": vca_codes_qui_tranchent,
    "vca-erreur-en-contrat.svg": vca_erreur_en_contrat,
    "vca-contrat-openapi.svg": vca_contrat_openapi,
    "vca-droit-a-chaque-requete.svg": vca_droit_a_chaque_requete,
    "vca-formulaire-qui-dit-l-erreur.svg": vca_formulaire_qui_dit_l_erreur,
    "vca-message-d-etat.svg": vca_message_d_etat,
    "vca-saisie-conservee.svg": vca_saisie_conservee,
    "vca-bouton-envoyer.svg": vca_bouton_envoyer,
    "vca-mcp-revision-et-transports.svg": vca_mcp_revision_et_transports,
    "vca-trois-portees-mcp.svg": vca_trois_portees_mcp,
    "vca-avant-d-installer-un-serveur.svg": vca_avant_d_installer_un_serveur,
    "vca-ce-qu-un-serveur-ajoute.svg": vca_ce_qu_un_serveur_ajoute,
}
