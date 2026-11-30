# Inscription d'un apprenant depuis la fiche d'un parcours — plan d'implémentation

**But :** qu'un visiteur anonyme puisse s'inscrire à un parcours depuis sa fiche, et que son compte
naisse de la confirmation par courriel, jamais de la route publique.

**Architecture :** hexagonale, comme le reste du dépôt. Les règles de recevabilité dans `domain/`,
l'orchestration dans `application/` derrière deux ports, Frappe cantonné à `infrastructure/` et
`entrypoints/`. `tests/test_architecture.py` refuse toute dépendance d'une couche vers une couche
plus externe : il tourne à chaque lot.

**Pile :** Frappe v15, Python, `unittest`. Tests par `bash docker/dev-test.sh [module]`, un module à
la fois sur ce poste. Couverture backend ≥ 99 % exigée par la chaîne.

**Conception :** `docs/specs/2026-11-23-academy-inscription-apprenant-design.md`. Le plan argumente
depuis elle ; les deux se lisent ensemble.

> Chaque tâche se termine sur un livrable testable seul, et sur un commit. Les cases servent au
> suivi.

## Contraintes générales

Elles s'appliquent à toutes les tâches, sans être répétées dans chacune.

- Tests d'abord, toujours. Couverture backend ≥ 99 % sur le cumul.
- Le domaine ne connaît pas Frappe : aucun `import frappe` sous `domain/`.
- Tout le texte vu par un apprenant est en français, accents compris.
- Commits en français, sujet court **sans accent**, corps qui explique le pourquoi.
- Jamais deux piles Docker ensemble, une suite de tests à la fois.
- Aucun secret dans le dépôt : les paramètres SMTP vivent en base, dans un `Email Account`.
- Aucun mot de passe ni secret TOTP dans un courriel, une réponse d'API ou un journal.
- Le rôle `LMS Student` n'est jamais soumis au second facteur
  (`domain/deuxieme_facteur.py:21`, règle conservée).
- Une adresse se compare toujours normalisée : `strip()` puis `casefold()`.

## Points de vigilance

Cinq situations que la conception implique sans qu'aucune tâche ne les exerce spontanément. Chacune
a son test, rattaché ci-dessous à la tâche qui porte le code.

1. **Adresse saisie avec majuscules ou espaces** — `  Awa@Exemple.CI ` et `awa@exemple.ci` sont la
   même personne. Sans normalisation, le doublon passe et deux comptes naissent. → tâche 1.
2. **Deux demandes confirmées coup sur coup pour la même adresse** — un double clic, ou un lien
   préchargé par le client de messagerie. Un seul compte doit naître. → tâche 4.
3. **Parcours retiré du catalogue entre la demande et la confirmation** — le jeton reste valide, le
   parcours non. La confirmation doit refuser proprement, sans créer de compte orphelin. → tâche 4.
4. **Fenêtre d'inscription fermée entre la demande et la confirmation** — 30 jours séparent les deux.
   La recevabilité se revérifie à la confirmation, pas seulement à la demande. → tâche 4.
5. **Adresse qui correspond à un compte existant, à la casse près** — `AWA@exemple.ci` quand
   `awa@exemple.ci` existe. Le compte existant est rattaché, aucun nouveau compte, mot de passe
   intact. → tâche 4.

---

## Tâche 0 : le compte d'envoi de courriel

> **État au 24/11 : faite.** Le compte `Envoi Openlab Academy` est posé sur le banc depuis les six
> valeurs du `.env` voisin — aucune n'a été affichée ni écrite dans le dépôt, et le fichier
> intermédiaire a été effacé. Connexion et authentification vérifiées sans envoi, puis un envoi réel
> du gabarit de confirmation : `Email Queue` au statut `Sent`. Le lien de cet essai portait un jeton
> qui n'existe pas, pour n'ouvrir aucun compte sur une adresse personnelle.
>
> `SMTP_SECURE` ne suffit pas à régler TLS/SSL : c'est le port qui tranche. C'est écrit dans
> `docs/CONTRIBUER.md`, avec la commande qui éprouve le compte sans rien envoyer.

Prérequis d'exploitation, sans lequel aucune des tâches suivantes n'est vérifiable de bout en bout.
Vérifié le 23/11 : aucun `Email Account`, `mail_server` absent, file d'attente vide.

**Fichiers :**
- Modifier : `docs/CONTRIBUER.md` (section exploitation : la marche à suivre, sans aucune valeur)

