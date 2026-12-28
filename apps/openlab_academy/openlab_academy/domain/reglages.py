"""Domaine : réglages pédagogiques et organisationnels de la plateforme (modifiables par l'administration).

Les valeurs par défaut sont celles du lancement ; les invariants garantissent qu'aucun réglage incohérent
ne peut être enregistré.
"""
import datetime
import re
from dataclasses import dataclass, field

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
# La filière « Agents IA », quatre parties autonomes. Le lancement a d'abord porté sur « IA agentique »,
# les mêmes séances d'un seul bloc ; ce parcours a quitté le catalogue, puisque la filière est sa
# réorganisation et non un second programme.
TITRES_AGENTS_IA = (
    "Agents IA I : comprendre et piloter un modèle de langage",
    "Agents IA II : construire un agent sans framework",
    "Agents IA III : mémoire, documents, cadres et interopérabilité",
    "Agents IA IV : sécuriser, déployer et exploiter un agent",
)
# Tout ce qu'un site neuf montre pendant la phase de lancement, qui cache ce qu'elle n'énumère pas. Chaque
# filière y est au complet : avec la seule partie I, un apprenant qui la finit ne verrait rien après elle.
TITRES_LANCEMENT = (
    *TITRES_AGENTS_IA,
    "Vibecoding I : la culture IA dont un développeur a besoin",
    "Vibecoding II : prompting, contexte et prise en main de Claude Code",
    "Vibecoding III : de l'idée au MVP, cadrage produit et interface",
    "Vibecoding IV : construire l'application, du formulaire à la base",
    "Vibecoding V : industrialiser l'agent, skills, subagents, hooks et plugins",
    "Vibecoding VI : architecture, qualité et tests qui prouvent quelque chose",
    "Vibecoding VII : sécurité du code, des données et de la chaîne agentique",
    "Vibecoding VIII : audits en fonctionnement, API et chaîne de contrôles",
    "Vibecoding IX : déploiement, exploitation et observabilité",
    "Vibecoding X : finalisation, preuves et soutenance",
    "Initiation à l'IA : comprendre le vocabulaire et savoir juger",
)
TITRE_LANCEMENT = TITRES_LANCEMENT[0]  # le parcours pilote : celui par lequel on entre
_HEURE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")
# Pyodide, l'interpréteur Python du navigateur : version figée, servie par le CDN du projet.
# Réglable pour une installation hors ligne ou pour figer la version d'une promotion.
SOURCE_PYODIDE_DEFAUT = "https://cdn.jsdelivr.net/pyodide/v0.28.3/full/"


class ReglagesInvalides(ValueError):
    """Un réglage est incohérent."""


def _enumerer(mots: list[str]) -> str:
    return mots[0] if len(mots) == 1 else f"{', '.join(mots[:-1])} et {mots[-1]}"


@dataclass(frozen=True)
class Rythme:
    """Format de cohorte : heures de travail apprenant pour chaque jour, du lundi au dimanche."""

    code: str
    libelle: str
    heures_par_jour: tuple[int, ...]

    def __post_init__(self):
        if not self.code.strip():
            raise ReglagesInvalides("code de rythme manquant")
        if len(self.heures_par_jour) != len(JOURS):
            raise ReglagesInvalides(f"rythme « {self.code} » : 7 valeurs attendues (lundi → dimanche)")
        if any(h < 0 for h in self.heures_par_jour):
            raise ReglagesInvalides(f"rythme « {self.code} » : heures négatives")
        if not any(self.heures_par_jour):
            raise ReglagesInvalides(f"rythme « {self.code} » : aucune heure dans la semaine")

    @property
    def heures(self) -> int:
        return sum(self.heures_par_jour)

    @property
    def semaine(self) -> tuple[tuple[str, int], ...]:
        return tuple(zip(JOURS, self.heures_par_jour))

    @property
    def descriptif(self) -> str:
        groupes: dict[int, list[str]] = {}
        for jour, heures in self.semaine:
            if heures:
                groupes.setdefault(heures, []).append(jour)
        parties = [f"{h} h {'le' if len(j) == 1 else 'les'} {_enumerer(j)}" for h, j in groupes.items()]
        return f"{self.heures} h par semaine : {', '.join(parties)}"


