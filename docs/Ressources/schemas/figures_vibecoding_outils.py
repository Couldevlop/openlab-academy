"""Figures de Vibecoding V : mémoire de projet, skills, subagents, hooks, plugins, relecture.

Les faits dessinés ici viennent de la documentation officielle de Claude Code, relevée le
9 décembre 2026, et de deux sources publiées. La documentation de ces mécanismes bouge vite :
ce module est le premier à relire quand elle change, parce que chaque figure porte un fait daté
et non une opinion.

Relevés du 9 décembre 2026, source par source.

`code.claude.com/docs/en/memory`
- Les fichiers d'instructions sont du contexte, pas de la configuration appliquée : « Claude
  treats CLAUDE.md files and auto memory as context. They aren't enforced configuration. »
- Ils arrivent comme un message d'utilisateur, après l'invite système : « CLAUDE.md content is
  delivered as a user message after the system prompt, not as part of the system prompt itself. »
- Les fichiers des répertoires parents se chargent au lancement ; ceux des sous-répertoires se
  chargent quand l'agent lit, écrit ou modifie un autre fichier de ce sous-répertoire, la lecture
  par `cat` ou `head` sur un fichier unique comprise.
- Un `CLAUDE.md` de sous-répertoire n'apparaît jamais sous « Memory files » dans `/context all`,
  parce qu'il se charge à la demande ; une ligne `Loaded` suivie de son chemin apparaît alors.
- Importations par `@chemin` : profondeur maximale de quatre sauts, chemins relatifs résolus
  depuis le fichier qui importe, espaces à échapper par une barre oblique inverse, chemin entre
  guillemets jamais importé, et analyse qui saute les extraits de code entre accents graves.
- Une importation externe dans un fichier de projet ouvre une boîte d'approbation à la première
  rencontre ; si on refuse, les importations restent désactivées et la boîte ne revient pas.
- Cible donnée : moins de deux cents lignes par fichier ; les importations n'allègent pas le coût.
- Mémoire automatique : quatre types de notes (`user`, `feedback`, `project`, `reference`), un
  index `MEMORY.md` plus un fichier par sujet, dans `~/.claude/projects/<projet>/memory/`, chargé
  à hauteur des deux cents premières lignes ou de 25 ko ; une seule mémoire par dépôt git, partagée
  par tous les arbres de travail, et locale à la machine.

`code.claude.com/docs/en/skills`
- Un skill est un dossier portant un `SKILL.md` ; l'en-tête n'est lu que si les trois tirets
  ouvrent la première ligne du fichier.
- « All fields are optional. Only `description` is recommended so Claude knows when to use the
  skill. » Le nom par défaut est celui du dossier.
- `description` et `when_to_use` réunis sont coupés à 1 536 caractères dans la liste des skills.
- Les descriptions sont en contexte à chaque tour ; le corps ne se charge qu'à l'invocation.
- `disable-model-invocation: true` retire la description du contexte et interdit à l'agent
  d'invoquer le skill ; `user-invocable: false` fait l'inverse.
- `allowed-tools` pré-approuve des outils pour la durée de l'invocation seulement : la permission
  s'éteint au message suivant la fin du tour. Les outils non listés restent appelables sous les
  règles de permission habituelles. En mode automatique, le classificateur peut refuser une
  commande de terminal pourtant listée.
- `disallowed-tools` retire des outils du bassin tant que le skill est actif.
- « Claude Code applies a project skill's `allowed-tools` even in a `-p` run in a folder you've
  never trusted. »
- Conflit de noms : entreprise avant personnel, et personnel avant projet.
- Cible donnée : garder `SKILL.md` sous cinq cents lignes, et porter la matière de référence dans
  des fichiers voisins qui ne coûtent rien tant qu'ils ne servent pas.

`code.claude.com/docs/en/sub-agents`
- Fichiers Markdown à en-tête YAML, dans `.claude/agents/` et `~/.claude/agents/`, parcourus
  récursivement ; l'identité vient du champ `name` seul, ni du nom de fichier ni du dossier.
- `name` et `description` sont les deux seuls champs obligatoires ; `name` fait au plus 256
  caractères et ne peut pas contenir de deux-points.
- `tools` omis : « Inherits every tool available to subagents if omitted. »
- `disallowedTools` : une entrée précisée comme `Bash(git push *)` retire l'outil entier.
- « Each subagent starts with a fresh, isolated context window. It doesn't see your conversation
  history, the skills you've already invoked, or the files Claude has already read. » Les fichiers
  d'instructions, eux, sont dans le contexte initial. Une bifurcation hérite de la conversation.
- Priorité : réglages gérés, puis `--agents`, puis `.claude/agents/`, puis `~/.claude/agents/`,
  puis les agents de plugin. Le projet passe donc devant l'utilisateur, à l'inverse des skills.
- « By default, a subagent can spawn subagents of its own, up to three layers below the main
  conversation. » Et « By default, at least 20 subagents can run at once in a session. »
- Un sous-agent qui n'est pas une bifurcation part à vide et peut avoir besoin de temps pour
  rassembler son contexte.

`code.claude.com/docs/en/hooks`
- Trois niveaux d'imbrication : l'événement, le groupe de correspondance, les gestionnaires.
- `matcher` : `"*"`, vide ou absent signifie « tout ». Composé seulement de lettres, chiffres,
  `_`, `-`, espaces, `,` et `|`, il vaut comme chaîne exacte ; tout autre caractère en fait une
  expression régulière JavaScript non ancrée.
- Code 0 : succès, et le JSON écrit sur la sortie standard est appliqué. Code 2 : « Exit with
  code 2 to block the action. » Autre code : erreur non bloquante, l'action se poursuit.
- Sur `PreToolUse`, le code 2 bloque l'appel, et « a `PreToolUse` call stays blocked even if you
  return `"allow"` or `continue: false`. »
- `continue: false` ne bloque pas un appel d'outil à lui seul : il faut aussi rendre
  `permissionDecision: "deny"`.
- Un `allow` rendu par un crochet ne contourne pas les règles de refus et de demande : « Deny and
  ask rules are still evaluated regardless of what the hook returns. »
- Entre plusieurs crochets du même événement : `deny` avant `defer`, avant `ask`, avant `allow`.
- Avertissement de la documentation : « Command hooks execute shell commands with your full user
  permissions. They can modify, delete, or access any files your user account can access. Review
  and test all hook commands before adding them to your configuration. »
- Confiance de l'espace de travail : en session interactive, les crochets de tous les fichiers de
  réglages attendent l'acceptation de la boîte de confiance ; en session `-p` ou par le kit de
  développement, « Claude Code never shows the dialog and treats the folder as trusted, so hooks
  committed in a repository's `.claude/settings.json` run in a folder you've never trusted. »
  La parade donnée : `--settings '{"disableAllHooks": true}'`.

`code.claude.com/docs/en/sandboxing`
- Le bac à sable enveloppe les commandes de terminal, et il est désactivé par défaut.
- Hors du bac à sable, avec votre accès complet : les crochets de commande, les serveurs MCP
  locaux, les moniteurs de plugin, les serveurs de langage, la commande de ligne d'état et
  `apiKeyHelper`. Les outils `Read`, `Edit`, `Write`, `WebFetch` et `WebSearch` suivent les règles
  de permission à la place.
- Sur une plateforme qui ne le prend pas en charge, le comportement par défaut est d'exécuter sans
  bac à sable ; `sandbox.failIfUnavailable` fait échouer le démarrage à la place.

`code.claude.com/docs/en/plugins/overview`, `plugins/security`, `plugins/create-marketplace`,
`plugins/manifest-reference`, `settings-reference`
- Un plugin est un dossier de composants installé et chargé comme une seule unité.
- Le manifeste est facultatif : « The manifest is optional. Without it, Claude Code loads the
  components it finds in the standard layout. » Il se place à `.claude-plugin/plugin.json`.
- Une place de marché est un dossier ou un dépôt portant `.claude-plugin/marketplace.json`, qui
  exige `name`, `owner` et un tableau `plugins` ; chaque entrée exige `name` et `source`.
- Les chemins relatifs s'écrivent depuis la racine de la place de marché, et `..` y est refusé.
- Le nom d'entrée et le nom du manifeste doivent être identiques, sinon l'installation échoue.
- Commandes : `claude plugin validate`, `claude plugin marketplace add`, `claude plugin install
  <entree>@<place>`, `claude plugin list`, `claude plugin details`.
- Trois portées d'installation : utilisateur, projet (par `.claude/settings.json` versionné, qui
  active sans installer), local.
- `extraKnownMarketplaces` enregistre une place de marché pour tout le dépôt, mais une entrée de
  `.claude/settings.json` n'est honorée qu'après acceptation de la boîte de confiance ; dans un
  dossier non approuvé, « it ignores them without a message ».
- `enabledPlugins` est indexé par `plugin@place`. Les réglages de projet passent devant ceux de
  l'utilisateur : refuser un plugin dans `~/.claude/settings.json` ne le désactive pas, il faut
  `.claude/settings.local.json`.
- Un plugin actif pèse à chaque tour : le nom et la description de chaque skill, agent et commande
  que l'agent peut invoquer de lui-même sont en contexte dans toutes les sessions.
- « A Claude Code plugin you install can execute arbitrary code on your machine with your user
  privileges. » Crochets, moniteurs, serveurs MCP et moniteurs d'un plugin tournent hors du bac à
  sable. Avertissement affiché avant installation : « Anthropic does not control what MCP servers,
  files, or other software are included in plugins and cannot verify that they will work as
  intended or that they won't change. »
- La mise à jour automatique peut changer sur le disque les fichiers que vous avez relus.

Sources publiées employées par la séance 06
- Spracklen et al., « We Have a Package for You! A Comprehensive Analysis of Package
  Hallucinations by Code Generating LLMs », 34e USENIX Security Symposium, 2025, pages 3687 à
  3706 ; résumé relevé le 9 décembre 2026 sur arxiv.org/abs/2406.10279 : 576 000 échantillons de
  code, 16 modèles, deux langages, au moins 5,2 % de paquets inventés pour les modèles
  commerciaux et 21,7 % pour les modèles ouverts, et 205 474 noms de paquets inventés distincts.
- OWASP Top 10 for LLM Applications 2025, entrée LLM09:2025 Misinformation, relevée le 9 décembre
  2026 sur genai.owasp.org : « The model suggests insecure or non-existent code libraries » ; le
  premier scénario décrit la publication de paquets malveillants sous des noms couramment
  inventés ; parades recommandées, la supervision humaine et le recoupement avec des sources de
  confiance.
"""
from trousse import Dessin, largeur_estimee