- [x] **Étape 1 : créer l'`Email Account` sortant dans le bureau**

Les six valeurs se lisent dans `D:\OPENLAB\nexusrh\nexusrh_ci\.env` (`SMTP_HOST`, `SMTP_PORT`,
`SMTP_SECURE`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`) et se saisissent dans le document
`Email Account` : `enable_outgoing = 1`, `default_outgoing = 1`. Aucune ne va dans le dépôt.

- [x] **Étape 2 : éprouver l'envoi**

Déposer un courriel dans la file vers une adresse réelle, puis vérifier qu'il part :
`frappe.sendmail(...)` suivi du statut dans `Email Queue`.
Attendu : statut `Sent`, et le message reçu.

- [x] **Étape 3 : documenter la marche à suivre**

Dans `docs/CONTRIBUER.md`, la procédure et l'origine des valeurs — jamais les valeurs.

- [x] **Étape 4 : commit**

```bash
git add docs/CONTRIBUER.md
git commit -m "docs(exploitation): la marche a suivre pour le compte d envoi"
```

---

## Tâche 1 : les règles d'une demande

**Fichiers :**
- Créer : `apps/openlab_academy/openlab_academy/domain/demande_inscription.py`
- Test : `apps/openlab_academy/openlab_academy/tests/test_demande_inscription.py`

**Interfaces — produit :**
- `class Statut(enum.Enum)` : `RECUE = "recue"`, `CONFIRMEE = "confirmee"`, `REFUSEE = "refusee"`,
  `EXPIREE = "expiree"`
- `class DemandeInvalide(ValueError)`
- `@dataclass(frozen=True) class Demande` : `parcours: str`, `nom: str`, `courriel: str`,
  `telephone: str`, `statut: Statut`, `recue_le: datetime.date`
- `def adresse_normalisee(brut: str) -> str` — `strip()` puis `casefold()` ; lève `DemandeInvalide`
  si l'adresse est vide ou sans `@`
- `def nom_valide(brut: str) -> str` — borné à 140 caractères, lève `DemandeInvalide` si vide
- `def recevable(demande: Demande, inscriptions_ouvertes: bool, aujourd_hui: datetime.date,
  jours_de_validite: int) -> None` — ne rend rien, lève `DemandeInvalide` avec un motif lisible

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestAdresse(unittest.TestCase):
    def test_une_adresse_est_comparee_sans_casse_ni_espaces(self):
        self.assertEqual(adresse_normalisee("  Awa@Exemple.CI "), "awa@exemple.ci")

    def test_une_adresse_sans_arobase_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            adresse_normalisee("awa.exemple.ci")

    def test_une_adresse_vide_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            adresse_normalisee("   ")


class TestRecevabilite(unittest.TestCase):
    def test_une_demande_recue_pendant_une_suspension_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            recevable(_demande(), inscriptions_ouvertes=False,
                      aujourd_hui=datetime.date(2026, 11, 23), jours_de_validite=30)

    def test_une_demande_passee_de_trente_jours_est_expiree(self):
        demande = _demande(recue_le=datetime.date(2026, 10, 1))
        with self.assertRaises(DemandeInvalide) as e:
            recevable(demande, True, datetime.date(2026, 11, 23), 30)
        self.assertIn("expir", str(e.exception).lower())

    def test_une_demande_deja_confirmee_ne_se_confirme_pas_deux_fois(self):
        with self.assertRaises(DemandeInvalide):
            recevable(_demande(statut=Statut.CONFIRMEE), True,
                      datetime.date(2026, 11, 23), 30)

    def test_une_demande_du_jour_pendant_les_inscriptions_passe(self):
        recevable(_demande(), True, datetime.date(2026, 11, 23), 30)
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_demande_inscription`
Attendu : ÉCHEC, `ModuleNotFoundError: openlab_academy.domain.demande_inscription`

- [x] **Étape 3 : écrire le module**

Les signatures ci-dessus, dans `domain/demande_inscription.py`. Un en-tête de module qui dit
pourquoi l'adresse se normalise et pourquoi la recevabilité se revérifie à la confirmation.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_demande_inscription`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/domain/demande_inscription.py apps/openlab_academy/openlab_academy/tests/test_demande_inscription.py
git commit -m "feat(inscription): les regles d une demande, sans Frappe"
```

---

## Tâche 2 : l'atelier de comptes, extrait de l'existant

`entrypoints/gratuites.py:89` fabrique déjà un compte apprenant. On le déplace dans un adaptateur
pour n'avoir qu'une politique de mot de passe, et `gratuites` l'appelle.

**Fichiers :**
- Créer : `apps/openlab_academy/openlab_academy/infrastructure/comptes_frappe.py`
- Modifier : `apps/openlab_academy/openlab_academy/entrypoints/gratuites.py:89-137`
- Test : `apps/openlab_academy/openlab_academy/tests/test_comptes_frappe.py`

**Interfaces — produit :**
- `LONGUEUR_MINIMALE: int` — le plancher actuel de `gratuites`, déplacé ici
- `def compte_existe(adresse: str) -> bool` — compare normalisé
- `def creer(adresse: str, nom: str, prenom: str = "", mot_de_passe: str = "") -> tuple[str, bool]`
  — rend `(identifiant du compte, créé ou non)`. Rôle `LMS Student` écrit en dur, `Website User`,
  `no_welcome_mail`, `ignore_permissions` comme aujourd'hui. **Ne réinitialise jamais** un compte
  existant : il est rendu tel quel.
- `def lien_de_premiere_connexion(adresse: str, heures: int) -> str` — clé de réinitialisation
  Frappe, à usage unique et datée

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestAtelierDeComptes(unittest.TestCase):
    def test_un_compte_naît_actif_avec_le_role_apprenant(self):
        adresse, cree = creer("essai.atelier@exemple.ci", "Kone")
        self.assertTrue(cree)
        self.assertEqual(frappe.db.get_value("User", adresse, "enabled"), 1)
        self.assertIn("LMS Student", frappe.get_roles(adresse))

    def test_un_compte_existant_est_rendu_sans_etre_reinitialise(self):
        creer("essai.atelier@exemple.ci", "Kone")
        empreinte = _empreinte_du_mot_de_passe("essai.atelier@exemple.ci")
        adresse, cree = creer("ESSAI.Atelier@exemple.ci", "Kone")
        self.assertFalse(cree)
        self.assertEqual(_empreinte_du_mot_de_passe(adresse), empreinte)

    def test_un_mot_de_passe_trop_court_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            creer("essai.court@exemple.ci", "Kone", mot_de_passe="123")
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_comptes_frappe`
Attendu : ÉCHEC, module absent

- [x] **Étape 3 : écrire l'adaptateur, puis faire appeler `gratuites`**

Déplacer le corps de `creer_apprenant` dans `comptes_frappe.creer`. `gratuites.creer_apprenant`
garde sa signature, son contrôle de droit `_exiger_le_droit()` et sa réponse
(`{"apprenant", "cree", "mot_de_passe"}`) : seule la fabrication descend d'un étage.

- [x] **Étape 4 : lancer les deux suites**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_comptes_frappe`
puis `bash docker/dev-test.sh openlab_academy.tests.test_gratuites`
Attendu : OK aux deux — la seconde prouve qu'aucun comportement n'a bougé.

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/infrastructure/comptes_frappe.py apps/openlab_academy/openlab_academy/entrypoints/gratuites.py apps/openlab_academy/openlab_academy/tests/test_comptes_frappe.py
git commit -m "refactor(comptes): une seule fabrique de compte apprenant"
```

---

## Tâche 3 : le doctype et son dépôt

**Fichiers :**
- Créer : `apps/openlab_academy/openlab_academy/openlab_academy/doctype/demande_inscription_openlab/`
  (`.json`, `__init__.py`, le contrôleur)
- Créer : `apps/openlab_academy/openlab_academy/infrastructure/demandes_frappe.py`
- Test : `apps/openlab_academy/openlab_academy/tests/test_demandes_frappe.py`

**Interfaces — consomme :** `domain.demande_inscription.Demande`, `Statut`, `adresse_normalisee`.

**Interfaces — produit :**
- Doctype **Demande Inscription OpenLab** : `parcours` (Link LMS Course), `nom` (Data),
  `courriel` (Data), `telephone` (Data), `statut` (Select), `recue_le` (Date),
  `empreinte_jeton` (Data, indexé). Le jeton n'est **jamais** stocké en clair.
- `class DepotDemandesFrappe` :
  - `def deposer(self, demande: Demande, empreinte: str) -> str` — rend le nom du document
  - `def par_empreinte(self, empreinte: str) -> tuple[str, Demande] | None`
  - `def confirmer(self, nom: str) -> None` — passe à `CONFIRMEE` et **efface l'empreinte**
  - `def refuser(self, nom: str, motif: str) -> None`

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestDepotDemandes(unittest.TestCase):
    def test_une_demande_deposee_se_retrouve_par_son_empreinte(self):
        nom = self.depot.deposer(_demande(), "empreinte-a")
        retrouve = self.depot.par_empreinte("empreinte-a")
        self.assertIsNotNone(retrouve)
        self.assertEqual(retrouve[0], nom)

    def test_le_jeton_n_est_jamais_stocke_en_clair(self):
        self.depot.deposer(_demande(), _empreinte("jeton-secret"))
        self.assertFalse(frappe.db.exists("Demande Inscription OpenLab",
                                          {"empreinte_jeton": "jeton-secret"}))

    def test_une_demande_confirmee_perd_son_empreinte(self):
        nom = self.depot.deposer(_demande(), "empreinte-b")
        self.depot.confirmer(nom)
        self.assertIsNone(self.depot.par_empreinte("empreinte-b"))
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_demandes_frappe`
Attendu : ÉCHEC, doctype inconnu

- [x] **Étape 3 : écrire le doctype et le dépôt**

Libellés bilingues comme les autres doctypes du dossier. `empreinte_jeton` indexé : c'est la clé de
lecture de la confirmation.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_demandes_frappe`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/openlab_academy/doctype/demande_inscription_openlab apps/openlab_academy/openlab_academy/infrastructure/demandes_frappe.py apps/openlab_academy/openlab_academy/tests/test_demandes_frappe.py
git commit -m "feat(inscription): la demande, et son depot"
```

---

## Tâche 4 : le cas d'usage

Le seul endroit qui crée un compte. C'est la tâche qui porte quatre des cinq points de vigilance.

**Fichiers :**
- Créer : `apps/openlab_academy/openlab_academy/application/accueillir_un_apprenant.py`
- Test : `apps/openlab_academy/openlab_academy/tests/test_accueillir_un_apprenant.py`

**Interfaces — consomme :** `domain.demande_inscription` (tâche 1), les signatures du dépôt
(tâche 3) et de l'atelier (tâche 2), décrites ici par des `Protocol`.

**Interfaces — produit :**
- `class AccueilImpossible(Exception)`
- `@dataclass class Accueil` : `apprenant: str`, `compte_cree: bool`
- `class AccueillirUnApprenant` :
  - `__init__(self, demandes, comptes, inscripteur, catalogue, aujourd_hui, jours_de_validite=30)`
  - `def confirmer(self, jeton: str) -> Accueil`

Le corps suit cet ordre, et l'ordre est la règle : lire la demande par l'empreinte du jeton →
**consommer le jeton** → revérifier le parcours au catalogue → revérifier la recevabilité →
créer ou rattacher le compte → inscrire au parcours. Le jeton est consommé avant toute création.

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestAccueil(unittest.TestCase):
    def test_un_jeton_inconnu_ne_cree_aucun_compte(self):
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer("jeton-qui-n-existe-pas")
        self.assertEqual(self.comptes.crees, [])

    def test_un_jeton_rejoue_ne_cree_qu_un_seul_compte(self):      # vigilance 2
        self.usage.confirmer(self.jeton)
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(len(self.comptes.crees), 1)

    def test_un_parcours_retire_du_catalogue_refuse_sans_creer(self):   # vigilance 3
        self.catalogue.retirer("python-pour-la-data")
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(self.comptes.crees, [])

    def test_une_fenetre_fermee_depuis_la_demande_refuse(self):        # vigilance 4
        self.catalogue.fermer_les_inscriptions()
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(self.comptes.crees, [])

    def test_une_adresse_connue_a_la_casse_pres_rattache_sans_creer(self):  # vigilance 5
        self.comptes.poser("awa@exemple.ci")
        accueil = self.usage.confirmer(self._jeton_pour("AWA@Exemple.CI"))
        self.assertFalse(accueil.compte_cree)
        self.assertEqual(accueil.apprenant, "awa@exemple.ci")
        self.assertEqual(self.comptes.reinitialises, [])
        self.assertIn(("awa@exemple.ci", "python-pour-la-data"), self.inscripteur.faits)

    def test_une_adresse_inconnue_cree_le_compte_et_l_inscrit(self):
        accueil = self.usage.confirmer(self.jeton)
        self.assertTrue(accueil.compte_cree)
        self.assertIn((accueil.apprenant, "python-pour-la-data"), self.inscripteur.faits)

    def test_le_jeton_est_consomme_avant_la_creation(self):
        self.comptes.tomber_a_la_creation = True
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertIsNone(self.demandes.par_empreinte(_empreinte(self.jeton)))
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_accueillir_un_apprenant`
Attendu : ÉCHEC, module absent

- [x] **Étape 3 : écrire le cas d'usage**

Les `Protocol` des quatre ports en tête de fichier, comme `application/publier_filieres.py` le fait
déjà. Aucun `import frappe`.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_accueillir_un_apprenant`
Attendu : OK, sept tests

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/application/accueillir_un_apprenant.py apps/openlab_academy/openlab_academy/tests/test_accueillir_un_apprenant.py
git commit -m "feat(inscription): le seul chemin qui cree un compte"
```

---

## Tâche 5 : les deux routes publiques

**Fichiers :**
- Modifier : `apps/openlab_academy/openlab_academy/entrypoints/site_api.py` (après `inscrire`)
- Test : `apps/openlab_academy/openlab_academy/tests/test_site_api_demande.py`

**Interfaces — consomme :** `AccueillirUnApprenant.confirmer` (tâche 4), `DepotDemandesFrappe`
(tâche 3), `adresse_normalisee` (tâche 1), et `courriels_inscription.envoyer_confirmation` /
`envoyer_bienvenue` (**tâche 6**).

> **Ordre d'exécution :** la tâche 6 se fait avant celle-ci. Les routes déposent les courriels ;
> sans l'envoi, elles n'ont rien à appeler et leurs tests ne tiennent pas debout.

**Interfaces — produit :**
- `LIMITE_DEMANDE = 5` — cinq demandes par heure et par IP
- `@frappe.whitelist(allow_guest=True, methods=["POST"])`
  `@rate_limit(limit=LIMITE_DEMANDE, seconds=HEURE)`
  `def demander_inscription(parcours: str, nom: str, courriel: str, telephone: str = "") -> dict`
  — rend **toujours** `{"recu": True}`, quelle que soit l'issue
- `@frappe.whitelist(allow_guest=True, methods=["POST"])`
  `@rate_limit(limit=LIMITE_DEMANDE, seconds=HEURE)`
  `def confirmer_demande(jeton: str) -> dict` — rend `{"destination": "..."}`

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestRouteDemande(unittest.TestCase):
    def test_la_reponse_est_la_meme_pour_une_adresse_connue_et_une_inconnue(self):
        connue = demander_inscription("python-pour-la-data", "Kone", self.adresse_existante)
        inconnue = demander_inscription("python-pour-la-data", "Kone", "jamais.vue@exemple.ci")
        self.assertEqual(connue, inconnue)

    def test_aucun_compte_n_est_cree_par_la_route(self):
        avant = frappe.db.count("User")
        demander_inscription("python-pour-la-data", "Kone", "jamais.vue@exemple.ci")
        self.assertEqual(frappe.db.count("User"), avant)

    def test_un_parcours_inexistant_est_traite_comme_inexistant(self):
        with self.assertRaises(frappe.DoesNotExistError):
            demander_inscription("parcours-fantome", "Kone", "awa@exemple.ci")

    def test_une_adresse_invalide_est_refusee_sans_nommer_de_compte(self):
        with self.assertRaises(frappe.ValidationError) as e:
            demander_inscription("python-pour-la-data", "Kone", "awa.exemple.ci")
        self.assertNotIn("@", str(e.exception))

    def test_un_jeton_invalide_ne_dit_pas_pourquoi(self):
        with self.assertRaises(frappe.ValidationError) as e:
            confirmer_demande("jeton-faux")
        self.assertNotIn("expir", str(e.exception).lower())
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_site_api_demande`
Attendu : ÉCHEC, fonctions absentes

- [x] **Étape 3 : écrire les deux routes**

Le parcours vient de l'URL côté page ; ici il est validé par `parcours_du_catalogue`, comme les
routes voisines. Les champs sont bornés en longueur. Compléter l'en-tête du module : dire que
`demander_inscription` répond toujours la même chose, et pourquoi le jeton CSRF ne la protège pas
(Frappe ne le valide pas pour une session visiteur).

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_site_api_demande`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/entrypoints/site_api.py apps/openlab_academy/openlab_academy/tests/test_site_api_demande.py
git commit -m "feat(inscription): les deux routes publiques, et leur reponse constante"
```

---

## Tâche 6 : les deux courriels

**Fichiers :**
- Créer : `apps/openlab_academy/openlab_academy/infrastructure/courriels_inscription.py`
- Créer : `apps/openlab_academy/openlab_academy/templates/courriels/confirmation.html`
- Créer : `apps/openlab_academy/openlab_academy/templates/courriels/bienvenue.html`
- Test : `apps/openlab_academy/openlab_academy/tests/test_courriels_inscription.py`

**Interfaces — produit :**
- `def envoyer_confirmation(adresse: str, parcours_titre: str, lien: str) -> None`
- `def envoyer_bienvenue(adresse: str, parcours_titre: str, lien: str, compte_existant: bool) -> None`

Les deux passent par `frappe.sendmail(..., now=False)` : la file, jamais l'envoi en ligne.

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestCourriels(unittest.TestCase):
    def test_la_confirmation_part_par_la_file(self):
        envoyer_confirmation("awa@exemple.ci", "Python pour la data", "https://…/c/abc")
        self.assertEqual(frappe.db.count("Email Queue", {"status": "Not Sent"}), 1)

    def test_aucun_courriel_ne_porte_de_mot_de_passe(self):
        envoyer_bienvenue("awa@exemple.ci", "Python pour la data", "https://…/p/xyz", False)
        corps = frappe.get_all("Email Queue", fields=["message"])[0].message
        for interdit in ("mot de passe", "password", "otpauth://"):
            self.assertNotIn(interdit, corps.lower())

    def test_un_compte_existant_recoit_une_invitation_a_se_connecter(self):
        envoyer_bienvenue("awa@exemple.ci", "Python pour la data", "https://…/login", True)
        corps = frappe.get_all("Email Queue", fields=["message"])[0].message
        self.assertIn("connecter", corps.lower())
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_courriels_inscription`
Attendu : ÉCHEC

- [x] **Étape 3 : écrire l'envoi et les deux gabarits**

Français, accents compris. Le gabarit de bienvenue a deux branches selon `compte_existant`.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_courriels_inscription`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/infrastructure/courriels_inscription.py apps/openlab_academy/openlab_academy/templates/courriels apps/openlab_academy/openlab_academy/tests/test_courriels_inscription.py
git commit -m "feat(inscription): les deux courriels, deposes dans la file"
```

---

## Tâche 7 : le bouton sur la fiche

**Fichiers :**
- Modifier : `apps/openlab_academy/openlab_academy/www/parcours-public.html:85-105`
- Modifier : `apps/openlab_academy/openlab_academy/www/parcours_public.py` (un booléen de contexte)
- Modifier : `apps/openlab_academy/openlab_academy/public/js/site/inscription.js`
- Test : `apps/openlab_academy/openlab_academy/tests/test_parcours_public_demande.py`

**Interfaces — produit :** `context.peut_demander: bool`, vrai quand le visiteur n'est pas connecté
et que `offre.ouverte` l'est.

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestFicheEtDemande(unittest.TestCase):
    def test_un_visiteur_anonyme_voit_le_bouton_sur_un_parcours_ouvert(self):
        self.assertIn('data-role="demander"', self._page("python-pour-la-data"))

    def test_un_parcours_ferme_ne_montre_pas_le_bouton(self):
        self.assertNotIn('data-role="demander"', self._page("parcours-ferme"))

    def test_pendant_une_suspension_le_bouton_disparait_meme_en_acces_libre(self):
        self._suspendre()
        self.assertNotIn('data-role="demander"', self._page("parcours-gratuit"))

    def test_un_visiteur_connecte_garde_le_chemin_existant(self):
        page = self._page("python-pour-la-data", connecte=True)
        self.assertIn('data-role="inscrire"', page)
        self.assertNotIn('data-role="demander"', page)
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_parcours_public_demande`
Attendu : ÉCHEC

- [x] **Étape 3 : ajouter la branche manquante**

Le bouton se place dans la cascade existante, dans la branche `{% else %}` qui porte aujourd'hui
« Me connecter pour m'inscrire ». Trois champs plus le bouton ; le parcours vient de l'URL et n'est
pas un champ du formulaire. Le lien de connexion reste, pour qui a déjà un compte.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_parcours_public_demande`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/www apps/openlab_academy/openlab_academy/public/js/site/inscription.js apps/openlab_academy/openlab_academy/tests/test_parcours_public_demande.py
git commit -m "feat(fiche): le visiteur anonyme peut demander son inscription"
```

---

## Tâche 8 : la commande qui corrige un rôle marqué hors trace

Le rôle `All` porte `two_factor_auth = 1` sans que la plateforme l'ait posé, et `appliquer` ne
retire que ce qu'elle a posé — asymétrie voulue, qu'on ne touche pas.

**Fichiers :**
- Modifier : `apps/openlab_academy/openlab_academy/entrypoints/securite.py`
- Modifier : `docs/CONTRIBUER.md` (la commande, à côté des quatre autres)
- Test : `apps/openlab_academy/openlab_academy/tests/test_deuxieme_facteur_frappe.py`

**Interfaces — produit :**
- `def retirer_le_second_facteur_d_un_role(role: str) -> None` — décoche `two_factor_auth` sur ce
  rôle seul, refuse si le rôle est inconnu, et refuse de laisser le site sans aucun rôle protégé
  quand le second facteur est actif.

- [x] **Étape 1 : écrire les tests qui échouent**

```python
def test_un_role_marque_hors_trace_se_retire_un_par_un(self):
    frappe.db.set_value("Role", "All", "two_factor_auth", 1)
    retirer_le_second_facteur_d_un_role("All")
    self.assertEqual(frappe.db.get_value("Role", "All", "two_factor_auth"), 0)

def test_un_role_inconnu_est_refuse(self):
    with self.assertRaises(SystemExit):
        retirer_le_second_facteur_d_un_role("Role Qui N Existe Pas")

def test_retirer_le_dernier_role_protege_est_refuse_quand_le_facteur_est_actif(self):
    self._activer_pour("System Manager")
    with self.assertRaises(SystemExit):
        retirer_le_second_facteur_d_un_role("System Manager")
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_deuxieme_facteur_frappe`
Attendu : ÉCHEC, fonction absente

- [x] **Étape 3 : écrire la commande**

Dans `securite.py`, au même format que les quatre existantes : un rôle à la fois, nommé, jamais un
balayage.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_deuxieme_facteur_frappe`
Attendu : OK

- [x] **Étape 5 : commit**

```bash
git add apps/openlab_academy/openlab_academy/entrypoints/securite.py apps/openlab_academy/openlab_academy/tests/test_deuxieme_facteur_frappe.py docs/CONTRIBUER.md
git commit -m "feat(securite): retirer le second facteur d un role, un par un"
```

---

## Tâche 9 : le parcours complet, éprouvé sur la pile

Le build vert ne suffit pas : on lance l'application et on l'exerce.

**Fichiers :**
- Test : `apps/openlab_academy/openlab_academy/tests/test_inscription_bout_en_bout.py`

- [x] **Étape 1 : écrire le test de bout en bout**

```python
def test_d_une_fiche_anonyme_jusqu_au_cours(self):
    demander_inscription("python-pour-la-data", "Kone", "bout.en.bout@exemple.ci")
    jeton = self._jeton_du_dernier_courriel()
    accueil = confirmer_demande(jeton)
    self.assertTrue(frappe.db.exists("User", "bout.en.bout@exemple.ci"))
    self.assertTrue(frappe.db.exists("LMS Enrollment",
                                     {"member": "bout.en.bout@exemple.ci",
                                      "course": "python-pour-la-data"}))
    self.assertEqual(frappe.db.count("Email Queue"), 2)
    self.assertNotIn("LMS Student", _roles_soumis_au_second_facteur())
```

- [x] **Étape 2 : lancer la suite complète**

Run : `bash docker/dev-test.sh`
Attendu : tout vert, couverture ≥ 99 %

- [x] **Étape 3 : exercer l'application à la main**

Ouvrir la fiche d'un parcours en navigation privée, demander une inscription, suivre le lien reçu,
choisir un mot de passe, atteindre le cours. Vérifier qu'aucun second facteur n'est demandé à
l'apprenant.

- [x] **Étape 4 : commit**

```bash
git add apps/openlab_academy/openlab_academy/tests/test_inscription_bout_en_bout.py
git commit -m "test(inscription): le parcours complet, de la fiche au cours"
```

---

## Tâche 10 : habiller la page de connexion

La page `/login` est aujourd'hui celle de Frappe, sans rapport visuel avec le site public. C'est la
page que le parcours d'inscription atteint deux fois — au lien de première connexion, puis à chaque
retour — donc elle appartient à ce lot.

**Le levier est déjà en place, et il évite toute dette** : `hooks.py:18` sert
`openlab.css` sur toutes les pages web, `/login` comprise (vérifié), le logo OpenLab y est déjà posé
(`/assets/openlab_academy/images/logo.svg`), et la page expose des classes stables. On habille donc
**en CSS seul**, sans surcharger le gabarit de Frappe ni le copier dans l'app : une mise à jour de
Frappe ne cassera rien, et il n'y a pas de gabarit dupliqué à maintenir.

**Fichiers :**
- Modifier : `apps/openlab_academy/openlab_academy/public/css/openlab.css` (une section dédiée)
- Test : `apps/openlab_academy/openlab_academy/tests/test_site_public.py` (une classe de plus)

**Prises offertes par la page :** `.login-content.page-card`, `.page-card-head`, `.page-card-body`,
`.page-card-actions`, `.form-signin`, `.btn-login`, `.btn-login-with-email-link`, `.login-divider`,
`.social-login-buttons`, `.app-logo`.

**Jetons à employer, et eux seuls** (`docs/charte-graphique.md`) : `--ol-navy` `#001E48`,
`--ol-orange` `#EC7623`, `--ol-orange-deep` `#B35210`, `--ol-mist` `#EEF1F6`, `--ol-ivory`
`#FAF8F5`, `--ol-graphite` `#1A1D24`, `--ol-slate` `#6B7590`. Montserrat pour les titres.

**Contrastes imposés par la charte, non négociables :** le texte blanc d'un bouton se pose sur
`--ol-orange-deep` `#B35210` (5,1:1), jamais sur `--ol-orange` ; `#9F490E` au survol. L'orange vif
reste aux filets et aux accents.

- [x] **Étape 1 : écrire les tests qui échouent**

```python
class TestPageDeConnexion(unittest.TestCase):
    def test_notre_feuille_de_style_est_servie_sur_la_page_de_connexion(self):
        self.assertIn("openlab_academy/css/openlab.css", self._page("/login"))

    def test_la_feuille_habille_la_carte_de_connexion(self):
        css = _lire_la_feuille()
        for prise in (".login-content", ".btn-login", ".page-card-head"):
            self.assertIn(prise, css)

    def test_le_bouton_de_connexion_n_emploie_pas_l_orange_vif_sous_du_blanc(self):
        regle = _regle_de(".btn-login")
        self.assertNotIn("#EC7623", regle.upper())
        self.assertIn("--ol-orange-deep", regle)

    def test_aucune_couleur_en_dur_dans_la_section_de_connexion(self):
        section = _section_connexion(_lire_la_feuille())
        self.assertEqual(re.findall(r"#[0-9A-Fa-f]{6}", section), [])
```

- [x] **Étape 2 : lancer les tests et vérifier qu'ils échouent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_site_public`
Attendu : ÉCHEC sur les trois derniers, la section n'existe pas encore

- [x] **Étape 3 : écrire la section d'habillage**

Dans `openlab.css`, une section commentée, sélecteurs tous préfixés par les prises ci-dessus pour
rester inertes partout ailleurs. Ce que l'habillage pose : fond `--ol-mist`, carte centrée sur fond
blanc avec ombre douce et coins arrondis, filet orange en tête de carte, logo au-dessus, titre en
Montserrat `--ol-navy`, champs à bordure `--ol-mist` qui passe à `--ol-sky` au focus avec un anneau
visible, bouton pleine largeur `--ol-orange-deep`, séparateur et lien secondaire en `--ol-slate`.
Le pied de carte porte un retour vers le site.

- [x] **Étape 4 : lancer les tests et vérifier qu'ils passent**

Run : `bash docker/dev-test.sh openlab_academy.tests.test_site_public`
Attendu : OK

- [x] **Étape 5 : regarder la page, sur les deux tailles**

Ouvrir `/login` en navigation privée, en 1280 px et en 390 px. Vérifier au clavier seul que le
parcours de tabulation reste visible, et que le focus ne disparaît jamais. Garder une capture.

- [x] **Étape 6 : commit**

```bash
git add apps/openlab_academy/openlab_academy/public/css/openlab.css apps/openlab_academy/openlab_academy/tests/test_site_public.py
git commit -m "feat(connexion): la page de connexion aux couleurs de l academie"
```
