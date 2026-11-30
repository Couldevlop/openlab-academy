# OpenLab Academy — Inscription d'un apprenant depuis la fiche d'un parcours

Date : 2026-11-23 · Branche : `feat/outils-video` (dépôt autonome)

## 1. Intention

Permettre à un visiteur de devenir apprenant en partant de la fiche d'un parcours, sans qu'aucune
porte ouverte au public ne crée jamais de compte par elle-même.

Aujourd'hui la fiche s'arrête au seuil. Un visiteur connecté voit « M'inscrire »
(`www/parcours-public.html:99`) ; un visiteur anonyme voit « Me connecter pour m'inscrire »
(`:101`), qui le renvoie vers `/login`. Or il n'existe aucun moyen de créer un compte : la page
promet une inscription qu'elle ne peut pas tenir, et la seule issue est d'écrire à quelqu'un.

Le compte naît donc d'une inscription à un parcours, confirmée par la personne elle-même. Il n'y a
pas d'inscription à la plateforme en tant que telle : on s'inscrit à un parcours, et le compte en
est la conséquence.

## 2. Buts

- Un bouton d'inscription sur la fiche : **permanent** quand le parcours est en accès libre,
  **présent pendant la fenêtre d'ouverture** quand il est payant.
- Une demande d'inscription enregistrée pour un visiteur anonyme, sans création de compte.
- Un courriel de confirmation ; c'est **le clic sur son lien**, et lui seul, qui crée le compte.
- À la création du compte : courriel des paramètres de connexion, et mot de passe à choisir à la
  première connexion.
- Pour un parcours payant, le compte permet ensuite de régler par le chemin existant ; l'accès au
  contenu reste conditionné au règlement, comme aujourd'hui.
- Chaque route exposée est protégée : méthode contrainte, limite de débit, entrées validées,
  réponses qui ne renseignent pas.

## 3. Non-buts

- Un formulaire d'inscription à la plateforme détaché d'un parcours. Écarté en conception.
- Toute refonte du paiement, des cohortes ou du dossier de paiement. On s'y raccroche, on n'y
  touche pas. En particulier, aucun chemin d'encaissement sans compte.
- Le second facteur imposé aux apprenants : voir §7.7, c'est une décision déjà prise par le projet.
- La réinitialisation autonome du second facteur pour qui a changé de téléphone. Nécessaire pour
  les comptes qui en portent un, mais c'est un lot à part : §9.

## 4. Anti-buts

Ce qui ferait de ce lot un échec même s'il fonctionne :

- **Un apprenant enfermé dehors.** Le 23 novembre 2026, l'activation du second facteur sur ce site
  a produit exactement cela sur le compte d'administration : aucun compte d'envoi n'est en service,
  et le premier enrôlement « OTP App » expédie le QR par courriel (`frappe/twofactor.py`). Le
  domaine du projet avait écrit ce risque avant qu'il ne survienne.
- **Une porte publique qui crée des `User`.** Un robot y fabriquerait des comptes à volonté. C'est
  la confirmation par courriel qui l'empêche : la route publique n'écrit qu'une demande.
- **Une réponse qui trahit qui est déjà inscrit.** Deux réponses différentes selon que l'adresse est
  connue ou non suffisent à énumérer la clientèle.
- **Le rôle `All` soumis au second facteur.** Il l'est aujourd'hui sans que la plateforme l'ait posé
  (`deuxieme_facteur_frappe.poses()` rend un tuple vide), et le site a été vérifié le 23/11 :
  `All` porte encore `two_factor_auth = 1`.
- Une personne qui remplit le formulaire et ne reçoit jamais rien.

## 5. Contraintes

- Architecture hexagonale : les règles dans `domain/`, l'orchestration dans `application/`, Frappe
  cantonné à `infrastructure/` et `entrypoints/`.
- Tests d'abord, et la suite complète avant de déclarer le lot fini. Une suite à la fois sur ce
  poste, jamais deux piles Docker ensemble.
- **Courriel, prérequis bloquant.** Rien de ce lot ne fonctionne sans envoi : ni la confirmation,
  ni les paramètres de connexion. Vérifié le 23/11 sur le site : aucun `Email Account`, pas de
  `mail_server`, file d'attente vide. Les six variables SMTP du projet voisin
  (`D:\OPENLAB\nexusrh\nexusrh_ci\.env` : `SMTP_HOST`, `SMTP_PORT`, `SMTP_SECURE`, `SMTP_USER`,
  `SMTP_PASS`, `SMTP_FROM`, toutes renseignées) sont reportées dans un `Email Account` Frappe, donc
  en base. Aucune ne vient dans le dépôt, ni dans un `site_config.json` suivi, ni dans un test.
- **Second facteur** : le domaine refuse le rôle apprenant, et cette règle est conservée (§7.7).
- Les montants, la gratuité et les fenêtres d'ouverture sont déjà calculés par le domaine
  (`domain/etats.py`, `domain/inscription_ouverte.py`, `application/inscrire_au_parcours.py`). La
  fiche les lit, elle ne les recalcule pas.

## 6. Approches

Trois voies ont été examinées, une a été retenue.

