"""Figures de Vibecoding IX : mise en service, exploitation et observabilité.

Trente-neuf figures préfixées `vcx-`, de sept à huit par séance. Elles ne disent rien que leur
section ne dise déjà, valeurs par défaut comprises. La partie se suit sans une ligne de code :
aucune figure ne dessine une commande, une option ou un nom d'instruction ; les figures
« demande et écran » montrent ce que l'apprenant demande à l'agent en français, et ce qu'il
constate lui-même à l'écran.

Les faits datés ci dessous ont été relevés dans leur source primaire les 9 et 10 décembre
2026. Ce sont les premières lignes à relire si une de ces sources change.

Sondes de vie et de disponibilité, documentation Kubernetes, pages
« Liveness, Readiness, and Startup Probes » et « Pod Lifecycle », lues dans le dépôt de la
documentation, https://github.com/kubernetes/website (chemins
`content/en/docs/concepts/workloads/pods/probes.md` et `.../pod-lifecycle.md`), le site
kubernetes.io étant refusé par le mandataire de ce poste :

- trois sondes, `startupProbe`, `livenessProbe`, `readinessProbe`, et quatre mécanismes
  exclusifs l'un de l'autre, `exec`, `grpc`, `httpGet`, `tcpSocket` ;
- `httpGet` réussit si le code de réponse est supérieur ou égal à 200 et inférieur à 400 ;
  `exec` réussit si la commande sort avec le code 0 ; `tcpSocket` réussit si le port est
  ouvert ;
- tant que la sonde de démarrage n'a pas réussi, ni la sonde de vie ni la sonde de
  disponibilité ne sont exécutées ; la sonde de démarrage n'est exécutée qu'au démarrage ;
- une sonde de vie en échec au delà de la tolérance configurée fait redémarrer le
  conteneur par le kubelet ; une sonde de disponibilité en échec fait retirer l'adresse IP
  du pod des EndpointSlices de tous les Services qui lui correspondent, et le conteneur
  continue de tourner ;
- avertissement textuel de la page : « Incorrect implementation of liveness probes can
  lead to cascading failures », avec le détail des redémarrages sous forte charge ;
- valeurs par défaut : `initialDelaySeconds` 0, `periodSeconds` 10, `timeoutSeconds` 1,
  `successThreshold` 1 (et obligatoirement 1 pour la vie et le démarrage),
  `failureThreshold` 3 ; `terminationGracePeriodSeconds` hérite du pod, 30 secondes s'il
  n'est pas précisé ;
- motif recommandé : la sonde de vie passe quand l'application est saine, la sonde de
  disponibilité vérifie en plus que chaque service d'arrière plan requis répond.

Retour arrière d'un déploiement, même dépôt de documentation, page « Deployments » : une
révision n'est créée que si `.spec.template` change, et « when you roll back to an earlier
revision, only the Deployment's Pod template part is rolled back » ;
`.spec.revisionHistoryLimit` vaut 10 par défaut, et à zéro un déploiement ne peut plus
être défait ; `maxUnavailable` vaut 25 % par défaut.

Douze facteurs, https://12factor.net, pages d'accueil, `config`, `build-release-run`,
`logs`, `dev-prod-parity` et `admin-processes` : le facteur 3 s'intitule « Store config in
the environment » ; son test décisif est que le dépôt pourrait devenir ouvert à tout
instant sans compromettre un seul identifiant ; le texte refuse le regroupement de la
configuration par environnements nommés, qui « does not scale cleanly » ; le facteur 5
sépare la construction, la publication et l'exécution, une publication portant un
identifiant unique et ne se modifiant jamais ; le facteur 11 traite les journaux comme un
flux d'événements, et « A twelve-factor app never concerns itself with routing or storage
of its output stream » ; le facteur 10 nomme trois écarts entre développement et
production, le temps, les personnes et les outils ; le facteur 12 veut les tâches
d'administration, migrations comprises, exécutées dans un environnement identique à celui
des processus longs. La page d'accueil ne porte ni auteur ni année.

Signaux d'or de la surveillance, « Site Reliability Engineering », O'Reilly Media,
chapitre 6 « Monitoring Distributed Systems », écrit par Rob Ewaschuk, édité par Betsy
Beyer, https://sre.google/sre-book/monitoring-distributed-systems/ : « The four golden
signals of monitoring are latency, traffic, errors, and saturation. » Le chapitre insiste
sur la distinction entre la latence des requêtes réussies et celle des requêtes en échec
(« a slow error is even worse than a fast error ! »), dit que la montée de la latence est
souvent un indicateur avancé de saturation, et que beaucoup de systèmes se dégradent avant
d'atteindre cent pour cent d'utilisation. Il ne donne aucun seuil chiffré de saturation :
aucune figure de ce module n'en avance un. Le chapitre 4, « Service Level Objectives »,
définit l'indicateur, l'objectif et l'engagement de niveau de service, et donne le test
qui les sépare : sans conséquence explicite, c'est un objectif et non un engagement.

Sauvegarde et restauration, documentation PostgreSQL 19, chapitre 25 « Backup and
Restore », https://www.postgresql.org/docs/current/backup.html et
https://www.postgresql.org/docs/current/backup-dump.html : trois approches
fondamentalement différentes, la copie SQL, la sauvegarde au niveau du système de fichiers
et l'archivage continu ; une copie produite par `pg_dump` est cohérente en interne et
représente un instantané pris au moment où la commande a commencé ; elle ne bloque pas les
autres opérations, sauf celles qui demandent un verrou exclusif comme la plupart des formes
d'`ALTER TABLE` ; sa sortie se recharge en général dans des versions plus récentes du
serveur, à la différence des deux autres approches ; `psql` poursuit par défaut après une
erreur SQL, `ON_ERROR_STOP=on` le fait sortir avec le code 3, et `--single-transaction`
rend la restauration entière ou nulle.

Construction d'images, documentation Docker, https://docs.docker.com/reference/dockerfile/
et https://docs.docker.com/build/building/best-practices/ : `USER <user>[:<group>]` fixe
l'utilisateur et le groupe pour la suite de l'étape courante, pour les instructions `RUN`
et à l'exécution pour `ENTRYPOINT` et `CMD` ; sans groupe primaire, l'image tourne avec le
groupe root ; les bonnes pratiques disent « If a service can run without privileges, use
`USER` to change to a non-root user » et conseillent un UID explicite ; une variable `ARG`
n'est pas embarquée dans l'image et n'est pas disponible dans le conteneur final, alors que
les valeurs `ENV` sont toujours conservées dans l'image construite ; la page avertit qu'un
secret passé en argument de construction est visible dans `docker history`, et renvoie à
`RUN --mount=type=secret`, qui donne accès au secret sans le cuire dans l'image ; une
construction à plusieurs étapes ne laisse dans l'image finale aucun des outils de
compilation, et la page ne chiffre aucun gain de taille ; `HEALTHCHECK` admet
`--interval` (30 s), `--timeout` (30 s), `--start-period` (0 s), `--start-interval` (5 s)
et `--retries` (3), ne compte qu'une fois par Dockerfile, et produit les états `starting`,
`healthy` puis `unhealthy`, le code de sortie 0 valant sain, 1 non sain et 2 étant réservé ;
un `.dockerignore` exclut des fichiers du contexte de construction ; les étiquettes d'image
sont modifiables, « Image tags are mutable », et l'épinglage par empreinte est le seul
moyen de retrouver la même image.
"""
from __future__ import annotations

from trousse import Dessin, largeur_estimee


# ---------------------------------------------------------------------------
# Aides de mise en page
#
# La trousse refuse un texte qui sort du dessin, jamais un texte qui sort de la boite ou
# on a voulu le mettre : un libelle trop long reste alors visible mais chevauche son
# voisin, et seul un oeil attentif le remarque. Les trois aides ci dessous mesurent avant
# de poser, et refusent a la construction.
# ---------------------------------------------------------------------------

def poser(d: Dessin, cx: float, largeur: float, y: float, contenu: str, *,
          taille: float = 12, gras: bool = False, couleur: str = "encre") -> None:
    """Un texte centré dans une boîte de largeur donnée, refusé s'il la dépasse."""
    mesure = largeur_estimee(contenu, taille) * (1.04 if gras else 1.0)
    if mesure > largeur - 10:
        raise ValueError(
            f"poser : « {contenu[:48]} » mesure {mesure:.0f} px pour une boîte de "
            f"{largeur:.0f} px. Couper la ligne, ou élargir la boîte.")
    d.texte(cx, y, contenu, taille=taille, gras=gras, couleur=couleur)


def poser_lignes(d: Dessin, cx: float, largeur: float, y: float, lignes: list[str], *,
                 taille: float = 11.5, interligne: float = 15,
                 couleur: str = "encre2") -> None:
    for i, ligne in enumerate(lignes):
        poser(d, cx, largeur, y + i * interligne, ligne, taille=taille, couleur=couleur)


def entete(d: Dessin, titre: str, sous_titre: str) -> None:
    d.texte(d.largeur / 2, 30, titre, taille=16, gras=True)
    d.texte(d.largeur / 2, 52, sous_titre, taille=11.5, couleur="encre2")


def bandeau(d: Dessin, y: float, titre: str, lignes: list[str], *, teinte: str = "critique",
            x0: float = 30, largeur: float = 840, hauteur: float = 72,
            tirets: bool = False) -> float:
    d.boite(x0, y, largeur, hauteur, teinte=teinte, rayon=8, tirets=tirets)
    poser(d, x0 + largeur / 2, largeur, y + 26, titre, taille=13, gras=True)
    poser_lignes(d, x0 + largeur / 2, largeur, y + 48, lignes, taille=11.5)
    return y + hauteur + 12


