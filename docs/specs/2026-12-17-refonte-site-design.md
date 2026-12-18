# Refonte du site public et de la plateforme — conception

Édition du 17 décembre 2026. Validée en conversation avec le porteur du projet : vision, structure de
l'accueil, douze emprunts aux concurrents, méthode A, ordre des lots 1 → 6.

## 1. Intention

Un visiteur qui arrive doit comprendre, en deux à trois minutes, qu'il est sur une plateforme de
formation **pas comme les autres**, trouver la réponse à toutes ses questions, et voir les avis des
apprenants (affichés dès qu'il y en a). Le site porte une vision, pas seulement un catalogue ; il est
harmonieusement structuré et ergonomique, et très bien animé.

### La vision (mots du porteur, mis en forme)

1. À Abidjan, beaucoup de **vibecodeurs** ont de très belles idées mais ne savent pas coder : leurs
   applications ne sont ni robustes ni sécurisées.
2. Beaucoup de **développeurs parlent d'agents IA** sans en avoir l'information ni la compétence. Le
   porteur partage son expérience de l'IA appliquée à la data science, acquise au **MIT Professional
   Education**.
3. **Démystifier** l'IA comme outil, la cybersécurité et le DevOps.

Fil conducteur proposé : **« De l'idée à une application qui tient en production. »** Robustesse,
sécurité et compétence réelle, contre l'effet de mode.

## 2. Objectifs, non-objectifs, anti-objectifs

**Objectifs**
- Tout savoir en moins de 3 minutes : vision, pour qui, atouts, qui enseigne, parcours, prix,
  sessions, avis, questions fréquentes.
- Une animation qui **montre** la promesse (code fragile → faille → correctif testé) au lieu de
  l'affirmer.
- Une orientation active : le visiteur sait quel parcours est le sien.
- Même identité visuelle sur le site, `/espace` et `/lms`.

**Non-objectifs**
- Reconstruire le lecteur de cours `/lms` (logiciel LMS de Frappe) : on l'habille, on ne le forke pas.
- Changer la charte (`docs/charte-graphique.md`) : couleurs, polices et logo restent ceux-là.

**Anti-objectifs** (échec même si « ça marche »)
- Un chiffre inventé, gonflé, non daté ou incohérent d'un bloc à l'autre.
- Un faux avis, un avis anonyme invérifiable, ou une section d'avis vide affichée.
- Une urgence factice (« places limitées » partout).
- Laisser croire à un partenariat avec le MIT ; afficher son logo.
- Recopier un texte, un visuel ou un élément de marque d'un concurrent.
- Une animation qui gêne la lecture, ralentit la page ou ignore `prefers-reduced-motion`.

## 3. Contraintes

- Site public rendu par Frappe (Jinja, `templates/site_public.html`, `www/*.py`), CSS dans
  `public/css/openlab.css` (jetons de charte) et `public/css/site.css`.
- Contrastes WCAG 2.2 AA de la charte : pas d'orange `#EC7623` en texte sur clair, boutons
  `#B35210`, jaune jamais en texte sur blanc.
- Tout ce qui est chiffré est **compté** (règle existante de `accueil.py` / `catalogue_public.chiffres`).
- Le jeton CSRF injecté par la coquille doit rester (pages qui écrivent).
- Sécurité : aucune exécution de code saisi par le visiteur ; aucun script tiers ajouté ; formulaires
  limités en débit côté serveur.
- Tests d'abord ; couverture backend cumulée ≥ 99 % en CI ; tests front vitest pour `/espace`.

## 4. Approches

| | Approche | Gain | Coût |
|---|---|---|---|
| **A (retenue)** | Faire évoluer le site Jinja ; animations CSS + JS natif (IntersectionObserver, transitions, `@keyframes`) | Référencement, affichage immédiat en 4G, aucune dépendance, tests existants réutilisés | Effets à écrire à la main |
| B | Site public en SPA Vue comme `/espace` | Souplesse | Moins bien lu par les moteurs, premier affichage lent |
| C | A + bibliothèque d'animation (GSAP, Motion) | Effets spectaculaires vite | Poids, code tiers à surveiller, inutile pour ce besoin |

Retenue par le porteur : **A**.

## 5. Les douze emprunts (idées, jamais visuels ni textes)

| Source | Emprunt | Lot |
|---|---|---|
| Holberton | 3 portes « Vous êtes… » | 1 |
| ALX Africa | Manifeste avant le catalogue | 1 |
| DataCamp | Boucle de travail animée : écrire → tester → revue sécurité → déployer | 1 |
| Master.dev | Formateur présenté par ce qu'il a construit | 1 |
| Coursera | FAQ sur l'accueil, réponses aux objections | 1 |
| Simplon | Chiffres datés et définis | 1 |
| Le Wagon | Avis reliés à leur source, comptés, mauvais compris | 1 (emplacement) / 6 (données) |
| Liora | « Est-ce pour moi ? » : test de niveau | 3 |
| Codecademy | Diagnostic en 3 questions → mini-parcours | 3 |
| Moringa | Carte de parcours : durée, rythme, prochaine session, prix | 4 |
| Ironhack | Calendrier des sessions en heure d'Abidjan, places réelles | 4 |
| Scrimba | Leçon d'essai sans compte ; liste des applis livrées | 4 / 5 |

Différenciation propre : **la démo jouable** « code vibecodé → faille → correctif testé » (lot 2),
que personne ne fait.

## 6. Lots

1. **Accueil et coquille** — détaillé en §7 ; plan : `2026-12-17-refonte-site-lot1-plan.md`.
2. **Démo jouable** : le héros du lot 1 devient interactif (le visiteur repère la faille, applique le
   correctif, voit le test passer). Mise en scène scénarisée côté navigateur, **aucune exécution**.
3. **Orientation** : diagnostic 3 questions (niveau, objectif, temps) + test de niveau court, calculés
   côté navigateur sur une table publiée par le serveur ; résultat = lien vers un mini-parcours.
4. **Cartes et fiches** : durée, rythme, prix, prochaine session, places restantes réelles (LMS Batch),
   projets livrés, calendrier des sessions en GMT.
5. **Leçon d'essai sans compte** : une séance marquée « essai » lisible par un invité.
6. **Plateforme** : avis via le doctype d'avis du LMS (source, date, note, nombre total) ; habillage
   commun de `/espace` et `/lms` (jetons, polices, transitions).

Chaque lot : tests, banc local exercé dans le navigateur, PR vers `develop`, montré avant le suivant.

## 7. Lot 1 en détail

**Mise à jour du 17/12/2026, après validation de la maquette** (`maquette-accueil.html`) : la page
suit la maquette, plus animée que la direction initiale ci-dessous, à la demande du porteur
(« plus d'animation et de dynamisme ») : héros avec fenêtre de code et réseau de particules, rubans
de technologies, orbite des trois constats et cinq domaines au défilement, onglets de méthode qui
avancent seuls, tuiles vivantes, boucle de travail tracée, éventail de projets, scanner d'appli
vibecodée (à la place du formateur), parcours, FAQ, appel final, pied « OPENLAB » rempli au
défilement. Espaces resserrés. Mouvement réduit respecté. Là où §7.1 dit « le reste est calme »,
la maquette prime.

### 7.1 Direction visuelle

- **Couleurs** : charte inchangée. Bleu nuit `#001E48` pour le héros et le scanner de failles, ivoire
  `#FAF8F5` / brume `#EEF1F6` pour les sections, orange réservé aux appels à l'action et aux filets,
  jaune pour les signaux de réussite (test passé), bleu ciel pour l'information.
- **Polices** : Montserrat (titres), Nunito Sans (texte), déjà chargées. Pour le code du héros :
  police à chasse fixe **système** (`ui-monospace`), sans nouvelle requête.
- **L'élément mémorable** (un seul) : le héros — une fenêtre de code où une application « vibecodée »
  s'écrit, une ligne vulnérable s'allume en rouge, une revue l'annote, le correctif la remplace, le
  test passe au jaune. Le reste de la page est calme.
- **Mouvement** : une séquence au chargement (le héros), puis des révélations sobres au défilement
  pour les sections de preuve uniquement ; compteurs animés une fois. `prefers-reduced-motion` : état
  final affiché directement.

### 7.2 Structure de l'accueil (de haut en bas)

```
┌ HÉROS (bleu nuit) ─────────────────────────────────────────────┐
│ « De l'idée à une application qui tient en production. »       │
│ sous-titre : vibecoder, dev, curieux — on apprend à construire  │
│ juste. [Trouver mon parcours]  [Voir comment on travaille]      │
│                               ┌ fenêtre de code animée ──────┐  │
│                               │ prompt → code → faille → fix │  │
│                               └──────────────────────────────┘  │
├ MANIFESTE : 3 constats (vibecodeurs, agents IA, démystifier)   │
├ 3 PORTES « Vous êtes… » → ancres ou liens de catalogue filtrés │
├ POURQUOI NOUS : atouts réels (copies corrigées une à une, grille │
│   connue d'avance, promotions à heure fixe, parcours libres,     │
│   mini-parcours de 80 h, certificat)                             │
├ BOUCLE DE TRAVAIL animée : écrire → tester → revue → déployer  │
├ SCANNER (bleu nuit) : une appli vibecodée, six failles → vertes │
├ LES PARCOURS : cartes existantes (vedette)                      │
├ EN CHIFFRES : comptés, datés « au JJ/MM/AAAA », définis         │
├ AVIS : masqué tant que 0 avis publié                            │
└ QUESTIONS FRÉQUENTES : accordéon <details>                      │
```

### 7.3 Contenus

- **Portes** : « J'ai des idées, je vibecode » → parcours Vibecoding ; « Je suis dev, je veux
  maîtriser les agents IA » → filière Agents IA ; « Je veux comprendre l'IA, la cyber, le DevOps » →
  catalogue. Cibles résolues côté serveur depuis le catalogue réel ; une porte sans cible pointe vers
  `/parcours`.
- **FAQ** (réponses tirées du produit réel) : prix et paiement (Orange Money, MTN MoMo, Moov, Wave,
  carte bancaire, virement — déjà acceptés) ; niveau requis ; durée et rythme ; séances en ligne à heure
  fixe ; matériel ; correction des travaux ; certificat ; « l'IA va-t-elle coder à ma place ? » ;
  parcours gratuits ; après la formation (*à fournir*).
- **Formateur** : section retirée de l'accueil à la demande du porteur (17/12/2026), remplacée par
  le scanner d'appli vibecodée. Elle pourra revenir dans un lot ultérieur.
- **Chiffres** : parcours, séances, parcours en accès libre (existants), avec date du calcul et une
  ligne de définition.

### 7.4 Code

- `www/accueil.py` : contexte enrichi (portes résolues, FAQ, date des chiffres, avis = liste vide
  jusqu'au lot 6, formateur = `None` tant que non fourni). Contenus textuels traduisibles `_()`.
- `www/accueil.html` : nouvelle structure ; `templates/site_public.html` : nav (Parcours, Notre
  méthode, Questions, Mon espace/Se connecter), pied enrichi (vision, liens, moyens de paiement).
- `public/css/site.css` : sections et animations ; `public/site/accueil.js` (nouveau) : séquence du
  héros et révélations, sans dépendance, inactif sous `prefers-reduced-motion`.
- Tests (`tests/test_site_public.py`) : portes résolues vers des cibles existantes ou `/parcours` ;
  avis et formateur absents du HTML quand vides ; FAQ présente ; chiffres datés ; aucun lien vers un
  parcours fermé en tête ; ancre `#questions` atteignable.

### 7.5 À fournir par le porteur

- Libellé exact du certificat MIT Professional Education ; 3-4 lignes de parcours ; photo (option).
- Ce qui suit la formation (accompagnement, communauté, emploi), si on en parle.

### 7.6 Arbitrages après relecture (décisions du concepteur, à corriger par le porteur)

- **Chiffre « formations »** : compté comme les cartes l'affichent (une filière = une formation, plus
  chaque parcours isolé), pour qu'aucun bloc ne contredise l'autre. Le nombre de séances reste compté
  sur tous les mini-parcours. Définition affichée sous chaque chiffre.
- **Date des chiffres** : celle de la dernière modification du catalogue publié (parcours ou séance),
  pas la date du jour.
- **Portes** : une porte mène à sa filière dès qu'elle est visible au public, ouverte ou non ; son état
  réel (« ouverte », « bientôt ») s'affiche sur la porte. Si la filière est masquée (phase de
  lancement), la porte mène à `/parcours`. « En tête » = le héros et les portes.
- **Scénario du héros** : fil rouge pharmacie du parcours Vibecoding, en Python : une recherche de
  médicament vibecodée par concaténation SQL → injection repérée → requête paramétrée → test pytest au
  vert. Décrit en **données** (étapes, ligne fautive, correctif, test) dans `public/site/scenario.json`,
  réutilisé tel quel par le lot 2. Le code est vérifié par un vrai test dans la suite, et relu par le
  porteur à la démo.

### 7.7 Faits fournis par le porteur (17/12/2026)

- **Niveau requis** : selon la formation. Certaines ne demandent rien d'autre que savoir lire, utiliser
  un ordinateur, être curieux et motivé. D'autres demandent un minimum en développement,
  mathématiques, probabilités, sécurité informatique ou systèmes, **sans exiger tout à la fois**. Le
  niveau s'affiche par formation (lot 4) ; la FAQ donne la règle générale.
- **Matériel** : un ordinateur et une connexion internet stable, pour toutes les formations.
- **Certificat** : délivré pour les parcours payants ; **pas de certificat pour les parcours gratuits**.
- **Correction** : les travaux des parcours gratuits sont **aussi** corrigés.

### 7.8 Où vivent les contenus éditoriaux

Fiche unique **« Vitrine »** (doctype Single) éditable depuis la console et liée depuis
Administration Générale : questions
fréquentes (table : question, réponse, ordre, publiée), « après la formation ». Les réponses chiffrées
(prix, nombre de parcours gratuits) restent calculées et insérées par le serveur, pas saisies.
Une section dont la fiche est vide n'est pas rendue. La fiche est préremplie à l'installation avec les
réponses de §7.7.

## 8. Laissé au constructeur

Détail des transitions et des durées ; découpage CSS ; formulation fine des textes dans l'esprit
ci-dessus, relue par le porteur à la démo du lot.
