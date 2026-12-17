# Refonte du site, lot 1 : accueil et coquille — plan de construction

> Exécution : tâche par tâche, cases à cocher. Lire la spec avant de commencer.

**Objectif :** remplacer l'accueil public par la page animée validée en maquette, branchée sur les
vrais chiffres du catalogue, avec une FAQ éditable depuis la console.

**Architecture :** décisions pures dans `domain/vitrine.py` (portes, FAQ), lecture Frappe dans
`infrastructure/vitrine_frappe.py`, contrôleur `www/accueil.py` qui assemble, gabarit Jinja qui
affiche. Animations en CSS et JS natifs, chargés **par l'accueil seul** (`accueil.css`,
`accueil.js`), parce que `site.css` est inclus sur toutes les pages web, `/espace` compris.

**Pile :** Frappe/Jinja, CSS natif (`@property`, `cos()`/`sin()`), JS sans dépendance,
`unittest`/`FrappeTestCase`, Vitest pour l'écran Administration.

**Spec :** `docs/specs/2026-12-17-refonte-site-design.md` (§7). **Maquette validée** (référence
visuelle et source du balisage, CSS et JS à porter) : copiée à la tâche 0 dans
`docs/specs/maquette-accueil.html` depuis
`C:\Users\m1333\AppData\Local\Temp\claude\s\838591572794\scratchpad\maquette\index.html`.

## Contraintes globales

- Charte : navy `#001E48`, orange `#EC7623` jamais en texte sur fond clair, boutons en
  `#B35210`, jaune `#FCD80F` jamais en texte sur blanc ; Montserrat titres, Nunito Sans texte ;
  code en `ui-monospace`.
- Tout chiffre affiché est compté. Aucun chiffre, avis, nom d'apprenant ni date d'exemple de la
  maquette ne passe en production (612, 14, 3, « 16/12/2026 », « 4 parties 65 séances »,
  journal de correction nominatif).
- Pas de logo MIT, rien qui suggère un partenariat. **Section formateur supprimée** à la demande du
  porteur (17/12), remplacée par le scanner d'appli vibecodée de la maquette.
- `prefers-reduced-motion` : état final affiché, aucun défilement automatique, aucun canevas animé.
- Coquille : garder `<script>window.frappe = …</script>` et `<!-- csrf_token -->`.
- Textes visibles traduisibles `_()`. Aucune trace d'assistant (code, commit, PR, noms de fichiers).
- Commits en français, sujet court sans accent, corps qui dit pourquoi. Pas de ligne de co-auteur.
- Une seule pile Docker, une suite de tests à la fois.

## Points de vigilance (non couverts par la spec, testés dans la tâche indiquée)

1. Catalogue vide (site neuf) : l'accueil se rend, chiffres à 0, date absente, portes vers
   `/parcours` — tâche 5.
2. Filière Vibecoding ou Agents IA non publiée : sa porte mène à `/parcours`, sans état — tâche 1.
3. Fiche Vitrine sans aucune question publiée : la section FAQ disparaît, l'ancre `#questions`
   n'est pas promise par l'accueil — tâches 5 et 7.
4. Réponse de FAQ saisie avec du HTML dans la console : rendue échappée, pas exécutée — tâche 7.
5. JS désactivé ou en échec : tout le texte (constats, onglets, FAQ, failles) reste lisible dans
   le HTML servi — tâche 7.

---

### Tâche 0 : branche, spec et maquette

**Fichiers :** `docs/specs/2026-12-17-refonte-site-design.md`, `docs/specs/maquette-accueil.html`

- [ ] `git switch develop && git pull && git switch -c feat/site-accueil-anime`
- [ ] Mettre la spec à jour : §7.1/7.2 décrivent la page de la maquette (héros code + particules,
  rubans, orbite des constats, onglets méthode, tuiles, boucle, éventail de projets, scanner,
  parcours, FAQ, appel, pied « OPENLAB ») ; §7.3 et §7.8 : formateur retiré, la fiche Vitrine ne
  porte que les questions fréquentes ; lien vers ce plan dans §6, lot 1.
- [ ] Copier la maquette dans `docs/specs/maquette-accueil.html`.
- [ ] Commit `docs(site): spec et maquette de l'accueil anime`.

### Tâche 1 : domaine de la vitrine

**Fichiers :** créer `domain/vitrine.py`, `tests/test_vitrine_domaine.py` (`unittest`, sans Frappe).

