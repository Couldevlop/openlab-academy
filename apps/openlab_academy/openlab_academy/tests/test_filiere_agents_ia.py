"""La filière « Agents IA » : quatre sous-parcours autonomes, et le projet final qui les traverse.

Le découpage est épinglé séance par séance. Une séance qui glisse d'une partie à l'autre casse une
progression et un jalon de projet sans rien casser dans le code : seul un test peut le dire. Les
titres et les numéros des séances sont donc comparés à ceux du parcours livré d'un bloc, ce qui
prouve aussi que le découpage ne perd ni ne renomme rien.

Chaque partie se suit et se certifie seule : elle est gratuite, ouverte sur sa cohorte, porte ses
trois heures par séance et se ferme sur un jalon rendu. Le projet final, lui, n'est pas quatre
projets : les trois premiers jalons déposent les pièces que la quatrième partie relit dans sa grille.
"""
import dataclasses
import unittest

from openlab_academy.domain.parcours import Bloc, Module, Parcours, valider_video
from openlab_academy.tests.fabriques import parcours as fabriquer, projet, question
from openlab_academy.infrastructure.filiere_source import FILIERES_DIR, charger_filieres
from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

CLE = "agents-ia"
RESUME_PROJET = "Résumé du projet final"
ASTUCES_PROJET = "Astuces pour réussir le projet final"
PROJET_FINAL = "Projet final et revue technique"
TITRE_BLOC = "IA agentique : comprendre, concevoir et maîtriser les agents IA"

# clé de fichier -> (titre affiché, séances, titre du jalon ou du projet final)
DECOUPAGE = (
    ("19-agents-ia-comprendre", "Agents IA I : comprendre et piloter un modèle de langage",
     ("01", "02", "03"), "Jalon I : le registre de prompts et le plafond de coût"),
    ("20-agents-ia-construire", "Agents IA II : construire un agent sans framework",
     ("04", "05", "06", "07", "08"), "Jalon II : l'agent complet, de la boucle à la reprise"),
    ("21-agents-ia-outiller", "Agents IA III : mémoire, documents, cadres et interopérabilité",
     ("09", "10", "11", "12", "13", "14"), "Jalon III : la recherche citée et le choix de cadre"),
    ("22-agents-ia-exploiter", "Agents IA IV : sécuriser, déployer et exploiter un agent",
     ("15", "16", "17", "18"), PROJET_FINAL),
)


SOURCES_DIR = PARCOURS_DIR / "sources"
SOURCE_BLOC = SOURCES_DIR / "06-ia-agentique.yaml"


def _par_cle() -> dict:
    return {f.stem: p for f, p in zip(sorted(PARCOURS_DIR.glob("*.yaml")), charger_dossier(PARCOURS_DIR))}


def _bloc():
    """Le parcours d'un bloc, chargé depuis `sources/`, qui n'est pas semé."""
    (parcours,) = charger_dossier(SOURCES_DIR)
    return parcours


