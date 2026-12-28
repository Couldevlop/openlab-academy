"""Ce que l'accueil promet au visiteur qui ne sait pas encore ce qu'il cherche.

Les questions fréquentes, décidées ici sans Frappe pour être éprouvées sans site : saisies dans
la console, on n'affiche que celles qui sont publiées et qui ont une réponse. Une question sans
réponse sur une page d'accueil dit « nous ne savons pas ».
"""
from dataclasses import dataclass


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


# Où écrire quand la FAQ n'a pas suffi ; se change dans la console. Donnée par le porteur le 28/12/2026.
ASSISTANCE_INITIALE = "info@openlabacademy.com"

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
             "En ligne, à votre rythme : vous lisez la séance, vous pratiquez, puis vous passez le "
             "quiz. Un mini-parcours compte environ 80 heures. Quand la formation se suit avec une "
             "promotion, elle reste ouverte entre ses dates de début et de fin.", 4, True),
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
