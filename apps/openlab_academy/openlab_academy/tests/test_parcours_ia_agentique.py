"""Parcours de lancement « IA agentique » : fichier livré complet, gratuit, ouvert sur la cohorte, mis en avant."""
import unittest

from openlab_academy.domain.parcours import Parcours
from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

# Le parcours d'un bloc n'est plus semé : il vit dans `sources/`, d'où les quatre parties de la
# filière sont produites. Ses séances restent la référence, et ce fichier les garde ; mais le
# catalogue ne porte plus qu'une entrée pour cette matière. Voir `data/parcours/sources/LISEZ-MOI.md`.
SOURCES_DIR = PARCOURS_DIR / "sources"
TITRE = "IA agentique : comprendre, concevoir et maîtriser les agents IA"
RESUME = "Résumé de la séance"
ASTUCES = "Astuces pour retenir cette séance"
RESUME_PROJET = "Résumé du projet final"
ASTUCES_PROJET = "Astuces pour réussir le projet final"
SOURCES = "Sources de la séance"
# plancher d'illustration par séance : nombre de figures, et nombre de figures porteuses de sens
FIGURES_PAR_SEANCE = 6
PORTEUSES_PAR_SEANCE = 4
MODULES = [
    ("01", "Histoire de l'IA agentique, de 1966 à aujourd'hui"),
    ("02", "Les modèles de langage, de l'intérieur"),
    ("03", "Le prompting, pratiques qui tiennent à la mesure"),
    ("04", "Anatomie d'un agent IA"),
    ("05", "Tool calling et boucle d'agent"),
    ("06", "L'orchestrateur sans framework"),
    ("07", "Brancher un vrai modèle sur votre boucle"),
    ("08", "État, mémoire et reprise sur erreur"),
    ("09", "Mémoire longue et recherche documentaire"),
    ("10", "Les chaînes LangChain, et la recherche documentaire refaite avec le cadre"),
    ("11", "Le même orchestrateur avec LangGraph"),
    ("12", "CrewAI, PydanticAI et GenAI, puis le comparatif"),
    ("13", "MCP et interopérabilité"),
    ("14", "Architectures multi-agents et A2A"),
    ("15", "Sécurité, évaluation et observabilité"),
    ("16", "Empaqueter et déployer par pipeline"),
    ("17", "Exploiter l'agent en production"),
    ("18", "Brancher l'agent sur un système d'information réel"),
]


def _figures_et_tableaux(porteur):
    """Les légendes et les cellules : du texte lu par l'apprenant, au même titre que les paragraphes."""
    for f in porteur.figures:
        yield from (f.nom, f.legende)
    for t in porteur.tableaux:
        yield t.titre
        yield from t.entetes
        for ligne in t.lignes:
            yield from ligne


def _textes(p: Parcours):
    """Tout ce qu'un apprenant peut lire dans ce parcours, sans exception.

    La version d'origine s'arrêtait à `contenu`, `livrable`, `mise_en_situation` et aux quiz. Elle
    laissait donc dehors `travaux_pratiques` et surtout `cours` — le corps même des leçons, et de
    loin le plus gros du fichier. Un « TODO » ou des points de suspension oubliés dans un paragraphe
    de cours passaient au vert : le contrôle annonçait « aucun texte inachevé » en ne regardant
    qu'une petite part du texte. Les titres de section, les légendes de figure, les cellules de
    tableau et les extraits de code en font partie : tout cela s'affiche dans la leçon.
    """
    yield from (p.title, p.short_introduction, p.description, *p.tags)
    for bloc in p.blocs:
        yield bloc.title
        for m in bloc.modules:
            yield from (m.num, m.title, m.contenu, m.livrable, m.mise_en_situation,
                        m.travaux_pratiques)
            yield from _figures_et_tableaux(m)
            for section in m.cours:
                yield section.titre
                yield from section.paragraphes
                yield from _figures_et_tableaux(section)
                for extrait in section.extraits:
                    yield from (extrait.titre, extrait.langage, extrait.code)
            for q in m.quiz:
                yield from (q.enonce, q.explication, *q.options)
    c = p.capstone
    yield from (c.titre, c.contexte, *c.objectifs, *c.fonctionnalites, *c.stack, *c.criteres_acceptation,
                *c.exigences_specifiques, *c.livrables)


