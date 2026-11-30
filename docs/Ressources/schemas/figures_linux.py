"""Figures du sous-parcours « Systèmes et réseaux pour l'exploitation ».

Elles portent toutes la même intention : montrer un mécanisme que la ligne de commande cache. Un
apprenant qui tape `ls -l` voit dix caractères ; il lui faut une figure pour comprendre que ces dix
caractères sont trois groupes de trois bits. Un apprenant qui tape `curl` voit une page ; il lui faut
une figure pour comprendre que sept échanges viennent d'avoir lieu.

Ce qui n'est pas dessiné l'est volontairement : rien ici ne reproduit une sortie de commande. Une
capture de terminal se périme à la version suivante et ne s'explique pas elle-même, alors qu'un
schéma de mécanisme reste juste tant que le mécanisme ne change pas.
"""
from trousse import Dessin


def arborescence_fhs() -> Dessin:
    """Séance 1 : la racine et ce que contient chaque branche, pour cesser de chercher au hasard."""
    d = Dessin(780, 360, "L'arborescence d'un système Linux et le rôle de chaque branche")
    d.texte(390, 32, "Une seule racine, et chaque branche a un rôle", taille=15, gras=True)
    d.texte(390, 54, "Il n'y a pas de lecteur C: ni D: : tout est accroché quelque part sous /",
            taille=12, couleur="encre2")

    d.boite(340, 74, 100, 30, teinte="trait", remplissage="s1")
    d.texte(390, 94, "/", taille=15, gras=True, couleur="surface")

    branches = [
        ("/etc", "la configuration", "s2", 40),
        ("/var", "ce qui grossit : journaux, bases", "s2", 190),
        ("/home", "les fichiers des personnes", "s3", 340),
        ("/usr", "les programmes installés", "s1", 490),
        ("/proc", "le noyau, en fichiers", "s1", 640),
    ]
    for nom, role, teinte, x in branches:
        d.fleche(390, 104, x + 50, 150, teinte="attenue", courbe=0.2)
        d.boite(x, 150, 100, 28, teinte=teinte)
        d.texte(x + 50, 169, nom, taille=13, gras=True)
        d.lignes_de_texte(x + 50, 196, _couper(role, 18), taille=10.5, interligne=13,
                          couleur="encre2")

    d.boite(40, 258, 700, 66, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 280, [
        "« Tout est fichier » n'est pas une image : un disque, un port série et un processus",
        "s'ouvrent, se lisent et se ferment avec les mêmes appels système que /etc/hosts.",
        "C'est pourquoi les mêmes outils marchent partout.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def _couper(texte: str, largeur: int) -> list[str]:
    """Coupe une phrase en lignes courtes, sans couper les mots."""
    lignes, courante = [], ""
    for mot in texte.split():
        if len(courante) + len(mot) + 1 > largeur and courante:
            lignes.append(courante)
            courante = mot
        else:
            courante = f"{courante} {mot}".strip()
    if courante:
        lignes.append(courante)
    return lignes


def vie_d_un_processus() -> Dessin:
    """Séance 2 : les états d'un processus, et pourquoi un « zombie » n'est pas une panne."""
    d = Dessin(780, 330, "Les états d'un processus et ce qui le fait passer de l'un à l'autre")
    d.texte(390, 32, "Un processus ne « tourne » pas en continu", taille=15, gras=True)
    d.texte(390, 54, "Il attend bien plus souvent qu'il ne calcule : c'est l'état D qui vous "
                     "intéresse en panne", taille=12, couleur="encre2")

    etats = [("R", "s3", 70, "prêt ou en cours", "il consomme du processeur"),
             ("S", "s1", 240, "endormi", "il attend un événement"),
             ("D", "serieux", 410, "attente ininterrompue", "il attend le disque ou le réseau"),
             ("Z", "attention", 580, "zombie", "fini, mais le parent n'a pas lu son code")]
    for lettre, teinte, x, nom, detail in etats:
        d.boite(x, 92, 130, 74, teinte=teinte)
        d.texte(x + 65, 118, lettre, taille=20, gras=True)
        d.texte(x + 65, 138, nom, taille=11, gras=True, couleur="encre2")
        d.lignes_de_texte(x + 65, 182, _couper(detail, 22), taille=10, interligne=12,
                          couleur="encre2")

    d.fleche(200, 118, 240, 118, teinte="attenue")
    d.fleche(240, 150, 200, 150, teinte="attenue", courbe=0.4)
    d.fleche(370, 129, 410, 129, teinte="attenue")
    d.fleche(540, 129, 580, 129, teinte="attenue")

    d.boite(40, 236, 700, 76, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 258, [
        "Un processus en D ne se tue pas, même avec kill -9 : il n'est pas interruptible tant que",
        "le noyau attend le matériel. Un D persistant désigne un disque ou un montage réseau en",
        "souffrance, jamais le programme lui-même. Un Z, lui, ne consomme rien : il occupe une",
        "ligne de table. Des milliers de Z désignent un parent qui ne fait pas son travail.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def anatomie_des_droits() -> Dessin:
    """Séance 3 : lire `-rwxr-x---` sans deviner, et faire le lien avec 750."""
    d = Dessin(780, 340, "Les dix caractères d'une permission, et leur équivalent en chiffres")
    d.texte(390, 32, "Dix caractères, quatre groupes", taille=15, gras=True)
    d.texte(390, 54, "Un seul pour le type, puis trois fois trois bits : lire, écrire, exécuter",
            taille=12, couleur="encre2")

    cases = [("-", 150, "attenue"), ("r", 200, "s1"), ("w", 240, "s1"), ("x", 280, "s1"),
             ("r", 330, "s2"), ("-", 370, "s2"), ("x", 410, "s2"),
             ("r", 460, "s3"), ("-", 500, "s3"), ("-", 540, "s3")]
    for lettre, x, teinte in cases:
        d.boite(x, 88, 36, 40, teinte=teinte)
        d.texte(x + 18, 114, lettre, taille=17, gras=True)

    groupes = [("type", 150, 36, "fichier, d dossier, l lien"),
               ("propriétaire", 200, 116, "lit, écrit, exécute = 7"),
               ("groupe", 330, 116, "lit, exécute = 5"),
               ("les autres", 460, 116, "rien = 0")]
    for nom, x, largeur, detail in groupes:
        d.ajouter(f'<path d="M {x} 136 L {x} 144 L {x + largeur} 144 L {x + largeur} 136" '
                  f'fill="none" stroke="var(--trait)" stroke-width="1.5"/>')
        d.texte(x + largeur / 2, 162, nom, taille=12, gras=True)
        d.lignes_de_texte(x + largeur / 2, 182, _couper(detail, 20), taille=10, interligne=12,
                          couleur="encre2")

    d.texte(390, 228, "chmod 750 dossier", taille=16, gras=True, couleur="s2")
    d.boite(40, 248, 700, 76, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 270, [
        "Sur un dossier, les trois lettres changent de sens, et c'est la source d'erreur la plus",
        "fréquente : r permet de lister les noms, w d'y créer ou supprimer, et x d'y entrer.",
        "Un dossier r-- se liste mais ne s'ouvre pas ; un dossier --x s'ouvre mais ne se liste pas.",
        "Un fichier reste donc lisible dans un dossier qu'on ne peut pas lister, si on en sait le nom.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def demarrage_systemd() -> Dessin:
    """Séance 4 : du noyau au service, et où se place votre unité."""
    d = Dessin(780, 310, "La chaîne de démarrage, du noyau au service applicatif")
    d.texte(390, 32, "Votre service est le dernier maillon d'une chaîne", taille=15, gras=True)
    d.texte(390, 54, "Savoir où il s'accroche dit pourquoi il démarre trop tôt, ou pas du tout",
            taille=12, couleur="encre2")

    etapes = [("Microprogramme", 24, "s1"), ("Chargeur", 174, "s1"), ("Noyau", 314, "s1"),
              ("systemd (PID 1)", 454, "s2"), ("Vos services", 614, "s3")]
    for nom, x, teinte in etapes:
        largeur = 130 if nom != "Vos services" else 120
        d.boite(x, 92, largeur, 44, teinte=teinte)
        d.texte(x + largeur / 2, 118, nom, taille=12, gras=True)
    # Chaque fleche part du bord droit d une boite et s arrete au bord gauche de la suivante.
    for x1, x2 in ((154, 174), (304, 314), (444, 454), (584, 614)):
        d.fleche(x1, 114, x2, 114, teinte="attenue")

    d.boite(40, 160, 700, 52, teinte="trait")
    d.texte(390, 182, "After= dit l'ordre. Requires= dit la dépendance. Ce n'est pas la même chose.",
            taille=12.5, gras=True)
    d.texte(390, 200, "After sans Requires démarre quand même si l'autre a échoué.",
            taille=11, couleur="encre2")

    d.boite(40, 228, 700, 66, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 250, [
        "Restart=always relance un service qui meurt. Sur un service qui meurt au démarrage faute",
        "de configuration, il produit une boucle : le journal se remplit, la panne reste.",
        "RestartSec et StartLimitBurst existent pour que l'échec finisse par être visible.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def quatre_commandes_du_diagnostic() -> Dessin:
    """Séance 5 : quoi regarder, dans quel ordre, et ce que chaque chiffre élimine."""
    d = Dessin(780, 350, "L'ordre de diagnostic : quatre questions, quatre commandes")
    d.texte(390, 32, "Quatre questions, toujours dans cet ordre", taille=15, gras=True)
    d.texte(390, 54, "Chacune élimine une famille de causes ; les sauter fait perdre des heures",
            taille=12, couleur="encre2")

    lignes = [("1", "La machine a-t-elle de la place ?", "df -h", "disque plein : 90 % des pannes "
               "« inexplicables »", "s1", 86),
              ("2", "A-t-elle de la mémoire ?", "free -h", "le tueur de mémoire a-t-il frappé ?",
               "s2", 146),
              ("3", "Qui consomme ?", "top ou ps", "un processus, ou l'attente du disque ?",
               "s3", 206),
              ("4", "Qu'a dit le système ?", "journalctl -p err", "la cause est souvent écrite "
               "noir sur blanc", "serieux", 266)]
    for num, question, commande, detail, teinte, y in lignes:
        d.boite(40, y, 36, 40, teinte=teinte)
        d.texte(58, y + 26, num, taille=16, gras=True)
        d.texte(92, y + 18, question, taille=12.5, gras=True, ancre="start")
        d.texte(92, y + 35, detail, taille=10.5, ancre="start", couleur="encre2")
        d.boite(530, y + 4, 210, 32, teinte="trait", remplissage="grille")
        d.texte(635, y + 25, commande, taille=12.5, gras=True, couleur="s2")

    d.texte(390, 330, "Un disque plein se présente comme une panne applicative, jamais comme un "
                      "disque plein.", taille=11.5, couleur="encre2")
    return d


def adresse_et_masque() -> Dessin:
    """Séance 6 : ce que /24 veut dire, et pourquoi deux machines ne se voient pas."""
    d = Dessin(780, 330, "Adresse, masque et réseau : ce que /24 découpe")
    d.texte(390, 32, "Le masque dit où s'arrête le réseau et où commence la machine",
            taille=15, gras=True)
    d.texte(390, 54, "Deux machines se parlent directement si, et seulement si, leur partie "
                     "réseau est identique", taille=12, couleur="encre2")

    octets = [("192", "s1"), ("168", "s1"), ("1", "s1"), ("42", "s3")]
    for i, (valeur, teinte) in enumerate(octets):
        x = 170 + i * 110
        d.boite(x, 92, 90, 44, teinte=teinte)
        d.texte(x + 45, 118, valeur, taille=17, gras=True)
    d.texte(630, 118, "/24", taille=17, gras=True, ancre="start", couleur="s2")

    d.ajouter('<path d="M 170 144 L 170 152 L 480 152 L 480 144" fill="none" '
              'stroke="var(--s1)" stroke-width="2"/>')
    d.ajouter('<path d="M 500 144 L 500 152 L 590 152 L 590 144" fill="none" '
              'stroke="var(--s3)" stroke-width="2"/>')
    d.texte(325, 170, "partie réseau : les 24 premiers bits", taille=12, gras=True, couleur="s1")
    d.texte(545, 170, "la machine", taille=12, gras=True, couleur="s3")

    d.boite(40, 196, 700, 118, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 218, [
        "192.168.1.42/24 et 192.168.1.90/24 partagent leur partie réseau : elles se parlent sans",
        "routeur. 192.168.1.42/24 et 192.168.2.90/24 ne la partagent pas : tout passe par la",
        "passerelle, et s'il n'y en a pas, le paquet n'arrive nulle part.",
        "",
        "C'est l'explication de la panne la plus courante en salle : deux machines branchées au",
        "même commutateur, qui ne se voient pas parce que leurs masques diffèrent.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def trajet_d_une_requete() -> Dessin:
    """Séance 7 : les sept étapes entre l'adresse tapée et la page affichée."""
    d = Dessin(780, 406, "Ce qui se passe entre l'adresse tapée et la page affichée")
    d.texte(390, 32, "Sept échanges, et chacun peut échouer autrement", taille=15, gras=True)
    d.texte(390, 54, "Savoir lequel a échoué, c'est savoir quelle commande lancer",
            taille=12, couleur="encre2")

    etapes = [
        ("1", "Résolution du nom", "le nom devient une adresse", "dig, ou getent hosts", "s1"),
        ("2", "Route choisie", "par quelle interface sortir", "ip route get", "s1"),
        ("3", "Connexion TCP", "trois paquets, le port répond ou non", "nc -vz", "s2"),
        ("4", "Poignée de main TLS", "certificat présenté et vérifié", "openssl s_client", "s2"),
        ("5", "Requête HTTP envoyée", "méthode, chemin, en-têtes", "curl -v", "s3"),
        ("6", "Réponse du serveur", "le code dit qui est en faute", "curl -I", "s3"),
        ("7", "Page rendue", "le navigateur assemble", "les outils du navigateur", "attenue"),
    ]
    y = 84
    for num, titre, detail, outil, teinte in etapes:
        d.boite(40, y, 30, 32, teinte=teinte)
        d.texte(55, y + 21, num, taille=13, gras=True)
        d.texte(84, y + 14, titre, taille=12, gras=True, ancre="start")
        d.texte(84, y + 29, detail, taille=10, ancre="start", couleur="encre2")
        d.texte(740, y + 21, outil, taille=11, ancre="end", couleur="s2")
        y += 38

    d.boite(40, 356, 700, 40, teinte="trait", remplissage="grille")
    d.texte(390, 381, "Un 4xx accuse votre requête. Un 5xx accuse le serveur. Un délai sans "
                      "réponse accuse le réseau.", taille=11.5, couleur="encre2")
    return d


def filtrage_et_ports() -> Dessin:
    """Séance 8 : ce que le pare-feu laisse passer, et dans quel sens."""
    d = Dessin(780, 330, "Le filtrage : ce qui entre, ce qui sort, et ce qui est déjà établi")
    d.texte(390, 32, "Un pare-feu filtre dans un sens, et se souvient", taille=15, gras=True)
    d.texte(390, 54, "La règle qui compte le plus est celle qui accepte les connexions déjà "
                     "établies", taille=12, couleur="encre2")

    d.boite(40, 92, 180, 120, teinte="s1")
    d.texte(130, 118, "Extérieur", taille=13, gras=True)
    d.lignes_de_texte(130, 146, ["N'importe qui,", "y compris les robots", "qui scannent en continu"],
                      taille=10.5, interligne=14, couleur="encre2")

    d.boite(300, 92, 180, 120, teinte="serieux", remplissage="grille")
    d.texte(390, 118, "Le filtre", taille=13, gras=True)
    d.lignes_de_texte(390, 146, ["Par défaut : refuser", "Ouvrir ce qui sert,", "et seulement cela"],
                      taille=10.5, interligne=14, couleur="encre2")

    d.boite(560, 92, 180, 120, teinte="s3")
    d.texte(650, 118, "Votre machine", taille=13, gras=True)
    d.lignes_de_texte(650, 146, ["22 : administration", "443 : le service", "5432 : jamais exposé"],
                      taille=10.5, interligne=14, couleur="encre2")

    d.fleche(220, 136, 300, 136, teinte="attenue")
    d.fleche(480, 136, 560, 136, teinte="attenue")
    d.fleche(560, 182, 480, 182, teinte="s3", courbe=0.2)

    d.boite(40, 230, 700, 84, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 252, [
        "Ouvrir un port n'est pas ouvrir un service : si rien n'écoute, la connexion est refusée",
        "aussitôt ; si le filtre jette le paquet, elle expire au bout de plusieurs secondes.",
        "Cette différence de délai est votre premier diagnostic, avant toute lecture de règle :",
        "refus immédiat, le filtre laisse passer et le service est absent. Attente, c'est le filtre.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def script_qui_survit() -> Dessin:
    """Séance 9 : les quatre lignes qui séparent un script jetable d'un script d'exploitation."""
    d = Dessin(780, 340, "Ce qui sépare un script jetable d'un script d'exploitation")
    d.texte(390, 32, "Quatre décisions, prises une fois, et le script devient fiable",
            taille=15, gras=True)
    d.texte(390, 54, "Sans elles, un script continue après une erreur et détruit ce qu'il "
                     "devait sauver", taille=12, couleur="encre2")

    paires = [
        ("Sans garde-fou", "critique", 40, [
            "Une commande échoue :", "le script continue", "comme si de rien n'était",
            "Une variable vide :", "rm -rf \"$DOSSIER\"/*", "efface la racine"]),
        ("Avec", "s3", 410, [
            "set -euo pipefail :", "le script s'arrête", "à la première erreur",
            "Variable vérifiée :", "le script refuse", "de partir sans elle"]),
    ]
    for titre, teinte, x, lignes in paires:
        d.boite(x, 86, 330, 160, teinte=teinte)
        d.texte(x + 165, 110, titre, taille=13, gras=True)
        d.lignes_de_texte(x + 165, 136, lignes, taille=11, interligne=17, couleur="encre2")

    d.boite(40, 262, 700, 66, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 284, [
        "pipefail mérite son propre paragraphe : sans lui, `faux | vrai` réussit, parce que seul le",
        "dernier maillon compte. Un script de sauvegarde qui enchaîne une extraction et une",
        "compression peut donc rendre une archive vide en signalant un succès.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def ou_part_la_place() -> Dessin:
    """Séance 5 : le disque plein dont `df` ne dit pas la cause."""
    d = Dessin(780, 330, "Disque plein : les trois causes que df ne montre pas")
    d.texte(390, 32, "df dit qu'il n'y a plus de place. Il ne dit pas pourquoi.",
            taille=15, gras=True)

    causes = [("Des fichiers", "du -sh /* | sort -h", "le cas simple, et le plus rare", "s1", 86),
              ("Un fichier supprimé\nmais encore ouvert", "lsof +L1",
               "la place ne revient qu'au redémarrage du service", "serieux", 150),
              ("Plus d'inodes", "df -i", "des millions de fichiers minuscules ; "
               "df -h montre de la place libre", "critique", 232)]
    for titre, commande, detail, teinte, y in causes:
        hauteur = 56 if "\n" not in titre else 72
        d.boite(40, y, 330, hauteur, teinte=teinte)
        d.lignes_de_texte(205, y + 24, titre.split("\n"), taille=12.5, interligne=16)
        d.boite(400, y + 8, 250, 30, teinte="trait", remplissage="grille")
        d.texte(525, y + 28, commande, taille=12, gras=True, couleur="s2")
        d.lignes_de_texte(525, y + 54, _couper(detail, 34), taille=10, interligne=12,
                          couleur="encre2")
    return d


def ssh_sans_mot_de_passe() -> Dessin:
    """Séance 8 : ce que la clé prouve, et ce qui ne doit jamais quitter votre machine."""
    d = Dessin(780, 320, "L'authentification par clé : ce qui circule et ce qui reste")
    d.texte(390, 32, "La clé privée ne quitte jamais votre machine", taille=15, gras=True)
    d.texte(390, 54, "Le serveur ne la reçoit pas, ne la voit pas, et n'en a pas besoin",
            taille=12, couleur="encre2")

    d.boite(40, 88, 300, 126, teinte="s3")
    d.texte(190, 112, "Votre machine", taille=13, gras=True)
    d.lignes_de_texte(190, 140, ["Clé privée : id_ed25519", "Elle reste ici. Toujours.",
                                 "Protégée par une phrase", "de passe et par ses droits 600"],
                      taille=11, interligne=16, couleur="encre2")

    d.boite(440, 88, 300, 126, teinte="s1")
    d.texte(590, 112, "Le serveur", taille=13, gras=True)
    d.lignes_de_texte(590, 140, ["Clé publique, dans", "~/.ssh/authorized_keys",
                                 "Elle peut être lue par", "n'importe qui sans danger"],
                      taille=11, interligne=16, couleur="encre2")

    d.fleche(340, 128, 440, 128, teinte="attenue")
    d.texte(390, 120, "défi", taille=10, couleur="encre2")
    d.fleche(440, 170, 340, 170, teinte="attenue", courbe=0.2)
    d.texte(390, 190, "signature", taille=10, couleur="encre2")

    d.boite(40, 234, 700, 70, teinte="trait", remplissage="grille")
    d.lignes_de_texte(390, 256, [
        "Le serveur envoie un défi, votre machine le signe avec la clé privée, le serveur vérifie",
        "la signature avec la clé publique. Le secret n'a pas voyagé, donc l'écoute du réseau ne",
        "donne rien. C'est pourquoi on désactive ensuite l'authentification par mot de passe.",
    ], taille=11.5, interligne=15, couleur="encre2")
    return d


def ce_que_vous_saurez_faire() -> Dessin:
    """Figure d'ouverture : les dix séances et ce que chacune rend possible."""
    d = Dessin(780, 400, "Les dix séances du sous-parcours et ce que chacune rend possible")
    d.texte(390, 32, "Dix séances, et ce que vous saurez faire après chacune",
            taille=15, gras=True)
    d.texte(390, 54, "Chaque ligne est une compétence vérifiable, pas un chapitre lu",
            taille=12, couleur="encre2")

    seances = [
        ("01", "Se repérer dans l'arborescence et retrouver un fichier par son rôle", "s1"),
        ("02", "Dire si un processus calcule, attend, ou bloque sur le matériel", "s1"),
        ("03", "Lire une permission et la corriger sans ouvrir en grand", "s1"),
        ("04", "Démarrer un service au bon moment et lire pourquoi il a échoué", "s1"),
        ("05", "Trouver la cause d'une saturation en quatre commandes", "s1"),
        ("06", "Dire pourquoi deux machines ne se voient pas", "s2"),
        ("07", "Situer une panne web sur l'une des sept étapes", "s2"),
        ("08", "Ouvrir un accès distant sans mot de passe et fermer le reste", "s2"),
        ("09", "Écrire un script qui s'arrête au lieu de faire des dégâts", "s3"),
        ("10", "Livrer un diagnostic qu'un collègue peut rejouer sans vous", "s3"),
    ]
    y = 82
    for num, phrase, teinte in seances:
        d.boite(40, y, 34, 26, teinte=teinte)
        d.texte(57, y + 18, num, taille=11.5, gras=True)
        d.texte(88, y + 18, phrase, taille=11.5, ancre="start")
        y += 30

    return d


FIGURES_LINUX = {
    "linux-arborescence.svg": arborescence_fhs,
    "linux-vie-d-un-processus.svg": vie_d_un_processus,
    "linux-anatomie-des-droits.svg": anatomie_des_droits,
    "linux-demarrage-systemd.svg": demarrage_systemd,
    "linux-quatre-commandes.svg": quatre_commandes_du_diagnostic,
    "linux-ou-part-la-place.svg": ou_part_la_place,
    "linux-adresse-et-masque.svg": adresse_et_masque,
    "linux-trajet-d-une-requete.svg": trajet_d_une_requete,
    "linux-filtrage-et-ports.svg": filtrage_et_ports,
    "linux-ssh-sans-mot-de-passe.svg": ssh_sans_mot_de_passe,
    "linux-script-qui-survit.svg": script_qui_survit,
    "linux-ce-que-vous-saurez-faire.svg": ce_que_vous_saurez_faire,
}