# ---------------------------------------------------------------------------
# Aides de mise en page, pour que chaque figure dise une chose et la dise large
# ---------------------------------------------------------------------------

def _entete(d: Dessin, titre: str, sous_titre: str) -> None:
    d.texte(d.largeur / 2, 30, titre, taille=16, gras=True)
    d.texte(d.largeur / 2, 52, sous_titre, taille=11.5, couleur="encre2")


def _pied(d: Dessin, phrase: str) -> None:
    d.texte(d.largeur / 2, d.hauteur - 14, phrase, taille=11.5, couleur="encre2")


def _rangees(d: Dessin, y: float, rangees, *, haut=58, pas=70, gauche=30,
             colonnes=(170, 290, None)) -> float:
    """Une pile de rangées à trois cases : étiquette teintée, fait, conséquence en tirets."""
    large = d.largeur - 2 * gauche
    c1, c2 = colonnes[0], colonnes[1]
    c3 = large - c1 - c2 - 24
    for etiquette, fait, suite, teinte in rangees:
        x = gauche
        d.boite(x, y, c1, haut, teinte=teinte, rayon=6)
        d.texte(x + c1 / 2, y + haut / 2 + 4, etiquette, taille=12.5, gras=True)
        x += c1 + 12
        d.boite(x, y, c2, haut, teinte="trait", rayon=6)
        d.texte(x + c2 / 2, y + haut / 2 + 4, fait, taille=11.5, couleur="encre")
        x += c2 + 12
        d.boite(x, y, c3, haut, teinte="attenue", rayon=6, tirets=True)
        d.texte(x + c3 / 2, y + haut / 2 + 4, suite, taille=11.5, couleur="encre2")
        y += pas
    return y


def _deux_colonnes(d: Dessin, y: float, hauteur: float, gauche_titre: str, gauche_lignes,
                   droite_titre: str, droite_lignes, *, teinte_g="s2", teinte_d="s1",
                   tirets_d=False) -> float:
    marge = 30
    large = (d.largeur - 2 * marge - 40) / 2
    d.boite(marge, y, large, hauteur, teinte=teinte_g, rayon=8)
    d.texte(marge + large / 2, y + 26, gauche_titre, taille=13, gras=True)
    d.lignes_de_texte(marge + large / 2, y + 56, gauche_lignes, taille=11, couleur="encre2")
    xd = marge + large + 40
    d.boite(xd, y, large, hauteur, teinte=teinte_d, rayon=8, tirets=tirets_d)
    d.texte(xd + large / 2, y + 26, droite_titre, taille=13, gras=True)
    d.lignes_de_texte(xd + large / 2, y + 56, droite_lignes, taille=11, couleur="encre2")
    return y + hauteur