class TestParcoursIaAgentique(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trouves = [p for p in charger_dossier(SOURCES_DIR) if p.title == TITRE]

    def setUp(self):
        self.assertEqual(len(self.trouves), 1)
        self.p = self.trouves[0]
        self.assertIsInstance(self.p, Parcours)

    def test_cles_de_lancement(self):
        self.assertEqual((self.p.gratuit, self.p.acces_limite_a_la_cohorte, self.p.mise_en_avant), (True, True, True))

    def test_modules_dans_l_ordre(self):
        modules = [(m.num, m.title) for b in self.p.blocs for m in b.modules]
        self.assertEqual(modules, MODULES)

    def test_seuil_du_quiz(self):
        """Maquette « Agents IA Engineering » : six questions, et cinq bonnes réponses exigées.

        `score_min` vaut 100 par défaut dans la plateforme : sans la valeur posée sur la fiche, le
        LMS continuerait d'exiger les six, et le seuil de la maquette ne s'appliquerait pas."""
        self.assertEqual(self.p.questions_par_quiz, 6)
        self.assertEqual(self.p.score_min, 83)
        self.assertEqual(self.p.tentatives_max, 3)

    def test_exercices_et_fil_rouge(self):
        for m in (m for b in self.p.blocs for m in b.modules):
            with self.subTest(m.num):
                self.assertEqual(len(m.quiz), 6)
                self.assertTrue(m.mise_en_situation.strip())
                # le livrable porte le numéro de la séance : les séances se lisent dans l'ordre du dépôt
                self.assertTrue(m.livrable.startswith(f"Étape {int(m.num)} :"), m.livrable)
                for q in m.quiz:
                    self.assertEqual(len(q.options), 4)
                    self.assertEqual(len(q.bonnes), 1)

    def test_charge_et_capstone(self):
        self.assertEqual(self.p.portfolio, ())
        self.assertEqual(self.p.heures_par_module, 3)
        self.assertEqual(self.p.charge_horaire(), 3 * len(MODULES) + self.p.capstone.duree_h)
        self.assertEqual(self.p.capstone.titre, "Projet final et revue technique")

    def test_chaque_seance_se_termine_par_un_resume_puis_des_astuces(self):
        """Une séance se révise sans la relire : le résumé puis les astuces, toujours à la fin et dans
        cet ordre. Seules les sources peuvent suivre, parce qu'elles se consultent après coup."""
        for m in (m for b in self.p.blocs for m in b.modules):
            with self.subTest(m.num):
                titres = [s.titre for s in m.cours]
                self.assertEqual(titres.count(RESUME), 1, titres)
                self.assertEqual(titres.count(ASTUCES), 1, titres)
                self.assertEqual(titres.index(ASTUCES), titres.index(RESUME) + 1, titres)
                self.assertEqual([t for t in titres[titres.index(ASTUCES) + 1:] if t != SOURCES], [], titres)

    def test_le_projet_final_se_termine_lui_aussi_par_un_resume_puis_des_astuces(self):
        """Le capstone n'est pas une séance, mais il se révise de la même façon."""
        titres = [s.titre for s in self.p.capstone.cours]
        self.assertEqual(titres[-2:], [RESUME_PROJET, ASTUCES_PROJET], titres)

    def test_aucun_texte_inacheve(self):
        for texte in _textes(self.p):
            self.assertNotIn("TODO", texte)
            self.assertNotIn("…", texte)

    def test_chaque_seance_est_illustree_jusqu_au_plancher(self):
        """Une séance de trois heures sans schéma s'enseigne mal : le plancher est écrit ici.

        « Illustrée » ne veut pas dire « avec des photos » : une photo d'ouverture habille, elle
        n'explique rien. Le plancher compte donc deux choses, et la seconde est la vraie : le
        nombre de figures, et parmi elles le nombre de **figures qui portent du sens** — un schéma
        dessiné par la trousse, un graphique, ou une figure publiée rapportée du web.

        Le plancher est bas exprès. Il ne juge pas la qualité d'un schéma, ce qu'aucun test ne sait
        faire ; il attrape le seul défaut qu'une machine voit sûrement, la séance qu'on a écrite en
        texte et qu'on n'est jamais revenu illustrer.
        """
        for m in (m for b in self.p.blocs for m in b.modules):
            noms = [f.nom for f in m.figures] + [f.nom for s in m.cours for f in s.figures]
            # un .jpg est une photographie d'habillage ; le sens est porté par les schémas de la
            # trousse (.svg), les extraits de la maquette et les figures publiées (`dossier-`,
            # `source-`), qui sont des .png mais pas des photos
            porteuses = [n for n in noms
                         if n.endswith(".svg") or n.startswith(("source-", "dossier-"))]
            with self.subTest(m.num):
                self.assertGreaterEqual(len(noms), FIGURES_PAR_SEANCE, noms)
                self.assertGreaterEqual(len(porteuses), PORTEUSES_PAR_SEANCE, noms)

    def test_aucune_figure_n_est_posee_deux_fois_dans_la_meme_seance(self):
        """Le plancher ci-dessus se contourne en répétant une figure : il ne doit pas pouvoir."""
        for m in (m for b in self.p.blocs for m in b.modules):
            noms = [f.nom for f in m.figures] + [f.nom for s in m.cours for f in s.figures]
            with self.subTest(m.num):
                self.assertEqual(sorted(noms), sorted(set(noms)), noms)
