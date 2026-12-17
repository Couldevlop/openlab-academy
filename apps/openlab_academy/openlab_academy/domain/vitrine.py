"""Ce que l'accueil promet au visiteur qui ne sait pas encore ce qu'il cherche.

Deux décisions, prises ici sans Frappe pour être éprouvées sans site :

- **Les portes** « Vous êtes… » mènent à une filière réelle quand elle est au catalogue, avec son
  état réel ; sinon au catalogue entier. Une porte qui mène à une page absente perd le visiteur au
  premier clic, et une porte qui annonce « ouvert » ce qui ne l'est pas le perd au second.
- **Les questions fréquentes** sont saisies dans la console ; on n'affiche que celles qui sont
  publiées et qui ont une réponse. Une question sans réponse sur une page d'accueil dit « nous ne
  savons pas ».
"""
from dataclasses import dataclass

CATALOGUE = "/parcours"


@dataclass(frozen=True)
class Porte:
    cle: str
    titre: str
    detail: str
    lien: str
    etat_libelle: str


# (clé, titre, détail, nom de la carte visée). La carte d'une filière s'appelle « filiere-<clé> »
# (voir `www/regroupement.py`) ; une porte sans carte visée mène toujours au catalogue.
PORTES: tuple[tuple[str, str, str, str], ...] = (
    ("vibecodeur", "J'ai des idées, je vibecode",
     "Passer d'une appli qui marche sur votre écran à une appli testée, sécurisée et déployée.",
     "filiere-vibecoding"),
    ("developpeur", "Je suis dev, je veux maîtriser les agents IA",
     "Comprendre, construire, outiller et exploiter un agent, sans boîte noire.",
     "filiere-agents-ia"),
    ("curieux", "Je veux comprendre l'IA, la cyber, le DevOps",
     "Des parcours pour démystifier les outils, à votre rythme.",
     ""),
)


def resoudre_portes(cartes: list[dict], repli: str = CATALOGUE) -> list[Porte]:
    """Chaque porte, avec le lien et l'état de la carte qu'elle vise, ou le catalogue à défaut."""
    par_nom = {c.get("name"): c for c in cartes if c.get("name")}
    portes = []
    for cle, titre, detail, nom in PORTES:
        carte = par_nom.get(nom) if nom else None
        portes.append(Porte(cle=cle, titre=titre, detail=detail,
                            lien=(carte.get("lien") or repli) if carte else repli,
                            etat_libelle=(carte.get("etat_libelle") or "") if carte else ""))
    return portes


@dataclass(frozen=True)
class Question:
    question: str
    reponse: str
    ordre: int
    publiee: bool


def questions_publiees(lignes: list[Question]) -> list[Question]:
    """Les questions à afficher : publiées, avec une réponse, dans l'ordre choisi (stable)."""
    gardees = [q for q in lignes if q.publiee and q.question.strip() and q.reponse.strip()]
    return sorted(gardees, key=lambda q: q.ordre)


# Prérempli à l'installation, puis édité dans la console. Faits donnés par le porteur le 17/12/2026.
FAQ_INITIALE: tuple[Question, ...] = (
    Question("Quel niveau faut-il pour commencer ?",
             "Cela dépend de la formation. Certaines ne demandent rien d'autre que savoir lire, "
             "utiliser un ordinateur, être curieux et motivé. D'autres demandent un minimum en "
             "développement, en mathématiques, en probabilités, en sécurité informatique ou en "
             "systèmes, sans exiger tout à la fois. Chaque fiche indique le sien.", 1, True),
    Question("De quel matériel ai-je besoin ?",
             "Un ordinateur et une connexion internet stable. C'est tout, pour toutes les "
             "formations.", 2, True),
    Question("Combien ça coûte, et comment payer ?",
             "Le prix de chaque parcours est affiché sur sa fiche, sans formulaire. Certains "
             "parcours sont gratuits. Paiement par Orange Money, MTN MoMo, Moov, Wave, carte "
             "bancaire ou virement.", 3, True),
    Question("Comment se passent les séances ?",
             "En ligne, à heure fixe, avec votre promotion. Un mini-parcours compte environ "
             "80 heures. Les parcours en accès libre se suivent à votre rythme.", 4, True),
    Question("Mes travaux sont-ils vraiment corrigés ?",
             "Oui, un par un, sur une grille que vous connaissez avant de rendre. Les travaux des "
             "parcours gratuits sont aussi corrigés.", 5, True),
    Question("Est-ce que j'obtiens un certificat ?",
             "Oui pour les parcours payants : il atteste de projets livrés et corrigés. Il n'y a "
             "pas de certificat pour les parcours gratuits.", 6, True),
    Question("L'IA ne va-t-elle pas coder à ma place ?",
             "Elle écrit vite, pas forcément juste. On apprend à s'en servir comme d'un assistant : "
             "comprendre ce qu'elle produit, le tester, repérer ses failles et le corriger.",
             7, True),
    Question("Que se passe-t-il après la formation ?", "", 8, False),
)