def rangs(d: Dessin, y: float, lignes: list[tuple], *, hauteur: float = 62,
          saut: float = 74, cols: tuple[float, float, float] = (150, 260, 410),
          x0: float = 30, ecart: float = 14) -> float:
    """Trois colonnes par rang : l'étiquette teintée, le fait, la conséquence en tirets."""
    for gauche, milieu, droite, teinte in lignes:
        x = x0
        d.boite(x, y, cols[0], hauteur, teinte=teinte, rayon=8)
        poser(d, x + cols[0] / 2, cols[0], y + hauteur / 2 + 5, gauche, taille=13, gras=True)
        for contenu, largeur, style, couleur in (
                (milieu, cols[1], False, "encre"), (droite, cols[2], True, "encre2")):
            x += (cols[0] if largeur == cols[1] else cols[1]) + ecart
            d.boite(x, y, largeur, hauteur, teinte="trait" if not style else "attenue",
                    rayon=6, tirets=style)
            bloc = [contenu] if isinstance(contenu, str) else list(contenu)
            poser_lignes(d, x + largeur / 2, largeur,
                         y + hauteur / 2 + 5 - (len(bloc) - 1) * 7, bloc,
                         taille=11.5, couleur=couleur)
        y += saut
    return y


def colonnes(d: Dessin, y: float, cases: list[tuple], *, hauteur: float = 150,
             largeur: float = 200, x0: float = 30, ecart: float = 15) -> float:
    """Une rangée de cartes côte à côte : titre, résumé d'une ligne, puis des détails."""
    x = x0
    for titre, resume, details, teinte in cases:
        d.boite(x, y, largeur, hauteur, teinte=teinte, rayon=8)
        poser(d, x + largeur / 2, largeur, y + 28, titre, taille=13.5, gras=True)
        poser(d, x + largeur / 2, largeur, y + 52, resume, taille=11.5, couleur="encre")
        poser_lignes(d, x + largeur / 2, largeur, y + 78, details, taille=11)
        x += largeur + ecart
    return y + hauteur + 12


def demande_et_ecran(titre: str, sous_titre: str, demande: list[str], ecran: list[str], *,
                     titre_demande: str = "Ce que vous demandez à l'agent",
                     titre_ecran: str = "Ce que vous vérifiez à l'écran",
                     pied: tuple[str, list[str]] | None = None) -> Dessin:
    """Deux panneaux : la demande en français, puis ce que l'apprenant constate lui-même."""
    hauteur_panneau = 52 + 16 * max(len(demande), len(ecran))
    hauteur = 76 + hauteur_panneau + 24 + (84 if pied else 0)
    d = Dessin(900, hauteur, titre)
    entete(d, titre, sous_titre)
    d.boite(30, 76, 400, hauteur_panneau, teinte="s1", rayon=8)
    poser(d, 230, 400, 102, titre_demande, taille=13, gras=True)
    poser_lignes(d, 230, 400, 130, demande, taille=11.5, interligne=16)
    d.fleche(434, 76 + hauteur_panneau / 2, 466, 76 + hauteur_panneau / 2, teinte="attenue")
    d.boite(470, 76, 400, hauteur_panneau, teinte="bon", rayon=8)
    poser(d, 670, 400, 102, titre_ecran, taille=13, gras=True)
    poser_lignes(d, 670, 400, 130, ecran, taille=11.5, interligne=16)
    if pied:
        bandeau(d, 76 + hauteur_panneau + 14, pied[0], pied[1], teinte="attenue",
                tirets=True, hauteur=70)
    return d


# ---------------------------------------------------------------------------
# Séance 01 — Environnements, construction reproductible et configuration
# ---------------------------------------------------------------------------