# ---------------------------------------------------------------------------
# Séance 01 — Mémoire de projet et règles par dossier
# ---------------------------------------------------------------------------

def vco_prouver_qu_une_regle_est_chargee() -> Dessin:
    d = Dessin(900, 430, "Prouver qu'une règle est chargée, puis qu'elle est suivie")
    _entete(d, "Prouver qu'une règle est chargée, puis qu'elle est suivie",
            "Deux questions différentes, deux preuves différentes, et aucune ne se devine.")
    _rangees(d, 78, [
        ("Au lancement", "/context all, liste « Memory files »",
         "Absent de la liste : l'agent ne le voit pas", "s1"),
        ("À la demande", "Une ligne « Loaded » et son chemin",
         "Un fichier de sous-dossier n'est jamais listé", "s2"),
        ("Suivi, ou non", "Dix tâches qui éprouvent dix règles",
         "Les attendus s'écrivent avant la première", "s3"),
        ("Quoi qu'il décide", "Un crochet avant l'appel d'outil",
         "Seul mécanisme qui refuse, séance 04", "critique"),
    ], haut=56, pas=66)
    _pied(d, "Le fichier arrive comme un message d'utilisateur, après l'invite système : "
             "il pèse, il ne contraint pas.")
    return d


def vco_quatre_types_de_memoire_auto() -> Dessin:
    d = Dessin(900, 420, "La mémoire automatique : quatre types de notes, et ce qu'elle refuse")
    _entete(d, "La mémoire automatique : quatre types de notes, et ce qu'elle refuse",
            "Un index MEMORY.md plus un fichier par sujet, une seule mémoire par dépôt git.")
    _rangees(d, 78, [
        ("user", "Votre rôle et vos habitudes de travail",
         "Ce que vous redites à chaque session", "s1"),
        ("feedback", "Vos corrections, et ce que vous confirmez",
         "La correction que vous avez tapée deux fois", "s2"),
        ("project", "Travaux en cours, échéances, décisions",
         "Ce qui ne se lit ni dans le code ni dans git", "s3"),
        ("reference", "Où trouver l'information hors du projet",
         "Suivi de tickets, tableau de bord, console", "attenue"),
    ], haut=52, pas=62)
    _pied(d, "Elle saute ce que le code dit déjà, et ce que vos fichiers d'instructions disent "
             "déjà. Deux cents lignes ou 25 ko sont chargés.")
    return d


def vco_importation_quatre_sauts() -> Dessin:
    d = Dessin(900, 400, "Une importation porte quatre sauts, et quatre pièges muets")
    _entete(d, "Une importation porte quatre sauts, et quatre pièges muets",
            "La syntaxe @chemin s'écrit en une seconde et se trompe aussi vite.")
    y = 80
    d.boite(30, y, 840, 96, teinte="s1", rayon=8)
    d.texte(450, y + 26, "Ce que l'importation fait", taille=13, gras=True)
    d.lignes_de_texte(450, y + 54, [
        "Quatre sauts au plus : un fichier importé peut importer à son tour, jusqu'à cette profondeur.",
        "Un chemin relatif se résout depuis le fichier qui importe, pas depuis le répertoire de travail.",
    ], taille=11, couleur="encre2")
    y += 112
    d.boite(30, y, 840, 148, teinte="critique", rayon=8, tirets=True)
    d.texte(450, y + 26, "Quatre silences qui coûtent une demi-heure", taille=13, gras=True)
    d.lignes_de_texte(450, y + 54, [
        "Un espace non échappé : le chemin s'arrête au premier blanc, même seul sur sa ligne.",
        "Un chemin entre guillemets : il n'est pas importé du tout, échappé ou non.",
        "Un chemin entre accents graves : l'analyse saute les extraits de code, donc rien ne charge.",
        "Une importation hors du dossier de travail : une boîte d'approbation, une seule fois.",
    ], taille=11, couleur="encre2")
    _pied(d, "Refusée une fois, cette approbation ne revient pas : les importations externes "
             "restent désactivées sans un mot.")
    return d


def vco_regle_par_chemin_declencheurs() -> Dessin:
    d = Dessin(900, 400, "Ce qui déclenche vraiment une règle attachée à un chemin")
    _entete(d, "Ce qui déclenche vraiment une règle attachée à un chemin",
            "Le champ paths est le seul que le chargeur lit ; toute autre clé est ignorée sans erreur.")
    _rangees(d, 80, [
        ("Déclenche", "Lire, écrire ou modifier un fichier visé",
         "Les outils de lecture et d'écriture de l'agent", "bon"),
        ("Déclenche aussi", "cat ou head sur un seul fichier visé",
         "Une lecture par le terminal compte comme une lecture", "bon"),
        ("Ne déclenche pas", "Parler du fichier sans l'ouvrir",
         "La règle reste absente, et rien ne le signale", "critique"),
        ("Piège du motif", "Un crochet ouvrant qui n'ouvre rien",
         "Le motif ne vise aucun fichier, les autres tiennent", "attention"),
    ], haut=54, pas=64)
    _pied(d, "Les motifs se comptent depuis le dossier qui contient le .claude de la règle, "
             "et non depuis la racine du dépôt.")
    return d


# ---------------------------------------------------------------------------
# Séance 02 — Skills
# ---------------------------------------------------------------------------

def vco_anatomie_d_un_skill() -> Dessin:
    d = Dessin(900, 420, "Un skill, et le seul champ qui compte vraiment")
    _entete(d, "Un skill, et le seul champ qui compte vraiment",
            "Un dossier, un SKILL.md, un en-tête dont tous les champs sont facultatifs.")
    y = 80
    d.boite(30, y, 400, 190, teinte="s1", rayon=8)
    d.texte(230, y + 26, "L'en-tête, champ par champ", taille=13, gras=True)
    d.lignes_de_texte(230, y + 54, [
        "description : recommandé, et rien d'autre",
        "name : le nom du dossier par défaut",
        "allowed-tools : pré-approuve, ne restreint pas",
        "disallowed-tools : retire du bassin d'outils",
        "disable-model-invocation : à vous seul",
    ], taille=11, couleur="encre2")
    d.boite(470, y, 400, 190, teinte="s2", rayon=8, tirets=True)
    d.texte(670, y + 26, "Le dossier autour du fichier", taille=13, gras=True)
    d.lignes_de_texte(670, y + 54, [
        "SKILL.md : la vue d'ensemble, sous 500 lignes",
        "reference.md : chargé quand il sert",
        "examples.md : chargé quand il sert",
        "scripts/ : exécuté, pas chargé en contexte",
        "Une matière lourde ne coûte rien au repos",
    ], taille=11, couleur="encre2")
    y += 206
    d.boite(30, y, 840, 88, teinte="critique", rayon=8)
    d.texte(450, y + 26, "Le piège qui fait perdre une heure", taille=13, gras=True)
    d.lignes_de_texte(450, y + 54, [
        "L'en-tête n'est lu que si les trois tirets ouvrent la première ligne du fichier.",
        "Une ligne vide avant, et le fichier entier devient du contenu : aucun champ ne s'applique.",
    ], taille=11, couleur="encre2")
    return d


