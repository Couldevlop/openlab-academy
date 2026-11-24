"""Cas d'usage : publier les filières, sans toucher à Frappe.

Le dépôt est un port. Le faux dépôt de ce fichier enregistre les appels, ce qui permet d'éprouver
les décisions du cas d'usage — créer, mettre à jour, ignorer, et dans quel ordre inscrire les
membres — là où la suite du conteneur n'éprouverait que la persistance.
"""
import unittest

from openlab_academy.application.publier_filieres import PublierFilieres, Statut
from openlab_academy.domain.filiere import Filiere, Membre


def _filiere(cle="devops", membres=("a", "b", "c")) -> Filiere:
    return Filiere(cle=cle, titre=f"Parcours {cle}", introduction="Des sous-parcours.",
                   couverture="couverture-filiere-devops.svg", domaine="systeme",
                   teinte="Orange",
                   membres=tuple(Membre(m, m.upper(), r) for r, m in enumerate(membres, 1)))


class FauxDepot:
    def __init__(self, existantes=(), cours=None):
        self._existantes = dict(existantes)
        self._cours = cours if cours is not None else {"a": "cours-a", "b": "cours-b",
                                                       "c": "cours-c"}
        self.ecritures: list = []

    def trouver(self, cle):
        return self._existantes.get(cle)

    def cours_de(self, cles):
        return {c: self._cours[c] for c in cles if c in self._cours}

    def creer(self, filiere, cours):
        self.ecritures.append(("creer", filiere.cle, tuple(cours)))
        return f"PRG-{filiere.cle}"

    def remplacer(self, identifiant, filiere, cours):
        self.ecritures.append(("remplacer", identifiant, tuple(cours)))
        # Le dépôt réel renomme le document quand le titre a changé, parce que `LMS Program` se
        # nomme d'après son titre. Il rend donc l'identifiant à jour, et le faux dépôt imite ce
        # contrat : sinon la couverture irait se joindre à un document qui n'existe plus.
        return filiere.titre

    def joindre_couverture(self, identifiant, nom):
        self.ecritures.append(("couverture", identifiant, nom))


class TestPublication(unittest.TestCase):
    def test_une_filiere_absente_est_creee(self):
        depot = FauxDepot()
        resultat = PublierFilieres(depot, lambda _: None).executer([_filiere()])
        self.assertEqual(resultat, {"Parcours devops": Statut.CREE})
        self.assertEqual(depot.ecritures[0], ("creer", "devops", ("cours-a", "cours-b", "cours-c")))

    def test_une_filiere_connue_est_mise_a_jour(self):
        depot = FauxDepot(existantes={"devops": "PRG-0001"})
        resultat = PublierFilieres(depot, lambda _: None).executer([_filiere()])
        self.assertEqual(resultat, {"Parcours devops": Statut.MAJ})
        self.assertEqual(depot.ecritures[0][:2], ("remplacer", "PRG-0001"))

    def test_les_membres_partent_dans_l_ordre_des_rangs(self):
        """L'ordre est la seule chose que la filière ajoute à ses membres : il doit arriver intact."""
        depot = FauxDepot()
        inverse = _filiere(membres=("c", "b", "a"))
        PublierFilieres(depot, lambda _: None).executer([inverse])
        self.assertEqual(depot.ecritures[0][2], ("cours-c", "cours-b", "cours-a"))

    def test_la_couverture_est_jointe(self):
        depot = FauxDepot()
        PublierFilieres(depot, lambda _: None).executer([_filiere()])
        self.assertIn(("couverture", "PRG-devops", "couverture-filiere-devops.svg"),
                      depot.ecritures)

    def test_un_membre_non_publie_est_ignore_sans_faire_echouer(self):
        """Une filière en cours de rédaction se publie avec ce qui existe, et le journal le dit."""
        dit: list = []
        depot = FauxDepot(cours={"a": "cours-a"})
        resultat = PublierFilieres(depot, dit.append).executer([_filiere()])
        self.assertEqual(resultat, {"Parcours devops": Statut.CREE})
        self.assertEqual(depot.ecritures[0][2], ("cours-a",))
        self.assertTrue(any("b" in m and "c" in m for m in dit), dit)

    def test_une_filiere_sans_aucun_membre_publie_est_ignoree(self):
        depot = FauxDepot(cours={})
        resultat = PublierFilieres(depot, lambda _: None).executer([_filiere()])
        self.assertEqual(resultat, {"Parcours devops": Statut.IGNORE})
        self.assertEqual(depot.ecritures, [])

    def test_une_erreur_de_depot_ne_fait_pas_tomber_les_autres(self):
        class Casse(FauxDepot):
            def creer(self, filiere, cours):
                if filiere.cle == "casse":
                    raise RuntimeError("base indisponible")
                return super().creer(filiere, cours)

        depot = Casse()
        resultat = PublierFilieres(depot, lambda _: None).executer(
            [_filiere(cle="casse"), _filiere(cle="devops")])
        self.assertEqual(resultat["Parcours casse"], Statut.ECHEC)
        self.assertEqual(resultat["Parcours devops"], Statut.CREE)


if __name__ == "__main__":
    unittest.main()


class TestRenommage(unittest.TestCase):
    """Un titre changé dans le YAML doit se voir à l'écran.

    Le cas s'est présenté en vrai : la filière a été rebaptisée « Parcours DevOps » dans le YAML,
    le semis a répondu « mise à jour », et le site a continué d'afficher « Filière DevOps » pendant
    plusieurs semis. La cause est que `LMS Program` se nomme d'après son titre et que Frappe
    réaligne le titre sur le nom à chaque enregistrement : seul un renommage fait suivre. Ce test
    fixe le contrat qui rend la correction possible, à savoir que `remplacer` rend l'identifiant à
    jour, et que le cas d'usage s'en sert pour la suite.
    """

    def test_la_couverture_suit_l_identifiant_rendu_par_remplacer(self):
        depot = FauxDepot(existantes={"devops": "Ancien titre"})
        resultat = PublierFilieres(depot, lambda _: None).executer([_filiere()])

        self.assertEqual(resultat, {"Parcours devops": Statut.MAJ})
        self.assertEqual(depot.ecritures, [
            ("remplacer", "Ancien titre", ("cours-a", "cours-b", "cours-c")),
            # La couverture va sur le titre rendu par `remplacer`, pas sur l'ancien identifiant.
            ("couverture", "Parcours devops", "couverture-filiere-devops.svg"),
        ])