def vcx_trois_environnements() -> Dessin:
    d = Dessin(900, 400, "Trois environnements, et les trois écarts qui font les surprises")
    entete(d, "Trois environnements, et les trois écarts qui font les surprises",
           "Les douze facteurs nomment ces écarts : le temps, les personnes, les outils")
    colonnes(d, 76, [
        ("Développement", "Votre poste", ["vous écrivez", "et vous relancez", "à la main"], "s1"),
        ("Recette", "La répétition", ["la même image", "les mêmes données", "d'exemple"], "s2"),
        ("Production", "De vrais clients", ["une pharmacie", "qui encaisse", "pendant ce temps"], "s3"),
    ], hauteur=140, largeur=270, ecart=15)
    d.fleche(300, 146, 315, 146, teinte="s1")
    d.fleche(585, 146, 600, 146, teinte="s2")
    y = bandeau(d, 236, "L'écart qui coûte le plus cher est celui des services d'arrière plan",
                ["Une base de fichier en développement et une base en réseau en production ne lèvent pas",
                 "les mêmes erreurs. Le texte des douze facteurs demande le même type et la même version."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Trois écarts nommés, et aucun n'est technique",
            ["Le temps : du code écrit aujourd'hui, livré dans trois semaines.",
             "Les personnes : qui écrit n'est pas qui exploite. Les outils : ce n'est pas la même pile."])
    return d


def vcx_config_dans_l_environnement() -> Dessin:
    d = Dessin(900, 400, "Le test décisif de la configuration, en une question")
    entete(d, "Le test décisif de la configuration, en une question",
           "Les douze facteurs, facteur 3 : « Store config in the environment »")
    d.boite(30, 78, 400, 130, teinte="bon", rayon=8)
    poser(d, 230, 400, 104, "Ce qui change d'un déploiement à l'autre", taille=13, gras=True)
    poser_lignes(d, 230, 400, 132, [
        "l'adresse de la base de données",
        "la clé du service de paiement",
        "le nom d'hôte public du site",
        "le niveau de détail des journaux",
    ], taille=11.5)
    d.boite(470, 78, 400, 130, teinte="s1", rayon=8)
    poser(d, 670, 400, 104, "Ce qui ne change pas, donc reste dans le code", taille=13, gras=True)
    poser_lignes(d, 670, 400, 132, [
        "la table des routes de l'application",
        "les règles de calcul du total",
        "le plan des migrations",
        "les textes de l'interface",
    ], taille=11.5)
    y = bandeau(d, 224, "La question qui tranche, et qui tient en une ligne",
                ["Le dépôt pourrait-il devenir ouvert à tout instant, sans compromettre un seul identifiant ?",
                 "Si la réponse est non, une valeur de configuration est encore écrite dans le code."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Le piège : grouper la configuration par environnement nommé",
            ["Le texte de référence refuse ce modèle : il ne passe pas l'échelle. Chaque nouveau",
             "déploiement réclame un nom, et les valeurs se dupliquent dans tous les fichiers."])
    return d


def vcx_construire_publier_executer() -> Dessin:
    d = Dessin(900, 390, "Construire, publier, exécuter : trois étapes, jamais mêlées")
    entete(d, "Construire, publier, exécuter : trois étapes, jamais mêlées",
           "Les douze facteurs, facteur 5. Une publication ne se modifie pas : elle se remplace.")
    etapes = [
        ("Construire", "s1", ["le dépôt devient", "un paquet exécutable"]),
        ("Publier", "s2", ["le paquet est joint", "à la configuration"]),
        ("Exécuter", "s3", ["les processus tournent", "sur une publication"]),
    ]
    x = 40
    for nom, teinte, lignes in etapes:
        d.boite(x, 80, 240, 110, teinte=teinte, rayon=8)
        poser(d, x + 120, 240, 112, nom, taille=15, gras=True)
        poser_lignes(d, x + 120, 240, 140, lignes, taille=11.5)
        x += 290
    d.fleche(280, 135, 330, 135, teinte="s1")
    d.fleche(570, 135, 620, 135, teinte="s2")
    y = bandeau(d, 210, "Chaque publication porte un identifiant unique, et un registre en ajout seul",
                ["Un horodatage ou un numéro qui monte : 2026-12-09-14:12, ou v100. On ne modifie jamais",
                 "une publication déjà créée. Revenir en arrière, c'est désigner la précédente."],
                teinte="bon")
    bandeau(d, y, "Ce que cette séparation interdit, et c'est tout l'intérêt",
            ["Changer le code d'une application qui tourne. Si le correctif passe par une modification",
             "en place sur le serveur, plus personne ne sait ce qui est déployé."])
    return d


def vcx_ce_que_l_agent_suppose_du_deploiement() -> Dessin:
    d = Dessin(900, 440, "Ce que l'agent décide quand la demande dit « déploie »")
    entete(d, "Ce que l'agent décide quand la demande dit « déploie »",
           "Quatre décisions prises sans vous, et qui se découvrent toutes en production")
    rangs(d, 78, [
        ("Où", "Un hébergeur, un nom de domaine",
         ["celui dont il a vu le plus", "d'exemples, pas le vôtre"], "s1"),
        ("Avec quoi", "Des valeurs de configuration",
         ["inventées, plausibles,", "et parfois en clair"], "s2"),
        ("Comment", "Une commande de mise en ligne",
         ["sans étape de publication", "ni identifiant de version"], "attention"),
        ("Et si", "Rien pour le cas d'échec",
         ["aucun retour arrière :", "la question n'a pas été posée"], "critique"),
    ], hauteur=58, saut=68, cols=(140, 280, 400))
    bandeau(d, 360, "Aucune de ces quatre décisions n'est fausse, et c'est le problème",
            ["Elles sont raisonnables. Elles ne sont simplement pas les vôtres, et vous les découvrez",
             "le jour où il faut défaire quelque chose devant quelqu'un qui attend."], hauteur=66)
    return d


def vcx_construction_reproductible() -> Dessin:
    d = Dessin(900, 380, "La même demande, deux images différentes")
    entete(d, "La même demande, deux images différentes",
           "Documentation Docker : « Image tags are mutable »")
    d.boite(30, 78, 400, 120, teinte="critique", rayon=8)
    poser(d, 230, 400, 104, "L'étiquette, qui bouge sans prévenir", taille=13, gras=True)
    poser_lignes(d, 230, 400, 130, [
        "un nom, comme « la version 3.13 allégée »",
        "Celui qui publie peut faire pointer",
        "ce nom sur une autre image demain.",
    ], taille=11.5)
    d.boite(470, 78, 400, 120, teinte="bon", rayon=8)
    poser(d, 670, 400, 104, "L'empreinte, qui ne bouge jamais", taille=13, gras=True)
    poser_lignes(d, 670, 400, 130, [
        "une suite de caractères calculée sur",
        "le contenu : la même image aujourd'hui",
        "et dans six mois.",
    ], taille=11.5)
    y = bandeau(d, 214, "Reproductible ne veut pas dire figé",
                ["Épingler, puis relever l'épingle volontairement, est un geste daté qui se relit.",
                 "Ne pas épingler, c'est accepter un changement non daté que personne n'a demandé."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Ce qui se verrouille aussi, et qu'on oublie",
            ["Le fichier de verrouillage des dépendances, et le contexte de construction, réduit par",
             "un fichier d'exclusion : la documentation en fait le moyen d'écarter des fichiers."],
            hauteur=68)
    return d


def vcx_demande_fichier_d_exemple() -> Dessin:
    return demande_et_ecran(
        "Le fichier d'exemple : demandé en français, vérifié sur GitHub",
        "Les noms et leur usage restent dans le dépôt ; les vraies valeurs, jamais",
        ["« Fais un fichier d'exemple qui liste",
         "chaque valeur de configuration du projet :",
         "son nom, à quoi elle sert, et aucune",
         "vraie valeur. Le fichier réel ne doit",
         "jamais être enregistré dans le dépôt.",
         "Puis explique-moi chaque ligne",
         "en une phrase, en français. »"],
        ["Sur la page GitHub du dépôt :",
         "le fichier d'exemple est présent,",
         "le fichier réel n'apparaît nulle part.",
         "Dans l'explication de l'agent : la base,",
         "la clé de paiement, l'hôte public, le niveau",
         "des journaux, la version livrée.",
         "Aucune valeur réelle n'y est lisible."],
        pied=("Une vraie clé lue dans l'exemple est une clé déjà partie",
              ["On ne la cache pas : on la remplace chez le fournisseur, puis on vide la ligne.",
               "Le dépôt doit pouvoir devenir public ce soir sans que rien ne change demain."]))


def vcx_depot_publiable_a_l_ecran() -> Dessin:
    d = Dessin(900, 420, "Quatre vérifications qui closent la séance, sans ouvrir un fichier")
    entete(d, "Quatre vérifications qui closent la séance, sans ouvrir un fichier",
           "Vous posez la question à l'agent, et la réponse se constate à l'écran")
    rangs(d, 78, [
        ("Non suivi", ["« Le fichier réel est-il bien", "exclu du dépôt ? »"],
         ["il n'apparaît pas dans la liste", "des fichiers de la page GitHub"], "s1"),
        ("Historique", ["« Une clé a-t-elle déjà été", "enregistrée par le passé ? »"],
         ["une date et un fichier,", "ou bien « aucune »"], "critique"),
        ("Démarrage", ["« Démarre l'application avec", "le seul exemple rempli »"],
         ["la page de l'application", "s'ouvre dans le navigateur"], "s2"),
        ("Deux constructions", ["« Construis deux fois de suite,", "et donne-moi les empreintes »"],
         ["les deux suites de caractères", "sont identiques"], "bon"),
    ], hauteur=58, saut=68, cols=(170, 300, 340))
    bandeau(d, 358, "Un secret trouvé dans l'historique est un secret brûlé",
            ["Le retirer aujourd'hui ne retire rien des enregistrements d'avant : il se remplace."],
            hauteur=48)
    return d


def vcx_quatre_facteurs_de_cette_partie() -> Dessin:
    d = Dessin(900, 440, "Les douze facteurs, et les cinq qui portent cette partie")
    entete(d, "Les douze facteurs, et les cinq qui portent cette partie",
           "Texte de référence : 12factor.net. Les sept autres restent vrais, mais hors sujet ici.")
    retenus = [
        ("3", "Config", "La configuration vit dans l'environnement", "séance 01", "s1"),
        ("5", "Build, release, run", "Construire, publier, exécuter : jamais mêlés", "séance 01", "s2"),
        ("10", "Dev/prod parity", "Le même type et la même version de services", "séance 01", "s3"),
        ("11", "Logs", "Les journaux sont un flux, pas un fichier", "séance 04", "bon"),
        ("12", "Admin processes", "Les migrations sont des tâches ponctuelles", "séance 03", "attention"),
    ]
    y = 80
    for numero, nom, quoi, ou, teinte in retenus:
        d.boite(30, y, 60, 48, teinte=teinte, rayon=8)
        poser(d, 60, 60, y + 31, numero, taille=17, gras=True)
        d.boite(104, y, 230, 48, teinte="trait", rayon=6)
        poser(d, 219, 230, y + 30, nom, taille=12.5, gras=True)
        d.boite(348, y, 400, 48, teinte="attenue", rayon=6, tirets=True)
        poser(d, 548, 400, y + 30, quoi, taille=11.5, couleur="encre2")
        d.boite(762, y, 108, 48, teinte="grille", rayon=6)
        poser(d, 816, 108, y + 30, ou, taille=11, couleur="encre2")
        y += 58
    bandeau(d, 376, "La page d'accueil du texte ne porte ni auteur ni année",
            ["Elle dit seulement d'où vient l'expérience résumée. Le relevé de cette séance est daté, lui."],
            hauteur=56)
    return d


# ---------------------------------------------------------------------------
# Séance 02 — Conteneuriser : image, variables, utilisateur non privilégié
# ---------------------------------------------------------------------------

def vcx_image_contexte_et_couches() -> Dessin:
    d = Dessin(900, 440, "Ce qu'une image contient, et ce que le contexte y envoie")
    entete(d, "Ce qu'une image contient, et ce que le contexte y envoie",
           "Chaque instruction ajoute une couche, et une couche écrite ne se reprend pas")
    couches = [
        ("La base", "L'image de départ, épinglée", "s1"),
        ("Le code", "Copié depuis le contexte", "s2"),
        ("Les paquets", "Les dépendances installées", "s3"),
        ("Le compte", "L'utilisateur d'exécution", "bon"),
        ("Le départ", "Ce qui démarre au lancement", "attention"),
    ]
    y = 82
    for nom, quoi, teinte in couches:
        d.boite(430, y, 150, 44, teinte=teinte, rayon=6)
        poser(d, 505, 150, y + 29, nom, taille=13, gras=True)
        d.boite(596, y, 274, 44, teinte="attenue", rayon=6, tirets=True)
        poser(d, 733, 274, y + 28, quoi, taille=11.5, couleur="encre2")
        y += 52
    d.boite(30, 82, 360, 200, teinte="trait", rayon=8)
    poser(d, 210, 360, 108, "Le contexte de construction", taille=13, gras=True)
    poser_lignes(d, 210, 360, 136, [
        "Tout ce que le dossier contient part",
        "au constructeur : le dossier de dépôt,",
        "les journaux locaux, la configuration",
        "réelle, les clés oubliées dans un coin.",
        "",
        "Un fichier d'exclusion les écarte du",
        "contexte, dit la documentation.",
    ], taille=11.5)
    bandeau(d, 348, "Le défaut qu'on ne voit jamais à l'écran",
            ["Un secret copié dans une couche y reste, même si une instruction suivante le supprime.",
             "L'image est faite de couches empilées, et chacune se relit séparément."], hauteur=70)
    return d


def vcx_deux_etapes_de_construction() -> Dessin:
    d = Dessin(900, 420, "Deux étapes de construction, un seul outillage livré")
    entete(d, "Deux étapes de construction, un seul outillage livré",
           "Documentation Docker : aucun des outils de compilation ne reste dans l'image finale")
    d.boite(30, 80, 380, 150, teinte="s2", rayon=8)
    poser(d, 220, 380, 106, "Étape de construction", taille=13.5, gras=True)
    poser_lignes(d, 220, 380, 134, [
        "le compilateur, les en-têtes,",
        "les paquets de développement,",
        "les outils de test et leurs caches",
    ], taille=11.5)
    poser(d, 220, 380, 204, "elle porte un nom : « construction »", taille=11, couleur="encre")
    d.boite(490, 80, 380, 150, teinte="bon", rayon=8)
    poser(d, 680, 380, 106, "Étape d'exécution", taille=13.5, gras=True)
    poser_lignes(d, 680, 380, 134, [
        "l'exécutable, ou le code et ses",
        "dépendances d'exécution,",
        "et rien d'autre",
    ], taille=11.5)
    poser(d, 680, 380, 204, "elle ne reprend que le résultat de « construction »", taille=11, couleur="encre")
    d.fleche(410, 155, 490, 155, teinte="s2")
    y = bandeau(d, 246, "Le gain n'est pas d'abord la taille, c'est la surface",
                ["Un compilateur présent dans l'image de production est un outil de plus à la disposition",
                 "de qui entre dans le conteneur. La documentation ne chiffre aucun gain de taille."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Ce que l'agent produit sans qu'on le demande",
            ["Une seule étape, l'image de développement complète, et la remarque « ça marche ».",
             "C'est vrai, et cela livre le compilateur à la pharmacie."], hauteur=68)
    return d


def vcx_arg_ou_env() -> Dessin:
    d = Dessin(900, 490, "Argument de construction, variable d'environnement, secret : trois choses")
    entete(d, "Argument de construction, variable d'environnement, secret : trois choses",
           "Documentation Docker, page de référence du fichier de construction")
    rangs(d, 80, [
        ("Argument", ["N'est pas embarqué dans l'image,", "ni disponible dans le conteneur"],
         ["mais visible dans", "l'historique de l'image"], "s1"),
        ("Variable", ["Les valeurs sont toujours", "conservées dans l'image construite"],
         ["même retirée plus tard,", "la valeur reste dans la couche"], "s2"),
        ("Secret", ["Un montage dédié donne accès", "à la valeur pendant l'étape"],
         ["sans l'écrire dans l'image ;", "lisible à un endroit réservé"], "bon"),
    ], hauteur=66, saut=78, cols=(130, 330, 360))
    y = bandeau(d, 320, "La phrase exacte de la documentation, qui règle la question",
                ["Elle déconseille de passer un secret en argument de construction, parce qu'il est",
                 "visible dans l'historique de l'image, et renvoie au montage de secret."],
                teinte="attention", tirets=True)
    bandeau(d, y, "L'erreur de la première conteneurisation, toujours la même",
            ["La clé du service de paiement, posée en variable d'environnement « pour que ça marche ».",
             "Elle part avec l'image, dans le registre, chez tout le monde qui la télécharge."],
            hauteur=68)
    return d


def vcx_utilisateur_non_privilegie() -> Dessin:
    d = Dessin(900, 400, "Pourquoi le conteneur ne tourne pas en administrateur")
    entete(d, "Pourquoi le conteneur ne tourne pas en administrateur",
           "Bonnes pratiques Docker : un service qui peut tourner sans privilèges change de compte")
    d.boite(30, 78, 400, 136, teinte="critique", rayon=8)
    poser(d, 230, 400, 104, "Sans instruction d'utilisateur", taille=13.5, gras=True)
    poser_lignes(d, 230, 400, 132, [
        "le processus de l'application est",
        "administrateur dans le conteneur ;",
        "une faille d'écriture de fichier",
        "devient une faille sur tout l'arbre",
    ], taille=11.5)
    d.boite(470, 78, 400, 136, teinte="bon", rayon=8)
    poser(d, 670, 400, 104, "Avec un identifiant explicite", taille=13.5, gras=True)
    poser_lignes(d, 670, 400, 132, [
        "l'application ne peut écrire que",
        "là où on l'y a autorisée ;",
        "le compte se lit dans le fichier",
        "de construction, pas dans un ticket",
    ], taille=11.5)
    y = bandeau(d, 230, "Ce que l'instruction fait exactement",
                ["Elle fixe l'utilisateur et le groupe pour la suite de l'étape en cours : les commandes",
                 "de construction qui suivent, puis le démarrage du conteneur. Pas avant, pas ailleurs."],
                teinte="s1")
    bandeau(d, y, "Le piège documenté : l'utilisateur sans groupe primaire",
            ["La page avertit que, sans groupe primaire, l'image tourne avec le groupe administrateur.",
             "On crée donc le groupe puis l'utilisateur, avec deux identifiants numériques en clair."],
            hauteur=68)
    return d


def vcx_healthcheck_trois_etats() -> Dessin:
    d = Dessin(900, 440, "Trois états de santé, et les cinq réglages qui les produisent")
    entete(d, "Trois états de santé, et les cinq réglages qui les produisent",
           "Documentation Docker, vérification de santé, valeurs par défaut relevées")
    etats = [
        ("En démarrage", "Le conteneur démarre", "bon"),
        ("Sain", "Une vérification a réussi", "s1"),
        ("Non sain", "Assez d'échecs de suite", "critique"),
    ]
    x = 40
    for nom, quoi, teinte in etats:
        d.boite(x, 78, 250, 76, teinte=teinte, rayon=8)
        poser(d, x + 125, 250, 108, nom, taille=15, gras=True)
        poser(d, x + 125, 250, 134, quoi, taille=11.5, couleur="encre2")
        x += 275
    d.fleche(290, 116, 315, 116, teinte="bon")
    d.fleche(565, 116, 590, 116, teinte="critique")
    reglages = [
        ("Intervalle", "30 s", "entre deux vérifications"),
        ("Délai d'attente", "30 s", "au delà, la vérification a échoué"),
        ("Période de démarrage", "0 s", "les échecs n'y comptent pas"),
        ("Intervalle au démarrage", "5 s", "pendant la période de démarrage"),
        ("Tentatives", "3", "échecs de suite avant « non sain »"),
    ]
    y = 172
    for nom, defaut, quoi in reglages:
        d.boite(30, y, 190, 36, teinte="trait", rayon=6)
        poser(d, 125, 190, y + 24, nom, taille=11.5, gras=True)
        d.boite(234, y, 90, 36, teinte="s2", rayon=6)
        poser(d, 279, 90, y + 24, defaut, taille=12, gras=True)
        d.boite(338, y, 532, 36, teinte="attenue", rayon=6, tirets=True)
        poser(d, 604, 532, y + 23, quoi, taille=11.5, couleur="encre2")
        y += 42
    bandeau(d, 386, "Une seule vérification compte par fichier de construction : la dernière écrite", [],
            teinte="attenue", hauteur=42, tirets=True)
    return d


def vcx_dockerfile_que_l_agent_ecrit() -> Dessin:
    d = Dessin(900, 400, "L'image que l'agent construit seul, et ses quatre défauts")
    entete(d, "L'image que l'agent construit seul, et ses quatre défauts",
           "Elle démarre, elle répond, elle passe la démonstration. Ce n'est pas la question.")
    defauts = [
        ("Base non épinglée", "« la dernière version »", "l'image change sans date", "s1"),
        ("Une seule étape", "le compilateur reste", "dans l'image livrée", "s2"),
        ("Administrateur", "aucun compte d'exécution", "le service a tous les droits", "attention"),
        ("Secret dans l'image", "la clé en variable", "visible par qui tire l'image", "critique"),
    ]
    y = 78
    for nom, quoi, consequence, teinte in defauts:
        d.boite(30, y, 210, 54, teinte=teinte, rayon=8)
        poser(d, 135, 210, y + 34, nom, taille=12.5, gras=True)
        d.boite(254, y, 260, 54, teinte="trait", rayon=6)
        poser(d, 384, 260, y + 33, quoi, taille=11.5, couleur="encre")
        d.boite(528, y, 342, 54, teinte="attenue", rayon=6, tirets=True)
        poser(d, 699, 342, y + 33, consequence, taille=11.5, couleur="encre2")
        y += 64
    y = bandeau(d, 338, "Le contrôle tient en quatre questions, dans cet ordre",
                ["Quelle empreinte ? Quelle étape livre quoi ? Quel utilisateur exécute ? Quel secret traverse ?"],
                hauteur=50)
    return d


def vcx_demande_d_image_a_deux_etapes() -> Dessin:
    return demande_et_ecran(
        "L'image à deux étapes, demandée en français",
        "Vous ne lisez pas le fichier de construction : vous exigez quatre choses dans la réponse",
        ["« Conteneurise l'application en deux",
         "étapes : la première construit, la",
         "seconde ne garde que le résultat, sans",
         "compilateur ni outil de développement.",
         "Épingle l'image de base par son empreinte.",
         "Fais tourner le service sous un compte",
         "non administrateur, avec un groupe et",
         "des identifiants numériques en clair.",
         "Ajoute une vérification de santé qui ne",
         "regarde que l'application. Aucune clé",
         "dans l'image. »"],
        ["1. Deux étapes, la première nommée",
         "2. La base désignée par son empreinte",
         "3. Le compte et son groupe, en chiffres",
         "4. Une vérification de santé qui ne",
         "    regarde que l'application",
         "",
         "Un point absent : vous redemandez.",
         "Puis vous vérifiez sur l'image construite,",
         "et non sur ce que l'agent en dit."],
        titre_ecran="Ce que vous exigez dans sa réponse")


def vcx_verifier_l_image_sans_l_ouvrir() -> Dessin:
    d = Dessin(900, 440, "Quatre vérifications sur l'image construite, pas sur le fichier")
    entete(d, "Quatre vérifications sur l'image construite, pas sur le fichier",
           "La réponse brute de la machine, recopiée par l'agent : un nombre ou un mot")
    rangs(d, 78, [
        ("Qui exécute ?", ["« Sous quel identifiant tourne", "le processus de l'image ? »"],
         ["un autre nombre que zéro :", "zéro veut dire administrateur"], "s1"),
        ("Quel outillage ?", ["« Cherche un compilateur", "dans l'image livrée »"],
         ["« absent »"], "s2"),
        ("Quel secret ?", ["« Cherche clé, jeton, mot de passe", "dans l'historique de l'image »"],
         ["rien, sauf la fausse clé", "posée exprès pour l'épreuve"], "critique"),
        ("Quelle santé ?", ["« Quel état de santé, trente", "secondes après le démarrage ? »"],
         ["« starting », puis « healthy » :", "en démarrage, puis sain"], "bon"),
    ], hauteur=58, saut=68, cols=(160, 310, 340))
    bandeau(d, 358, "Pourquoi l'image, et pas le fichier",
            ["Le fichier dit ce qu'on a voulu, l'image dit ce qui est. Un compte posé dans la mauvaise",
             "étape ne produit aucune erreur : seule la réponse de l'image construite le montre."],
            teinte="attenue", tirets=True, hauteur=68)
    return d


# ---------------------------------------------------------------------------
# Séance 03 — Migrations, sauvegardes et stratégie de retour arrière
# ---------------------------------------------------------------------------

def vcx_migration_n_est_pas_symetrique() -> Dessin:
    d = Dessin(900, 400, "Une migration va dans un sens, et le retour n'est pas son miroir")
    entete(d, "Une migration va dans un sens, et le retour n'est pas son miroir",
           "Le code se remplace par la version d'avant. La donnée écrite, non.")
    d.boite(30, 80, 400, 140, teinte="s1", rayon=8)
    poser(d, 230, 400, 106, "Ce qui se défait vraiment", taille=13.5, gras=True)
    poser_lignes(d, 230, 400, 134, [
        "ajouter une colonne autorisant le vide",
        "ajouter un index",
        "ajouter une table",
        "élargir le type d'une colonne",
    ], taille=11.5)
    d.boite(470, 80, 400, 140, teinte="critique", rayon=8)
    poser(d, 670, 400, 106, "Ce qui ne se défait pas", taille=13.5, gras=True)
    poser_lignes(d, 670, 400, 134, [
        "supprimer une colonne : la donnée est partie",
        "fusionner deux colonnes en une",
        "transformer un format de date en place",
        "normaliser une adresse en la réécrivant",
    ], taille=11.5)
    y = bandeau(d, 236, "La règle qui en découle, et qui ne coûte rien à tenir",
                ["Une migration de mise en service ne retire ni ne réécrit. Elle ajoute, et laisse",
                 "l'ancienne version de l'application continuer à fonctionner telle quelle."],
                teinte="bon")
    bandeau(d, y, "Le retrait se fait plus tard, dans une livraison à part",
            ["Quand plus aucune version déployée ne lit la colonne. C'est une seconde migration,",
             "datée, et c'est le prix d'un retour arrière qui reste possible entre les deux."],
            hauteur=68)
    return d


def vcx_trois_approches_de_sauvegarde() -> Dessin:
    d = Dessin(900, 460, "Trois approches de sauvegarde, et ce que chacune permet")
    entete(d, "Trois approches de sauvegarde, et ce que chacune permet",
           "Documentation PostgreSQL 19, chapitre 25 : trois approches fondamentalement différentes")
    rangs(d, 78, [
        ("Copie SQL", ["Un outil écrit les instructions", "qui recréent la base"],
         ["se recharge en général dans", "une version plus récente"], "s1"),
        ("Système de fichiers", ["On copie les fichiers de la base", "serveur arrêté"],
         ["très dépendant de la version", "exacte du serveur"], "s2"),
        ("Archivage continu", ["On garde les journaux d'écriture", "au fil de l'eau"],
         ["permet de revenir à un instant", "choisi, pas à une nuit près"], "s3"),
    ], hauteur=66, saut=78, cols=(170, 300, 350))
    y = bandeau(d, 318, "Ce que la documentation dit de la copie SQL, et qui rassure",
                ["Elle est cohérente en interne : un instantané pris au moment où la copie a commencé.",
                 "Elle ne bloque pas les autres opérations, sauf celles à verrou exclusif."],
                teinte="bon")
    bandeau(d, y, "Pour une application de quartier, la première suffit souvent", [
        "À condition de connaître ce qu'elle coûte : tout ce qui a été écrit depuis la dernière copie."],
        hauteur=44)
    return d


def vcx_restauration_tout_ou_rien() -> Dessin:
    d = Dessin(900, 400, "Restaurer à moitié est le pire des trois résultats")
    entete(d, "Restaurer à moitié est le pire des trois résultats",
           "Documentation PostgreSQL : par défaut, le client poursuit après une erreur")
    d.boite(30, 78, 400, 130, teinte="critique", rayon=8)
    poser(d, 230, 400, 104, "Le comportement par défaut", taille=13, gras=True)
    poser_lignes(d, 230, 400, 132, [
        "La copie se recharge ligne après ligne.",
        "Une erreur à la ligne 400 n'arrête rien.",
        "La base finit à moitié restaurée,",
        "et l'outil rend la main sans bruit.",
    ], taille=11.5)
    d.boite(470, 78, 400, 130, teinte="bon", rayon=8)
    poser(d, 670, 400, 104, "Les deux réglages qui changent tout", taille=13, gras=True)
    poser_lignes(d, 670, 400, 132, [
        "S'arrêter à la première erreur :",
        "l'outil sort en échec, et le dit",
        "Tout restaurer en une seule fois :",
        "entière ou nulle, jamais entre les deux",
    ], taille=11.5)
    y = bandeau(d, 224, "Ce que la documentation prévient sur la seconde",
                ["Avec une transaction unique, une erreur minime annule une restauration qui tournait",
                 "depuis des heures. Le texte le dit, et le préfère tout de même à un nettoyage à la main."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Après restauration, un geste que personne ne fait",
            ["La documentation conseille de relancer les statistiques du planificateur.",
             "Sans cela, la base est juste et lente, et la lenteur sera mise sur le dos de l'application."],
            hauteur=68)
    return d


def vcx_code_et_donnees_separes() -> Dessin:
    d = Dessin(900, 390, "Revenir en arrière ne ramène que le code")
    entete(d, "Revenir en arrière ne ramène que le code",
           "Documentation Kubernetes, page Deployments : seule la partie gabarit de pod revient")
    d.boite(30, 80, 400, 120, teinte="s1", rayon=8)
    poser(d, 230, 400, 106, "Ce que le retour arrière défait", taille=13, gras=True)
    poser_lignes(d, 230, 400, 134, [
        "l'image utilisée",
        "les variables du gabarit",
        "les ressources demandées",
    ], taille=11.5)
    d.boite(470, 80, 400, 120, teinte="critique", rayon=8)
    poser(d, 670, 400, 106, "Ce qu'elle laisse en l'état", taille=13, gras=True)
    poser_lignes(d, 670, 400, 134, [
        "le schéma de la base, déjà migré",
        "les lignes écrites entre temps",
        "les messages déjà envoyés aux clients",
    ], taille=11.5)
    d.fleche(230, 208, 230, 228, teinte="s1")
    d.fleche(670, 208, 670, 228, teinte="critique")
    y = bandeau(d, 236, "La conséquence, et c'est elle qui organise la séance",
                ["Un plan de retour arrière qui ne parle que de la version de l'application est incomplet.",
                 "Il doit dire, migration par migration, si l'ancienne version sait encore lire la base."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Le réglage qui supprime le retour arrière sans le dire",
            ["L'historique de révisions vaut dix par défaut. À zéro, un déploiement ne peut plus être défait."],
            hauteur=44)
    return d


def vcx_epreuve_de_restauration() -> Dessin:
    d = Dessin(900, 460, "Une sauvegarde jamais restaurée n'est pas une sauvegarde")
    entete(d, "Une sauvegarde jamais restaurée n'est pas une sauvegarde",
           "L'épreuve tient en quatre gestes et se chronomètre")
    etapes = [
        ("1", "Prendre la copie de la veille, pas une copie fraîche", "s1"),
        ("2", "La restaurer dans une base vide, sur une autre machine", "s2"),
        ("3", "Lancer l'application contre cette base restaurée", "s3"),
        ("4", "Compter ce qui manque, et noter le temps écoulé", "bon"),
    ]
    y = 80
    for numero, quoi, teinte in etapes:
        d.boite(30, y, 56, 48, teinte=teinte, rayon=8)
        poser(d, 58, 56, y + 31, numero, taille=17, gras=True)
        d.boite(100, y, 770, 48, teinte="trait", rayon=6)
        poser(d, 485, 770, y + 30, quoi, taille=12.5, couleur="encre")
        y += 58
    y = bandeau(d, 316, "Les deux nombres que cette épreuve produit, et qu'aucun document ne donne",
                ["Combien de temps la restauration prend. Combien de travail est perdu entre deux copies.",
                 "Ces deux nombres se disent au client avant l'incident, pas pendant."],
                teinte="bon")
    bandeau(d, y, "Le piège : la copie que personne n'a jamais ouverte", [
        "Un fichier de zéro octet produit chaque nuit depuis six mois a l'air d'une sauvegarde."],
        hauteur=42)
    return d


def vcx_plan_de_retour_arriere() -> Dessin:
    d = Dessin(900, 400, "Le plan de retour arrière, écrit avant d'en avoir besoin")
    entete(d, "Le plan de retour arrière, écrit avant d'en avoir besoin",
           "Cinq lignes, décidées à froid, parce qu'à chaud personne ne décide bien")
    plan = [
        ("Le signal", "Qu'est-ce qui déclenche le retour", "pas « ça a l'air cassé »", "s1"),
        ("Qui", "Qui a le droit de le déclencher", "nommé, et joignable", "s2"),
        ("La procédure", "Quelle procédure exacte, essayée", "elle a déjà été exécutée une fois", "s3"),
        ("La donnée", "Ce que l'ancienne version sait lire", "migration par migration", "attention"),
        ("La limite", "Au bout de quoi on ne revient plus", "et ce qu'on fait alors", "critique"),
    ]
    y = 78
    for nom, question, precision, teinte in plan:
        d.boite(30, y, 150, 46, teinte=teinte, rayon=8)
        poser(d, 105, 150, y + 29, nom, taille=12.5, gras=True)
        d.boite(194, y, 330, 46, teinte="trait", rayon=6)
        poser(d, 359, 330, y + 29, question, taille=11.5, couleur="encre")
        d.boite(538, y, 332, 46, teinte="attenue", rayon=6, tirets=True)
        poser(d, 704, 332, y + 29, precision, taille=11.5, couleur="encre2")
        y += 56
    bandeau(d, 364, "Un plan non essayé est une intention : il s'exécute une fois, en recette, au chronomètre",
            [], hauteur=30)
    return d


def vcx_migration_en_cinq_temps_demandee() -> Dessin:
    return demande_et_ecran(
        "Le renommage en cinq temps, demandé en français",
        "L'agent écrit chaque étape ; c'est vous qui exigez le découpage",
        ["« Renomme la colonne du montant, mais",
         "l'ancienne version de l'application doit",
         "continuer de fonctionner à chaque étape.",
         "Découpe le travail en cinq temps, sur",
         "deux livraisons au moins. Pour chaque",
         "temps, dis-moi en une phrase ce qui",
         "change dans la base, et si l'ancienne",
         "version sait encore la lire. »"],
        ["Cinq lignes dans sa réponse : ajouter,",
         "écrire dans les deux, remplir, basculer",
         "la lecture, retirer des jours plus tard.",
         "« L'ancienne version lit encore : oui »",
         "sur chacune des quatre premières.",
         "En recette, après le deuxième temps :",
         "vous revenez à la version d'avant,",
         "et une vente s'enregistre à l'écran."],
        pied=("Une seule migration qui fait tout : vous redemandez",
              ["C'est ce que l'agent produit quand la demande ne dit rien de l'ancienne version.",
               "Elle est correcte, et elle rend le retour arrière impossible."]))


def vcx_demande_de_restauration() -> Dessin:
    return demande_et_ecran(
        "L'épreuve de restauration, demandée en français et vérifiée à l'écran",
        "Une base vide, une autre machine, tout ou rien, et le chronomètre en main",
        ["« Restaure la copie d'hier soir dans",
         "une base vide, sur la machine de",
         "recette, jamais sur la production.",
         "Arrête-toi à la première erreur, et",
         "restaure tout ou rien. Relance ensuite",
         "le calcul des statistiques. Dis-moi",
         "quand c'est fini, sans rien résumer. »"],
        ["L'application ouverte sur la base",
         "restaurée : la dernière vente d'hier",
         "soir est là, celles du jour n'y sont pas.",
         "La durée, notée à votre chronomètre,",
         "de la demande jusqu'à l'écran utilisable.",
         "Ce qui manque : tout ce qui a été saisi",
         "depuis la copie. Ce sont vos deux nombres."],
        pied=("Jamais par dessus une base qui sert",
              ["Une restauration par dessus la production écrase le travail du jour.",
               "Elle se fait dans une base vide, ailleurs, et l'on regarde avant de décider."]))


# ---------------------------------------------------------------------------
# Séance 04 — Journaux, métriques, sondes de vie et alertes de base
# ---------------------------------------------------------------------------

def vcx_journaux_flux_d_evenements() -> Dessin:
    d = Dessin(900, 390, "Un journal est un flux, pas un fichier")
    entete(d, "Un journal est un flux, pas un fichier",
           "Les douze facteurs, facteur 11 : l'application n'achemine ni ne stocke sa sortie")
    d.boite(30, 80, 250, 110, teinte="s1", rayon=8)
    poser(d, 155, 250, 108, "L'application", taille=13.5, gras=True)
    poser_lignes(d, 155, 250, 134, [
        "écrit ses événements",
        "sur la sortie standard,",
        "sans tampon",
    ], taille=11.5)
    d.boite(325, 80, 250, 110, teinte="s2", rayon=8)
    poser(d, 450, 250, 108, "L'environnement", taille=13.5, gras=True)
    poser_lignes(d, 450, 250, 134, [
        "capte le flux, l'agrège",
        "et l'envoie où il faut",
    ], taille=11.5)
    d.boite(620, 80, 250, 110, teinte="s3", rayon=8)
    poser(d, 745, 250, 108, "La destination", taille=13.5, gras=True)
    poser_lignes(d, 745, 250, 134, [
        "ni visible ni réglable",
        "depuis l'application",
    ], taille=11.5)
    d.fleche(280, 135, 325, 135, teinte="s1")
    d.fleche(575, 135, 620, 135, teinte="s2")
    y = bandeau(d, 210, "Ce que cela interdit, et qui simplifie beaucoup de code",
                ["Gérer soi-même des fichiers de journal, leur rotation, leur purge. Écrire dans un fichier",
                 "n'est qu'un format de sortie parmi d'autres, dit le texte de référence."],
                teinte="bon")
    bandeau(d, y, "Ce qui ne doit jamais entrer dans une ligne de journal",
            ["Un mot de passe, un jeton, un numéro complet de carte, le contenu d'un message privé.",
             "Un journal part ailleurs, se garde longtemps, et se lit par des gens non prévus."],
            hauteur=68)
    return d


def vcx_quatre_signaux_d_or() -> Dessin:
    d = Dessin(900, 400, "Quatre signaux, et ce que chacun répond")
    entete(d, "Quatre signaux, et ce que chacun répond",
           "« Site Reliability Engineering », chapitre 6, écrit par Rob Ewaschuk")
    colonnes(d, 78, [
        ("Latence", "Le temps de service", ["d'une requête,", "réussie ou non,", "et pas la moyenne"], "s1"),
        ("Trafic", "La demande posée", ["mesurée dans une", "unité propre au", "service"], "s2"),
        ("Erreurs", "Le taux d'échec", ["explicite, implicite,", "ou contraire à une", "règle annoncée"], "s3"),
        ("Saturation", "Le remplissage", ["la ressource la plus", "contrainte, celle qui", "cède la première"], "attention"),
    ], hauteur=150, largeur=200, ecart=15)
    y = bandeau(d, 240, "Ce que le chapitre dit de la saturation, et le seuil qu'il ne donne pas",
                ["Beaucoup de systèmes se dégradent avant cent pour cent d'utilisation : il faut donc une cible.",
                 "Le texte n'en chiffre aucune, et cette figure n'en invente pas."],
                teinte="attenue", tirets=True)
    bandeau(d, y, "Quatre mesures suffisent pour une première mise en service",
            ["Elles tiennent sur un écran, se relèvent sans outil payant, et disent déjà si le service sert.",
             "Trente tableaux de bord disent moins, parce que personne ne les regarde."], hauteur=68)
    return d


def vcx_latence_des_erreurs() -> Dessin:
    d = Dessin(900, 380, "Une erreur lente est pire qu'une erreur rapide")
    entete(d, "Une erreur lente est pire qu'une erreur rapide",
           "« Site Reliability Engineering », chapitre 6 : suivre la latence des erreurs, pas les écarter")
    d.boite(30, 80, 400, 134, teinte="attention", rayon=8)
    poser(d, 230, 400, 106, "Ce que montre une moyenne mêlée", taille=13, gras=True)
    poser_lignes(d, 230, 400, 134, [
        "Mille requêtes, 120 ms de moyenne.",
        "Le tableau de bord est vert.",
        "Les cent erreurs ont répondu en 8 ms,",
        "et elles tirent la moyenne vers le bas.",
    ], taille=11.5)
    d.boite(470, 80, 400, 134, teinte="s1", rayon=8)
    poser(d, 670, 400, 106, "Ce que montrent deux courbes", taille=13, gras=True)
    poser_lignes(d, 670, 400, 134, [
        "Les réussies : 132 ms.",
        "Les échouées : 8 ms, donc un refus net.",
        "Ou bien 30 s, donc un appel qui expire :",
        "ce n'est pas du tout la même panne.",
    ], taille=11.5)
    y = bandeau(d, 230, "La phrase du chapitre, et pourquoi elle vaut une mesure séparée",
                ["Un refus immédiat est un refus. Un refus au bout de trente secondes a d'abord tenu",
                 "une connexion, un fil d'exécution et la patience de quelqu'un."],
                teinte="bon")
    bandeau(d, y, "Deux chiffres à la place d'un, et le même tableau de bord", [
        "Séparer les deux latences ne coûte qu'une étiquette de plus sur la mesure."], hauteur=42)
    return d


def vcx_trois_sondes() -> Dessin:
    d = Dessin(900, 490, "Trois sondes, trois décisions différentes")
    entete(d, "Trois sondes, trois décisions différentes",
           "Documentation Kubernetes, page « Liveness, Readiness, and Startup Probes »")
    rangs(d, 78, [
        ("Démarrage", ["Vérifie que l'application a fini", "de démarrer"],
         ["tant qu'elle n'a pas réussi,", "les deux autres n'ont pas lieu"], "s1"),
        ("Vie", ["Décide quand redémarrer", "le conteneur"],
         ["en échec répété, la machine", "redémarre le conteneur"], "critique"),
        ("Disponibilité", ["Décide quand le conteneur peut", "recevoir du trafic"],
         ["en échec, il ne reçoit plus de", "clients ; il tourne toujours"], "bon"),
    ], hauteur=66, saut=78, cols=(160, 300, 360))
    y = bandeau(d, 318, "Le motif que la documentation recommande, et qui règle la confusion",
                ["La sonde de vie passe quand l'application elle-même est saine. La sonde de disponibilité",
                 "vérifie en plus que chaque service d'arrière plan requis répond."],
                teinte="s2")
    bandeau(d, y, "Quatre façons d'interroger, et une seule par sonde",
            ["Une adresse web qui répond par un code de 200 à 399 ; une vérification lancée dans le conteneur",
             "qui réussit ; un port qui accepte la connexion ; un service distant qui se dit en marche."],
            hauteur=68)
    return d


def vcx_sonde_mal_reglee() -> Dessin:
    d = Dessin(900, 440, "La sonde de vie qui interroge la base, et la panne qu'elle fabrique")
    entete(d, "La sonde de vie qui interroge la base, et la panne qu'elle fabrique",
           "Avertissement textuel de la documentation : des défaillances en cascade")
    etapes = [
        ("1", "La base ralentit sous la charge du soir", "s1"),
        ("2", "La sonde de vie l'interroge, et dépasse son délai", "s2"),
        ("3", "La machine redémarre les conteneurs, un par un", "attention"),
        ("4", "Les conteneurs restants reçoivent la charge des redémarrés", "serieux"),
        ("5", "Ils ralentissent, et leur sonde échoue à son tour", "critique"),
    ]
    y = 78
    for numero, quoi, teinte in etapes:
        d.boite(30, y, 56, 44, teinte=teinte, rayon=8)
        poser(d, 58, 56, y + 29, numero, taille=16, gras=True)
        d.boite(100, y, 770, 44, teinte="trait", rayon=6)
        poser(d, 485, 770, y + 28, quoi, taille=12.5, couleur="encre")
        y += 54
    y = bandeau(d, 350, "Le réglage qui évite cette cascade, et il tient en une phrase",
                ["La sonde de vie ne vérifie que l'application elle-même, sans toucher à la base.",
                 "La dépendance d'arrière plan se vérifie dans la sonde de disponibilité, qui ne tue rien."],
                teinte="bon")
    return d


def vcx_symptome_ou_cause() -> Dessin:
    d = Dessin(900, 400, "Ce qui réveille quelqu'un est un symptôme, jamais une cause")
    entete(d, "Ce qui réveille quelqu'un est un symptôme, jamais une cause",
           "« Site Reliability Engineering », chapitre 6 : qu'est-ce qui est cassé, et pourquoi")
    d.boite(30, 78, 400, 140, teinte="critique", rayon=8)
    poser(d, 230, 400, 104, "Symptôme : ce qui se dit au client", taille=13, gras=True)
    poser_lignes(d, 230, 400, 132, [
        "« la caisse n'enregistre plus »",
        "« la page de vente renvoie une erreur »",
        "« l'export du comptable ne part pas »",
        "Ces trois lignes méritent une alerte.",
    ], taille=11.5)
    d.boite(470, 78, 400, 140, teinte="attenue", rayon=8, tirets=True)
    poser(d, 670, 400, 104, "Cause : ce qui aide à comprendre", taille=13, gras=True)
    poser_lignes(d, 670, 400, 132, [
        "« le disque est à court de place »",
        "« la mémoire du conteneur monte »",
        "« la base refuse les connexions »",
        "Ces trois lignes servent au diagnostic.",
    ], taille=11.5)
    y = bandeau(d, 234, "Deux façons de regarder, et le chapitre les veut toutes les deux",
                ["De l'extérieur, comme un client : le symptôme, et il est présent, pas prévu.",
                 "De l'intérieur, par les mesures exposées : les pannes masquées par les reprises."],
                teinte="s1")
    bandeau(d, y, "La règle d'alerte d'une première mise en service",
            ["On n'alerte que sur ce qu'un client ressent. Tout le reste est un tableau à consulter,",
             "pas un message au milieu de la nuit. Une alerte qu'on ignore deux fois est morte."],
            hauteur=68)
    return d


def vcx_ligne_de_journal_lisible() -> Dessin:
    return demande_et_ecran(
        "Une ligne de journal qui se lit un samedi matin",
        "Vous demandez le format en français, puis vous provoquez l'événement et lisez la ligne",
        ["« À chaque événement, écris une ligne",
         "qui porte l'heure, le niveau, un numéro",
         "de requête, et ce qui s'est passé en",
         "mots du métier. Jamais de mot de passe,",
         "de jeton ni de contenu de message,",
         "même en recette. Puis refuse exprès une",
         "vente, et montre-moi la ligne produite. »"],
        ["Une ligne utile, qui se lit sans le code :",
         "18 h 42, avertissement, son numéro de requête,",
         "vente 4312 refusée : stock insuffisant",
         "pour l'article 88, en 34 millisecondes.",
         "",
         "Une ligne inutile : « Erreur ».",
         "Et nulle part : un mot de passe, un jeton."],
        titre_ecran="Ce que vous lisez dans le journal",
        pied=("Où lire le journal",
              ["Là où votre hébergeur affiche les journaux de l'application, ou dans la réponse de",
               "l'agent, recopiée telle quelle. Un mot de passe trouvé là est déjà parti ailleurs."]))


def vcx_epreuve_des_deux_sondes() -> Dessin:
    return demande_et_ecran(
        "Deux sondes distinctes, et l'épreuve de la base coupée",
        "La sonde de vie ne touche à rien d'extérieur ; celle de disponibilité vérifie les dépendances",
        ["« Fais deux points de contrôle séparés.",
         "Celui de la sonde de vie ne vérifie que",
         "l'application, sans toucher à la base",
         "ni au service de paiement. Celui de la",
         "sonde de disponibilité vérifie en plus",
         "la base et le paiement, et annonce la",
         "version. Donne-moi leurs deux adresses,",
         "et fais-leur répondre en français. »"],
        ["En recette, la base coupée exprès :",
         "la première adresse affiche « vivant »,",
         "la seconde affiche « indisponible : base »,",
         "et le processus n'a pas redémarré.",
         "",
         "La base rétablie : les deux reviennent",
         "au vert d'elles-mêmes, sans rien relancer."],
        pied=("Si le processus redémarre, vous venez de voir la cascade",
              ["La sonde de vie interroge encore la base. Vous redemandez à l'agent de l'en retirer,",
               "puis vous refaites l'épreuve jusqu'à ce que la vie reste au vert."]))


# ---------------------------------------------------------------------------
# Séance 05 — Tests de fumée, et la règle qui interdit à l'agent de livrer
# ---------------------------------------------------------------------------

def vcx_test_de_fumee() -> Dessin:
    d = Dessin(900, 430, "Le test de fumée après livraison, en moins de deux minutes")
    entete(d, "Le test de fumée après livraison, en moins de deux minutes",
           "Cinq vérifications de l'extérieur, comme un client, sur l'adresse publique")
    verifs = [
        ("Répond", "La page d'accueil rend un code 200", "s1"),
        ("Identifie", "Une connexion réussit, et une mauvaise échoue", "s2"),
        ("Écrit", "Une vente d'essai s'enregistre, puis se relit", "s3"),
        ("Dépend", "La sonde de disponibilité voit la base", "bon"),
        ("Version", "L'application annonce la version attendue", "attention"),
    ]
    y = 78
    for nom, quoi, teinte in verifs:
        d.boite(30, y, 150, 44, teinte=teinte, rayon=8)
        poser(d, 105, 150, y + 29, nom, taille=12.5, gras=True)
        d.boite(194, y, 676, 44, teinte="trait", rayon=6)
        poser(d, 532, 676, y + 28, quoi, taille=12.5, couleur="encre")
        y += 54
    y = bandeau(d, 350, "La dernière est celle qu'on oublie, et c'est la seule qui prouve la livraison",
                ["Les quatre premières passent aussi sur l'ancienne version, toujours en place."],
                teinte="attention", tirets=True)
    return d


def vcx_ce_que_le_vert_ne_dit_pas() -> Dessin:
    d = Dessin(900, 400, "Une chaîne verte ne dit rien de la production")
    entete(d, "Une chaîne verte ne dit rien de la production",
           "Quatre écarts que la partie VIII n'a pas pu fermer, et que la livraison révèle")
    ecarts = [
        ("La donnée", "des jeux d'essai propres", "de vraies lignes, vieilles de trois ans", "s1"),
        ("La charge", "un appel à la fois", "quarante caisses à l'heure de pointe", "s2"),
        ("Le réseau", "tout sur la même machine", "une base ailleurs, parfois lente", "attention"),
        ("La config", "des valeurs de test", "les vraies clés, et parfois une de trop", "critique"),
    ]
    y = 78
    for nom, dans_la_ci, en_production, teinte in ecarts:
        d.boite(30, y, 150, 54, teinte=teinte, rayon=8)
        poser(d, 105, 150, y + 34, nom, taille=12.5, gras=True)
        d.boite(194, y, 300, 54, teinte="trait", rayon=6)
        poser(d, 344, 300, y + 33, dans_la_ci, taille=11.5, couleur="encre")
        d.boite(508, y, 362, 54, teinte="attenue", rayon=6, tirets=True)
        poser(d, 689, 362, y + 33, en_production, taille=11.5, couleur="encre2")
        y += 64
    y = bandeau(d, 338, "D'où vient le test de fumée : il est le seul à s'exécuter là où ça compte",
                ["Il ne remplace pas la suite de tests. Il mesure l'écart qu'elle ne pouvait pas voir."],
                hauteur=50)
    return d


def vcx_frontiere_des_decisions() -> Dessin:
    d = Dessin(900, 420, "Ce qu'une machine décide seule, et ce qu'elle ne décide pas")
    entete(d, "Ce qu'une machine décide seule, et ce qu'elle ne décide pas",
           "La frontière passe par une question : l'effet reste-t-il dans le système ?")
    d.boite(30, 78, 400, 190, teinte="bon", rayon=8)
    poser(d, 230, 400, 104, "L'agent décide, et doit décider", taille=13, gras=True)
    poser_lignes(d, 230, 400, 132, [
        "construire l'image et la publier",
        "lancer la suite de tests, et la relancer",
        "déployer en recette, autant de fois qu'il faut",
        "rédiger la note de version de la livraison",
        "préparer la procédure de retour arrière",
        "exécuter le test de fumée, et en rendre compte",
    ], taille=11.5)
    d.boite(470, 78, 400, 190, teinte="critique", rayon=8)
    poser(d, 670, 400, 104, "L'agent ne décide pas", taille=13, gras=True)
    poser_lignes(d, 670, 400, 132, [
        "mettre une version devant de vrais clients",
        "lancer une migration qui retire une donnée",
        "déclencher le retour arrière en production",
        "restaurer une sauvegarde par dessus la base",
        "lever une limite de débit sous attaque",
        "annoncer un incident aux utilisateurs",
    ], taille=11.5)
    bandeau(d, 288, "La ligne de partage n'est pas la difficulté de la tâche, c'est la réversibilité",
            ["La colonne de gauche se refait. La colonne de droite laisse une trace chez quelqu'un d'autre :",
             "un client servi, une donnée perdue, un message lu. Ce qui ne se défait pas se décide."],
            hauteur=72)
    return d


def vcx_quatre_raisons_de_la_regle() -> Dessin:
    d = Dessin(900, 420, "Quatre raisons d'ingénierie, et aucune n'est une méfiance")
    entete(d, "Quatre raisons d'ingénierie, et aucune n'est une méfiance",
           "La règle tiendrait même si l'agent écrivait un code parfait")
    raisons = [
        ("Irréversible", "L'effet ne se défait pas",
         ["un client a été servi,", "ou une donnée est partie"], "critique"),
        ("Hors du dépôt", "L'information manque",
         ["l'inventaire du soir, le jour", "de paie, la fête du quartier"], "s1"),
        ("Hors du système", "L'effet touche des tiers",
         ["une caisse qui s'arrête", "ferme une pharmacie"], "s2"),
        ("Nommée", "Quelqu'un doit répondre",
         ["une responsabilité sans", "personne n'existe pas"], "serieux"),
    ]
    y = 78
    for nom, quoi, detail, teinte in raisons:
        d.boite(30, y, 180, 58, teinte=teinte, rayon=8)
        poser(d, 120, 180, y + 34, nom, taille=12.5, gras=True)
        d.boite(224, y, 250, 58, teinte="trait", rayon=6)
        poser(d, 349, 250, y + 33, quoi, taille=11.5, couleur="encre")
        d.boite(488, y, 382, 58, teinte="attenue", rayon=6, tirets=True)
        poser_lignes(d, 679, 382, y + 26, detail, taille=11.5)
        y += 68
    bandeau(d, 352, "La troisième est la seule qu'aucun progrès du modèle ne retirera",
            ["Un système ne peut pas porter une conséquence qui tombe en dehors de lui."], hauteur=42)
    return d


def vcx_ou_la_regle_tient() -> Dessin:
    d = Dessin(900, 400, "Où la règle tient vraiment, et où elle n'est qu'une phrase")
    entete(d, "Où la règle tient vraiment, et où elle n'est qu'une phrase",
           "Une consigne se contourne par accident ; un droit absent ne se contourne pas")
    niveaux = [
        ("Le fichier d'instructions", "Une phrase polie", "tient jusqu'au premier malentendu", "critique"),
        ("Le refus de permission", "Un outil interdit", "le geste est refusé, ou soumis à accord", "attention"),
        ("Le jeton de déploiement", "Un droit absent", "la machine ne peut pas livrer", "bon"),
        ("L'approbation de la chaîne", "Un humain nommé", "la livraison attend une action", "s1"),
    ]
    y = 78
    for nom, quoi, effet, teinte in niveaux:
        d.boite(30, y, 240, 54, teinte=teinte, rayon=8)
        poser(d, 150, 240, y + 33, nom, taille=12.5, gras=True)
        d.boite(284, y, 200, 54, teinte="trait", rayon=6)
        poser(d, 384, 200, y + 33, quoi, taille=11.5, couleur="encre")
        d.boite(498, y, 372, 54, teinte="attenue", rayon=6, tirets=True)
        poser(d, 684, 372, y + 33, effet, taille=11.5, couleur="encre2")
        y += 64
    y = bandeau(d, 338, "Les trois derniers niveaux tiennent sans dépendre de ce que l'agent comprend",
                ["C'est le critère : une règle qui demande à être comprise pour s'appliquer n'est pas une règle."],
                hauteur=50)
    return d


def vcx_apres_la_livraison() -> Dessin:
    d = Dessin(900, 460, "La demi-heure qui suit la livraison, et ce qu'on y regarde")
    entete(d, "La demi-heure qui suit la livraison, et ce qu'on y regarde",
           "Le moment où un retour arrière coûte le moins cher est aussi le plus court")
    moments = [
        ("Minute 0", "Le test de fumée, et la version annoncée", "s1"),
        ("Minute 5", "Le taux d'erreurs, comparé à l'heure d'avant", "s2"),
        ("Minute 15", "La latence des requêtes réussies et échouées", "s3"),
        ("Minute 30", "Un appel à la personne qui se sert de l'outil", "bon"),
    ]
    y = 78
    for quand, quoi, teinte in moments:
        d.boite(30, y, 150, 50, teinte=teinte, rayon=8)
        poser(d, 105, 150, y + 32, quand, taille=13, gras=True)
        d.boite(194, y, 676, 50, teinte="trait", rayon=6)
        poser(d, 532, 676, y + 31, quoi, taille=12.5, couleur="encre")
        y += 60
    y = bandeau(d, 322, "Le critère de retour arrière se fixe avant, en nombres",
                ["« Plus de deux pour cent d'erreurs pendant cinq minutes, ou une vente qui ne s'enregistre",
                 "pas » se décide. « Ça n'a pas l'air normal » ne se décide pas, il se discute."],
                teinte="attention", tirets=True)
    bandeau(d, y, "Le dernier point n'est pas de la politesse", [
        "La personne au comptoir voit en trente secondes ce qu'aucun tableau de bord ne montre."],
        hauteur=42)
    return d


def vcx_demande_de_test_de_fumee() -> Dessin:
    return demande_et_ecran(
        "Le test de fumée, demandé en français et vu échouer exprès",
        "Cinq vérifications de l'extérieur après chaque livraison, et un compte rendu en clair",
        ["« Fais un test de fumée de cinq",
         "vérifications, lancé de l'extérieur sur",
         "l'adresse publique après chaque livraison :",
         "l'accueil, une bonne et une mauvaise",
         "connexion, une vente d'essai écrite, relue",
         "puis retirée, la disponibilité, la version.",
         "Au premier échec, il s'arrête en rouge",
         "et nomme la vérification qui a cédé. »"],
        ["Sur la page de la chaîne, après livraison :",
         "le travail en vert, cinq lignes en français.",
         "Puis cassez exprès chaque vérification :",
         "cinq fois rouge, cinq noms différents.",
         "Et l'épreuve de la version : l'ancienne",
         "reste en place, quatre lignes passent,",
         "la cinquième s'arrête en rouge."],
        pied=("Le même test se fait à la main, dans le navigateur",
              ["Ouvrir l'accueil, se connecter avec un faux mot de passe, enregistrer une vente d'essai",
               "puis la retirer, lire la version affichée : deux minutes, et vous savez ce qu'il vérifie."]))


FIGURES_VIBECODING_EXPL = {
    # Séance 01
    "vcx-trois-environnements.svg": vcx_trois_environnements,
    "vcx-config-dans-l-environnement.svg": vcx_config_dans_l_environnement,
    "vcx-construire-publier-executer.svg": vcx_construire_publier_executer,
    "vcx-ce-que-l-agent-suppose-du-deploiement.svg": vcx_ce_que_l_agent_suppose_du_deploiement,
    "vcx-construction-reproductible.svg": vcx_construction_reproductible,
    "vcx-quatre-facteurs-de-cette-partie.svg": vcx_quatre_facteurs_de_cette_partie,
    "vcx-demande-fichier-d-exemple.svg": vcx_demande_fichier_d_exemple,
    "vcx-depot-publiable-a-l-ecran.svg": vcx_depot_publiable_a_l_ecran,
    # Séance 02
    "vcx-image-contexte-et-couches.svg": vcx_image_contexte_et_couches,
    "vcx-deux-etapes-de-construction.svg": vcx_deux_etapes_de_construction,
    "vcx-arg-ou-env.svg": vcx_arg_ou_env,
    "vcx-utilisateur-non-privilegie.svg": vcx_utilisateur_non_privilegie,
    "vcx-healthcheck-trois-etats.svg": vcx_healthcheck_trois_etats,
    "vcx-dockerfile-que-l-agent-ecrit.svg": vcx_dockerfile_que_l_agent_ecrit,
    "vcx-demande-d-image-a-deux-etapes.svg": vcx_demande_d_image_a_deux_etapes,
    "vcx-verifier-l-image-sans-l-ouvrir.svg": vcx_verifier_l_image_sans_l_ouvrir,
    # Séance 03
    "vcx-migration-n-est-pas-symetrique.svg": vcx_migration_n_est_pas_symetrique,
    "vcx-trois-approches-de-sauvegarde.svg": vcx_trois_approches_de_sauvegarde,
    "vcx-restauration-tout-ou-rien.svg": vcx_restauration_tout_ou_rien,
    "vcx-code-et-donnees-separes.svg": vcx_code_et_donnees_separes,
    "vcx-epreuve-de-restauration.svg": vcx_epreuve_de_restauration,
    "vcx-plan-de-retour-arriere.svg": vcx_plan_de_retour_arriere,
    "vcx-migration-en-cinq-temps-demandee.svg": vcx_migration_en_cinq_temps_demandee,
    "vcx-demande-de-restauration.svg": vcx_demande_de_restauration,
    # Séance 04
    "vcx-journaux-flux-d-evenements.svg": vcx_journaux_flux_d_evenements,
    "vcx-quatre-signaux-d-or.svg": vcx_quatre_signaux_d_or,
    "vcx-latence-des-erreurs.svg": vcx_latence_des_erreurs,
    "vcx-trois-sondes.svg": vcx_trois_sondes,
    "vcx-sonde-mal-reglee.svg": vcx_sonde_mal_reglee,
    "vcx-symptome-ou-cause.svg": vcx_symptome_ou_cause,
    "vcx-ligne-de-journal-lisible.svg": vcx_ligne_de_journal_lisible,
    "vcx-epreuve-des-deux-sondes.svg": vcx_epreuve_des_deux_sondes,
    # Séance 05
    "vcx-test-de-fumee.svg": vcx_test_de_fumee,
    "vcx-ce-que-le-vert-ne-dit-pas.svg": vcx_ce_que_le_vert_ne_dit_pas,
    "vcx-frontiere-des-decisions.svg": vcx_frontiere_des_decisions,
    "vcx-quatre-raisons-de-la-regle.svg": vcx_quatre_raisons_de_la_regle,
    "vcx-ou-la-regle-tient.svg": vcx_ou_la_regle_tient,
    "vcx-apres-la-livraison.svg": vcx_apres_la_livraison,
    "vcx-demande-de-test-de-fumee.svg": vcx_demande_de_test_de_fumee,
}
