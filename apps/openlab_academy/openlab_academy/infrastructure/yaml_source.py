"""Adaptateur d'entrée : fichiers YAML de parcours -> entités du domaine."""
import pathlib
import re

import yaml

from openlab_academy.domain.grille import Grille, GrilleInvalide
from openlab_academy.domain.parcours import (Annonce, Bloc, BlocAnnonce, Evaluations, Extrait, Figure, Module,
                                             Niveau, Parcours, ParcoursInvalide, Projet, PromptModele, Question,
                                             Section, Tableau, valider_video)
from openlab_academy.domain.reglages import Reglages, ReglagesInvalides
from openlab_academy.domain.reglages_evaluation import Chaine

PARCOURS_DIR = pathlib.Path(__file__).parents[1] / "data" / "parcours"

# Une section de cours : tout le reste est une faute de frappe, et une faute de frappe qui passe
# fait disparaître du contenu sans bruit.
CLES_DE_SECTION = frozenset({"titre", "texte", "figures", "tableaux", "code", "prompts"})
CLES_DE_PROMPT = frozenset({"titre", "vague", "prompt", "resultat"})
_NOM_ARCHIVE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}\.zip")
_NOM_IMAGE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}\.(?:jpg|jpeg|png|webp|svg)")
_LISTES_PROJET = ("objectifs", "fonctionnalites", "stack", "criteres_acceptation", "livrables")
# Paramètres qu'un parcours peut surcharger : clé YAML -> champ du domaine Parcours
_PARAMETRES = {"projets_par_portfolio": "projets_attendus", "heures_par_module": "heures_par_module",
               "questions_par_quiz": "questions_par_quiz",
               "delai_exercices_minutes": "delai_exercices_minutes", "tentatives_max": "tentatives_max",
               "score_min": "score_min"}
# Délai d'exercices : 0 est une valeur, et non une absence (les exercices s'ouvrent avec la leçon, pour un
# parcours qui enchaîne cours et épreuve le même soir). Un parcours qui ne dit rien omet la clé, et le réglage
# de la plateforme s'applique ; la sentinelle « non réglé » (-1) n'appartient qu'à la base.
_MINIMUMS = {"delai_exercices_minutes": 0}


def _entier(valeur) -> bool:
    return isinstance(valeur, int) and not isinstance(valeur, bool)


class FormatInvalide(ValueError):
    """Fichier de parcours mal formé ou contraire aux invariants du domaine."""


