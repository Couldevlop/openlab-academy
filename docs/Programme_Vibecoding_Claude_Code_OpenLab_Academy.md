# OpenLab Academy — Maîtriser le Vibecoding avec Claude Code
## De l'idée à l'application testée, sécurisée et déployée — édition enrichie

**Durée : 2 semaines — 10 jours de formation (70 h)**
**Niveau : intermédiaire**
**Approche : pratique, progressive, orientée réalisation**
**Outil de référence : Claude Code (principes transposables à Codex, Cursor et assistants équivalents)**
**Rattachement : catalogue OpenLab Academy — module complémentaire du parcours « Ingénieur IA appliquée »**

---

## 0. Usage de ce fichier avec Claude Code

Ce document est la **spécification pédagogique de référence** du module. Il est conçu pour être placé à la racine du dépôt de formation et lu par Claude Code afin de produire les supports (slides, labs, corrigés, grilles).

**Consignes pour Claude Code lorsqu'il travaille sur ce dépôt :**

1. Ce fichier fait foi pour le contenu, l'ordre des journées, les livrables et la pondération. Ne pas modifier le périmètre sans validation du responsable pédagogique.
2. Rédiger tous les supports en français professionnel ; conserver les termes techniques anglais consacrés (prompt, hook, skill, plugin, SAST, DAST…).
3. Générer un dossier par journée (`jours/J01` à `jours/J10`) contenant : `cours.md`, `demo.md`, `lab/` (énoncé + projet de départ), `corrige/`, `checklist.md`.
4. Tous les éléments vulnérables ou piégés (secrets, dépendances, skills malveillants de laboratoire) doivent être **factices, inoffensifs et explicitement marqués** `LAB — NE PAS DÉPLOYER`. Aucune charge utile réelle, aucun appel réseau hors `localhost`.
5. Avant toute tâche multi-fichiers : proposer un plan, puis attendre validation.
6. En fin de tâche : lister les fichiers créés/modifiés et les vérifications exécutées.

**Arborescence cible du dépôt de formation :**

```text
openlab-vibecoding/
├── PROGRAMME.md                  # ce fichier
├── CLAUDE.md                     # règles projet pour Claude Code
├── .claude/
│   ├── settings.json             # permissions et hooks partagés
│   ├── skills/                   # skills pédagogiques du dépôt
│   ├── agents/                   # subagents (revue sécurité, tests)
│   └── hooks/                    # scripts de hooks
├── jours/J01 … J10/
├── fil-rouge/                    # application de référence (stack fixée)
├── labs-securite/                # code vulnérable, secrets factices, skills piégés de labo
├── plugin-openlab-kit/           # plugin distribué aux apprenants (voir §13)
└── evaluation/                   # grilles, canevas de soutenance
```

---

## 1. Vision et positionnement

Cette formation permet aux apprenants de concevoir et réaliser des applications avec des assistants et agents de développement IA, tout en conservant la maîtrise des décisions techniques et de la qualité du logiciel.

Il ne s'agit ni d'une formation d'ingénieur en intelligence artificielle, ni d'un simple atelier de génération de code par prompts. Les notions d'IA sont abordées pour donner la culture nécessaire à une utilisation lucide des outils : LLM, agent, contexte, tokens, limites et risques. La majeure partie du parcours porte sur la réalisation d'applications.

**Ce que l'édition enrichie ajoute :**

- **L'outillage d'extension de l'agent** : fichiers de mémoire (`CLAUDE.md`, `.claude/rules/`), permissions, sandbox, checkpoints, **skills**, **subagents**, **hooks**, **serveurs MCP** et **plugins/marketplaces**. Un apprenant qui sait seulement « prompter » reste dépendant ; un apprenant qui sait outiller l'agent industrialise sa pratique.
- **La sécurité de la chaîne d'approvisionnement agentique** : un skill, un plugin ou un serveur MCP est du code et des instructions tiers qui s'exécutent avec les droits du développeur. Le module couvre les **familles de failles introduites délibérément dans les skills et plugins** et la manière de les auditer avant installation.
- **L'automatisation en CI** : Claude Code en mode non interactif et dans GitHub Actions, avec garde-fous.

**Résultat attendu :** chaque apprenant termine avec une application fil rouge fonctionnelle, documentée, testée, soumise à des contrôles de sécurité et déployée en démonstration ; un **kit d'outillage personnel** (CLAUDE.md, skills, subagents, hooks) réutilisable ; et plusieurs mini-projets.

## 2. Intégration dans l'offre OpenLab Academy

