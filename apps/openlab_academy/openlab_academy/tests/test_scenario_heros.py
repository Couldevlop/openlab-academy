"""Le code que l'accueil montre doit dire vrai.

La fenêtre du héros affiche une recherche « vibecodée », la faille qu'on y trouve et le correctif.
Une vitrine qui enseigne la sécurité ne peut pas montrer une faille qui n'en est pas une, ni un
correctif qui ne corrige rien : le scénario est donc exécuté ici, sur une vraie base SQLite.
"""
import json
import sqlite3
import unittest
from pathlib import Path

SCENARIO = Path(__file__).resolve().parents[1] / "public" / "site" / "scenario.json"
STOCK = [("Doliprane",), ("Amoxicilline",), ("Spasfon",)]


def _charger() -> dict:
    return json.loads(SCENARIO.read_text(encoding="utf-8"))


def _fonction(lignes: list[str]):
    """La fonction `chercher` décrite par ces lignes, branchée sur un stock de trois médicaments."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE medicament (nom TEXT)")
    db.executemany("INSERT INTO medicament VALUES (?)", STOCK)
    espace = {"db": db}
    exec("\n".join(lignes), espace)  # noqa: S102 — le scénario est un fichier du dépôt, pas une saisie
    return espace


class TestLeScenarioDuHeros(unittest.TestCase):
    def setUp(self):
        self.scenario = _charger()

    def _corrige(self) -> list[str]:
        s = self.scenario
        gardees = [ligne for i, ligne in enumerate(s["vulnerable"]) if i not in s["remplacees"]]
        return gardees + s["correctif"]

    def test_la_version_vibecodee_laisse_passer_l_injection(self):
        chercher = _fonction(self.scenario["vulnerable"])["chercher"]
        self.assertEqual(len(chercher(self.scenario["attaque"]).fetchall()), len(STOCK))

    def test_le_correctif_ferme_l_injection(self):
        chercher = _fonction(self._corrige())["chercher"]
        self.assertEqual(chercher(self.scenario["attaque"]).fetchall(), [])
        self.assertEqual(chercher("Doliprane").fetchall(), [("Doliprane",)])

    def test_les_tests_affiches_passent_sur_le_correctif(self):
        espace = _fonction(self._corrige() + self.scenario["tests"])
        noms = [n for n in espace if n.startswith("test_")]
        self.assertEqual(len(noms), 3)
        for nom in noms:
            espace[nom]()
        self.assertIn("3 tests passés", self.scenario["resultat"])

    def test_les_tests_affiches_echouent_sur_la_version_vibecodee(self):
        espace = _fonction(self.scenario["vulnerable"] + self.scenario["tests"])
        echecs = 0
        for nom in [n for n in espace if n.startswith("test_")]:
            try:
                espace[nom]()
            except AssertionError:
                echecs += 1
        self.assertGreaterEqual(echecs, 1)

    def test_la_ligne_fautive_est_celle_qui_construit_la_requete(self):
        fautive = self.scenario["vulnerable"][self.scenario["ligne_fautive"]]
        self.assertIn('f"', fautive)
        self.assertIn("SELECT", fautive)

    def test_l_alerte_montre_l_attaque_qui_est_eprouvee(self):
        self.assertIn(self.scenario["attaque"], self.scenario["alerte"])