def vco_qui_invoque_un_skill() -> Dessin:
    d = Dessin(900, 390, "Qui peut invoquer un skill, et ce que cela coûte en contexte")
    _entete(d, "Qui peut invoquer un skill, et ce que cela coûte en contexte",
            "Deux champs décident, et ils décident aussi de ce qui pèse à chaque tour.")
    _rangees(d, 78, [
        ("Par défaut", "Vous par /nom, l'agent de lui-même",
         "La description est en contexte à chaque tour", "s1"),
        ("disable-model-", "Vous seul, par /nom",
         "La description sort du contexte, coût nul au repos", "s2"),
        ("user-invocable:", "L'agent seul, jamais vous",
         "Pour un travail de fond qu'on ne lance pas à la main", "s3"),
    ], haut=60, pas=72)
    d.boite(30, 300, 840, 62, teinte="attention", rayon=8, tirets=True)
    d.lignes_de_texte(450, 324, [
        "Les descriptions pèsent, le corps non : il ne se charge qu'à l'invocation.",
        "description et when_to_use réunis sont coupés à 1 536 caractères dans la liste.",
    ], taille=11, couleur="encre2")
    return d


def vco_outils_pre_approuves() -> Dessin:
    d = Dessin(900, 420, "allowed-tools pré-approuve, et pour un temps très court")
    _entete(d, "allowed-tools pré-approuve, et pour un temps très court",
            "Ce champ n'enferme pas l'agent : il lui épargne des demandes, le temps d'un tour.")
    _rangees(d, 78, [
        ("Ce qu'il fait", "Les outils listés partent sans demander",
         "Utile pour un skill de validation ou de livraison", "bon"),
        ("Durée", "La permission s'éteint au message suivant",
         "Pour la session entière : des règles de permission", "s1"),
        ("Hors liste", "Les autres outils restent appelables",
         "Sous vos règles habituelles : ce n'est pas un enclos", "attention"),
        ("Mode auto", "Le classificateur peut refuser quand même",
         "Une commande de terminal listée n'est pas garantie", "attention"),
        ("Le risque", "Un skill du dépôt se pré-approuve lui-même",
         "Il s'applique même en -p dans un dossier non approuvé", "critique"),
    ], haut=48, pas=58)
    _pied(d, "D'où la règle de relecture : avant de lancer l'agent dans un dépôt reçu, "
             "lire les allowed-tools de ses skills.")
    return d


def vco_precedence_des_skills() -> Dessin:
    d = Dessin(900, 360, "Entreprise, puis personnel, puis projet : l'ordre qui surprend")
    _entete(d, "Entreprise, puis personnel, puis projet : l'ordre qui surprend",
            "Deux skills de même nom : celui du dépôt n'est pas celui qui part.")
    rangs = [
        ("1 · Entreprise", "Réglages gérés par l'organisation", "s3"),
        ("2 · Personnel", "~/.claude/skills/, sur tous vos projets", "s1"),
        ("3 · Projet", "Le .claude/skills/ du dépôt, versionné", "s2"),
    ]
    y = 82
    for etiquette, ou, teinte in rangs:
        d.boite(30, y, 230, 54, teinte=teinte, rayon=6)
        d.texte(145, y + 32, etiquette, taille=13, gras=True)
        d.boite(272, y, 598, 54, teinte="trait", rayon=6)
        d.texte(571, y + 32, ou, taille=12, couleur="encre")
        y += 66
    d.boite(30, y + 6, 840, 70, teinte="critique", rayon=8, tirets=True)
    d.lignes_de_texte(450, y + 32, [
        "Un skill « livrer » dans votre dossier personnel et dans le dépôt : /livrer lance le vôtre.",
        "Les skills de plugin, eux, ne se heurtent à rien : leur nom porte le préfixe du plugin.",
    ], taille=11, couleur="encre2")
    return d


def vco_skill_regle_ou_crochet() -> Dessin:
    d = Dessin(900, 410, "Règle durable, skill, crochet : trois endroits, trois coûts")
    _entete(d, "Règle durable, skill, crochet : trois endroits, trois coûts",
            "Le choix se fait sur deux questions : quand faut-il que ce soit là, et qui décide.")
    _rangees(d, 80, [
        ("Règle durable", "En contexte à chaque session",
         "Un fait que l'agent doit tenir partout", "s1"),
        ("Règle par chemin", "En contexte quand un fichier visé s'ouvre",
         "Une convention qui ne vaut que pour un dossier", "s2"),
        ("Skill", "Le corps se charge à l'invocation",
         "Une marche à suivre en plusieurs étapes", "s3"),
        ("Crochet", "S'exécute avant l'appel d'outil",
         "Ce qui doit arriver quoi que l'agent décide", "critique"),
    ], haut=54, pas=64)
    _pied(d, "Une marche à suivre rangée dans un fichier d'instructions est payée mille fois "
             "pour servir une fois.")
    return d


# ---------------------------------------------------------------------------
# Séance 03 — Subagents
# ---------------------------------------------------------------------------