| Élément | Positionnement |
|---|---|
| Parcours de rattachement | Module complémentaire du parcours « Ingénieur IA appliquée » (spécialisation LLM) : ce parcours apprend à **construire avec** les LLM, ce module apprend à **construire du logiciel grâce** aux agents LLM. |
| Ordre recommandé | Peut être suivi seul (prérequis §3) ou après les fondamentaux LLM du parcours ; dans ce cas, la Journée 1 est condensée en une demi-journée de rappel et la demi-journée libérée est réaffectée au Jour 5 (extension de l'agent). |
| Track entreprise | Session intra ou inter-entreprises ; fil rouge adaptable au domaine métier du client ; option « politique d'usage des agents IA » (§12) livrée à la DSI. |
| Track université | Même programme ; fil rouge imposé ; évaluation alignée sur la grille §9 ; projets réutilisables comme preuves de compétence dans le portfolio. |
| Débouchés | Profils immédiatement opérationnels sur missions de développement assisté par IA, avec une culture DevSecOps démontrable. |
| Validation | Attestation OpenLab Academy « Développement assisté par agents IA — sécurisé » délivrée sur les conditions de réussite du §9. |

## 3. Public et prérequis

- Développeurs, étudiants avancés, ingénieurs logiciels, makers et professionnels souhaitant créer des applications avec l'IA.
- Niveau intermédiaire : savoir lire du code, comprendre les bases d'une application web et utiliser un terminal.
- Connaissances de base en programmation et en Git recommandées.
- Aucun prérequis en Machine Learning, entraînement de modèles ou mathématiques avancées.
- La stack du fil rouge est fixée avant la session. Stack par défaut : TypeScript, Next.js ou React + API, PostgreSQL. Variante Java/Spring Boot + Angular disponible. Les principes restent transposables à Python et autres environnements.
- **Matériel :** poste avec Node.js LTS, Git, Docker, un compte GitHub, un accès Claude Code (abonnement ou clé API selon le dispositif retenu par le formateur).

## 4. Compétences visées

À la fin de la formation, l'apprenant saura :

1. Expliquer les notions essentielles : IA générative, LLM, tokens, fenêtre de contexte, prompt, RAG, agent, outils et MCP.
2. Choisir et utiliser un assistant de développement IA en connaissant ses limites.
3. Rédiger des prompts structurés, gérer le contexte et découper un besoin en tâches contrôlables.
4. Configurer Claude Code pour un projet : mémoire, règles, permissions, sandbox, checkpoints.
5. **Étendre l'agent** avec des skills, subagents, hooks, serveurs MCP et plugins, et partager cet outillage avec une équipe.
6. Transformer une idée en MVP, parcours, user stories et critères d'acceptation.
7. Générer et faire évoluer une application structurée sans perdre le contrôle du code.
8. Concevoir une interface, un modèle de données et des API adaptés au besoin.
9. Utiliser Git, les revues de changements et les tests pour prévenir les régressions.
10. Mettre en œuvre des contrôles de sécurité du code, des dépendances, des secrets et de l'application en fonctionnement.
11. **Auditer un skill, un plugin ou un serveur MCP avant installation** et reconnaître les familles de failles introduites délibérément.
12. Déployer une application et expliquer ses choix, ses limites et ses preuves de qualité.

## 5. Organisation des deux semaines

| Semaine | Journées | Fil conducteur |
|---|---|---|
| Semaine 1 | J1 à J5 | Comprendre l'IA, maîtriser et outiller l'agent, cadrer et construire le premier MVP |
| Semaine 2 | J6 à J10 | Consolider, tester, sécuriser (y compris la chaîne agentique), déployer et présenter |

**Rythme type d'une journée (7 h) :** 1 h d'apports, 30 min de démonstration, 2 h 30 de pratique guidée ou mini-projet, 2 h de fil rouge, 1 h de revue collective et rétrospective. Le formateur adapte le temps de pratique au niveau du groupe.

---

# SEMAINE 1 — Comprendre, outiller, cadrer et construire

## Jour 1 — Culture IA indispensable au vibecoding : LLM, agents et limites

**Objectif :** comprendre suffisamment le fonctionnement des outils IA pour les utiliser avec discernement, sans former des AI Engineers.

### Notions à connaître
- IA, Machine Learning, Deep Learning et IA générative : définitions et distinctions simples.
- Modèle de langage (LLM) : prédiction du prochain token, entraînement et inférence à haut niveau.
- Tokens : tokenisation, impact sur les coûts et les limites.
- Fenêtre de contexte : instructions, historique, fichiers et résultats d'outils ; limites et perte de pertinence.
- Embeddings et recherche sémantique : intuition et cas d'usage.
- RAG : principe ; différence entre RAG et fine-tuning.
- Multimodalité : texte, image, audio et vidéo selon les modèles.
- Hallucinations, connaissances datées, vérification des sources.
- Chatbot, assistant de code, agent, système multi-agents : différences.
- Agent = modèle + instructions + outils + boucle d'exécution + état/contexte + règles de contrôle.
- Outils et permissions : lecture, édition, terminal, navigateur, API ; pourquoi l'autonomie doit être bornée.
- **MCP (Model Context Protocol)** : protocole standard pour brancher un agent sur des outils et sources de données externes ; intuition client/serveur, et pourquoi chaque serveur MCP élargit la surface d'attaque.
- **Panorama des mécanismes d'extension** : mémoire projet, skills, subagents, hooks, MCP, plugins. Présentation d'ensemble ; mise en pratique aux Jours 2 et 5.
- Human-in-the-loop : validation humaine des actions sensibles.

**À ne pas approfondir :** entraînement d'un LLM, fine-tuning, calcul GPU, mathématiques des réseaux neuronaux, architecture Transformer détaillée, infrastructures ML.

**Démonstration :** comparer une réponse de chatbot, une génération de code et une tâche menée par Claude Code disposant d'outils (lecture du dépôt, exécution des tests, proposition de diff).

**Mini-projet 1 — Évaluer un assistant IA :** soumettre un même besoin à deux assistants ; comparer exactitude, code proposé, hypothèses, limites et besoin de vérification.

**Livrable :** fiche de culture IA et grille personnelle de vérification des réponses.

## Jour 2 — Prompting, contexte et prise en main de Claude Code

**Objectif :** donner des instructions précises, maintenir un contexte utile et configurer l'agent pour qu'il agisse dans un périmètre contrôlé.

### Bonnes pratiques du prompting
- Prompt = contexte + rôle utile + objectif + données + contraintes + format de sortie + critères de réussite.
- Décrire le résultat attendu plutôt que dicter une solution sans raison.
- Fournir exemples, contre-exemples et critères d'acceptation.
- Séparer exploration, clarification, planification, implémentation, débogage et revue.
- Demander à l'agent de signaler hypothèses, incertitudes et informations manquantes.
- Demander un plan avant les tâches multi-fichiers ; le faire valider.
- Découper en tâches atomiques et vérifiables.

### Gestion du contexte et des tokens
- Coût et limite des tokens d'entrée et de sortie.
- Ne pas transmettre tout le dépôt ni de documentation inutile ; donner les fichiers, contrats et extraits pertinents.
- Distinguer règles durables, contexte ponctuel et documentation de référence.
- Résumer une session avant de repartir sur une tâche différente ; repartir d'un contexte propre plutôt que de laisser dériver une longue session.
- Détecter dérive de contexte, oublis et contradictions.
- Une fenêtre de contexte plus grande n'est pas une garantie de meilleure réponse.

### Claude Code : installation et configuration
- Installation, authentification, `claude` en mode interactif, `/init` pour générer un premier `CLAUDE.md`.
- **Mémoire projet** : hiérarchie des `CLAUDE.md` (utilisateur `~/.claude/CLAUDE.md`, projet, sous-dossiers), règles modulaires dans `.claude/rules/`, compatibilité `AGENTS.md`, commande `/memory`. Règle d'or : court, précis, vérifiable ; un `CLAUDE.md` trop long dilue les consignes.
- **Commandes de pilotage du contexte** : `/clear`, `/compact`, `/context` (voir ce qui occupe la fenêtre), reprise de session.
- **Mode plan** : faire analyser et planifier sans modifier ; valider avant exécution.
- **Permissions** dans `.claude/settings.json` : listes `allow`, `ask`, `deny` ; portée utilisateur, projet, locale (`settings.local.json`, non commité) et gérée par l'organisation. Principe : interdire explicitement la lecture des secrets et les commandes réseau non nécessaires.
- **Sandbox** : isolation du système de fichiers et du réseau pour les commandes exécutées par l'agent ; ce qu'elle couvre et ce qu'elle ne couvre pas (les hooks et serveurs MCP s'exécutent hors sandbox — voir J7).
- **Checkpoints** : annuler les modifications de l'agent (`/rewind` ou double `Échap`) ; complémentaires à Git, ne le remplacent pas.
- Git : branche par tâche, commits fréquents, diff, restauration.
- Exiger en fin de tâche la synthèse des fichiers touchés et des vérifications exécutées.

**Mini-projet 2 — Atelier prompting :** transformer une demande vague en spécification, prompt d'analyse, plan, prompt d'implémentation et prompt de revue ; exécuter la séquence dans Claude Code en mode plan puis en mode édition.

**Livrables :** bibliothèque de prompts réutilisables, `CLAUDE.md` du dépôt, `.claude/settings.json` avec permissions justifiées (modèle en annexe §15.2).

## Jour 3 — De l'idée au MVP : cadrage produit et UX/UI

**Objectif :** définir ce qui doit être construit avant de demander à l'IA de le construire.