class TestLeBlocNEstPlusUnParcoursDuCatalogue(unittest.TestCase):
    """Le même contenu ne peut pas s'offrir deux fois dans le catalogue.

    La consigne était de **réorganiser l'existant** en sous-parcours. Le découpage a bien été fait à
    partir de `06-ia-agentique.yaml`, mais ce fichier est resté dans le dossier semé : le catalogue
    a donc porté, côte à côte, « IA agentique » (19 leçons) et « Parcours Agents IA » (22 séances en
    quatre parties), pour la même matière. Deux cartes voisines, presque le même nom : on s'y trompe,
    et l'auteur du découpage s'y est trompé le premier.

    Le fichier d'un bloc redevient donc ce qu'il est : la **source** d'où les quatre parties sont
    produites, rangée dans `sources/`, que `charger_dossier` ne voit pas puisque son `glob` ne
    descend pas. La comparaison séance par séance continue de le lire, donc les quatre parties
    restent fidèles ; mais plus personne ne peut s'y inscrire.
    """

    def test_le_dossier_seme_ne_porte_plus_le_parcours_d_un_bloc(self):
        titres = [p.title for p in charger_dossier(PARCOURS_DIR)]
        self.assertNotIn(TITRE_BLOC, titres)

    def test_la_source_existe_toujours_et_se_charge(self):
        self.assertTrue(SOURCE_BLOC.exists(), "la source du découpage a disparu")
        self.assertEqual(_bloc().title, TITRE_BLOC)

    def test_le_lancement_s_ouvre_sur_les_quatre_parties_et_non_le_bloc(self):
        """La phase de lancement ne peut plus montrer un parcours que le semis ne publie pas.

        Elle ne laissait voir que « IA agentique », d'un seul bloc. Ce parcours parti du catalogue,
        elle aurait caché toute la filière : le pilote est donc la première partie, et les quatre
        parties sont exposées ensemble, sans quoi un apprenant verrait la partie I et rien après.
        """
        from openlab_academy.domain.reglages import TITRE_LANCEMENT, TITRES_AGENTS_IA, TITRES_LANCEMENT

        self.assertEqual(list(TITRES_AGENTS_IA), [titre for _, titre, *_ in DECOUPAGE])
        self.assertEqual(TITRES_LANCEMENT[:len(TITRES_AGENTS_IA)], TITRES_AGENTS_IA)
        self.assertEqual(TITRE_LANCEMENT, TITRES_LANCEMENT[0])

    def test_le_lancement_expose_les_trois_offres_au_complet(self):
        """Agents IA, Vibecoding et Initiation à l'IA, chacun avec toutes ses parties.

        La phase cache tout ce qu'elle n'énumère pas : un titre oublié ou renommé dans un fichier de
        parcours disparaîtrait d'un site neuf sans une erreur. La liste se compare donc au catalogue.
        """
        from openlab_academy.domain.reglages import TITRES_LANCEMENT

        attendus = [p.title for p in charger_dossier(PARCOURS_DIR)
                    if p.title.startswith(("Agents IA ", "Vibecoding ", "Initiation à l'IA"))]
        self.assertEqual(len(attendus), 15)
        self.assertCountEqual(TITRES_LANCEMENT, attendus)

    def test_le_catalogue_ne_porte_qu_une_entree_pour_cette_matiere(self):
        """Aucun parcours semé ne reprend le titre du bloc, même partiellement."""
        semes = [p.title for p in charger_dossier(PARCOURS_DIR)]
        self.assertEqual([t for t in semes if t.startswith("IA agentique")], [])