class _Lecteur:
    def __init__(self, source: str, reglages: Reglages):
        self.source = source
        self.reglages = reglages

    def parametres(self, d: dict) -> dict:
        valeurs = {"projets_attendus": self.reglages.projets_par_portfolio,
                   "heures_par_module": self.reglages.heures_par_module,
                   "questions_par_quiz": self.reglages.questions_par_quiz,
                   "delai_exercices_minutes": self.reglages.delai_exercices_minutes,
                   "tentatives_max": self.reglages.tentatives_max,
                   "score_min": self.reglages.score_min}
        surcharges = d.get("parametres") or {}
        if not isinstance(surcharges, dict):
            raise FormatInvalide(f"{self.source}: parametres doit être un dictionnaire")
        for cle, valeur in surcharges.items():
            if cle not in _PARAMETRES:
                raise FormatInvalide(f"{self.source}: parametres.{cle} inconnu ({sorted(_PARAMETRES)})")
            if not _entier(valeur):
                raise FormatInvalide(f"{self.source}: parametres.{cle} doit être un entier")
            minimum = _MINIMUMS.get(cle)
            if minimum is not None and valeur < minimum:
                raise FormatInvalide(f"{self.source}: parametres.{cle} doit valoir au moins {minimum} "
                                     "(sans cette clé, le réglage de la plateforme s'applique)")
            valeurs[_PARAMETRES[cle]] = valeur
        return valeurs

    def evaluations(self, m: dict, chemin: str) -> Evaluations:
        """Pièces d'évaluation de la séance ; absente, la séance les porte toutes."""
        if "sans_exercices" in m:
            raise FormatInvalide(f"{self.source}: {chemin}sans_exercices n'existe plus, utilisez "
                                 f"evaluations: {Evaluations.AUCUNE.value}")
        valeur = m.get("evaluations")
        if valeur is None:
            return Evaluations.COMPLETES
        try:
            return Evaluations(str(valeur))
        except ValueError:
            raise FormatInvalide(f"{self.source}: {chemin}evaluations inconnu "
                                 f"{sorted(e.value for e in Evaluations)}") from None

    def booleen(self, d: dict, cle: str) -> bool:
        valeur = d.get(cle, False)
        if not isinstance(valeur, bool):
            raise FormatInvalide(f"{self.source}: {cle} doit être un booléen")
        return valeur

    def exiger(self, obj: dict, champ: str, chemin: str):
        valeur = obj.get(champ)
        if valeur in (None, "", []):
            raise FormatInvalide(f"{self.source}: {chemin}{champ} manquant")
        return valeur

    def textes(self, valeurs, chemin: str) -> tuple[str, ...]:
        for i, v in enumerate(valeurs):
            if not isinstance(v, str):
                raise FormatInvalide(f"{self.source}: {chemin}[{i}] doit être un texte (« : » non quoté ?)")
        return tuple(valeurs)

    def question(self, q, chemin: str) -> Question:
        if not isinstance(q, dict):
            raise FormatInvalide(f"{self.source}: {chemin} doit être une question (dictionnaire)")
        bonnes = self.exiger(q, "bonnes", chemin)
        if not isinstance(bonnes, list) or not all(_entier(b) for b in bonnes):
            raise FormatInvalide(f"{self.source}: {chemin}bonnes doit être une liste de numéros d'options")
        return Question(enonce=str(self.exiger(q, "question", chemin)),
                        options=self.textes(self.exiger(q, "options", chemin), f"{chemin}options"),
                        bonnes=tuple(bonnes), explication=str(self.exiger(q, "explication", chemin)))

    def grille(self, brut, chemin: str) -> Grille | None:
        """Clé facultative `grille:` : liste de critères (code, libelle, poids, niveaux[, description, controles])."""
        if brut is None:
            return None
        if not isinstance(brut, list):
            raise FormatInvalide(f"{self.source}: {chemin} doit être une liste de critères")
        try:
            return Grille.depuis_dict({"criteres": [self._critere(c, f"{chemin}[{i}]") for i, c in enumerate(brut)]})
        except GrilleInvalide as e:
            raise FormatInvalide(f"{self.source}: {chemin} invalide : {e}") from None

    def _critere(self, c, chemin: str) -> dict:
        if not isinstance(c, dict):
            raise FormatInvalide(f"{self.source}: {chemin} doit être un critère (dictionnaire)")
        niveaux = self.exiger(c, "niveaux", f"{chemin}.")
        if not isinstance(niveaux, list) or not all(isinstance(n, dict) and "libelle" in n for n in niveaux):
            raise FormatInvalide(f"{self.source}: {chemin}.niveaux doit être une liste de niveaux avec un libelle")
        if not _entier(c.get("poids")):
            raise FormatInvalide(f"{self.source}: {chemin}.poids doit être un entier")
        libelle = str(self.exiger(c, "libelle", f"{chemin}."))
        return {"code": str(self.exiger(c, "code", f"{chemin}.")), "libelle": libelle, "poids": c["poids"],
                "description": str(c.get("description") or libelle),
                "controles": self.textes(c.get("controles") or (), f"{chemin}.controles"),
                "niveaux": [{"libelle": str(n["libelle"]), "descripteur": str(n.get("descripteur") or n["libelle"]),
                             "points": n.get("points", i)} for i, n in enumerate(niveaux)]}

    def correction(self, brut, chemin: str) -> Chaine | None:
        """Clé facultative `correction:` : chaîne d'étapes propre à l'exercice (voir Chaine.depuis_dict)."""
        if brut is None:
            return None
        try:
            return Chaine.depuis_dict(brut)
        except ReglagesInvalides as e:
            raise FormatInvalide(f"{self.source}: {chemin} invalide : {e}") from None

    def archive(self, brut, chemin: str) -> str:
        """Clé facultative `archive:` : nom de fichier seul d'une archive à joindre à la leçon. Jamais un chemin
        (OWASP A01 : le fichier est lu dans le dossier des ressources de l'application, pas où le texte l'indique)."""
        if brut is None:
            return ""
        nom = str(brut)
        if not _NOM_ARCHIVE.fullmatch(nom):
            raise FormatInvalide(f"{self.source}: {chemin} doit être un nom de fichier .zip sans chemin")
        return nom

    def video(self, brut, chemin: str) -> str:
        """Clé facultative `video:` : vidéo d'une séance, affichée en tête de la leçon, vidéo
        d'introduction du parcours quand la clé est à la racine du fichier, ou vidéo du jalon quand
        elle est sur lui.

        La forme est tenue par le domaine (`valider_video`) : un chemin de l'atelier à la règle de
        nommage, ou une adresse https. Le fichier lui-même est contrôlé à la publication, pas ici."""
        if brut is None:
            return ""
        try:
            return valider_video(str(brut))
        except ParcoursInvalide as e:
            raise FormatInvalide(f"{self.source}: {chemin} : {e}") from None

    def atelier(self, brut, archive: str, chemin: str) -> bool:
        """Clé facultative `atelier:` : la séance s'exerce dans l'atelier de code du navigateur.

        Elle n'a de sens qu'avec une archive, puisque l'atelier ouvre les fichiers du dépôt du jour.
        """
        if brut is None:
            return False
        if not isinstance(brut, bool):
            raise FormatInvalide(f"{self.source}: {chemin} doit valoir true ou false")
        if brut and not archive:
            raise FormatInvalide(f"{self.source}: {chemin} demande une archive pour la séance")
        return brut

    def couverture(self, brut, chemin: str = "couverture") -> str:
        """Clé facultative `couverture:` : nom de fichier seul d'une image livrée avec l'application. Jamais un
        chemin (OWASP A01 : l'image est lue dans le dossier des ressources, pas où le texte l'indique)."""
        if brut is None:
            return ""
        nom = str(brut)
        if not _NOM_IMAGE.fullmatch(nom):
            raise FormatInvalide(f"{self.source}: {chemin} doit être un nom d'image sans chemin "
                                 "(.jpg, .jpeg, .png, .webp ou .svg)")
        return nom

    def _entrees(self, brut, chemin: str) -> list[dict]:
        """Une liste de dictionnaires, ou rien. Le message nomme la clé pour qu'un fichier de contenu se
        corrige sans ouvrir le code."""
        if brut is None:
            return []
        if not isinstance(brut, list) or any(not isinstance(e, dict) for e in brut):
            raise FormatInvalide(f"{self.source}: {chemin} doit être une liste de dictionnaires")
        return brut

    def _construire(self, fabrique, chemin: str, **champs):
        """Les invariants restent dans le domaine ; le lecteur se borne à situer l'erreur dans le fichier."""
        try:
            return fabrique(**champs)
        except ParcoursInvalide as e:
            raise FormatInvalide(f"{self.source}: {chemin} invalide : {e}") from None

    def figures(self, brut, chemin: str) -> tuple[Figure, ...]:
        return tuple(
            self._construire(Figure, f"{chemin}[{i}]", nom=str(f.get("nom") or ""),
                             legende=str(f.get("legende") or ""))
            for i, f in enumerate(self._entrees(brut, chemin)))

    def tableaux(self, brut, chemin: str) -> tuple[Tableau, ...]:
        resultat = []
        for i, t in enumerate(self._entrees(brut, chemin)):
            lignes = t.get("lignes")
            if not isinstance(lignes, list) or any(not isinstance(l, list) for l in lignes):
                raise FormatInvalide(f"{self.source}: {chemin}[{i}].lignes doit être une liste de listes")
            resultat.append(self._construire(
                Tableau, f"{chemin}[{i}]", titre=str(t.get("titre") or ""),
                entetes=tuple(str(c) for c in (t.get("entetes") or ())),
                lignes=tuple(tuple(str(c) for c in ligne) for ligne in lignes)))
        return tuple(resultat)

    def extraits(self, brut, chemin: str) -> tuple[Extrait, ...]:
        return tuple(
            self._construire(Extrait, f"{chemin}[{i}]", titre=str(e.get("titre") or ""),
                             langage=str(e.get("langage") or ""), code=str(e.get("source") or ""))
            for i, e in enumerate(self._entrees(brut, chemin)))

    def _refuser_inconnues(self, brut: dict, attendues: frozenset, ou: str) -> None:
        inconnues = sorted(set(brut) - attendues)
        if inconnues:
            raise FormatInvalide(f"{self.source}: {ou} porte des clés inconnues : "
                                 f"{', '.join(inconnues)} ; attendu {', '.join(sorted(attendues))}")

    def prompts(self, brut, chemin: str) -> tuple[PromptModele, ...]:
        """Clé facultative `prompts:` : les prompts écrits en entier, chacun avec la réponse obtenue."""
        resultat = []
        for i, p in enumerate(self._entrees(brut, chemin)):
            ou = f"{chemin}[{i}]"
            self._refuser_inconnues(p, CLES_DE_PROMPT, ou)
            resultat.append(self._construire(
                PromptModele, ou, **{cle: str(p.get(cle) or "").strip() for cle in CLES_DE_PROMPT}))
        return tuple(resultat)

    def sections(self, brut, chemin: str) -> tuple[Section, ...]:
        """Clé facultative `cours:` : le chapitre en sections titrées. Le texte d'une section se découpe en
        paragraphes sur les sauts de ligne, comme les travaux pratiques : un scalaire YAML replié (>-)
        réduit déjà une ligne vide à un simple saut."""
        resultat = []
        for i, s in enumerate(self._entrees(brut, chemin)):
            ou = f"{chemin}[{i}]"
            self._refuser_inconnues(s, CLES_DE_SECTION, ou)
            paragraphes = tuple(p.strip() for p in re.split(r"\n+", str(s.get("texte") or "")) if p.strip())
            resultat.append(self._construire(
                Section, ou, titre=str(s.get("titre") or ""), paragraphes=paragraphes,
                figures=self.figures(s.get("figures"), f"{ou}.figures"),
                tableaux=self.tableaux(s.get("tableaux"), f"{ou}.tableaux"),
                extraits=self.extraits(s.get("code"), f"{ou}.code"),
                prompts=self.prompts(s.get("prompts"), f"{ou}.prompts")))
        return tuple(resultat)

    def module(self, m: dict, chemin: str) -> Module:
        quiz = m.get("quiz") or []
        if not isinstance(quiz, list):
            raise FormatInvalide(f"{self.source}: {chemin}quiz doit être une liste de questions")
        evaluations = self.evaluations(m, chemin)
        archive = self.archive(m.get("archive"), f"{chemin}archive")
        video = self.video(m.get("video"), f"{chemin}video")
        # le livrable n'est exigé que des séances qui en portent un ; le domaine refuse celui qui traîne ailleurs
        livrable = self.exiger(m, "livrable", chemin) if evaluations.veut_livrable else m.get("livrable")
        return Module(*(str(self.exiger(m, c, chemin)) for c in ("num", "title", "contenu")), str(livrable or ""),
                      quiz=tuple(self.question(q, f"{chemin}quiz[{i}].") for i, q in enumerate(quiz)),
                      mise_en_situation=str(m.get("mise_en_situation") or ""),
                      evaluations=evaluations,
                      travaux_pratiques=str(m.get("travaux_pratiques") or ""),
                      archive=archive,
                      video=video,
                      atelier=self.atelier(m.get("atelier"), archive, f"{chemin}atelier"),
                      cours=self.sections(m.get("cours"), f"{chemin}cours"),
                      figures=self.figures(m.get("figures"), f"{chemin}figures"),
                      tableaux=self.tableaux(m.get("tableaux"), f"{chemin}tableaux"),
                      extraits=self.extraits(m.get("code"), f"{chemin}code"),
                      grille_cas=self.grille(m.get("grille_mise_en_situation"), f"{chemin}grille_mise_en_situation"),
                      correction_cas=self.correction(m.get("correction_mise_en_situation"),
                                                     f"{chemin}correction_mise_en_situation"),
                      grille_livrable=self.grille(m.get("grille_livrable"), f"{chemin}grille_livrable"),
                      correction_livrable=self.correction(m.get("correction_livrable"),
                                                          f"{chemin}correction_livrable"))

    def projet(self, p: dict, chemin: str, portfolio: bool) -> Projet:
        listes = {c: self.textes(self.exiger(p, c, chemin), f"{chemin}{c}") for c in _LISTES_PROJET}
        if "exigences_specifiques" not in p:
            raise FormatInvalide(f"{self.source}: {chemin}exigences_specifiques manquant")
        niveau = self.exiger(p, "niveau", chemin)
        try:
            niveau = Niveau(niveau)
        except ValueError:
            raise FormatInvalide(f"{self.source}: {chemin}niveau '{niveau}' inconnu") from None
        duree = self.exiger(p, "duree_h", chemin)
        if not _entier(duree):
            raise FormatInvalide(f"{self.source}: {chemin}duree_h doit être un entier")
        apres = p.get("apres_module")
        return Projet(
            titre=str(self.exiger(p, "titre", chemin)), duree_h=duree, niveau=niveau,
            contexte=str(self.exiger(p, "contexte", chemin)),
            exigences_specifiques=self.textes(p["exigences_specifiques"] or (), f"{chemin}exigences_specifiques"),
            apres_module=None if apres is None else str(apres),
            cours=self.sections(p.get("cours"), f"{chemin}cours"),
            figures=self.figures(p.get("figures"), f"{chemin}figures"),
            tableaux=self.tableaux(p.get("tableaux"), f"{chemin}tableaux"),
            extraits=self.extraits(p.get("code"), f"{chemin}code"),
            grille=self.grille(p.get("grille"), f"{chemin}grille"),
            correction=self.correction(p.get("correction"), f"{chemin}correction"),
            # Le domaine refuse cette cle sur un projet du portfolio : la regle de nommage n admet
            # qu un « jalon-intro.mp4 » par parcours, et le dernier publie gagnerait sans qu on sache
            # lequel. L erreur du domaine est traduite en FormatInvalide par `self.video`.
            video=self.video(p.get("video"), f"{chemin}video"), **listes,
        )

    def bloc_annonce(self, b, chemin: str) -> BlocAnnonce:
        if not isinstance(b, dict):
            raise FormatInvalide(f"{self.source}: {chemin} doit être un bloc (dictionnaire)")
        return BlocAnnonce(titre=str(self.exiger(b, "titre", f"{chemin}.")),
                           seances=self.textes(self.exiger(b, "seances", f"{chemin}."),
                                               f"{chemin}.seances"))

    def programme_annonce(self, valeurs) -> tuple[BlocAnnonce, ...]:
        """Le plan d'un parcours annoncé. Facultatif : son absence n'est pas une erreur."""
        if not valeurs:
            return ()
        if not isinstance(valeurs, list):
            raise FormatInvalide(f"{self.source}: programme doit être une liste de blocs")
        return tuple(self.bloc_annonce(b, f"programme[{i}]") for i, b in enumerate(valeurs))

    def annonce(self, d: dict) -> Annonce:
        return Annonce(
            title=str(self.exiger(d, "title", "")),
            short_introduction=str(self.exiger(d, "short_introduction", "")),
            description=str(self.exiger(d, "description", "")),
            tags=self.textes(d.get("tags") or (), "tags"), card_gradient=str(d.get("card_gradient", "Blue")),
            domaine=str(d.get("domaine", "")).strip(),
            couverture=self.couverture(d.get("couverture")),
            programme=self.programme_annonce(d.get("programme")),
        )

    def element(self, d) -> "Parcours | Annonce":
        if not isinstance(d, dict):
            raise FormatInvalide(f"{self.source}: le fichier doit contenir un parcours (dictionnaire)")
        statut = d.get("statut", "complet")
        if statut == "a_venir":
            return self.annonce(d)
        if statut != "complet":
            raise FormatInvalide(f"{self.source}: statut « {statut} » inconnu (complet | a_venir)")
        return self.parcours(d)

    def parcours(self, d) -> Parcours:
        blocs = tuple(
            Bloc(str(self.exiger(b, "title", f"blocs[{i}].")),
                 tuple(self.module(m, f"blocs[{i}].modules[{j}].")
                       for j, m in enumerate(self.exiger(b, "modules", f"blocs[{i}]."))))
            for i, b in enumerate(self.exiger(d, "blocs", "")))
        parametres = self.parametres(d)
        projets = self.exiger(d, "portfolio", "") if parametres["projets_attendus"] > 0 else d.get("portfolio") or ()
        portfolio = tuple(self.projet(p, f"portfolio[{k}].", True) for k, p in enumerate(projets))
        return Parcours(
            title=str(self.exiger(d, "title", "")),
            short_introduction=str(self.exiger(d, "short_introduction", "")),
            description=str(self.exiger(d, "description", "")),
            tags=self.textes(d.get("tags") or (), "tags"), card_gradient=str(d.get("card_gradient", "Blue")),
            domaine=str(d.get("domaine", "")).strip(),
            couverture=self.couverture(d.get("couverture")),
            video=self.video(d.get("video"), "video"),
            blocs=blocs, portfolio=portfolio,
            capstone=self.projet(self.exiger(d, "capstone", ""), "capstone.", False),
            gratuit=self.booleen(d, "gratuit"),
            acces_limite_a_la_cohorte=self.booleen(d, "acces_limite_a_la_cohorte"),
            mise_en_avant=self.booleen(d, "mise_en_avant"),
            progression_sequentielle=self.booleen(d, "progression_sequentielle"),
            **parametres,
        )