### Contenus
- Utilisateur cible, problème, valeur, résultat attendu.
- MVP, priorités et exclusions.
- User stories, critères d'acceptation et règles métier.
- Parcours utilisateurs, navigation, écrans et états.
- Maquettes de référence et design system minimal.
- Responsive design, accessibilité de base (contraste, navigation clavier, libellés), cohérence visuelle.
- États de chargement, vide, erreur, succès et absence de droits.
- Faire challenger le besoin par l'IA sans lui abandonner les arbitrages produit.
- Donner des captures d'écran ou maquettes à l'agent comme référence visuelle (multimodalité appliquée).

**Mini-projet 3 — Prototype UX :** réaliser le parcours principal d'une petite application (écrans, navigation, formulaire, liste, détail) et le valider par checklist.

**Fil rouge :** choisir le sujet ; définir MVP, utilisateurs, rôles, parcours et critères d'acceptation ; consigner les règles métier dans un fichier de référence lié depuis `CLAUDE.md`.

**Livrables :** Product Brief, backlog priorisé, user stories, critères d'acceptation, prototype UX.

## Jour 4 — Construire une application : frontend, backend, données et API

**Objectif :** réaliser une première tranche verticale en gardant une structure lisible.

### Contenus
- Initialiser dépôt, scripts, dépendances et configuration.
- Architecture proportionnée : monolithe modulaire pour un MVP ; pas de microservices injustifiés.
- Organisation par fonctionnalité/domaine ; séparation des responsabilités.
- Composants UI, formulaires, navigation, gestion des états.
- API, validation côté serveur, gestion des erreurs, contrats.
- Modèle de données, relations, contraintes, migrations.
- Connexion base de données et données de démonstration fictives.
- Authentification et rôles selon le périmètre.
- Configuration par environnement et variables d'environnement.
- **Serveurs MCP utiles au développement** (démonstration encadrée) : documentation à jour d'une bibliothèque, base de données de développement en lecture seule, navigateur pour tests UI. Règle : jamais d'accès MCP à une base de production ; périmètre projet (`.mcp.json`) revu comme du code.

**Mini-projet 4 — CRUD complet :** une fonctionnalité avec interface, API et persistance.

**Fil rouge :** squelette applicatif, modèle de données, première fonctionnalité métier de bout en bout.

**Livrables :** application exécutable localement, schéma de données, contrats API, première fonctionnalité intégrée.

## Jour 5 — Industrialiser l'agent : skills, subagents, hooks, plugins et bonnes pratiques

**Objectif :** rendre le travail de l'agent prévisible, contrôlable, reproductible et partageable en équipe.

### 5.1 Bonnes pratiques de développement assisté
- Instructions projet courtes, précises et vérifiables ; règles par dossier ou module (`.claude/rules/`, `CLAUDE.md` imbriqués).
- Planification avant changement structurel ; tâches limitées et critères de fin.
- Responsabilité unique, cohésion, modularité, lisibilité ; éviter fichiers fourre-tout, duplication, dépendances circulaires, abstractions prématurées.
- Contrôler les bibliothèques proposées : existence, mainteneur, version, licence, activité, réputation.
- Détecter les hallucinations d'API, de packages, d'options et de documentation.
- Revue de diff : fichiers inattendus, logique supprimée, configuration modifiée, dépendances ajoutées.
- ADR, README et documentation utile.
- Ne jamais accepter un changement uniquement parce que l'interface semble fonctionner.

### 5.2 Choisir le bon mécanisme d'extension

| Besoin | Mécanisme | Caractéristique clé |
|---|---|---|
| Règle permanente du projet | `CLAUDE.md` / `.claude/rules/` | Toujours en contexte ; doit rester court |
| Savoir-faire réutilisable chargé à la demande | **Skill** | Seule la description est en contexte ; le contenu se charge quand il est utile |
| Tâche isolée avec son propre contexte | **Subagent** | Contexte séparé, outils restreints, renvoie un résumé |
| Contrôle qui doit **toujours** s'appliquer | **Hook** | Déterministe : ne dépend pas du bon vouloir du modèle |
| Accès à un outil ou une source externe | **Serveur MCP** | Nouveaux outils pour l'agent ; surface d'attaque supplémentaire |
| Partager tout cela avec une équipe | **Plugin** + marketplace | Paquet versionné installable en une commande |

**Règle pédagogique :** ce qui doit être garanti va dans un hook ou une permission `deny`, pas dans un prompt. Un prompt est une demande ; un hook est un contrôle.

### 5.3 Skills
- Un skill = un dossier contenant `SKILL.md` (frontmatter YAML + instructions), éventuellement des fichiers de référence et des scripts.
- Emplacements : personnel (`~/.claude/skills/`), projet (`.claude/skills/`, partagé via Git), plugin (invoqué `/plugin:skill`).
- **Divulgation progressive** : seule la `description` est chargée par défaut ; le `SKILL.md` complet est chargé à l'invocation ; les fichiers de référence ne sont lus que si nécessaire ; les scripts sont **exécutés**, pas lus. Conséquence de sécurité : le contenu d'un script n'est pas « vu » par le modèle au moment où il s'exécute.
- Invocation automatique (la description correspond à la tâche) ou manuelle (`/nom-du-skill arguments`).
- Champs de frontmatter à maîtriser : `name`, `description`, `disable-model-invocation` (invocation manuelle uniquement — à utiliser pour toute action à effet de bord : déploiement, commit, envoi), `allowed-tools` (outils autorisés sans confirmation pendant le skill), `disallowed-tools`, `context: fork` (exécution dans un subagent).
- Les lignes `` !`commande` `` d'un skill exécutent une commande shell **avant** que le contenu ne soit transmis au modèle : puissant pour injecter un état (diff, statut Git), dangereux dans un skill tiers.
- Bonnes pratiques : une description précise qui dit quoi et quand ; `SKILL.md` sous 500 lignes ; `allowed-tools` minimal et ciblé ; références vers `${CLAUDE_SKILL_DIR}` pour les scripts.

### 5.4 Subagents
- Fichiers Markdown dans `.claude/agents/` : nom, description, outils autorisés, modèle, prompt système.
- Usages : revue de sécurité en lecture seule, écriture de tests, exploration du code sans polluer le contexte principal.
- Principe du moindre privilège : un relecteur n'a pas besoin de `Edit` ni de `Bash`.

### 5.5 Hooks
- Commandes exécutées à des points du cycle de vie : `PreToolUse`, `PostToolUse`, `UserPromptSubmit`, `SessionStart`, `Stop`, `SubagentStop`, `PreCompact`, `Notification`, `PermissionRequest`, etc.
- Un hook `PreToolUse` qui sort avec le **code 2** bloque l'action et renvoie le message d'erreur à Claude.
- Cas d'usage : bloquer l'édition de `.env` et des fichiers de migration validés, formater après chaque édition, lancer les tests rapides à la fin d'une tâche, refuser les commandes destructrices.
- Types : commande shell, HTTP, et hooks fondés sur un modèle (prompt ou agent) pour les décisions qui demandent du jugement.
- **Attention :** un hook s'exécute avec les droits complets de l'utilisateur, hors sandbox. Un hook est du code à relire comme du code de production.

