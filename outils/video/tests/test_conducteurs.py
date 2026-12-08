"""Les conducteurs face caméra : le plan de tournage et le script doivent se répondre.

Un conducteur se lit face caméra, sous le nom du formateur. Deux dérives sont possibles, et les
deux coûtent une reprise de tournage :

* le plan annonce une capsule **visage** et aucun conducteur ne l'accompagne — c'est le jour de la
  prise qu'on s'en aperçoit ;
* un conducteur existe pour une capsule que le plan ne prévoit plus — on tourne pour rien.

Ces tests confrontent donc les deux sources ligne à ligne, plutôt que de faire confiance à une
relecture. Aucun n'écrit de `.docx` ailleurs que dans un dossier jetable.
"""
import os
import pathlib
import re
import sys
import tempfile
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import conducteurs  # noqa: E402

try:  # python-docx est un moteur de rendu, pas une dependance de ce qui decide
    import docx  # noqa: F401
    RENDU_POSSIBLE = True
except ImportError:  # pragma: no cover - vrai sur la chaine, faux sur le poste
    RENDU_POSSIBLE = False


RESSOURCES = RACINE.parents[1] / "docs" / "Ressources"

# Un plan par filière, et le nombre de capsules visage qu'il doit annoncer. Le compte est écrit
# ici plutôt que déduit : c'est le garde-fou de la lecture, et sans lui les deux tests suivants
# passeraient tranquillement sur un plan dont la regex ne reconnaît plus une seule ligne.
PLANS = {
    "plan-tournage-ia-agentique.md": 12,  # quatre parties, trois capsules visage chacune
    "plan-tournage-vibecoding.md": 3,     # partie I seule pour l'instant ; neuf parties à venir
}
# Une ligne de capsule visage : « | I.1.4 | titre | 6 min | **visage** | », et le même avec le
# préfixe de filière : « | VC.I.4.4 | … ». Le préfixe existe parce que les deux filières
# numérotent leurs parties en chiffres romains à partir de I, et que les clés vivent dans une
# seule table.
LIGNE_VISAGE = re.compile(
    r"^\|\s*((?:[A-Z]{2}\.)?[IVX]+\.[0-9J]+\.[0-9]+)\s*\|[^|]*\|[^|]*\|\s*\*\*visage\*\*")


def capsules_visage(*plans: str) -> set[str]:
    """Les numéros de capsules que les plans veulent face caméra."""
    return {m.group(1)
            for plan in (plans or tuple(PLANS))
            for ligne in (RESSOURCES / plan).read_text(encoding="utf-8").splitlines()
            if (m := LIGNE_VISAGE.match(ligne))}


def capsules_ecrites() -> set[str]:
    """Les numéros couverts par un conducteur. « I.1.1-suite » couvre I.1.1, comme « I.1.1 »."""
    return {cle.split("-")[0] for cle, *_ in conducteurs.CONDUCTEURS}


class TestLePlanEtLesConducteursSeRepondent(unittest.TestCase):
    def test_chaque_plan_annonce_le_nombre_de_capsules_visage_attendu(self):
        """Garde-fou de la lecture : si un compte bouge, les deux tests suivants perdent leur sens.

        Compté plan par plan, et non en bloc : une regex qui cesserait de reconnaître les lignes
        d'un seul des deux passerait inaperçue dans un total, l'autre plan comblant le compte.
        """
        for plan, attendu in PLANS.items():
            with self.subTest(plan):
                self.assertEqual(len(capsules_visage(plan)), attendu)

    def test_chaque_capsule_visage_a_son_conducteur(self):
        """Sans conducteur, la capsule se découvre le jour de la prise, prompteur vide."""
        manquantes = sorted(capsules_visage() - capsules_ecrites())
        self.assertEqual(manquantes, [], f"capsules visage sans conducteur : {manquantes}")

    def test_aucun_conducteur_ne_tourne_pour_rien(self):
        """Un conducteur sans ligne au plan, c'est une prise à jeter."""
        orphelins = sorted(capsules_ecrites() - capsules_visage())
        self.assertEqual(orphelins, [], f"conducteurs sans ligne au plan : {orphelins}")


class TestLaFormeDesConducteurs(unittest.TestCase):
    def test_chaque_conducteur_se_ferme_sur_le_generique(self):
        """La plaque de fin prend la suite : si on parle par-dessus, le montage est à refaire."""
        for cle, _, _, blocs in conducteurs.CONDUCTEURS:
            with self.subTest(cle):
                self.assertEqual(blocs[-1][1], [conducteurs.GENERIQUE])

    def test_une_ligne_porte_une_seule_phrase(self):
        """Au prompteur, l'œil saute à la ligne : deux phrases sur une ligne s'entendent coupées."""
        fin_de_phrase = re.compile(r"[.!?…»]\s+[A-ZÀÉÈÎÔÇ]")
        for cle, _, _, blocs in conducteurs.CONDUCTEURS:
            for _, lignes in blocs:
                for ligne in lignes:
                    if ligne in (conducteurs.SILENCE, conducteurs.GENERIQUE):
                        continue
                    with self.subTest(cle=cle, ligne=ligne):
                        self.assertIsNone(fin_de_phrase.search(ligne))

    def test_aucune_cle_en_double(self):
        cles = [cle for cle, *_ in conducteurs.CONDUCTEURS]
        self.assertEqual(sorted(cles), sorted(set(cles)))

    def test_la_duree_dite_est_annoncee(self):
        """Le débit est mesuré, pas estimé : une capsule qui déborde se voit avant d'être tournée."""
        for cle, _, _, blocs in conducteurs.CONDUCTEURS:
            with self.subTest(cle):
                self.assertGreater(conducteurs.mots_dits(blocs), 0)


class TestLaLigneDeCommande(unittest.TestCase):
    def test_un_drapeau_n_est_pas_pris_pour_un_dossier(self):
        """`--aide` créait un dossier nommé « --aide » et y écrivait les dix fichiers, sans un mot.

        Un chemin commence rarement par un tiret, et jamais ici : l'outil rend l'aide et s'arrête,
        plutôt que de semer des fichiers à un endroit que personne n'ira chercher.
        """
        for drapeau in ("--aide", "-h", "--help"):
            with self.subTest(drapeau), tempfile.TemporaryDirectory() as vide:
                # Dans un répertoire jetable : le test dit ce que l'appel crée, et non ce que le
                # dépôt contenait déjà.
                depart = os.getcwd()
                os.chdir(vide)
                try:
                    self.assertEqual(conducteurs.main([drapeau]), 0)
                    self.assertEqual(sorted(pathlib.Path(vide).iterdir()), [])
                finally:
                    os.chdir(depart)

    @unittest.skipUnless(RENDU_POSSIBLE, "python-docx absent : le rendu ne peut pas etre "
                         "exerce, mais tout ce qui decide l a ete au-dessus")
    def test_un_dossier_donne_recoit_les_deux_fichiers_par_conducteur(self):
        with tempfile.TemporaryDirectory() as dossier:
            self.assertEqual(conducteurs.main([dossier]), 0)
            rendus = sorted(p.name for p in pathlib.Path(dossier).iterdir())
            self.assertEqual(len(rendus), 2 * len(conducteurs.CONDUCTEURS))
            for cle, *_ in conducteurs.CONDUCTEURS:
                self.assertIn(cle + ".conducteur.docx", rendus)
                self.assertIn(cle + ".prompteur.html", rendus)


if __name__ == "__main__":
    unittest.main()