### 6.1 La demande d'abord, le compte à la confirmation — **retenue**

La route publique n'écrit qu'une demande d'inscription : un enregistrement inerte, rattaché au
parcours. Un courriel part vers l'adresse donnée, avec un lien à usage unique. Le clic sur ce lien
confirme la demande, et c'est lui qui crée le compte.

Ce qu'elle coûte : un doctype, un cas d'usage, deux modèles de courriel.

Ce qu'elle apporte : la seule écriture ouverte au public ne touche pas au référentiel des comptes ;
la réponse affichée peut être constante, ce qui ferme l'énumération ; l'adresse est prouvée avant
qu'un compte existe ; et une confirmation rejouée ne produit pas de doublon.

### 6.2 Le compte créé par la route, désactivé jusqu'à validation

Deux fois moins de pièces. Mais la porte publique écrit dans `User` : un robot y crée des comptes
en masse, et la différence de réponse entre une adresse connue et une inconnue dit qui est déjà
inscrit. Écartée : elle contredit deux anti-buts.

### 6.3 Le formulaire d'inscription natif de Frappe

Presque rien à écrire. Il ignore le parcours, la fenêtre d'ouverture et le règlement, et ouvre
l'inscription à tout venant. Écartée.

## 7. Ce qui est décidé

### 7.1 La fiche

Le bouton s'ajoute à la cascade existante de `www/parcours-public.html`, après `offre.deja_inscrit`
et `not offre.ouverte`, dans la seule branche qui manque : visiteur anonyme. Le vocabulaire reste
celui de la page, et le bouton porte « M'inscrire à ce parcours ».

| Parcours | Visiteur anonyme voit |
|---|---|
| En accès libre | le bouton, en permanence |
| Payant, fenêtre ouverte | le bouton |
| Payant, fenêtre fermée | ce que la page dit déjà aujourd'hui, inchangé |

Une suspension d'inscriptions passe avant la gratuité dans le calcul existant
(`application/inscrire_au_parcours.py:111`) : pendant une suspension, le bouton disparaît, y compris
en accès libre. C'est l'intention, et le test le fixe.

Le formulaire tient en trois champs — nom, courriel, téléphone — plus le parcours, qui vient de
l'URL et n'est jamais pris du formulaire.

### 7.2 Le domaine

`domain/demande_inscription.py` : les états d'une demande (`RECUE`, `CONFIRMEE`, `REFUSEE`,
`EXPIREE`), et les règles de recevabilité — fenêtre ouverte ou accès libre, demande en double,
demande expirée. Aucune dépendance à Frappe.

### 7.3 L'application

`application/accueillir_un_apprenant.py` : prend une demande confirmée et rend un apprenant. C'est
le seul endroit qui crée un compte. Deux ports, décrits par des `Protocol` :

- un dépôt de demandes (lire, confirmer, refuser, expirer) ;
- un atelier de comptes (créer le compte, poser le rôle, inscrire au parcours, émettre le lien de
  première connexion).

Deux branches, selon que l'adresse correspond déjà à un compte :

| Cas | Ce qui se passe |
|---|---|
| Adresse inconnue | compte créé, inscrit au parcours, courriel des paramètres de connexion |
| Adresse connue | **aucun compte créé**, le compte existant est inscrit au parcours, courriel qui invite à se connecter. Ni mot de passe ni second facteur touchés |

Le cas d'usage est idempotent : appelé deux fois sur la même demande, il ne crée qu'un compte et
n'inscrit qu'une fois. La réponse affichée au visiteur est la même dans les deux cas ; seul le
courriel reçu diffère.

### 7.4 L'infrastructure

- `infrastructure/demandes_frappe.py` : le doctype **Demande Inscription OpenLab** — parcours, nom,
  courriel, téléphone, statut, horodatage, et l'empreinte du jeton de confirmation. Le jeton lui-même
  n'est pas stocké en clair.
- `infrastructure/comptes_frappe.py` : l'atelier de comptes. **Il est extrait de l'existant** :
  `entrypoints/gratuites.py:89` (`creer_apprenant`) fabrique déjà un compte apprenant — « Website
  User », rôle « LMS Student », mot de passe tiré, `no_welcome_mail`. On le déplace dans cet
  adaptateur et `gratuites` l'appelle, plutôt que d'écrire une seconde fabrique qui divergerait sur
  la politique de mot de passe. *Décision de construction, prise en conception.*

### 7.5 Le parcours d'une demande

1. Le visiteur poste le formulaire. Une demande est écrite, rien d'autre. La réponse affichée est
   toujours la même.
2. Un courriel part avec un lien de confirmation à usage unique et daté.
3. Le clic crée le compte (ou rattache le compte existant) et inscrit au parcours.
4. Un second courriel porte les paramètres de connexion et le lien de première connexion.
5. **Parcours payant** : l'apprenant règle ensuite par le chemin existant, inchangé. L'accès au
   contenu reste conditionné au règlement, comme aujourd'hui. Aucun nouveau chemin d'encaissement
   n'est créé, et les points `confirmer_paiement`, `enregistrer_virement`, `reconcilier_paiements`
   ne sont pas modifiés : ils continuent de travailler sur un compte, qui existe désormais.