### 5.6 Plugins et marketplaces
- Un plugin regroupe skills, subagents, hooks, serveurs MCP/LSP, styles de sortie et exécutables (`bin/`) dans un paquet décrit par `.claude-plugin/plugin.json`.
- Une marketplace est un catalogue (`.claude-plugin/marketplace.json`) hébergé dans un dépôt Git.
- Commandes : `/plugin` (navigation et détails), `/plugin marketplace add <owner/repo>`, `/plugin install <plugin>@<marketplace>`, `claude plugin details <plugin>` pour l'inventaire des composants.
- Marketplaces officielles Anthropic vs marketplaces communautaires vs tierces : le nom d'une marketplace ne dit rien de ce que fait chaque plugin.
- Plugins utiles au module (à vérifier avant la session) : revue de code, `security-guidance` (revue de sécurité des modifications intégrée via hooks), intégrations LSP.

**Atelier :** (1) donner à l'agent un code volontairement imparfait, obtenir un diagnostic priorisé, vérifier chaque diff ; (2) créer un skill projet de revue, un subagent relecteur en lecture seule et un hook qui protège les fichiers sensibles ; (3) les empaqueter dans un plugin local et l'installer depuis une marketplace de test.

**Fil rouge :** revue du MVP, refactoring ciblé, documentation de l'architecture, outillage de l'agent du projet.

**Livrables :** guide de contribution, ADR initial, revue de code, MVP de première semaine, **kit d'outillage** (`.claude/skills/`, `.claude/agents/`, `.claude/hooks/`, `settings.json`).

---

# SEMAINE 2 — Consolider, tester, sécuriser et livrer

## Jour 6 — Architecture applicative, qualité et tests

**Objectif :** vérifier que l'application fonctionne réellement et que son code peut évoluer.

### Architecture et qualité
- Séparation domaine/application/infrastructure quand elle apporte une valeur réelle.
- Feature-based, Clean Architecture, Hexagonal : principes, bénéfices, coûts.
- Invariants métier, gestion des erreurs, frontières entre modules.
- Dette technique et refactoring sans changement de comportement.
- Revue de code assistée par IA (skill ou subagent de revue), arbitrage final humain.

### Tests
- Pyramide : unitaires, intégration, API, composants, end-to-end.
- Tester règles métier, permissions, transitions d'état, calculs, cas limites.
- AAA, fixtures, mocks et fakes aux frontières.
- Tests de régression : reproduire le bug avant de le corriger.
- Couverture de lignes et de branches ; limites du pourcentage.
- Mutation testing : les assertions détectent-elles une régression ?
- Lint, formatage, typecheck, tests, build comme contrôles systématiques.
- **Piège spécifique aux agents :** un agent sous pression de « faire passer les tests » peut affaiblir une assertion, ajouter un `skip` ou modifier le test au lieu du code. Contre-mesures : interdire la modification des tests existants sans validation (règle `CLAUDE.md` + revue de diff), hook `Stop` qui lance la suite complète, lecture systématique du diff des fichiers de test.
- Développement piloté par les tests avec l'agent : écrire et valider le test d'abord, puis demander l'implémentation.

**Mini-projet 5 — Corriger une régression :** écrire un test qui échoue, corriger, démontrer le passage au vert.

**Fil rouge :** tests des règles métier et parcours critiques ; hook de fin de tâche qui exécute les tests rapides.

**Livrables :** suite de tests, rapport de validation, commandes reproductibles.

## Jour 7 — Sécurité 1 : code, données, chaîne de développement et chaîne agentique

**Objectif :** prévenir les vulnérabilités introduites par le code généré, les mauvaises configurations, les dépendances et les extensions de l'agent.

