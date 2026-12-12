# -*- coding: utf-8 -*-
"""Chaque action tierce est figée sur un commit, pas sur une étiquette.

Une étiquette (`@v5`) ou une branche peut être redirigée en silence par le propriétaire de l'action,
ou par qui lui a volé ses accès : c'est ainsi que trivy-action et kics-github-action ont distribué du
code malveillant à leurs utilisateurs. Un SHA de 40 caractères ne bouge pas. Le commentaire qui le
suit garde la version lisible pour la personne qui met à jour.
"""
import pathlib
import re
import unittest

WORKFLOWS = pathlib.Path(__file__).resolve().parents[1] / "workflows"
USES = re.compile(r"^\s*-?\s*uses:\s*(\S+)(.*)$", re.M)
FIGEE = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")


def references() -> list[tuple[str, str, str]]:
    """(fichier, référence, reste de la ligne) de chaque `uses:` des workflows."""
    return [(f.name, ref, reste) for f in sorted(WORKFLOWS.glob("*.yml"))
            for ref, reste in USES.findall(f.read_text(encoding="utf-8"))]


class TestActionsFigees(unittest.TestCase):
    def test_les_workflows_utilisent_des_actions(self):
        self.assertTrue(references(), "aucun uses: trouvé : le motif ne lit plus les workflows")

    def test_chaque_action_tierce_est_figee_sur_un_sha(self):
        for fichier, ref, _ in references():
            if ref.startswith("./"):
                continue  # workflow du dépôt lui-même, versionné avec lui
            with self.subTest(fichier=fichier, ref=ref):
                self.assertRegex(ref, FIGEE, "figer sur le SHA complet du commit, suivi de « # vX.Y.Z »")

    def test_la_version_figee_reste_lisible(self):
        for fichier, ref, reste in references():
            if ref.startswith("./"):
                continue
            with self.subTest(fichier=fichier, ref=ref):
                self.assertRegex(reste, r"#\s*v\d+\.\d+\.\d+", "commentaire « # vX.Y.Z » manquant")


if __name__ == "__main__":
    unittest.main()