@dataclass(frozen=True)
class CritereBareme:
    nom: str
    poids: int


BAREME_DEFAUT = (CritereBareme("Fonctionnel", 40), CritereBareme("Qualité & tests", 25),
                 CritereBareme("Architecture", 15), CritereBareme("Sécurité", 10), CritereBareme("Documentation", 10))
EXIGENCES_DEFAUT = (
    "README : installation, architecture, choix techniques",
    "Tests automatisés, couverture ≥ 70 %",
    "Lint, formatage et typage vérifiés",
    "CI GitHub Actions verte",
    "Conteneurisé : démarre en une commande",
    "Secrets hors du code (.env.example fourni)",
    "Sécurité OWASP de base",
    "Architecture propre : domaine séparé de l'infrastructure",
    "Commits conventionnels",
    "Décisions documentées (ADR)",
)
RYTHMES_DEFAUT = (
    Rythme("standard", "Standard", (2, 0, 2, 0, 2, 3, 3)),
    Rythme("intensif", "Intensif", (2, 2, 2, 2, 2, 3, 3)),
)


@dataclass(frozen=True)
class ReglagesExercices:
    """Exercices de fin de leçon : délai de déblocage, tentatives et score exigé.

    Les mêmes règles valent pour la plateforme entière et pour un parcours qui les redéfinit.
    """

    delai_minutes: int
    tentatives_max: int
    score_min: int

    def __post_init__(self):
        if self.delai_minutes < 0:
            raise ReglagesInvalides("delai_exercices_minutes ne peut pas être négatif")
        if self.tentatives_max <= 0:
            raise ReglagesInvalides("tentatives_max doit être positif")
        if not 1 <= self.score_min <= 100:
            raise ReglagesInvalides("score_min entre 1 et 100 %")


