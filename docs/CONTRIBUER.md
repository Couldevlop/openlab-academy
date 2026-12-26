# Contribuer à Openlab Academy

Point d'entrée du dépôt : ce qu'il faut savoir avant de toucher au projet. Le flux Git
et la chaîne d'intégration ont leur propre page, [flux-git.md](flux-git.md).

## Ce que contient le dépôt

| Chemin | Contenu |
| --- | --- |
| `apps/openlab_academy/openlab_academy/` | l'application Frappe : `domain/` (règles métier pures, qui ne connaissent pas Frappe), `application/` (cas d'usage), `entrypoints/` (points d'entrée appelés par Frappe), `infrastructure/` (SMS, WhatsApp, courriel, CinetPay), `www/` et `templates/` (pages servies), `data/parcours/*.yaml` (les parcours, source de vérité), `translations/`, `patches/`, `tests/` |
| `apps/openlab_academy/frontend/` | l'espace d'évaluation, Vue 3 et TypeScript strict, construit par Vite dans `openlab_academy/public/espace/` |
| `docker/` | la pile de démonstration (image, composition, nginx, scripts de test) |
| `poc/` | le banc de développement : bench Frappe, MariaDB, Redis |
| `docs/` | charte, spécifications (`specs/`), ressources pédagogiques (`Ressources/`), captures (`captures/`), supports (`supports/`) |
| `.github/` | chaîne d'intégration, et `scripts/audit_front.py` |

Les parcours ne se modifient pas dans l'interface : ils vivent dans
`data/parcours/*.yaml` et le crochet `after_migrate` les republie. Une séance dont la
case « Contenu retouché » est cochée est préservée.

## Lancer et tester

Les deux piles Docker ne tiennent **jamais ensemble** en mémoire sur ce poste : arrêter
l'une avant de lancer l'autre.

```bash
# banc de développement (port 8000)
cd poc && docker-compose -p openlab-academy up -d

# pile de démonstration (port 8080, hôte academy.localhost)
docker-compose -p ol-academy -f docker/docker-compose.yml build
docker-compose -p ol-academy -f docker/docker-compose.yml up -d
```

```bash
# suite complète du backend, couverture ≥ 99 % (banc de développement requis)
bash docker/dev-test.sh
# un seul module, quand la mémoire est juste — un à la fois. Le seuil de couverture ne s'applique
# pas à ce mode : un module seul n'exerce que quelques pour cent du code.
bash docker/dev-test.sh openlab_academy.tests.test_schema

# front
cd apps/openlab_academy/frontend && npm run lint && npm run typecheck && npm test && npm run build

# archives livrées : les six contrôles que la chaîne d'intégration applique. Toute archive se vérifie
# avant d'être reconstruite, et aucune ne se modifie à la main : elle se rend depuis sa source.
python docs/Ressources/construire_schemas.py --verifier
python docs/Ressources/construire_notebooks.py --verifier
python docs/Ressources/construire_labs.py --verifier --eprouver
python docs/Ressources/construire_archive_socle.py --verifier
python docs/Ressources/construire_caisse.py --verifier
python docs/Ressources/construire_depots_python.py --verifier
# les reconstruire : le même script sans --verifier
python docs/Ressources/construire_notebooks.py

# dépendances du front, outillage compris
python .github/scripts/audit_front.py apps/openlab_academy/frontend

# répartiteur des lots de tests : ses propres tests, et la table des coûts mesurés
python -m unittest discover -s .github/scripts -p "test_*.py"
# fondre une exécution de plus dans la table des coûts : elle garde leur moyenne, un seul
# relevé étant trop bruité (un module varie de moitié d'une exécution à l'autre)
gh run view <id> --log | python .github/scripts/lots_de_tests.py apps/openlab_academy/openlab_academy/tests --mesurer - --execution <id>
```

## Pièges

- **Le banc de développement n'a pas de volume pour `frappe-bench`.** Recréer le
  conteneur Frappe efface le bench entier. On le redémarre, on ne le recrée pas.
- **`docker-compose` v1** : pas de `name:`, pas de `profiles:`, pas de syntaxe propre à
  la v2 dans les fichiers de composition. Le nom de pile vient toujours de `-p`.
- **Mémoire**, encore : un `build` et un navigateur ouvert suffisent à faire tomber
  MariaDB. Le lancer au premier plan et attendre.
- **`poc/init.sh` doit rester en fins de ligne LF** et épinglé sur Python 3.12.15.
- Les tests qui touchent un site Frappe réel ne tournent pas hors conteneur.

## Conventions

- **Tests d'abord.** La chaîne refuse en dessous de 99 % de couverture sur le backend.
  En CI, la suite tourne en **quatre lots parallèles** (`.github/scripts/lots_de_tests.py` ;
  le nombre de lots est tenu par `LOTS` dans `ci.yml`). Un module de test ajouté doit avoir
  son temps mesuré dans `couts_de_tests.json` (`--mesurer`, voir plus haut), sinon la chaîne
  le refuse ; si le lot le plus lourd approche alors du délai du job, on ajoute un lot. La barrière de couverture
  s'applique sur leur cumul, dans un job dédié. En local, `dev-test.sh` lance tout d'un
  coup, sans découpage.
- **Sécurité et architecture au premier plan** : OWASP et architecture hexagonale sont
  des critères de revue, pas des ajouts. Le domaine ne connaît pas Frappe.
- **Commits en français**, sujet court sans accent, à l'impératif ou au constat
  (`fix(academy): le controle des archives compare ce qu'elles servent`), corps qui
  explique le pourquoi et ce que le lecteur ne devinerait pas. Un commit, un sujet.
- **Tout le texte vu par un apprenant est en français**, accents compris.
- Les illustrations sont libres de droits et créditées dans
  `data/ressources/CREDITS-ILLUSTRATIONS.md`.

## Secrets et fichiers locaux

Jamais versionnés, et absents d'un dépôt fraîchement cloné : `credentials-local.md`
(identifiants des comptes de test), `docker/secrets/` (mots de passe de la pile),
`.env` et dérivés. `.gitignore` les exclut, Gitleaks et Semgrep vérifient l'historique
à chaque PR. Un identifiant inventé pour un test se déclare dans `.gitleaks.toml`.

## Second facteur d'authentification

Il se règle dans **Réglages OpenLab Academy → Sécurité** : la case, la méthode, et les rôles
concernés, un par ligne. Le rôle des apprenants y est refusé — il les bloquerait tous sur un
téléphone sans rien protéger de plus.

L'ordre compte, et le code l'impose. En méthode « OTP App », Frappe envoie le code d'inscription
**par courriel** au tout premier accès ; sans compte d'envoi en service, ce courriel ne part jamais
et la porte reste close. On inscrit donc avant d'activer :

```bash
# 1. affiche le QR à photographier (le secret ne sort que là, dans votre terminal)
bench --site <site> execute openlab_academy.entrypoints.securite.inscrire_le_second_facteur   --kwargs "{'utilisateur': 'vous@exemple.ci'}"

# 2. vérifie un premier code, ce qui valide l'inscription
bench --site <site> execute openlab_academy.entrypoints.securite.confirmer_le_second_facteur   --kwargs "{'utilisateur': 'vous@exemple.ci', 'code': '123456'}"

# 3. active. Refusé tant que l'étape 2 n'a pas abouti pour au moins un compte actif
bench --site <site> execute openlab_academy.entrypoints.securite.activer_le_second_facteur

# en cas de besoin : rouvre la porte, en toute circonstance
bench --site <site> execute openlab_academy.entrypoints.securite.eteindre_le_second_facteur

# un rôle marqué hors de notre trace, retiré un par un et nommé
bench --site <site> execute openlab_academy.entrypoints.securite.retirer_le_second_facteur_d_un_role   --kwargs "{'role': 'All'}"
```

La dernière commande traite un cas précis : le rôle `All`, que **tout le monde** porte, apprenants
compris. Marqué `two_factor_auth` — par une autre application, par une main dans le bureau — il
impose un second facteur à chaque apprenant sur un téléphone, ce que la plateforme refuse par
ailleurs. `activer_le_second_facteur` ne le retirera pas : elle ne retire que ce qu'elle a posé, et
cette asymétrie est voulue — une migration de routine ne doit pas désarmer une protection qu'elle
n'a pas mise. Le retrait est donc explicite, un rôle à la fois. Un rôle que nous protégeons et qui
serait le dernier est refusé : pour éteindre, il y a la commande qui l'annonce.

Ces commandes ne sont pas exposées en API : le secret TOTP ne doit traverser ni une réponse HTTP,
ni les journaux d'un navigateur. Une migration n'active jamais le second facteur d'elle-même ; si
le réglage demandé n'est plus tenable, elle le laisse éteint et le dit.

## Le compte d'envoi de courriel

Rien de l'inscription publique ne fonctionne sans envoi : ni le courriel qui fait confirmer une
demande, ni celui qui porte le lien de première connexion. Le compte d'envoi vit **en base**, dans
un document `Email Account`, et jamais dans le dépôt.

À créer une fois par site, dans le bureau (*Email Account* → nouveau) :

| Champ | Ce qu'on y met |
|---|---|
| `Email Account Name` | un nom lisible ; sur le banc de développement : « Envoi Openlab Academy » |
| `Email Address`, `Login ID` | l'adresse d'envoi |
| `SMTP Server`, `SMTP Port` | le serveur sortant et son port |
| `Use TLS` / `Use SSL` | selon ce que le serveur attend |
| `Password` | le mot de passe de l'adresse |
| `Enable Outgoing`, `Default Outgoing` | cochés tous les deux |

**Les six valeurs se lisent dans le `.env` d'un autre projet du poste** (`SMTP_HOST`, `SMTP_PORT`,
`SMTP_SECURE`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`). Aucune ne va dans le dépôt, ni dans un
commit, ni dans un fichier de configuration suivi : elles sont saisies dans le document et y
restent.

`SMTP_SECURE` ne tranche pas à lui seul : selon l'outil qui a écrit le fichier il vaut `ssl`, `tls`
ou un booléen. C'est le port qui décide — 465 veut `Use SSL`, 587 et 25 veulent `Use TLS`. Cocher
les deux, ou se tromper, donne une authentification qui passe et un envoi qui échoue plus tard.

Pour vérifier le compte **sans rien envoyer** — la connexion et l'authentification, et elles seules :

```bash
bench --site <site> console
```

```python
frappe.get_doc("Email Account", "<nom du compte>").get_smtp_server().session
```

Une session rendue sans exception vaut preuve. Un refus d'authentification se voit ici, et non trois
jours plus tard sur une inscription perdue.

Pour éprouver l'envoi, déposer un message dans la file et lire son statut :

```bash
bench --site <site> execute frappe.sendmail   --kwargs "{'recipients': ['vous@exemple.ci'], 'subject': 'Essai', 'message': 'Essai', 'now': True}"
```

Attendu : le message reçu, et le document `Email Queue` correspondant au statut `Sent`. Un statut
`Error` porte la raison dans son champ `error`.

Les suites de tests, elles, ne dépendent pas de ce compte : elles en créent un d'essai, qui ne sort
rien — seul le dépôt dans la file y est mesuré.

## Publier

Le dépôt est autonome depuis le 18 novembre 2026 : un `git push` ordinaire suffit,
sans découpage. Toute branche part de `develop` et y retourne par PR ; le crochet
`pre-push` (`core.hooksPath` sur `.githooks`, à régler une fois par clone) refuse un
push direct sur `main` ou `develop` — contournement assumé et tracé :
`PUSH_DIRECT=1 git push`. La suite est décrite dans [flux-git.md](flux-git.md).