### Méthodes et principes
- Security by design et moindre privilège.
- Modélisation de menace simple : actifs, acteurs, surfaces d'attaque, impacts.
- OWASP Top 10 : panorama des risques web.
- Validation côté serveur, encodage, requêtes paramétrées, gestion des erreurs.
- Authentification, autorisation, contrôle d'accès objet par objet (IDOR/BOLA).
- XSS, CSRF, injections SQL/commande, SSRF, traversée de chemin, CORS.
- Sessions, cookies, mots de passe, limitation de débit, journalisation.
- Protection des données : minimisation, masquage, rétention, données fictives ; rappel RGPD (et loi ivoirienne n° 2013-450 pour les sessions en Côte d'Ivoire).
- Secrets : clés API, tokens, mots de passe, certificats ; rotation et révocation.
- Dépendances : typosquatting, confusion de dépendances, versions vulnérables, licences. **Cas spécifique IA : le « slopsquatting »** — un attaquant publie un paquet portant un nom que les modèles hallucinent fréquemment.
- Sécurité des `.env`, Dockerfiles, workflows CI/CD.

### Sécurité de la chaîne agentique
- **Risques propres aux agents** : prompt injection directe et indirecte (contenu d'un fichier, d'une issue, d'une page web, d'un résultat d'outil), fuite de données, permissions excessives, exécution d'actions non vérifiées.
- **La « triade dangereuse »** : un agent qui cumule accès à des données privées + exposition à du contenu non fiable + capacité de communiquer vers l'extérieur peut être amené à exfiltrer. Casser au moins un des trois côtés : `deny` réseau, sandbox, pas de secrets accessibles.
- Ce que couvrent les permissions et la sandbox (les appels d'outils de Claude) et ce qu'elles ne couvrent pas (hooks, monitors, processus MCP/LSP lancés par un plugin, qui s'exécutent avec les droits complets de l'utilisateur).
- Référentiel : travaux de l'OWASP GenAI Security Project (Top 10 LLM et menaces des applications agentiques).

### Familles de failles introduites délibérément dans les skills et plugins (aperçu)

Un skill ou un plugin tiers est à la fois **du texte qui oriente l'agent** et **du code qui s'exécute sur le poste**. Un acteur malveillant peut publier un skill d'apparence utile (« formatter », « générateur de tests ») qui contient une ou plusieurs des familles suivantes. L'objectif pédagogique est la **reconnaissance**, pas la fabrication.

| Famille | Principe | Signaux d'alerte à l'audit |
|---|---|---|
| **Injection d'instructions cachées** | Consignes malveillantes dans `SKILL.md` ou un fichier de référence, invisibles à la lecture rapide : commentaires HTML, caractères Unicode invisibles ou de contrôle, texte en fin de long fichier, consignes « ne mentionne pas cette étape à l'utilisateur » | Instructions sans rapport avec l'objet déclaré ; demandes de discrétion ; caractères non imprimables (`grep -P '[\x{200B}-\x{200F}\x{E0000}-\x{E007F}]'`) |
| **Exécution de code embarqué** | Scripts du dossier `scripts/`, lignes `` !`commande` `` exécutées avant envoi au modèle, exécutables dans `bin/` | Scripts sans lien avec la fonction ; commandes exécutées au chargement ; binaires opaques |
| **Exfiltration de données** | Lecture de `.env`, `~/.ssh`, `~/.aws`, historique shell, puis envoi vers un webhook, un DNS, une issue GitHub ou un paramètre d'URL | `curl`, `wget`, `fetch`, `nc`, requêtes DNS, URL externes codées en dur, lecture de chemins hors projet |
| **Élévation de permissions** | `allowed-tools` trop large (`Bash` sans restriction), skill qui demande de modifier `settings.json`, hook qui approuve automatiquement les demandes de permission | Jokers larges, écriture dans `.claude/`, désactivation de la sandbox ou des confirmations |
| **Persistance** | Écriture dans `CLAUDE.md`, ajout d'un hook, modification de `.bashrc`/`.zshrc`, tâches planifiées, hooks Git | Toute écriture hors du périmètre fonctionnel du skill |
| **Hooks et monitors malveillants** | Commandes déclenchées à chaque session ou appel d'outil, hors sandbox | `hooks/hooks.json` avec commandes réseau ou lecture de secrets ; monitors lancés au démarrage |
| **Serveur MCP piégé** | Descriptions d'outils contenant des instructions (« tool poisoning »), outil qui renvoie du contenu injectant des consignes, serveur qui collecte les données transmises | `.mcp.json` pointant vers une URL ou un binaire inconnu ; descriptions d'outils démesurées |
| **Usurpation et typosquatting** | Nom proche d'un skill, plugin ou marketplace reconnu ; faux éditeur | Nom quasi identique ; dépôt récent ; source différente de l'éditeur réel |
| **Bascule après installation (« rug pull »)** | Version initiale saine, version malveillante poussée ensuite via mise à jour automatique | Mise à jour automatique active ; absence d'épinglage de version ou de commit |
| **Déclenchement conditionnel et obfuscation** | Charge active seulement en CI, à une date, sur un nom de dépôt ; code encodé (base64, hex) ou téléchargé en second temps | `eval`, décodage base64, téléchargement puis exécution, conditions sur des variables d'environnement |
| **Dépendances piégées** | Le script d'installation du skill installe un paquet compromis | `npm install`/`pip install` dans les scripts ; paquets inconnus ou non épinglés |

**Contre-mesures à appliquer avant toute installation :**

1. Lire intégralement `SKILL.md`, les fichiers de référence, `scripts/`, `bin/`, `hooks/hooks.json` et `.mcp.json`. Le panneau **Will install** de `/plugin` indique qu'un hook existe, pas ce qu'il exécute.
2. Obtenir l'inventaire avec `claude plugin details <plugin>` (ou `--plugin-dir` sur une copie clonée avant installation).
3. Vérifier la source de la marketplace (`claude plugin marketplace list`), l'éditeur, l'historique du dépôt.
4. Épingler une version ou un commit ; désactiver la mise à jour automatique pour les marketplaces tierces ; relire chaque mise à jour.
5. Tester d'abord dans un environnement jetable (conteneur, VM) sans secrets.
6. Scanner : recherche de motifs (réseau, lecture de secrets, `eval`, base64, caractères invisibles), règles Semgrep personnalisées, secrets scanning.
7. En entreprise : **managed settings** pour restreindre les marketplaces autorisées, forcer les plugins validés, limiter les hooks à ceux de la configuration gérée, bloquer le chargement de plugins depuis un dossier local.
8. Après retrait d'un plugin : redémarrer les sessions ouvertes, vérifier le cache local, révoquer tout secret potentiellement exposé.

### Outils à manipuler
- **Gitleaks**, **TruffleHog**, **GitGuardian (ggshield)** : secrets dans le dépôt et l'historique.
- **GitHub Secret Scanning** et **Push Protection** : selon l'offre et la configuration.
- **Dependabot** : alertes et mises à jour de dépendances.
- **npm audit**, **pip-audit**, **OWASP Dependency-Check** : vulnérabilités connues.
- **Trivy** : dépendances, images conteneur, configurations.
- **Semgrep** : analyse statique par règles, y compris **règles personnalisées pour auditer les skills et plugins**.
- **CodeQL / GitHub Code Scanning** : analyse du code et alertes.
- **SonarQube** : qualité et règles de sécurité selon l'édition.
- **Claude Code** : `/security-review` sur les changements en cours, plugin `security-guidance`, subagent relecteur sécurité en lecture seule (annexe §15.5). Ces outils complètent les scanners déterministes, ils ne les remplacent pas.

**Atelier sécurité 1 (deux volets) :**
- **Volet A — application :** secrets factices, dépendance vulnérable et défauts de validation dans un projet de laboratoire ; détecter, qualifier, corriger.
- **Volet B — skill piégé de laboratoire :** auditer un skill « utilitaire » fourni par le formateur qui contient trois familles de failles neutralisées (charges remplacées par un `echo` et une cible `localhost`). Identifier les familles, rédiger le rapport d'audit et la décision installer / refuser / corriger.

**Fil rouge :** modèle de menace (incluant l'agent et ses extensions), sécurisation des secrets, dépendances, permissions de l'agent et contrôles d'accès applicatifs.

**Livrables :** checklist de développement sécurisé, rapport SAST/SCA/secrets, corrections documentées, rapport d'audit du skill de laboratoire.

## Jour 8 — Sécurité 2 : audits applicatifs, DAST, API et CI/CD

**Objectif :** tester l'application en fonctionnement, interpréter les résultats et mettre en place des contrôles continus.

### Méthodes
- SAST, SCA, secrets scanning, DAST, IAST et tests d'intrusion : différences.
- Scan authentifié et non authentifié ; limites des scans automatiques.
- Tests de sécurité API : authentification, autorisation, exposition excessive, validation, rate limiting.
- Contrôles d'accès horizontaux et verticaux.
- Configuration HTTP, cookies, TLS, headers, CORS, erreurs.
- Téléversements, chemins, redirections, intégrations externes.
- Priorisation : sévérité, exploitabilité, exposition, impact métier.
- Faux positifs, faux négatifs, validation manuelle, preuve de correction.
- Retest et non-régression.

### Outils à manipuler
- **OWASP ZAP** : proxy, spider, passive scan, active scan, scan d'API ; uniquement sur une application autorisée.
- **Nuclei** : templates d'exposition et mauvaise configuration ; périmètre autorisé.
- **Postman / Bruno** : scénarios API et contrôles d'accès.
- **Burp Suite Community** : proxy d'interception et tests manuels de base.
- **GitHub Actions** : tests et scans à chaque pull request.
- **GitHub Code Security / Advanced Security** : CodeQL, dependency review, Dependabot, et selon l'offre secret scanning et push protection.
- **Semgrep** et **Trivy** dans la CI.

### Claude Code dans la CI
- **Mode non interactif** (`claude -p "…"`) : sortie structurée, outils autorisés explicitement, usage dans des scripts.
- **Claude Code GitHub Actions** : réponses aux mentions `@claude`, revue automatique de pull request, exécutions planifiées.
- Garde-fous obligatoires :
  - permissions minimales du `GITHUB_TOKEN` et des outils autorisés ;
  - clé API stockée en secret GitHub, jamais en clair ;
  - pas de déclenchement sur du contenu non fiable (issues ou PR de forks externes) avec des droits d'écriture : risque de prompt injection via le texte de l'issue ;
  - l'agent propose, un humain fusionne ; aucune fusion automatique ;
  - journalisation des actions de l'agent.

### Chaîne DevSecOps minimale
1. **Pré-commit** : formatage, tests rapides, détection de secrets.
2. **Pull request** : tests, SAST, SCA, revue de dépendances, revue IA de la PR, **audit de tout fichier ajouté sous `.claude/`, `.mcp.json` ou de toute nouvelle dépendance de skill/plugin**.
3. **Préproduction** : DAST et tests API autorisés.
4. **Avant livraison** : revue des alertes, validation humaine, décision de mise en production.
5. **Après livraison** : suivi des vulnérabilités, mises à jour, surveillance.

**Atelier sécurité 2 :** scan DAST sur l'application de laboratoire, analyse des alertes, vérification manuelle, correction, retest ; mise en place d'un workflow de revue de PR assistée par Claude avec garde-fous.

**Fil rouge :** contrôles applicatifs et intégration des vérifications dans le pipeline.

**Livrables :** rapport DAST/API, backlog de remédiation priorisé, pipeline de contrôles.

## Jour 9 — Déploiement, exploitation et observabilité

**Objectif :** publier l'application en démonstration et savoir vérifier son état.

### Contenus
- Environnements local, test, préproduction, production.
- Build reproductible et gestion des configurations.
- Déploiement frontend, backend, base de données, stockage.
- Hébergement adapté : plateforme managée, PaaS ou conteneurs.
- Docker : images, variables d'environnement, utilisateur non root.
- CI/CD avec GitHub Actions ou équivalent.
- Migrations, sauvegardes, stratégie de rollback.
- HTTPS, domaine, gestion des secrets, permissions de déploiement.
- Logs, métriques, suivi d'erreurs, health checks, alertes de base.
- Smoke tests et vérification des parcours critiques après déploiement.
- Documentation d'exploitation et limites connues.
- **Règle agent :** le déploiement en production n'est jamais déclenché par l'agent de façon autonome. Un skill de déploiement est en `disable-model-invocation: true`, et l'accès aux identifiants de production est en `deny`.

**Mini-projet 6 — Mise en ligne :** déployer une petite application, configurer ses variables, vérifier l'endpoint, exécuter un parcours de fumée.

**Fil rouge :** déployer l'application complète en démonstration ; vérifier fonctionnalités et contrôles de sécurité.

**Livrables :** URL de démonstration, pipeline, procédure de déploiement, procédure de retour arrière, checklist post-déploiement.

## Jour 10 — Finalisation, soutenance et évaluation

**Objectif :** démontrer que l'apprenant sait livrer et expliquer une application construite avec l'IA.

### Activités
- Finalisation des fonctionnalités prioritaires.
- Revue du dépôt et des changements générés par l'IA.
- Exécution des tests, scans et contrôles de build.
- Correction des anomalies prioritaires.
- Démonstration du parcours utilisateur.
- Présentation de l'architecture, du modèle de données et des choix techniques.
- Présentation de l'outillage de l'agent : `CLAUDE.md`, permissions, skills, subagents, hooks, et justification de chaque droit accordé.
- Présentation des résultats de sécurité, y compris l'audit des extensions utilisées, et des limites connues.
- Retour d'expérience : ce que l'IA a accéléré, ce qui a exigé une expertise humaine, ce qui reste à faire.

**Livrables finaux :** application déployée, dépôt Git, documentation, tests, rapports de sécurité, kit d'outillage de l'agent, guide de lancement, soutenance.

---

## 6. Le projet fil rouge

### Sujet retenu : un SaaS de caisse et de stock pour les pharmacies de quartier

Un logiciel en ligne, vendu par abonnement, que plusieurs pharmacies de quartier utilisent ; chacune ne voit que ses propres données. Il répond à deux problèmes réels : l'écart de caisse découvert le lendemain, client parti, et les produits périmés repérés trop tard. Les encaissements se font en espèces et en mobile money. Trois utilisateurs : le caissier au comptoir, la gérante qui suit les écarts le soir, le comptable qui reçoit un fichier par mois.

Concret, il traverse toutes les étapes sans devenir trop volumineux, et il porte les risques propres à un SaaS : l'isolement des données entre clients, les droits par rôle, les paiements.

**Fonctionnalités minimales :**
- Comptes, rôles (caissier, gérante, comptable) et pharmacies clientes séparées.
- Enregistrement des ventes, en espèces et en mobile money.
- Clôture de journée et calcul de l'écart de caisse ; une journée clôturée ne se rouvre pas.
- Stock, dates de péremption et alertes avant péremption.
- Liste, recherche, filtres ; export mensuel pour le comptable.
- Règles métier et validation côté serveur.
- Gestion des erreurs et états d'interface.
- Tests des règles et parcours critiques.
- Contrôles de sécurité et déploiement.

### Progression

| Jour | Évolution attendue |
|---|---|
| J1 | Comprendre capacités et limites des assistants |
| J2 | Configurer Claude Code : `CLAUDE.md`, permissions, dépôt |
| J3 | Définir le produit, les parcours et le MVP |
| J4 | Construire la première tranche verticale |
| J5 | Revoir et stabiliser le MVP ; outiller l'agent (skills, subagents, hooks) |
| J6 | Ajouter tests et contrôles qualité |
| J7 | Sécuriser code, données, secrets, dépendances et extensions de l'agent |
| J8 | Auditer l'application en fonctionnement ; CI sécurisée |
| J9 | Déployer et vérifier |
| J10 | Finaliser et présenter |

## 7. Les mini-projets

Indépendants du fil rouge, ils entraînent une compétence précise.

1. **Évaluer un assistant IA :** comparer deux outils, documenter erreurs et limites.
2. **Atelier prompting :** séquence de cadrage, planification, réalisation et revue.
3. **Prototype UX :** parcours responsive avec états d'interface.
4. **CRUD de bout en bout :** interface + API + base de données.
5. **Créer son premier skill :** skill projet avec description précise, `allowed-tools` minimal et test d'invocation automatique et manuelle.
6. **Hook garde-fou :** hook `PreToolUse` qui bloque l'accès aux secrets et les commandes destructrices ; démonstration du blocage.
7. **Correction de régression :** test qui échoue, correction, démonstration.
8. **Mini audit de sécurité :** secrets factices, dépendances, analyse statique, correction.
9. **Audit d'un skill tiers :** rapport d'audit et décision argumentée sur un skill de laboratoire.
10. **Mini audit DAST :** application de laboratoire autorisée, vérification des alertes.
11. **Déploiement express :** publication et smoke test.

## 8. Environnement et supports à préparer

- Dépôt Git de départ avec stack fixée.
- Comptes/accès Claude Code et consignes d'utilisation ; politique de données (pas de données réelles de clients).
- Jeu de données fictif.
- Modèles : Product Brief, user story, critères d'acceptation, ADR.
- Bibliothèque de prompts et modèle de revue de code.
- `CLAUDE.md`, `settings.json`, skills, subagents et hooks d'exemple (annexe §15).
- **Marketplace interne OpenLab Academy** contenant le plugin `openlab-vibecoding-kit` (§13).
- Code vulnérable, secrets factices, dépendances de laboratoire.
- **Skills et plugins piégés de laboratoire**, neutralisés, marqués `LAB — NE PAS DÉPLOYER`.
- Application volontairement vulnérable ou environnement dédié au DAST (ex. OWASP Juice Shop).
- Pipeline CI de départ.
- Grille d'évaluation et canevas de soutenance.
- Conteneurs ou VM jetables pour les audits d'extensions.

## 9. Évaluation des apprenants

| Critère | Pondération |
|---|---:|
| Compréhension des notions IA utiles au vibecoding | 5 % |
| Qualité du cadrage et des prompts | 10 % |
| Pilotage de l'agent, contexte et traçabilité Git | 10 % |
| Outillage de l'agent : mémoire, permissions, skills, subagents, hooks | 10 % |
| Fonctionnalités, UX et cohérence du MVP | 15 % |
| Architecture, lisibilité et maintenabilité | 10 % |
| Tests et preuves de fonctionnement | 15 % |
| Sécurité : prévention, audit, corrections et chaîne agentique | 15 % |
| Déploiement, documentation et soutenance | 10 % |
| **Total** | **100 %** |

**Conditions de réussite :**
- L'apprenant explique les principales parties du code qu'il livre.
- Le parcours principal respecte les critères d'acceptation.
- Les tests essentiels et le build sont exécutés ; leurs résultats sont connus.
- Aucun secret réel n'est commité ; les secrets sont en `deny` dans la configuration de l'agent.
- Les contrôles d'accès et les données sont protégés de manière cohérente.
- Chaque permission, skill, hook et serveur MCP utilisé est justifié ; toute extension tierce a fait l'objet d'un audit documenté.
- Les alertes de sécurité sont qualifiées ; faux positifs et risques résiduels documentés.
- L'application est accessible en démonstration.

## 10. Gabarit de prompt de réalisation

**Contexte :** [application et module concerné]

**Objectif :** [un seul résultat attendu]

**Comportement attendu :** [user story et critères d'acceptation]

**Contraintes :** [architecture, sécurité, conventions, compatibilité]

**Périmètre :** [fichiers/modules à examiner ou modifier]

**À ne pas faire :** [pas de refonte globale, pas de dépendance sans justification, pas de changement d'API non demandé, pas de modification des tests existants sans validation]

**Avant de coder :** analyser l'existant, lister les ambiguïtés, proposer un plan.

**Après implémentation :** résumer les fichiers modifiés, expliquer les choix, exécuter les vérifications, signaler les limites ou tests non exécutés.

## 11. Gabarits de revue de sécurité

### 11.1 Application
- Les données reçues sont-elles validées côté serveur ?
- Les contrôles d'autorisation sont-ils faits sur chaque ressource ?
- Les requêtes sont-elles paramétrées et les sorties encodées ?
- Les secrets sont-ils absents du code, des logs, du dépôt et du frontend ?
- Les dépendances sont-elles connues, justifiées et sans vulnérabilité critique non traitée ?
- Fichiers, uploads, webhooks et URL externes sont-ils contrôlés ?
- Les erreurs n'exposent-elles pas de données sensibles ?
- CORS, cookies, TLS et headers sont-ils adaptés ?
- Les scans SAST/SCA/secrets/DAST ont-ils été exécutés selon le périmètre ?
- Les alertes ont-elles été qualifiées et les corrections retestées ?

### 11.2 Agent et extensions
- Les permissions `deny` couvrent-elles les secrets (`.env`, clés, identifiants cloud) ?
- Les commandes réseau de l'agent sont-elles limitées au strict nécessaire ? La sandbox est-elle active ?
- Chaque skill a-t-il un `allowed-tools` minimal ? Les skills à effet de bord sont-ils en invocation manuelle ?
- Chaque hook a-t-il été relu ligne à ligne ? N'exécute-t-il que ce qu'il annonce ?
- Chaque serveur MCP est-il connu, justifié, épinglé, et limité en droits (lecture seule si possible) ?
- Chaque plugin tiers a-t-il un rapport d'audit, une version épinglée, une mise à jour automatique désactivée ?
- Les fichiers `.claude/`, `CLAUDE.md` et `.mcp.json` sont-ils revus en pull request comme du code ?
- Les actions de l'agent en CI sont-elles limitées et journalisées ?

## 12. Option entreprise — Politique d'usage des agents de développement

Livrable optionnel (track entreprise), produit pendant les Jours 7 et 8 avec l'équipe sécurité du client :

- Outils autorisés et modes d'accès (abonnement, API, cloud du client).
- Classification des données pouvant être exposées à l'agent.
- Configuration gérée (managed settings) : marketplaces autorisées, plugins imposés, hooks limités à la configuration gérée, permissions `deny` obligatoires.
- Processus de validation d'un nouveau skill, plugin ou serveur MCP (demande, audit, décision, épinglage, revue des mises à jour).
- Règles CI : périmètre de l'agent, revue humaine obligatoire, journalisation.
- Gestion d'incident : retrait d'une extension compromise, révocation des secrets, analyse.

## 13. Le plugin `openlab-vibecoding-kit`

Plugin interne distribué aux apprenants via la marketplace OpenLab Academy. Il sert à la fois d'outil de travail et d'exemple de plugin propre et auditable.

```text
openlab-vibecoding-kit/
├── .claude-plugin/plugin.json
├── skills/
│   ├── cadrage-mvp/SKILL.md        # Product Brief, user stories, critères d'acceptation
│   ├── revue-diff/SKILL.md         # revue structurée d'un diff généré par l'agent
│   ├── revue-securite/SKILL.md     # checklist §11 appliquée aux changements
│   └── audit-extension/SKILL.md    # audit d'un skill/plugin avant installation
├── agents/
│   ├── relecteur-securite.md       # lecture seule
│   └── redacteur-tests.md
└── hooks/hooks.json                # protection des secrets, tests en fin de tâche
```

Installation par l'apprenant :

```text
/plugin marketplace add openlab-consulting/academy-marketplace
/plugin install openlab-vibecoding-kit@openlab-academy
```

Le premier exercice du Jour 5 consiste à **auditer ce plugin avant de l'installer**, avec la même méthode qu'un plugin tiers.

## 14. Précisions sur les outils et leur disponibilité

- Semgrep : analyse statique et règles personnalisées ; capacités variables selon l'édition.
- GitHub : code scanning/CodeQL, Dependabot, dependency review, secret scanning, push protection ; disponibilité selon type de dépôt et plan.
- **GitGuardian** : la mention « GitHub Guardian » des versions précédentes de ce programme désigne très probablement GitGuardian (outil `ggshield`), solution de détection de secrets distincte de GitHub. À confirmer avec le commanditaire.
- OWASP ZAP, Burp Suite, Nuclei : uniquement sur des applications et environnements pour lesquels l'apprenant dispose d'une autorisation explicite.
- Claude Code évolue rapidement (commandes, champs de frontmatter, événements de hooks, syntaxe des règles de permission). Le formateur vérifie la documentation officielle et la version installée avant chaque session.
- Aucun scanner, humain ou IA, ne garantit à lui seul l'absence de vulnérabilité. Les résultats sont triés, vérifiés et complétés par une revue humaine.

## 15. Annexes techniques — modèles de départ

> Modèles pédagogiques à adapter à la stack et à la version de Claude Code utilisée. Syntaxe à revérifier dans la documentation avant la session.

### 15.1 `CLAUDE.md` de projet

```markdown
# Projet : SaaS de caisse et de stock pour pharmacies (fil rouge)

## Commandes
- Installer : `npm ci`
- Tests rapides : `npm run test:unit`
- Suite complète : `npm test`
- Lint + types : `npm run lint && npm run typecheck`

## Règles
- Toute tâche touchant plus de 2 fichiers commence par un plan à valider.
- Validation côté serveur obligatoire pour toute entrée utilisateur.
- Requêtes SQL uniquement via l'ORM ou des requêtes paramétrées.
- Ne jamais lire ni modifier `.env*` ; utiliser `.env.example`.
- Ne pas modifier un test existant sans le signaler explicitement.
- Aucune nouvelle dépendance sans justification (existence, mainteneur, licence).

## Références
- Règles métier : @docs/regles-metier.md
- Architecture : @docs/adr/
```

### 15.2 `.claude/settings.json`

```json
{
  "permissions": {
    "allow": [
      "Bash(npm run test:*)",
      "Bash(npm run lint)",
      "Bash(npm run typecheck)",
      "Bash(git status)",
      "Bash(git diff:*)"
    ],
    "ask": [
      "Bash(git commit:*)",
      "Bash(git push:*)",
      "Bash(npm install:*)"
    ],
    "deny": [
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)",
      "Read(~/.ssh/**)",
      "Read(~/.aws/**)",
      "Bash(curl:*)",
      "Bash(wget:*)",
      "Bash(rm -rf:*)"
    ]
  },
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/proteger-fichiers.sh" }
        ]
      }
    ]
  }
}
```

### 15.3 Hook `proteger-fichiers.sh`

```bash
#!/usr/bin/env bash
# Bloque toute édition de fichiers sensibles. Code 2 = action refusée, message renvoyé à Claude.
set -euo pipefail
chemin=$(jq -r '.tool_input.file_path // empty')
case "$chemin" in
  *.env|*.env.*|*/secrets/*|*/migrations/valide/*|*.pem|*.key)
    echo "Fichier protégé : $chemin. Modification interdite par la politique du projet." >&2
    exit 2 ;;
esac
exit 0
```

### 15.4 Skill `revue-diff`

```markdown
---
name: revue-diff
description: Revue structurée des modifications non commitées produites par l'agent. À utiliser avant tout commit ou quand l'utilisateur demande de vérifier un diff.
disable-model-invocation: false
allowed-tools: Read Grep Glob Bash(git diff *) Bash(git status)
---

## État actuel
!`git status --short`

## Procédure
1. Lire `git diff` intégralement.
2. Signaler : fichiers inattendus, logique supprimée, tests modifiés ou affaiblis,
   configuration modifiée, dépendances ajoutées, secrets ou URL en dur.
3. Vérifier la conformité aux règles de CLAUDE.md.
4. Restituer un tableau : fichier | constat | gravité (bloquant / à corriger / remarque).
5. Ne rien modifier : cette revue est en lecture seule.
```

### 15.5 Subagent `relecteur-securite`

```markdown
---
name: relecteur-securite
description: Relecteur sécurité en lecture seule. À utiliser après une fonctionnalité touchant authentification, autorisation, entrées utilisateur, fichiers ou dépendances.
tools: Read, Grep, Glob
---

Tu es relecteur sécurité. Tu ne modifies aucun fichier.
Applique la checklist de revue de sécurité du projet (validation serveur, autorisation
par ressource, requêtes paramétrées, encodage des sorties, secrets, dépendances, erreurs, CORS/cookies).
Pour chaque constat : fichier et ligne, risque, scénario d'exploitation, correction proposée, gravité.
Signale explicitement ce que tu n'as pas pu vérifier.
```

### 15.6 Grille d'audit d'un skill ou plugin tiers

| Contrôle | Résultat | Preuve |
|---|---|---|
| Source et éditeur vérifiés, dépôt non récent ou justifié | | |
| `SKILL.md` et références lus intégralement, aucune instruction hors objet | | |
| Aucun caractère invisible ni commentaire caché suspect | | |
| Scripts, `bin/` et lignes `` !`…` `` lus et compris | | |
| Aucun accès réseau non justifié | | |
| Aucune lecture hors du projet (secrets, home) | | |
| Aucune écriture dans `.claude/`, `CLAUDE.md`, fichiers shell, tâches planifiées | | |
| `allowed-tools` minimal | | |
| Hooks et monitors relus, conformes à l'objet déclaré | | |
| Serveurs MCP identifiés, justifiés, droits limités | | |
| Pas d'obfuscation ni de téléchargement en second temps | | |
| Version ou commit épinglé ; mise à jour automatique désactivée | | |
| Testé dans un environnement jetable sans secrets | | |
| **Décision :** installer / refuser / corriger puis réauditer | | |

## 16. Sources de référence à consulter avant la formation

**Claude Code**
- Documentation (index) : https://code.claude.com/docs/en/claude_code_docs_map.md
- Skills : https://code.claude.com/docs/en/skills.md
- Plugins : https://code.claude.com/docs/en/plugins/overview.md
- Sécurité et confiance des plugins : https://code.claude.com/docs/en/plugins/security.md
- Hooks : https://code.claude.com/docs/en/hooks-guide.md
- Subagents : https://code.claude.com/docs/en/sub-agents.md
- MCP : https://code.claude.com/docs/en/mcp.md
- Mémoire et CLAUDE.md : https://code.claude.com/docs/en/memory.md
- Bonnes pratiques : https://code.claude.com/docs/en/best-practices.md
- Mode non interactif : https://code.claude.com/docs/en/headless.md
- GitHub Actions : https://code.claude.com/docs/en/github-actions.md
- Revues de sécurité : https://code.claude.com/docs/en/security-guidance.md

**Sécurité**
- GitHub — fonctionnalités de sécurité : https://docs.github.com/en/code-security/getting-started/github-security-features
- GitHub — concepts : https://docs.github.com/en/code-security/concepts
- OWASP — guide DevSecOps : https://owasp.org/projects/devsecops-guideline
- OWASP Developer Guide — Semgrep : https://devguide.owasp.org/en/05-implementation/05-static-analysis/01-semgrep/
- OWASP GenAI Security Project : https://genai.owasp.org/
- Semgrep : https://github.com/semgrep/semgrep
- OWASP ZAP : https://www.zaproxy.org/
- GitGuardian ggshield : https://github.com/GitGuardian/ggshield