class TestDecoupage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.livres = _par_cle()
        cls.parties = [cls.livres[cle] for cle, *_ in DECOUPAGE]
        cls.bloc = _bloc()

    def seances(self, parcours: Parcours):
        return [(m.num, m.title) for b in parcours.blocs for m in b.modules]

    def test_les_quatre_parties_sont_livrees_et_titrees(self):
        for partie, (cle, titre, *_) in zip(self.parties, DECOUPAGE):
            with self.subTest(cle):
                self.assertIsInstance(partie, Parcours)
                self.assertEqual(partie.title, titre)

    def test_les_seances_sont_celles_du_parcours_entier_dans_le_meme_ordre(self):
        """Le découpage ne perd, ne renomme et ne réordonne aucune séance."""
        attendues = self.seances(self.bloc)
        reparties = [s for partie in self.parties for s in self.seances(partie)]
        self.assertEqual(reparties, attendues)

    def test_les_seances_sont_identiques_a_celles_du_parcours_entier(self):
        """Deux copies des mêmes dix-huit séances vivent dans le dépôt tant que le bloc est livré :
        celle-ci est la seule garantie qu'une correction faite d'un côté n'a pas été oubliée de l'autre.

        La vidéo est le seul champ qui ne se compare pas : son chemin commence par le dossier du
        sous-parcours (« 19-agents-ia-comprendre/s02-intro.mp4 »), et le bloc entier n'a pas de dossier
        à lui. Exiger l'égalité y obligerait à inventer une seconde adresse pour le même film, que la
        règle de nommage ne permet pas. Tout le reste du contenu continue de devoir coïncider.
        """
        sans_video = dataclasses.replace
        entier = [sans_video(m, video="") for b in self.bloc.blocs for m in b.modules]
        decoupees = [sans_video(m, video="") for partie in self.parties for b in partie.blocs
                     for m in b.modules]
        self.assertEqual(decoupees, entier)

    def test_chaque_partie_porte_les_seances_annoncees(self):
        for partie, (cle, _, nums, _) in zip(self.parties, DECOUPAGE):
            with self.subTest(cle):
                self.assertEqual([n for n, _ in self.seances(partie)], list(nums))

    def test_chaque_partie_se_suit_seule(self):
        """Autonome veut dire : au catalogue comme les autres, gratuite, ouverte sur sa cohorte."""
        for partie, (cle, *_) in zip(self.parties, DECOUPAGE):
            with self.subTest(cle):
                self.assertEqual((partie.gratuit, partie.acces_limite_a_la_cohorte), (True, True))
                self.assertEqual(partie.heures_par_module, 3)
                # le seuil de la maquette suit les séances dans chaque partie, qui se certifie seule
                self.assertEqual((partie.questions_par_quiz, partie.score_min), (6, 83))
                self.assertEqual(partie.portfolio, ())
                self.assertFalse(partie.mise_en_avant, "la carte mise en avant est celle de la filière")
                self.assertEqual(partie.domaine, "ia")

    def test_les_seances_gardent_leurs_epreuves(self):
        for partie, (cle, *_) in zip(self.parties, DECOUPAGE):
            for m in (m for b in partie.blocs for m in b.modules):
                with self.subTest(cle=cle, seance=m.num):
                    self.assertEqual(len(m.quiz), 6)
                    self.assertTrue(m.mise_en_situation.strip())
                    self.assertTrue(m.livrable.startswith(f"Étape {int(m.num)} :"), m.livrable)

    def test_chaque_partie_se_ferme_sur_un_rendu(self):
        for partie, (cle, _, _, rendu) in zip(self.parties, DECOUPAGE):
            with self.subTest(cle):
                self.assertEqual(partie.capstone.titre, rendu)
                self.assertEqual(partie.capstone.duree_h, 3)
                self.assertTrue(partie.capstone.livrables)
                titres = [s.titre for s in partie.capstone.cours]
                self.assertEqual(titres[-2:], [RESUME_PROJET, ASTUCES_PROJET], titres)

    def test_le_projet_final_traverse_les_quatre_parties(self):
        """Les trois jalons déposent les pièces, la quatrième partie porte le projet et sa grille."""
        jalons, final = self.parties[:3], self.parties[3]
        self.assertEqual(final.capstone.titre, PROJET_FINAL)
        for partie in jalons:
            with self.subTest(partie.title):
                self.assertTrue(partie.capstone.titre.startswith("Jalon "))
                self.assertIn("projet final", partie.capstone.contexte)

    def test_chaque_jalon_porte_un_bareme_qui_fait_cent(self):
        """Un jalon qui se rend seul se note seul : chaque partie I à III porte sa grille pondérée.

        Le total est vérifié parce qu'une grille qui ne fait pas cent se corrige au jugé, ce qui est
        exactement ce qu'une grille doit empêcher. La quatrième partie n'est pas concernée : elle
        porte le projet final, dont le barème sur cent est déjà celui de l'énoncé complet.
        """
        for partie in self.parties[:3]:
            grilles = [t for s in partie.capstone.cours for t in s.tableaux
                       if "Points" in t.entetes]
            with self.subTest(partie.capstone.titre[:20]):
                self.assertEqual(len(grilles), 1, "un jalon porte une grille, et une seule")
                (grille,) = grilles
                colonne = grille.entetes.index("Points")
                points = [int(ligne[colonne]) for ligne in grille.lignes]
                self.assertEqual(sum(points), 100, points)
                self.assertTrue(all(p > 0 for p in points), points)
                # une ligne à elle seule ne doit pas décider du jalon : au delà de 40 %, la grille
                # cesse d'être une grille et devient une condition unique déguisée
                self.assertLessEqual(max(points), 40, points)

    def test_le_projet_final_garde_le_bareme_de_l_enonce_complet(self):
        """La partie IV ne réécrit pas la grille : elle porte celle des huit domaines, sur cent."""
        final = self.parties[3].capstone
        grilles = [t for s in final.cours for t in s.tableaux if "Points" in t.entetes]
        self.assertEqual(len(grilles), 1)
        (grille,) = grilles
        colonne = grille.entetes.index("Points")
        self.assertEqual(sum(int(ligne[colonne]) for ligne in grille.lignes), 100)
        self.assertEqual(len(grille.lignes), 8)

    def test_charge_horaire_de_chaque_partie(self):
        for partie, (cle, _, nums, _) in zip(self.parties, DECOUPAGE):
            with self.subTest(cle):
                self.assertEqual(partie.charge_horaire(), 3 * len(nums) + 3)

    def test_aucun_texte_inacheve_dans_les_entetes_et_les_jalons(self):
        for partie in self.parties:
            c = partie.capstone
            for texte in (partie.title, partie.short_introduction, partie.description, *partie.tags,
                          c.titre, c.contexte, *c.objectifs, *c.fonctionnalites, *c.stack,
                          *c.criteres_acceptation, *c.exigences_specifiques, *c.livrables,
                          *(s.titre for s in c.cours), *(p for s in c.cours for p in s.paragraphes)):
                with self.subTest(texte[:40]):
                    self.assertNotIn("TODO", texte)
                    self.assertNotIn("…", texte)