**Interfaces produites :**
- `@dataclass(frozen=True) Porte(cle: str, titre: str, detail: str, lien: str, etat_libelle: str)`
- `PORTES: tuple[tuple[str, str, str, str], ...]` — `(cle, titre, detail, nom_de_carte)` :
  `("vibecodeur", "J'ai des idées, je vibecode", …, "filiere-vibecoding")`,
  `("developpeur", "Je suis dev, je veux maîtriser les agents IA", …, "filiere-agents-ia")`,
  `("curieux", "Je veux comprendre l'IA, la cyber, le DevOps", …, "")`.
- `resoudre_portes(cartes: list[dict], repli: str = "/parcours") -> list[Porte]` : carte trouvée par
  `name` → son `lien` et son `etat_libelle` ; sinon `repli` et `""`.
- `@dataclass(frozen=True) Question(question: str, reponse: str, ordre: int, publiee: bool)`
- `questions_publiees(lignes: list[Question]) -> list[Question]` : publiées, non vides (après
  `strip`), triées par `ordre` puis ordre d'origine.
- `FAQ_INITIALE: tuple[Question, ...]` : les questions de la maquette, réponses de §7.7
  (niveau, matériel, pas de certificat pour les gratuits, gratuits corrigés), paiement
  (Orange Money, MTN MoMo, Moov, Wave, carte bancaire, virement). « Après la formation » présente
  avec `publiee=False` et réponse vide.

- [ ] Tests d'abord :
  - `test_une_porte_suit_sa_filiere_quand_elle_est_au_catalogue` : carte
    `{"name": "filiere-vibecoding", "lien": "/filiere/vibecoding", "etat_libelle": "Bientôt ouvert"}`
    → porte `lien == "/filiere/vibecoding"`, `etat_libelle == "Bientôt ouvert"`.
  - `test_une_porte_sans_filiere_publiee_mene_au_catalogue` : `resoudre_portes([])` → trois portes,
    toutes `lien == "/parcours"`, `etat_libelle == ""`.
  - `test_les_questions_non_publiees_ou_vides_sont_ecartees`, `test_les_questions_suivent_leur_ordre`.
  - `test_la_faq_initiale_dit_les_faits_du_porteur` : une réponse contient « pas de certificat »,
    une contient « aussi corrigés », une contient « connexion internet stable », une nomme
    « Wave » ; la question « après la formation » n'est pas publiée.
- [ ] `python -m pytest tests/test_vitrine_domaine.py` → échec à l'import.
- [ ] Écrire `domain/vitrine.py`. Rejouer → vert.
- [ ] Commit `feat(site): portes et questions de la vitrine, decidees sans serveur`.

### Tâche 2 : scénario du héros, vérifié pour de vrai

**Fichiers :** créer `public/site/scenario.json`, `tests/test_scenario_heros.py` (`unittest`).

**Format produit** (lu par `accueil.js` et par le lot 2) :
`{"fichier": "pharmacie/recherche.py", "vulnerable": [lignes…], "ligne_fautive": int,
"alerte": str, "correctif": str, "test": str, "resultat": "3 tests passés"}`, contenu repris de la
maquette (f-string SQL → `db.execute("SELECT * FROM medicament WHERE nom = ?", (nom,))`).

- [ ] Tests d'abord, avec `sqlite3` en mémoire et une table `medicament` de 3 lignes :
  - `test_la_version_vibecodee_laisse_passer_l_injection` : exécuter le corps reconstruit depuis
    `vulnerable` avec `nom = "x' OR '1'='1"` → 3 lignes.
  - `test_le_correctif_ferme_l_injection` : même entrée avec `correctif` → 0 ligne ;
    `"Doliprane"` → 1 ligne.
  - `test_la_ligne_fautive_est_celle_qui_construit_la_requete` : `vulnerable[ligne_fautive]`
    contient `f"` et `SELECT`.
- [ ] Rouge, puis écrire le JSON, puis vert.
- [ ] Commit `feat(site): scenario du heros, injection et correctif eprouves`.

### Tâche 3 : chiffres « formations » et date du catalogue

**Fichiers :** `www/catalogue_public.py`, `tests/test_site_public.py`.

**Interfaces :**
- `chiffres(cours: list, cartes: list | None = None) -> dict` : ajoute
  `"formations": len(cartes)` quand `cartes` est donné (une filière = une formation, §7.6), sinon
  `len(cours)` ; et `"date": date_du_catalogue(noms)`. Le cas vide renvoie aussi
  `formations: 0, date: None`.
- `date_du_catalogue(noms: list[str]) -> datetime.date | None` : plus grand `modified` parmi les
  `LMS Course` nommés et leurs `Course Lesson` (via `Course Chapter`) ; `None` si `noms` vide.