def vco_contexte_isole_du_subagent() -> Dessin:
    d = Dessin(900, 420, "Ce qu'un sous-agent reçoit, et ce qu'il ne reçoit pas")
    _entete(d, "Ce qu'un sous-agent reçoit, et ce qu'il ne reçoit pas",
            "Sa fenêtre est neuve : c'est l'intérêt, et c'est aussi tout le travail de la séance.")
    _deux_colonnes(d, 78, 200,
                   "Ce qu'il a", [
                       "son propre texte d'instructions",
                       "le message de délégation écrit pour lui",
                       "les fichiers d'instructions, tous niveaux",
                       "les outils que son champ tools nomme",
                       "une fenêtre de contexte à lui seul",
                   ],
                   "Ce qu'il n'a pas", [
                       "votre conversation, pas une ligne",
                       "les skills que vous avez déjà invoqués",
                       "les fichiers que l'agent a déjà lus",
                       "ce que vous avez corrigé il y a dix minutes",
                       "le contexte qui rendait la tâche évidente",
                   ], teinte_g="bon", teinte_d="critique", tirets_d=True)
    d.boite(30, 298, 840, 76, teinte="attention", rayon=8)
    d.texte(450, 322, "La conséquence que l'on paie deux fois", taille=13, gras=True)
    d.lignes_de_texte(450, 348, [
        "Le message de délégation est tout ce qu'il saura : écrit vite, il refait votre travail à l'aveugle.",
    ], taille=11, couleur="encre2")
    _pied(d, "Une bifurcation de la conversation en cours fait l'inverse : elle hérite de tout, "
             "et ne protège donc plus rien.")
    return d


def vco_precedence_inversee() -> Dessin:
    d = Dessin(900, 350, "Skills et sous-agents : deux précédences opposées")
    _entete(d, "Skills et sous-agents : deux précédences opposées",
            "Le même nom dans le dépôt et chez vous ne donne pas le même gagnant.")
    _deux_colonnes(d, 78, 170,
                   "Un skill", [
                       "entreprise avant personnel",
                       "personnel avant projet",
                       "le vôtre gagne contre celui du dépôt",
                       "d'où un /nom qui ne fait pas ce qu'on croit",
                   ],
                   "Un sous-agent", [
                       "réglages gérés, puis le drapeau --agents",
                       "puis .claude/agents/ du projet",
                       "puis ~/.claude/agents/ chez vous",
                       "celui du dépôt gagne contre le vôtre",
                   ], teinte_g="s1", teinte_d="s2")
    _pied(d, "Deux mécanismes voisins, deux règles inverses : la vérification se fait à l'outil, "
             "jamais de mémoire.")
    return d


def vco_outils_du_subagent() -> Dessin:
    d = Dessin(900, 390, "Le champ tools d'un sous-agent, et ses deux surprises")
    _entete(d, "Le champ tools d'un sous-agent, et ses deux surprises",
            "Un relecteur qui peut écrire n'est pas un relecteur : le champ est la seule barrière.")
    _rangees(d, 78, [
        ("tools absent", "Il hérite de tous les outils disponibles",
         "Un relecteur par omission peut donc écrire", "critique"),
        ("tools listé", "Read, Grep, Glob et rien de plus",
         "Une liste dont rien ne résout fait échouer le départ", "bon"),
        ("disallowedTools", "Bash(git push *) retire Bash en entier",
         "La précision ne découpe pas, elle supprime l'outil", "attention"),
        ("Agent retiré", "Il ne peut plus déléguer à son tour",
         "Sinon trois étages sous la conversation principale", "s1"),
    ], haut=54, pas=64)
    _pied(d, "Le seul champ obligatoire avec name est description : tout le reste se décide, "
             "y compris par oubli.")
    return d


def vco_subagents_imbriques() -> Dessin:
    d = Dessin(900, 360, "Trois étages, et vingt sous-agents à la fois")
    _entete(d, "Trois étages, et vingt sous-agents à la fois",
            "Déléguer n'est pas gratuit : ce qui part en parallèle revient en une fois.")
    niveaux = [
        ("Conversation principale", "elle garde la décision et le résumé", "s1", 0),
        ("Premier étage", "le relecteur que vous avez écrit", "s2", 60),
        ("Deuxième étage", "un vérificateur par constat", "s3", 120),
        ("Troisième étage", "l'outil Agent est retiré ici", "attenue", 180),
    ]
    y = 84
    for nom, quoi, teinte, decalage in niveaux:
        d.boite(30 + decalage, y, 400, 48, teinte=teinte, rayon=6)
        d.texte(230 + decalage, y + 29, nom, taille=12.5, gras=True)
        d.boite(450 + decalage, y, 420 - decalage, 48, teinte="trait", rayon=6)
        d.texte(450 + decalage + (420 - decalage) / 2, y + 29, quoi, taille=11.5,
                couleur="encre2")
        y += 58
    _pied(d, "Au moins vingt à la fois par session, et aucune limite sur le total : la facture "
             "se lit en jetons, pas en fenêtres.")
    return d


def vco_quand_deleguer() -> Dessin:
    d = Dessin(900, 370, "Déléguer, ou garder dans la conversation")
    _entete(d, "Déléguer, ou garder dans la conversation",
            "Un seul critère tranche : le détail du travail vous sert-il, ou vous encombre-t-il ?")
    _deux_colonnes(d, 78, 190,
                   "On délègue", [
                       "une sortie longue dont le résumé suffit",
                       "une revue qui doit ignorer vos intentions",
                       "un travail clos qui rend une conclusion",
                       "une restriction d'outils à faire tenir",
                   ],
                   "On garde", [
                       "ce qui a besoin de l'historique",
                       "une suite d'étapes dans le même contexte",
                       "une question sur ce qui vient d'être dit",
                       "tout ce que vous devrez arbitrer vous-même",
                   ], teinte_g="bon", teinte_d="s1")
    _pied(d, "Un sous-agent qui n'est pas une bifurcation part à vide : il lui faut du temps "
             "pour rassembler ce que vous aviez déjà.")
    return d


# ---------------------------------------------------------------------------
# Séance 04 — Hooks
# ---------------------------------------------------------------------------

