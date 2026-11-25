"""Domaine : la référence qu'un apprenant recopie avec son versement.

Elle n'autorise rien. Elle **identifie**, et c'est tout : c'est par elle qu'on rattache un
versement reçu sur un compte mobile money au dossier qui l'attendait. Jamais par le numéro de
l'expéditeur, puisqu'on paie très souvent depuis le téléphone d'un proche.

Tout le soin porte sur un seul fait : **cette chaîne sera recopiée à la main**, dans le motif d'un
transfert, sur un clavier de téléphone, parfois dictée de vive voix. Deux conséquences.

D'abord l'alphabet. Le nom interne d'un dossier est tiré au hasard par Frappe dans tout l'alphabet
latin — on y trouve des valeurs comme `pp9i4hbdlg` ou `bv9dv952lo`, où cohabitent `l`, `1`, `o` et
`0`. Dicté ou retapé, cela produit des erreurs certaines. La référence, elle, est tirée dans un
alphabet où **aucun caractère n'en évoque un autre** : ni I, ni L, ni O, ni U. Trente-deux
caractères restent, ce qui laisse largement de quoi ne jamais se répéter.

Ensuite la lecture. `normaliser` accepte ce qu'une personne pressée écrira vraiment : minuscules,
espaces, tirets manquants ou en trop, préfixe oublié, et les confusions classiques (O pour zéro, I
ou L pour un). Cette tolérance est sans risque **précisément parce que la référence n'autorise
rien** — au pire elle désigne un autre dossier, que l'intendant voit à l'écran avant d'agir.
"""
import secrets

PREFIXE = "OL"
# ni I, ni L, ni O, ni U : les quatre lettres qu'on confond avec un chiffre ou entre elles
ALPHABET = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
LONGUEUR = 8
GROUPE = 4

# ce qu'on rattrape silencieusement : la saisie de quelqu'un qui lit « O » là où il y a un zéro
CONFUSIONS = str.maketrans({"O": "0", "I": "1", "L": "1", "U": "V"})
PREFIXE_TRADUIT = PREFIXE.translate(CONFUSIONS)


def engendrer(tirage=None) -> str:
    """Une référence neuve, sous sa forme nue (sans préfixe ni tiret).

    `tirage` sert aux tests ; par défaut le tirage est cryptographique. Ce n'est pas un secret,
    mais une référence devinable inviterait à essayer les voisines.
    """
    choisir = tirage or (lambda: secrets.choice(ALPHABET))
    return "".join(choisir() for _ in range(LONGUEUR))


def formater(nue: str) -> str:
    """La forme montrée et recopiée : « OL-7K4C-8V84 ».

    Les groupes de quatre ne sont pas décoratifs : on recopie et on dicte par paquets, pas caractère
    par caractère.
    """
    nue = (nue or "").strip().upper()
    if not nue:
        return ""
    groupes = [nue[i:i + GROUPE] for i in range(0, len(nue), GROUPE)]
    return f"{PREFIXE}-" + "-".join(groupes)


def normaliser(saisie: str | None) -> str:
    """Ce qu'une personne a tapé, ramené à la forme nue — ou chaîne vide si rien n'en sort.

    Accepte les minuscules, les espaces, les tirets absents ou surnuméraires, le préfixe oublié ou
    répété, et rattrape les confusions de caractères. Tout ce qui reste étranger à l'alphabet est
    écarté : la référence ne sert jamais à construire une requête, mais une saisie propre évite
    d'aller interroger la base pour rien.
    """
    brut = (saisie or "").upper()
    for separateur in (" ", "-", "_", ".", "\t", " "):
        brut = brut.replace(separateur, "")
    while brut.startswith(PREFIXE):
        brut = brut[len(PREFIXE):]
    brut = brut.translate(CONFUSIONS)
    nue = "".join(c for c in brut if c in ALPHABET)
    # « OL » est fait des deux lettres qu'on confond justement avec un chiffre : quelqu'un qui tape
    # « 0L- » ou « 01- » écrit bien le préfixe, mais la translation l'a changé en « 01 ». On ne le
    # retire qu'en cas d'excédent exact, pour ne jamais rogner une référence qui commence par 01.
    if len(nue) == LONGUEUR + len(PREFIXE) and nue.startswith(PREFIXE_TRADUIT):
        nue = nue[len(PREFIXE_TRADUIT):]
    return nue if len(nue) == LONGUEUR else ""