- [ ] Tests d'abord : `test_les_formations_se_comptent_comme_les_cartes` (deux cartes → 2),
  `test_la_date_des_chiffres_suit_la_derniere_modification` (poser `modified` d'une séance à
  `2027-01-02 10:00:00` par `frappe.db.set_value(..., update_modified=False)` puis vérifier la
  date maximale), et compléter `test_un_catalogue_vide_compte_zero_plutot_que_de_casser`
  (`formations == 0`, `date is None`).
- [ ] `bash docker/dev-test.sh openlab_academy.tests.test_site_public` → rouge, coder, vert.
- [ ] Commit `feat(site): formations comptees comme les cartes, chiffres dates`.

### Tâche 4 : fiche « Vitrine OpenLab » et son lien d'administration

**Fichiers :** créer `openlab_academy/doctype/vitrine_openlab/` (Single, module « OpenLab
Academy », permissions System Manager comme `reglages_openlab_academy`), créer
`openlab_academy/doctype/question_frequente_openlab/` (`istable: 1`, champs `question` Data requis,
`reponse` Small Text, `ordre` Int, `publiee` Check défaut 1), champ `questions` (Table) sur la
Vitrine ; créer `infrastructure/vitrine_frappe.py` ; modifier `entrypoints/install.py`
(`after_migrate` appelle `vitrine_frappe.preparer()` avant `seed.run`) ; modifier
`frontend/src/domaine/accueil.ts` (entrée « Vitrine du site » → `/app/vitrine-openlab`, rubrique
« Configuration de l'académie ») et `Administration.test.ts` ; test `tests/test_vitrine_frappe.py`.

**Interfaces :**
- `vitrine_frappe.questions() -> list[Question]` (lecture `ignore_permissions`, pour un invité).
- `vitrine_frappe.preparer() -> None` : remplit `FAQ_INITIALE` **seulement si** la table est vide.

- [ ] Tests d'abord : `test_preparer_remplit_une_vitrine_vide`,
  `test_preparer_ne_touche_pas_une_faq_deja_saisie` (une ligne modifiée à la main survit à un
  second `preparer()`), `test_un_invite_lit_les_questions`. Vitest :
  `expect(liens).toContain('/app/vitrine-openlab')`.
- [ ] Rouge, coder, synchroniser (`docker/dev-sync.sh`) et migrer, vert ;
  `npm run lint && npm run typecheck && npm test` dans `frontend`.
- [ ] Commit `feat(site): fiche Vitrine pour la FAQ, preremplie et editable`.

### Tâche 5 : contexte de l'accueil

**Fichiers :** `www/accueil.py`, `tests/test_site_public.py`.

**Contexte produit :** `vedette` (inchangé), `chiffres` (avec `formations`, `date`, en passant les
cartes regroupées), `portes: list[Porte]` (résolues sur les cartes regroupées, avant la coupe à 6),
`questions: list[Question]`, `avis: list` (toujours `[]` au lot 1), `scenario` (le JSON de la
tâche 2, lu une fois au niveau module), `lien_parcours`, `metatags` (titre et description repris de
la tagline « De l'idée à une application qui tient en production. »).

- [ ] Tests d'abord :
  - `test_l_accueil_resout_ses_portes_vers_des_cibles_existantes` : chaque `lien` vaut
    `/parcours` ou commence par `/filiere/`.
  - `test_aucune_porte_ne_promet_un_parcours_ferme_comme_ouvert` : une porte dont la filière n'est
    pas ouverte n'affiche pas « Inscriptions ouvertes ».
  - `test_l_accueil_d_un_site_vide_se_rend` (dépublier les cours du `setUp` et ceux du site dans la
    transaction) : `chiffres["formations"] == 0`, `chiffres["date"] is None`, portes vers `/parcours`.
  - `test_sans_question_publiee_la_faq_est_vide` : vider la table → `context.questions == []`.
  - Les deux tests existants restent verts.
- [ ] Rouge, coder, vert.
- [ ] Commit `feat(site): accueil nourri par les portes, la FAQ et des chiffres dates`.

### Tâche 6 : coquille du site

**Fichiers :** `templates/site_public.html`, `public/css/site.css` (classes `ol-` seulement),
`tests/test_site_public.py`.

- Barre : pilule flottante en verre (maquette `.barre`), liens « Parcours » `/parcours`,
  « Méthode » `/accueil#methode`, « Questions » `/accueil#questions`, action « Mon espace » /
  « Se connecter » (logique de session inchangée). Surlignage de la section active : `accueil.js`,
  sur l'accueil seulement.
- Pied : identité, tagline, liens, puces des moyens de paiement, grand « OPENLAB » en contour
  (remplissage au défilement par `accueil.js` ; ailleurs, contour fixe).
- `{% block tete %}` et `{% block script %}` restent les points d'entrée des fichiers propres à une
  page.

- [ ] Tests d'abord, avec `get_response("parcours")` comme `test_parcours_ferme_page.py` :
  `test_la_coquille_garde_le_jeton_csrf` (`window.frappe` et `csrf_token` présents dans le rendu),
  `test_la_coquille_mene_aux_questions` (`/accueil#questions` dans le HTML),
  `test_le_pied_nomme_les_moyens_de_paiement` (« Orange Money », « Wave »).
- [ ] Rouge, coder, vert. Vérifier `/parcours` et une fiche à l'œil : rien de cassé.
- [ ] Commit `feat(site): barre flottante et pied de page de la vitrine`.

### Tâche 7 : la page animée

**Fichiers :** `www/accueil.html` (réécrit), créer `public/css/accueil.css`, créer
`public/site/accueil.js`, `tests/test_site_public.py`.

Porter la maquette section par section, classes préfixées `ol-a-` pour ne rien heurter ;
`accueil.css` dans `{% block tete %}`, `accueil.js` (`defer`) dans `{% block script %}`.

| Section maquette | Données |
|---|---|
| Héros, fenêtre de code | `scenario` dans `<script type="application/json" id="ol-scenario">{{ scenario \| tojson }}</script>` |
| Rubans de technologies | liste fixe dans le gabarit |
| Orbite `#vision` (3 constats, 5 satellites) | textes fixes `_()` |
| Méthode `#methode` (4 onglets) | textes fixes ; certificat « parcours payants » |
| Tuiles | compteur = `chiffres.seances`, légende « au JJ/MM/AAAA » depuis `chiffres.date` ; pas de journal nominatif : le journal rejoue les étapes du `scenario` |
| Boucle | textes fixes |
| Éventail de projets | textes fixes, présentés comme « ce que vous construirez » |
| Scanner | six failles fixes, note 31 → 96, libellée « exemple » |
| Parcours | `portes`, puis `vedette` via `templates/carte_parcours.html` |
| `#questions` | `questions`, réponses échappées ; section absente si liste vide |
| Appel final | `lien_parcours` |

`accueil.js` : un fichier sans module, démarré sur `DOMContentLoaded`, qui sous
`matchMedia('(prefers-reduced-motion: reduce)')` n'affiche que l'état final. Tout texte est déjà
dans le HTML ; le JS ne fait que l'animer.

- [ ] Tests d'abord (rendu `get_response("accueil")` en invité) :
  - `test_l_accueil_ne_contient_aucun_chiffre_de_maquette` : ni « Maquette », ni « 612 ».
  - `test_l_accueil_annonce_ses_seances_comptees` : `str(chiffres["seances"])` présent.
  - `test_la_faq_est_rendue_echappee` : une question publiée avec `<b>x</b>` apparaît en
    `&lt;b&gt;`.
  - `test_sans_question_l_ancre_questions_disparait` : `id="questions"` absent.
  - `test_aucun_avis_ni_formateur_n_est_rendu` : ni `ol-a-avis` ni « Qui vous forme ».
  - `test_le_texte_se_lit_sans_script` : les trois constats et les six failles sont dans le HTML.
- [ ] Rouge, porter, vert.
- [ ] Commit `feat(site): accueil anime, du code qui tient au scanner de failles`.

### Tâche 8 : exercer sur le banc, puis publier

- [ ] `bash docker/dev-sync.sh`, migrer, ouvrir l'accueil du banc dans Chrome : héros joué jusqu'au
  test vert, orbite qui s'ouvre au défilement, onglets qui avancent, scanner qui passe au vert,
  FAQ qui s'ouvre, console sans erreur.
- [ ] Largeur 390 : aucune barre de défilement horizontale ; orbite et éventail empilés.
- [ ] Mouvement réduit (émulation Chrome) : état final affiché, rien ne bouge.
- [ ] `/parcours`, une fiche, `/filiere/agents-ia`, `/espace` : rien de changé hors barre et pied ;
  `/espace` sans `accueil.css`.
- [ ] Console : modifier une question de la Vitrine, recharger l'accueil, la voir.
- [ ] Suites `test_vitrine_domaine`, `test_scenario_heros`, `test_vitrine_frappe`,
  `test_site_public` une à une ; front.
- [ ] `/publier` : PR vers `develop`, quatre contrôles lus au vert. Montrer au porteur avant le lot 2.