def vco_trois_niveaux_d_un_crochet() -> Dessin:
    d = Dessin(900, 400, "Les trois niveaux d'un crochet, et le piège du motif")
    _entete(d, "Les trois niveaux d'un crochet, et le piège du motif",
            "Événement, groupe de correspondance, gestionnaires : trois emboîtements, pas deux.")
    _rangees(d, 78, [
        ("Événement", "PreToolUse, PostToolUse, SessionStart",
         "Il dit quand, et s'il peut bloquer", "s1"),
        ("Correspondance", "Le nom de l'outil visé, ou rien",
         "Vide, absent ou étoile : tout correspond", "s2"),
        ("Gestionnaires", "Un tableau, type command le plus souvent",
         "Plusieurs gestionnaires pour un même groupe", "s3"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 82, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 320, "Le motif change de nature sans le dire", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "Lettres, chiffres, tiret, souligné, espace, virgule et barre : le motif vaut comme texte exact.",
        "Un seul autre caractère, et c'est une expression régulière non ancrée, qui attrape plus large.",
    ], taille=11, couleur="encre2")
    return d


def vco_codes_de_sortie_d_un_crochet() -> Dessin:
    d = Dessin(900, 400, "Les codes de sortie d'un crochet, et le seul qui bloque")
    _entete(d, "Les codes de sortie d'un crochet, et le seul qui bloque",
            "Un crochet qui échoue sans le code 2 laisse passer l'action : c'est l'erreur courante.")
    _rangees(d, 78, [
        ("Code 0", "Succès, et le JSON écrit est appliqué",
         "Rien sur la sortie : l'appel suit son cours", "bon"),
        ("Code 2", "L'action est bloquée, là où c'est possible",
         "Sur PreToolUse, l'appel ne part pas", "critique"),
        ("Autre code", "Erreur non bloquante",
         "L'action se poursuit : un exit 1 ne protège rien", "attention"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 82, teinte="s1", rayon=8)
    d.texte(450, 320, "Un seul langage par crochet", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "Soit les codes de sortie seuls, soit un code 0 et du JSON pour un refus motivé.",
        "Un appel bloqué par le code 2 reste bloqué, même si le JSON rend « allow ».",
    ], taille=11, couleur="encre2")
    return d


def vco_crochet_et_regles_de_permission() -> Dessin:
    d = Dessin(900, 390, "Un crochet et les règles de permission : qui tranche quoi")
    _entete(d, "Un crochet et les règles de permission : qui tranche quoi",
            "Le crochet peut refuser ; se taire ne vaut pas accepter, et accepter ne lève pas un refus.")
    _rangees(d, 78, [
        ("deny du crochet", "L'appel est refusé, avec sa raison",
         "Le refus déterministe que vous cherchiez", "critique"),
        ("Silence", "Aucune décision à rapporter",
         "L'appel repart dans le circuit habituel", "attenue"),
        ("allow du crochet", "La demande d'autorisation est sautée",
         "Les règles de refus et de demande s'évaluent quand même", "attention"),
        ("Plusieurs crochets", "deny, puis defer, puis ask, puis allow",
         "Le plus restrictif gagne, quel que soit l'ordre d'écriture", "s1"),
    ], haut=54, pas=64)
    _pied(d, "Formulez donc la garantie ainsi : le crochet refuse quoi que l'agent décide, "
             "et non quoi qu'il arrive.")
    return d


def vco_crochets_hors_du_bac_a_sable() -> Dessin:
    d = Dessin(900, 400, "Les crochets s'exécutent hors du bac à sable, avec votre accès")
    _entete(d, "Les crochets s'exécutent hors du bac à sable, avec votre accès",
            "Le bac à sable enveloppe les commandes de l'agent. Un crochet n'en est pas une.")
    _deux_colonnes(d, 78, 190,
                   "Dans le bac à sable", [
                       "les commandes de terminal de l'agent",
                       "et les processus qu'elles démarrent",
                       "écritures limitées, réseau filtré",
                       "désactivé par défaut, à activer soi-même",
                   ],
                   "Dehors, avec votre accès complet", [
                       "les crochets de commande",
                       "les serveurs MCP locaux et de langage",
                       "les moniteurs d'un plugin",
                       "la ligne d'état et apiKeyHelper",
                   ], teinte_g="bon", teinte_d="critique", tirets_d=True)
    d.boite(30, 290, 840, 86, teinte="attention", rayon=8)
    d.texte(450, 314, "L'avertissement de la documentation, mot pour mot", taille=13, gras=True)
    d.lignes_de_texte(450, 340, [
        "Un crochet de commande tourne avec toutes vos permissions d'utilisateur.",
        "Il peut modifier, supprimer ou lire tout ce que votre compte peut atteindre.",
    ], taille=11, couleur="encre2")
    return d


def vco_confiance_de_l_espace_de_travail() -> Dessin:
    d = Dessin(900, 400, "Les crochets d'un dépôt reçu, et la confiance de l'espace de travail")
    _entete(d, "Les crochets d'un dépôt reçu, et la confiance de l'espace de travail",
            "La même configuration ne se comporte pas de la même façon selon la façon de lancer.")
    _rangees(d, 80, [
        ("Session interactive", "Les crochets attendent la boîte de confiance",
         "Ceux de tous les fichiers, le vôtre compris", "bon"),
        ("Session -p", "Aucune boîte, le dossier est tenu pour sûr",
         "Un crochet versionné part dans un dépôt jamais approuvé", "critique"),
        ("La parade", "Lire le .claude/ avant de lancer",
         "Ou désactiver tous les crochets pour cette exécution", "s1"),
    ], haut=58, pas=70)
    _pied(d, "C'est la raison pour laquelle un script qui passe « claude -p » sur un dépôt reçu "
             "se relit avant de se lancer.")
    return d


# ---------------------------------------------------------------------------
# Séance 05 — Plugins et place de marché
# ---------------------------------------------------------------------------

def vco_anatomie_d_un_plugin() -> Dessin:
    d = Dessin(900, 420, "Un plugin : un dossier de composants, et un manifeste facultatif")
    _entete(d, "Un plugin : un dossier de composants, et un manifeste facultatif",
            "Chaque composant a un emplacement par défaut ; respecté, il dispense du manifeste.")
    _rangees(d, 78, [
        (".claude-plugin/", "plugin.json, le manifeste",
         "Facultatif : sans lui, l'emplacement suffit", "attenue"),
        ("skills/", "Un dossier par skill, avec son SKILL.md",
         "Invoqué comme /nom-du-plugin:nom-du-skill", "s1"),
        ("agents/", "Un fichier Markdown par sous-agent",
         "Sans hooks, mcpServers ni permissionMode", "s2"),
        ("hooks/", "hooks.json, la configuration des crochets",
         "Le fichier à lire en premier avant d'installer", "critique"),
        (".mcp.json", "Les serveurs d'outils à joindre",
         "Un serveur local démarre comme un processus chez vous", "critique"),
    ], haut=48, pas=58)
    _pied(d, "Tout le reste se place à la racine du plugin, jamais dans .claude-plugin/.")
    return d


def vco_place_de_marche_et_plugin() -> Dessin:
    d = Dessin(900, 390, "De la place de marché à la session, en quatre temps")
    _entete(d, "De la place de marché à la session, en quatre temps",
            "Une place de marché est un catalogue, pas une boutique : elle dit où aller chercher.")
    _rangees(d, 78, [
        ("1 · Le catalogue", "marketplace.json : name, owner, plugins",
         "Chaque entrée porte un name et un source", "s1"),
        ("2 · On valide", "claude plugin validate sur le dossier",
         "La syntaxe, les champs exigés, chaque entrée", "s2"),
        ("3 · On enregistre", "claude plugin marketplace add <source>",
         "Écrit dans vos réglages, une fois pour toutes", "s3"),
        ("4 · On installe", "claude plugin install <entree>@<place>",
         "Le nom d'entrée, pas celui du manifeste", "bon"),
    ], haut=52, pas=62)
    _pied(d, "Deux échecs classiques : un chemin relatif écrit depuis le mauvais dossier, "
             "et un nom d'entrée différent du nom du manifeste.")
    return d


def vco_trois_portees_d_installation() -> Dessin:
    d = Dessin(900, 400, "Trois portées d'installation, et celle qui n'installe rien")
    _entete(d, "Trois portées d'installation, et celle qui n'installe rien",
            "Activer pour l'équipe et installer sur une machine sont deux gestes différents.")
    _rangees(d, 78, [
        ("Utilisateur", "Pour vous, dans tous vos projets",
         "Écrit dans vos réglages personnels", "s1"),
        ("Projet", "Pour toute l'équipe, par le dépôt",
         "Active sans installer : chacun installe chez lui", "s2"),
        ("Local", "Pour vous, dans ce dépôt seulement",
         "Le fichier local, non versionné", "s3"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 82, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 320, "La précédence qui bloque les gens", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "Les réglages de projet passent devant les vôtres : y refuser le plugin ne le désactive pas.",
        "Pour s'en passer sur sa machine, il faut le mettre à faux dans le fichier local du dépôt.",
    ], taille=11, couleur="encre2")
    return d


def vco_ce_qu_un_plugin_coute() -> Dessin:
    d = Dessin(900, 390, "Ce qu'un plugin actif coûte, même quand rien ne s'en sert")
    _entete(d, "Ce qu'un plugin actif coûte, même quand rien ne s'en sert",
            "Un plugin activé fait partie de toutes vos sessions, pas seulement de celles qui l'emploient.")
    _rangees(d, 78, [
        ("À chaque tour", "Nom et description de chaque composant",
         "Pour que l'agent sache qu'ils existent", "s1"),
        ("Au repos", "Le corps des skills ne se charge pas",
         "Le coût reste celui des descriptions", "bon"),
        ("En processus", "Les serveurs MCP tournent à côté",
         "Et les crochets se déclenchent à leurs événements", "attention"),
        ("Au fil du temps", "La mise à jour automatique les remplace",
         "Ce que vous avez relu peut changer sur le disque", "critique"),
    ], haut=54, pas=64)
    _pied(d, "Un plugin qui ne sert plus se désactive sans se désinstaller : le coût tombe, "
             "la configuration reste.")
    return d


def vco_relire_un_plugin_avant_installation() -> Dessin:
    d = Dessin(900, 400, "Relire un plugin avant de l'installer, en quatre lectures")
    _entete(d, "Relire un plugin avant de l'installer, en quatre lectures",
            "Un plugin installé exécute du code sur votre machine avec vos privilèges.")
    _rangees(d, 80, [
        ("La provenance", "claude plugin marketplace list",
         "D'où la place de marché a été ajoutée", "s1"),
        ("L'inventaire", "claude --plugin-dir ... plugin details",
         "Ce que l'outil trouve, sans ouvrir de session", "s2"),
        ("Les crochets", "hooks/hooks.json, ligne par ligne",
         "Le panneau dit qu'il y en a, pas ce qu'ils lancent", "critique"),
        ("Les serveurs", ".mcp.json et le dossier bin/",
         "Chaque commande, chaque fichier exécutable", "critique"),
    ], haut=54, pas=64)
    _pied(d, "Le nom d'une place de marché ne dit pas ce que ses plugins font : la relecture "
             "ne dépend pas du rang.")
    return d


def vco_distribuer_le_kit_a_une_equipe() -> Dessin:
    d = Dessin(900, 400, "Distribuer le kit : ce que le dépôt déclare, ce que chacun fait")
    _entete(d, "Distribuer le kit : ce que le dépôt déclare, ce que chacun fait",
            "Deux clés de réglages versionnées, et un geste qui reste sur chaque machine.")
    _deux_colonnes(d, 78, 192,
                   "Ce que le dépôt déclare", [
                       "extraKnownMarketplaces : la place de marché",
                       "enabledPlugins : les plugins activés",
                       "indexés par plugin@place-de-marche",
                       "versionnés, donc relus comme du code",
                   ],
                   "Ce que chacun fait encore", [
                       "accepter la boîte de confiance du dossier",
                       "installer le plugin sur sa machine",
                       "relire les crochets avant de l'activer",
                       "vérifier par claude plugin list",
                   ], teinte_g="s1", teinte_d="s2")
    d.boite(30, 292, 840, 84, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 316, "Le silence qui fait chercher une heure", taille=13, gras=True)
    d.lignes_de_texte(450, 342, [
        "Dans un dossier dont la confiance n'a pas été acceptée, ces entrées sont ignorées sans un mot.",
    ], taille=11, couleur="encre2")
    return d


# ---------------------------------------------------------------------------
# Séance 06 — Relire ce que l'agent propose
# ---------------------------------------------------------------------------

def vco_bibliotheque_inventee() -> Dessin:
    d = Dessin(900, 360, "Les paquets inventés, mesurés sur 576 000 échantillons de code")
    _entete(d, "Les paquets inventés, mesurés sur 576 000 échantillons de code",
            "Spracklen et al., USENIX Security 2025 : 16 modèles, deux langages, 205 474 noms distincts.")
    d.histogramme(30, 92, 840, 150, [
        ("Modèles commerciaux", 5.2),
        ("Modèles ouverts", 21.7),
    ], unite="%", maximum=25, colonne_libelle=250, decimales=1)
    d.boite(30, 266, 840, 76, teinte="critique", rayon=8, tirets=True)
    d.texte(450, 290, "Pourquoi cela se transforme en attaque", taille=13, gras=True)
    d.lignes_de_texte(450, 316, [
        "Un nom souvent inventé peut être publié par un tiers : le paquet existe alors, et il est à lui.",
    ], taille=11, couleur="encre2")
    return d


def vco_trois_controles_d_une_dependance() -> Dessin:
    d = Dessin(900, 400, "Trois contrôles sur une dépendance proposée, dans cet ordre")
    _entete(d, "Trois contrôles sur une dépendance proposée, dans cet ordre",
            "Le premier prend dix secondes et attrape le cas le plus fréquent.")
    _rangees(d, 80, [
        ("1 · Elle existe", "Le dépôt de paquets officiel la connaît",
         "Un nom plausible n'est pas un nom publié", "s1"),
        ("2 · C'est elle", "Même nom exact, même auteur déclaré",
         "Une lettre de différence est une autre bibliothèque", "s2"),
        ("3 · Elle vit", "Dernière version, tickets, adoption",
         "Un paquet publié hier n'a aucune histoire", "s3"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 80, teinte="bon", rayon=8)
    d.texte(450, 320, "Ce que les parades recommandées disent", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "Supervision humaine, et recoupement avec une source de confiance hors du modèle.",
    ], taille=11, couleur="encre2")
    return d


def vco_api_hallucinee() -> Dessin:
    d = Dessin(900, 400, "Une interface inventée dans une bibliothèque qui existe")
    _entete(d, "Une interface inventée dans une bibliothèque qui existe",
            "Le cas le plus difficile : la dépendance est réelle, la méthode appelée ne l'est pas.")
    _rangees(d, 80, [
        ("Le signe", "Une méthode au nom trop commode",
         "Elle fait exactement ce que la tâche demandait", "attention"),
        ("Le piège", "L'importation réussit, le code se lit bien",
         "L'erreur n'arrive qu'à l'exécution de cette ligne", "critique"),
        ("Le contrôle", "La documentation de la version installée",
         "Pas une recherche : la page de cette version", "bon"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 80, teinte="s1", rayon=8, tirets=True)
    d.texte(450, 320, "La demande qui fait sortir le doute", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "« Pour chaque appel de bibliothèque, donne la version et la page qui le documente. »",
    ], taille=11, couleur="encre2")
    return d


def vco_diff_inattendu() -> Dessin:
    d = Dessin(900, 400, "Le diff inattendu : trois endroits où il se cache")
    _entete(d, "Le diff inattendu : trois endroits où il se cache",
            "Un changement hors sujet se repère par la liste des fichiers, pas par la lecture du code.")
    _rangees(d, 80, [
        ("Le fichier de trop", "Un chemin sans rapport avec la tâche",
         "La question : qu'est-ce qu'il faisait là ?", "critique"),
        ("La version remontée", "Une dépendance mise à jour en passant",
         "Jamais dans la demande, souvent dans le diff", "attention"),
        ("Le test assoupli", "Un attendu modifié pour passer au vert",
         "Un test changé pour réussir n'est plus un test", "critique"),
    ], haut=58, pas=70)
    d.boite(30, 296, 840, 80, teinte="bon", rayon=8)
    d.texte(450, 320, "L'ordre de lecture qui tient", taille=13, gras=True)
    d.lignes_de_texte(450, 346, [
        "La liste des fichiers, puis les suppressions, puis les tests, et le corps en dernier.",
    ], taille=11, couleur="encre2")
    return d


def vco_chaine_de_verification() -> Dessin:
    d = Dessin(900, 390, "Une chaîne de vérification que l'outillage de ce parcours rend tenable")
    _entete(d, "Une chaîne de vérification que l'outillage de ce parcours rend tenable",
            "Chaque maillon vient d'une séance, et chacun attrape ce que le précédent laisse passer.")
    _rangees(d, 78, [
        ("Règle par chemin", "Elle rappelle la convention au bon moment",
         "Séance 01 : du contexte, pas une barrière", "s1"),
        ("Skill de revue", "Une marche à suivre, invoquée quand il faut",
         "Séance 02 : le corps ne pèse qu'à l'usage", "s2"),
        ("Sous-agent neuf", "Il ne connaît pas vos intentions",
         "Séance 03 : il cherche ce que ça casse", "s3"),
        ("Crochet", "Il refuse l'appel quoi que l'agent décide",
         "Séance 04 : le seul maillon déterministe", "critique"),
        ("Vous", "Vous arbitrez, et vous signez",
         "Aucun maillon ne remplace celui-là", "bon"),
    ], haut=48, pas=58)
    return d


FIGURES_VIBECODING_OUTILS = {
    "vco-prouver-qu-une-regle-est-chargee.svg": vco_prouver_qu_une_regle_est_chargee,
    "vco-quatre-types-de-memoire-auto.svg": vco_quatre_types_de_memoire_auto,
    "vco-importation-quatre-sauts.svg": vco_importation_quatre_sauts,
    "vco-regle-par-chemin-declencheurs.svg": vco_regle_par_chemin_declencheurs,
    "vco-anatomie-d-un-skill.svg": vco_anatomie_d_un_skill,
    "vco-qui-invoque-un-skill.svg": vco_qui_invoque_un_skill,
    "vco-outils-pre-approuves.svg": vco_outils_pre_approuves,
    "vco-precedence-des-skills.svg": vco_precedence_des_skills,
    "vco-skill-regle-ou-crochet.svg": vco_skill_regle_ou_crochet,
    "vco-contexte-isole-du-subagent.svg": vco_contexte_isole_du_subagent,
    "vco-precedence-inversee.svg": vco_precedence_inversee,
    "vco-outils-du-subagent.svg": vco_outils_du_subagent,
    "vco-subagents-imbriques.svg": vco_subagents_imbriques,
    "vco-quand-deleguer.svg": vco_quand_deleguer,
    "vco-trois-niveaux-d-un-crochet.svg": vco_trois_niveaux_d_un_crochet,
    "vco-codes-de-sortie-d-un-crochet.svg": vco_codes_de_sortie_d_un_crochet,
    "vco-crochet-et-regles-de-permission.svg": vco_crochet_et_regles_de_permission,
    "vco-crochets-hors-du-bac-a-sable.svg": vco_crochets_hors_du_bac_a_sable,
    "vco-confiance-de-l-espace-de-travail.svg": vco_confiance_de_l_espace_de_travail,
    "vco-anatomie-d-un-plugin.svg": vco_anatomie_d_un_plugin,
    "vco-place-de-marche-et-plugin.svg": vco_place_de_marche_et_plugin,
    "vco-trois-portees-d-installation.svg": vco_trois_portees_d_installation,
    "vco-ce-qu-un-plugin-coute.svg": vco_ce_qu_un_plugin_coute,
    "vco-relire-un-plugin-avant-installation.svg": vco_relire_un_plugin_avant_installation,
    "vco-distribuer-le-kit-a-une-equipe.svg": vco_distribuer_le_kit_a_une_equipe,
    "vco-bibliotheque-inventee.svg": vco_bibliotheque_inventee,
    "vco-trois-controles-d-une-dependance.svg": vco_trois_controles_d_une_dependance,
    "vco-api-hallucinee.svg": vco_api_hallucinee,
    "vco-diff-inattendu.svg": vco_diff_inattendu,
    "vco-chaine-de-verification.svg": vco_chaine_de_verification,
}
