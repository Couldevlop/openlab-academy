"""La filière : un ensemble ordonné de sous-parcours, présenté et vendu d'un bloc.

**Le mot « filière » ne sort jamais à l'écran.** L'interface dit « parcours DevOps » et
« sous-parcours », parce que c'est le vocabulaire de l'équipe. Le code, lui, a besoin de deux mots
distincts : `Parcours` désigne déjà l'objet du module voisin, et appeler l'ensemble du même nom que
ses membres rendrait chaque signature ambiguë. « Filière » tient donc ce rôle à l'intérieur, et la
traduction se fait dans les gabarits et les fiches YAML.

Une filière n'est pas un parcours plus gros. C'est un **regroupement** : chacun de ses membres se
suit seul, se certifie seul et garde sa propre fiche, mais le catalogue n'en montre qu'une carte,
et c'est en l'ouvrant qu'on découvre la progression. Le modèle répond à une difficulté concrète :
neuf cartes de la même famille, posées côte à côte, ne disent pas dans quel ordre les prendre, et
font croire qu'il faut tout acheter.

**Ce module ne détient pas la liste des filières**, comme `domaine.py` ne détient pas celle des
familles. Il détient les règles, et elles tiennent toutes à une seule idée : la page de filière
affiche une progression numérotée, donc les rangs doivent former une suite complète de 1 à N. Un
trou, un doublon, et le « 3 sur 9 » affiché devient faux sans que rien ne tombe en panne.
"""
import re
from dataclasses import dataclass, field

TITRE_MAX = 120  # même limite qu'un parcours : le gabarit de carte est le même
_CLE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
_COUVERTURE = re.compile(r"[a-z0-9][a-z0-9-]{0,79}\.(?:svg|jpg|png|webp)\Z")


class FiliereInvalide(ValueError):
    """Filière que la plateforme refuse de publier.

    Une erreur à soi, et non `ParcoursInvalide` : ce module ignore ce qu'est un parcours, et c'est
    volontaire. La filière ne connaît de ses membres que leur identifiant, leur titre et leur
    rang ; elle n'a donc aucune raison d'importer le domaine des parcours, ce qui garderait les
    deux hiérarchies libres d'évoluer séparément.
    """


@dataclass(frozen=True)
class Membre:
    """Un sous-parcours vu depuis la filière : juste de quoi l'afficher et l'ordonner."""
    cle: str
    titre: str
    rang: int


def ordonner(membres) -> tuple[Membre, ...]:
    """Les membres triés par rang. Le tri est ici plutôt qu'à l'affichage parce qu'un gabarit qui
    trie est un gabarit dont on ne peut pas tester l'ordre."""
    return tuple(sorted(membres, key=lambda m: m.rang))


def _exiger(condition: bool, message: str) -> None:
    if not condition:
        raise FiliereInvalide(message)


@dataclass(frozen=True)
class Filiere:
    cle: str
    titre: str
    introduction: str
    couverture: str
    domaine: str
    teinte: str
    membres: tuple[Membre, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        _exiger(bool(_CLE.fullmatch(self.cle)),
                f"la clé « {self.cle} » part dans une URL : minuscules, chiffres et traits d'union")
        _exiger(bool(self.titre.strip()), "une filière sans titre n'a pas de carte")
        _exiger(len(self.titre) <= TITRE_MAX,
                f"titre de {len(self.titre)} caractères, maximum {TITRE_MAX}")
        _exiger(bool(_COUVERTURE.fullmatch(self.couverture)),
                f"couverture « {self.couverture} » : un nom de fichier de la charte, pas un chemin")
        _exiger(bool(self.membres), f"la filière « {self.cle} » n'a aucun sous-parcours")

        cles = [m.cle for m in self.membres]
        _exiger(len(set(cles)) == len(cles),
                f"un sous-parcours est cité deux fois dans « {self.cle} »")
        rangs = sorted(m.rang for m in self.membres)
        _exiger(rangs == list(range(1, len(rangs) + 1)),
                f"les rangs de « {self.cle} » doivent aller de 1 à {len(rangs)} sans trou "
                f"ni doublon, reçu {rangs}")

        object.__setattr__(self, "membres", ordonner(self.membres))

    @property
    def nombre(self) -> int:
        return len(self.membres)

    def rang_lisible(self, rang: int) -> str:
        """« 3 sur 9 », calculé et non recopié.

        Cette mention a été écrite à la main dans les fiches, et s'y est périmée deux fois : une
        fois en ajoutant un sous-parcours, une fois en scindant un autre. Elle se déduit, donc elle
        se déduit.
        """
        _exiger(any(m.rang == rang for m in self.membres),
                f"rang {rang} absent de la filière « {self.cle} », qui en compte {self.nombre}")
        return f"{rang} sur {self.nombre}"
