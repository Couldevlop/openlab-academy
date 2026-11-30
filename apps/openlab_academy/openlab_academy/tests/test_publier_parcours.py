import contextlib
import unittest

from openlab_academy.application.publier_parcours import PublierParcours, Statut
from openlab_academy.tests.fabriques import parcours


class DepotEnMemoire:
    """Implémentation réelle du port DepotCatalogue, en mémoire, avec transactions."""

    def __init__(self, inscrits=(), echoue_sur=(), travaux=()):
        self.cours: dict[str, object] = {}
        self.inscrits = set(inscrits)
        self.echoue_sur = set(echoue_sur)
        self.travaux = set(travaux)

    def trouver(self, titre):
        return titre if titre in self.cours else None

    def a_des_inscrits(self, cours_id):
        return cours_id in self.inscrits

    def a_des_travaux(self, cours_id):
        return cours_id in self.travaux

    def creer(self, p):
        self._ecrire(p)
        return p.title

    def remplacer(self, cours_id, p):
        self._ecrire(p)

    def completer(self, cours_id, p):
        self.completes = getattr(self, "completes", []) + [cours_id]

    def _ecrire(self, p):
        self.cours[p.title] = p
        if p.title in self.echoue_sur:
            raise RuntimeError("écriture impossible")

    @contextlib.contextmanager
    def unite_de_travail(self):
        instantane = dict(self.cours)
        try:
            yield
        except Exception:
            self.cours = instantane
            raise


class TestPublierParcours(unittest.TestCase):
    def setUp(self):
        self.journal = []

    def publier(self, depot, *lot, forcer=()):
        return PublierParcours(depot, self.journal.append).executer(lot, forcer=forcer)

    def test_creation_puis_mise_a_jour(self):
        depot = DepotEnMemoire()
        self.assertEqual(self.publier(depot, parcours()), {"T": Statut.CREE})
        nouveau = parcours(short_introduction="nouvelle")
        self.assertEqual(self.publier(depot, nouveau), {"T": Statut.MAJ})
        self.assertIs(depot.cours["T"], nouveau)

    def test_cours_avec_inscrits_jamais_modifie(self):
        depot = DepotEnMemoire(inscrits={"T"})
        original = parcours()
        depot.cours["T"] = original
        self.assertEqual(self.publier(depot, parcours(short_introduction="x")), {"T": Statut.IGNORE})
        self.assertIs(depot.cours["T"], original)
        self.assertIn("« T » a des inscrits", self.journal[0])
        self.assertEqual(depot.completes, ["T"])  # seules les grilles manquantes sont créées

    def test_republication_forcee_d_un_cours_avec_inscrits_mais_sans_travaux(self):
        """Une refonte de contenu doit pouvoir atteindre un parcours déjà ouvert.

        Le semis protège ce parcours, et c'est la bonne règle quand personne ne regarde. Mais une
        formation dont le contenu est refait et dont la cohorte est ouverte depuis deux jours resterait
        sinon figée sur sa première version, sans aucun moyen de la mettre à jour.
        """
        depot = DepotEnMemoire(inscrits={"T"})
        depot.cours["T"] = parcours()
        refonte = parcours(short_introduction="refonte")
        self.assertEqual(self.publier(depot, refonte, forcer={"T"}), {"T": Statut.MAJ})
        self.assertIs(depot.cours["T"], refonte)
        self.assertIn("Republication forcée", self.journal[0])

    def test_republication_forcee_refusee_quand_des_travaux_existent(self):
        """Forcer réécrit les séances, les quiz et les devoirs : des copies rendues y perdraient leur
        énoncé. Le travail d'un apprenant passe avant une refonte, et le refus est dit."""
        depot = DepotEnMemoire(inscrits={"T"}, travaux={"T"})
        original = parcours()
        depot.cours["T"] = original
        self.assertEqual(self.publier(depot, parcours(short_introduction="x"), forcer={"T"}),
                         {"T": Statut.IGNORE})
        self.assertIs(depot.cours["T"], original)
        self.assertIn("des travaux d'apprenants", self.journal[0])

    def test_forcer_ne_touche_que_les_titres_nommes(self):
        depot = DepotEnMemoire(inscrits={"A", "B"})
        depot.cours["A"], depot.cours["B"] = parcours(title="A"), parcours(title="B")
        statuts = self.publier(depot, parcours(title="A", short_introduction="x"),
                               parcours(title="B", short_introduction="x"), forcer={"A"})
        self.assertEqual(statuts, {"A": Statut.MAJ, "B": Statut.IGNORE})

    def test_echec_isole_et_annule(self):
        depot = DepotEnMemoire(echoue_sur={"KO"})
        statuts = self.publier(depot, parcours(title="KO"), parcours(title="OK"))
        self.assertEqual(statuts, {"KO": Statut.ECHEC, "OK": Statut.CREE})
        self.assertNotIn("KO", depot.cours)
        self.assertIn("OK", depot.cours)
        self.assertIn("« KO »", self.journal[0])
        self.assertIn("RuntimeError", self.journal[0])

    def test_statut_serialisable(self):
        self.assertEqual(Statut.CREE.value, "cree")
        self.assertEqual(str(Statut.ECHEC), "echec")