class TestLaTailleVisee(unittest.TestCase):
    """Soixante-cinq séances de trois heures par partie : la taille décidée, éprouvée sur le domaine.

    Le découpage livré n'en porte encore que trois à six ; ce test ne les compte donc pas. Il répond à
    la seule question qui bloquerait la rédaction : une partie de cette taille passe-t-elle les règles
    du domaine, et la vidéo d'une soixante-cinquième séance a-t-elle un nom valide ? Les séances
    écrites s'ajoutent ensuite sans surprise, et le jour où une partie est complète, c'est ici que le
    compte de 65 est exigé.
    """

    SEANCES = 65

    def partie(self) -> Parcours:
        seances = tuple(Module(f"{n:02d}", f"Séance {n}", "contenu", f"Étape {n} : livrable",
                               quiz=tuple(question() for _ in range(5)), mise_en_situation="Cas pratique")
                        for n in range(1, self.SEANCES + 1))
        return fabriquer(blocs=(Bloc("Partie", seances),), portfolio=(), projets_attendus=0, heures_par_module=3,
                         questions_par_quiz=5,
                         capstone=projet(titre="Jalon", apres_module=None, duree_h=3))

    def test_une_partie_de_soixante_cinq_seances_est_un_parcours_valide(self):
        partie = self.partie()
        self.assertEqual([m.num for b in partie.blocs for m in b.modules][-1], "65")
        self.assertEqual(partie.heures_par_module, 3)

    def test_la_charge_horaire_d_une_partie_entiere(self):
        """195 h de séances, plus les trois heures du rendu de fin de partie."""
        self.assertEqual(self.partie().charge_horaire(), 3 * self.SEANCES + 3)

    def test_la_video_d_une_soixante_cinquieme_seance_porte_un_nom_valide(self):
        self.assertEqual(valider_video("19-agents-ia-comprendre/s65-intro.mp4"),
                         "19-agents-ia-comprendre/s65-intro.mp4")


class TestFiliere(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        livres = _par_cle()
        cls.filieres = {f.cle: f for f in charger_filieres(FILIERES_DIR, {c: p.title for c, p in livres.items()})}

    def test_la_filiere_porte_les_quatre_parties_dans_l_ordre(self):
        filiere = self.filieres[CLE]
        self.assertEqual([m.cle for m in filiere.membres], [cle for cle, *_ in DECOUPAGE])
        self.assertEqual([m.titre for m in filiere.membres], [titre for _, titre, *_ in DECOUPAGE])
        self.assertEqual(filiere.nombre, 4)
        self.assertEqual(filiere.rang_lisible(4), "4 sur 4")

    def test_les_quatre_parties_n_appartiennent_qu_a_cette_filiere(self):
        """Le chargeur refuse déjà un parcours rangé deux fois ; ici, c'est le découpage qui est vérifié."""
        ailleurs = {m.cle for cle, f in self.filieres.items() if cle != CLE for m in f.membres}
        self.assertEqual(ailleurs & {cle for cle, *_ in DECOUPAGE}, set())

    def test_le_parcours_entier_n_est_pas_membre_de_la_filiere(self):
        """La filière montre le contenu redécoupé, jamais le bloc de dix-huit séances en plus."""
        membres = {m.cle for f in self.filieres.values() for m in f.membres}
        self.assertNotIn("06-ia-agentique", membres)


if __name__ == "__main__":
    unittest.main()