@dataclass(frozen=True)
class Reglages:
    projets_par_portfolio: int = 10
    heures_par_module: int = 8
    delai_ouverture_semaines: int = 2
    jour_ouverture: int = 0  # 0 = lundi … 6 = dimanche
    questions_par_quiz: int = 5
    tentatives_max: int = 3
    score_min: int = 100  # % de bonnes réponses exigé pour valider la leçon
    delai_exercices_minutes: int = 60  # délai entre l'ouverture d'une leçon et l'accès aux exercices
    bareme: tuple[CritereBareme, ...] = BAREME_DEFAUT
    exigences_communes: tuple[str, ...] = EXIGENCES_DEFAUT
    rythmes: tuple[Rythme, ...] = field(default=RYTHMES_DEFAUT)
    heure_debut: str = "18:30"
    heure_fin: str = "20:30"
    fuseau: str = "Africa/Abidjan"
    parcours_pilote: str = TITRE_LANCEMENT
    formateur: str = "Administrator"
    places_par_cohorte: int = 30  # sans places, le LMS n'offre pas l'inscription autonome
    ouverture_lancement: datetime.date | None = None  # ouverture du parcours de lancement (vide = date du jour)
    fermeture_lancement: datetime.date | None = None  # dernier jour de ces parcours (vide = un mois après l'ouverture)
    source_pyodide: str = SOURCE_PYODIDE_DEFAUT  # d'où l'atelier charge son interpréteur Python
    # Catalogue unique : la liste du LMS renvoie au catalogue de l'académie, qui range les sous-parcours
    # sous une carte de filière au lieu de les lister à plat. Décocher laisse la liste d'origine du LMS.
    catalogue_unique: bool = True

    # Progression verrouillee : une leçon ne se declare terminee que si tout ce qu'elle porte est fait
    # (quiz au score exige, livrable depose, avis donne), et le LMS garde alors la suivante fermee.
    # Decocher rend au LMS son comportement d'origine : un clic suffit a passer.
    progression_verrouillee: bool = True

    def __post_init__(self):
        for champ in ("projets_par_portfolio", "heures_par_module", "questions_par_quiz", "tentatives_max",
                      "places_par_cohorte"):
            if getattr(self, champ) <= 0:
                raise ReglagesInvalides(f"{champ} doit être positif")
        if not 1 <= self.score_min <= 100:
            raise ReglagesInvalides("score_min entre 1 et 100 %")
        if self.delai_exercices_minutes < 0:
            raise ReglagesInvalides("delai_exercices_minutes ne peut pas être négatif")
        if self.delai_ouverture_semaines < 0:
            raise ReglagesInvalides("delai_ouverture_semaines ne peut pas être négatif")
        if not 0 <= self.jour_ouverture <= 6:
            raise ReglagesInvalides("jour_ouverture doit désigner un jour de 0 (lundi) à 6 (dimanche)")
        for champ in ("parcours_pilote", "formateur", "fuseau"):
            if not getattr(self, champ).strip():
                raise ReglagesInvalides(f"{champ} manquant")
        self._verifier_bareme()
        self._verifier_rythmes()
        for heure in (self.heure_debut, self.heure_fin):
            if not _HEURE.match(heure):
                raise ReglagesInvalides(f"heure « {heure} » invalide (format HH:MM)")
        if self.heure_fin <= self.heure_debut:
            raise ReglagesInvalides("la séance doit finir après son début")
        if (self.ouverture_lancement and self.fermeture_lancement
                and self.fermeture_lancement <= self.ouverture_lancement):
            raise ReglagesInvalides("la date de fin des parcours de lancement doit suivre leur date d'ouverture")
        self._verifier_source_pyodide()

    def _verifier_source_pyodide(self) -> None:
        """L'atelier concatène « pyodide.js » à cette adresse et la met dans un src de script.

        D'où les deux exigences : la barre finale, sans quoi rien ne charge, et une origine sûre,
        soit une adresse https, soit un chemin du site lui-même pour une installation hors ligne.
        Un schéma libre ici ferait de ce champ un point d'injection de script (OWASP A03), même
        si seul un administrateur l'écrit.
        """
        adresse = self.source_pyodide.strip()
        if not adresse:
            raise ReglagesInvalides("source_pyodide manquant")
        if not adresse.endswith("/"):
            raise ReglagesInvalides("source_pyodide doit finir par « / »")
        if not (adresse.startswith("https://") or adresse.startswith("/")):
            raise ReglagesInvalides("source_pyodide doit être une adresse https ou un chemin du site")

    def _verifier_bareme(self) -> None:
        for critere in self.bareme:
            if critere.poids < 0:
                raise ReglagesInvalides(f"barème : poids négatif pour « {critere.nom} »")
        total = sum(c.poids for c in self.bareme)
        if total != 100:
            raise ReglagesInvalides(f"barème : total {total} % au lieu de 100 %")

    def _verifier_rythmes(self) -> None:
        if not self.rythmes:
            raise ReglagesInvalides("il faut au moins un rythme de cohorte")
        codes = [r.code for r in self.rythmes]
        for code in codes:
            if codes.count(code) > 1:
                raise ReglagesInvalides(f"code de rythme « {code} » en double")

    @property
    def exercices(self) -> ReglagesExercices:
        """Réglages des exercices de la plateforme : ceux qu'un parcours applique s'il ne les redéfinit pas."""
        return ReglagesExercices(self.delai_exercices_minutes, self.tentatives_max, self.score_min)

    def rythme(self, code: str) -> Rythme:
        for r in self.rythmes:
            if r.code == code:
                return r
        raise ReglagesInvalides(f"rythme « {code} » inconnu : {[r.code for r in self.rythmes]}")