def depuis_dict(d, source: str, reglages: Reglages = Reglages()) -> Parcours | Annonce:
    try:
        return _Lecteur(source, reglages).element(d)
    except ParcoursInvalide as e:
        raise FormatInvalide(f"{source}: {e}") from e


class _CleEnDouble(yaml.constructor.ConstructorError):
    """Une clé déclarée deux fois, et rien d'autre.

    Une classe à elle, parce que `ConstructorError` est aussi ce que PyYAML lève devant un tag
    non sûr, `!!python/object/apply` en tête. Les attraper ensemble ferait passer une
    désérialisation refusée pour une faute de frappe, et le message cesserait de nommer le
    danger (OWASP A08). Les deux chemins restent donc distincts.
    """


class _SansDoublon(yaml.SafeLoader):
    """Le chargeur sûr, qui refuse en plus une clé déclarée deux fois dans le même bloc.

    YAML garde silencieusement la dernière valeur. Une section de cours qui déclarerait
    `figures` une seconde fois perdrait donc la première liste sans un mot : rien dans le rendu
    ne le signalerait, et le fichier resterait valide. Le cas s'est produit en posant une figure
    au dessus du texte d'une section qui en portait déjà. Un contenu perdu en silence coûte plus
    cher qu'un chargement refusé.
    """

    def construct_mapping(self, noeud, deep=False):  # noqa: N802  (signature de PyYAML)
        # Le contrôle porte sur le bloc **tel qu'il est écrit**, avant que PyYAML n'y verse les
        # ancres fusionnées : après fusion, une clé redéfinie par dessus un « << » est normale et
        # c'est la redéfinition qui doit gagner. La clé de fusion elle même n'est pas une clé du
        # bloc, c'est l'ordre d'y verser un autre bloc ; la lire comme une clé ordinaire refusait
        # tout document à ancre fusionnée, ce que PyYAML accepte depuis toujours.
        vues = set()
        for cle_noeud, _ in getattr(noeud, "value", ()):
            if getattr(cle_noeud, "tag", "") == "tag:yaml.org,2002:merge":
                continue
            try:
                cle = self.construct_object(cle_noeud, deep=deep)
                deja_vue = cle in vues
            except (TypeError, yaml.YAMLError):
                # Clé composite, non hachable, ou tag que le chargeur sûr refuse : PyYAML dit
                # mieux que nous ce qui ne va pas, et c'est lui qui lèvera.
                continue
            if deja_vue:
                raise _CleEnDouble(
                    None, None,
                    f"la clé « {cle} » est déclarée deux fois dans le même bloc ; YAML ne "
                    f"garderait que la dernière", cle_noeud.start_mark)
            vues.add(cle)
        return super().construct_mapping(noeud, deep)


def charger_dossier(dossier: pathlib.Path, reglages: Reglages = Reglages()) -> list[Parcours | Annonce]:
    lot = []
    for fichier in sorted(dossier.glob("*.yaml")):
        try:
            data = yaml.load(fichier.read_text(encoding="utf-8"), Loader=_SansDoublon)
        except _CleEnDouble as e:
            raise FormatInvalide(f"{fichier.name}: {e.problem}") from e
        except yaml.YAMLError as e:
            raise FormatInvalide(f"{fichier.name}: YAML invalide ou non sûr ({e.__class__.__name__})") from e
        lot.append(depuis_dict(data, fichier.name, reglages))
    return lot