### 7.6 Les courriels

Deux modèles, envoyés par la file de Frappe et non en ligne dans la requête : un SMTP lent ne doit
pas faire échouer une demande. Aucun des deux ne contient de mot de passe ni de secret TOTP.

### 7.7 Le mot de passe, et le second facteur

Le mot de passe est aléatoire, posé par le serveur, jamais affiché ni envoyé. Le lien de première
connexion amène l'apprenant à en choisir un : c'est cela, le « changement à la première connexion »,
et c'est plus sûr qu'un mot de passe transmis puis changé.

**Le second facteur n'est pas imposé aux apprenants**, et la règle qui l'interdit est conservée.
`domain/deuxieme_facteur.py:21` pose `ROLE_APPRENANT = "LMS Student"`, et `roles_demandes()` refuse
ce rôle avec son motif : « il bloquerait chaque apprenant sur un téléphone, sans rien protéger de
plus ». L'en-tête du module développe l'argument, et décrit par avance l'incident du 23/11. Le
compte d'un apprenant n'ouvre que ses propres cours ; l'exiger de tous ferait dépendre chaque
inscription d'un téléphone et d'un courriel qui part.

Il reste **proposable** à l'apprenant qui le veut : c'est un lot suivant, pas celui-ci (§9).

Le second facteur demeure imposé aux rôles d'administration et de caisse, et son prérequis tient
toujours : **décocher `two_factor_auth` sur le rôle `All`** avant toute activation. Ce rôle est
marqué sans que la plateforme l'ait posé, donc `appliquer` ne le retirera pas — son asymétrie est
voulue et n'est pas touchée. La correction se fait par une commande de terminal dédiée, à ajouter
à `entrypoints/securite.py`, avec son test conteneur : rien à la main dans `System Settings`.

### 7.8 Les routes, une par une

| Route | Méthode | Accès | Limite | Ce qui la protège en plus |
|---|---|---|---|---|
| `site_api.offre` | GET | visiteur | déjà posée | lecture seule, existe déjà |
| `site_api.demander_inscription` | POST | visiteur | serrée, par IP et par heure | réponse constante, parcours pris de l'URL, courriel validé, champs bornés en longueur, aucune écriture hors de la demande |
| `site_api.confirmer_demande` | GET puis POST | visiteur porteur du jeton | serrée | jeton à usage unique, daté, comparé en temps constant, jamais stocké en clair ; consommé avant la création du compte |
| `site_api.inscrire` | POST | authentifié | déjà posée | inchangée |
| création d'un compte | — | aucune exposition | — | pas de route : appelée par le code, derrière la confirmation |

Deux précisions qui corrigent une erreur de la première version de ce document :

- **Le jeton CSRF ne protège pas la première route.** Frappe ne valide pas le jeton pour une
  session `Guest` : il n'y a pas de session à protéger. Ce qui protège cette route est la limite de
  débit, la validation des entrées, et surtout le fait qu'elle n'écrit qu'une demande inerte.
- La confirmation consomme le jeton **avant** de créer le compte, pour qu'un double clic ou un
  préchargement de lien ne produise pas deux comptes.

Autres règles tenues : la réponse de `demander_inscription` est la même qu'un compte existe ou non ;
les messages d'erreur ne nomment jamais un compte ; une demande expire ; le journal ne reçoit ni
adresse complète ni jeton.

## 8. Les tests, d'abord

- Domaine : recevabilité, états, doublon, expiration. Sans Frappe.
- Application : idempotence, un seul compte pour deux confirmations, branche « adresse connue » qui
  ne touche ni mot de passe ni second facteur, aucun compte créé tant que la demande n'est pas
  confirmée.
- Routes : méthode refusée, limite de débit, réponse constante sur adresse connue et inconnue,
  parcours inexistant traité comme inexistant, jeton invalide, jeton rejoué, jeton expiré.
- Conteneur : création réelle, rôle posé, inscription au parcours, lien de première connexion
  utilisable une fois et une seule, les deux courriels déposés dans la file.
- Non-régression : fiche d'un parcours fermé sans bouton, bouton absent pendant une suspension,
  visiteur connecté sur le chemin existant, `gratuites.creer_apprenant` toujours vert après
  extraction de l'atelier.

## 9. Ce qui reste au constructeur

- Le nom exact des champs du doctype et son libellé bilingue.
- Durée de validité : proposition de 72 h pour le lien de confirmation et celui de première
  connexion, 30 jours pour une demande.
- Le texte des deux courriels, à relire par la personne qui tient la voix de l'académie.
- La valeur de la limite de débit, à caler sur `LIMITE_INSCRIPTION`.
- L'implémentation du lien à usage unique : clé de Frappe ou jeton maison.

Et deux lots suivants, volontairement hors de celui-ci :

- Le second facteur **proposé** à l'apprenant qui le souhaite, avec son écran d'enrôlement.
- La réinitialisation du second facteur pour un compte dont la personne a changé de téléphone :
  sans elle, le support passe par le terminal.
