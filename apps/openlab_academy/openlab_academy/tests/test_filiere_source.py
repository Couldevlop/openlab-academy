"""Chargement des filières depuis le YAML livré.

L'ordre des sous-parcours vient de la **position** dans la liste `membres`, et non d'un rang écrit
à la main. C'est le seul choix qui rend un trou impossible : on ne peut pas oublier le numéro 4
d'une liste, alors qu'on peut très bien oublier d'écrire `rang: 4`. Le fichier de filière est donc
la seule source de l'ordre, et les fiches de parcours n'en savent rien.
"""
import pathlib
import tempfile
import unittest

from openlab_academy.domain.filiere import FiliereInvalide
from openlab_academy.infrastructure.filiere_source import (FILIERES_DIR, FiliereSourceInvalide,
                                                           charger_filieres)

FICHIER = """\
cle: devops
titre: Filière DevOps
introduction: Neuf sous-parcours autonomes.
couverture: couverture-filiere-devops.svg
domaine: systeme
teinte: Orange
membres:
  - 10-culture-devops-et-agilite
  - 11-systemes-et-reseaux
"""


class _Dossier:
    """Un dossier de filières jetable, pour n'éprouver que le chargeur."""

    def __enter__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.chemin = pathlib.Path(self._tmp.name)
        return self

    def __exit__(self, *_):
        self._tmp.cleanup()

    def ecrire(self, nom: str, contenu: str) -> None:
        (self.chemin / nom).write_text(contenu, encoding="utf-8")


def _titres() -> dict:
    return {"10-culture-devops-et-agilite": "Culture DevOps et méthodes agiles",
            "11-systemes-et-reseaux": "Systèmes et réseaux pour l'exploitation"}


class TestChargement(unittest.TestCase):
    def test_une_filiere_se_charge_avec_ses_membres_dans_l_ordre(self):
        with _Dossier() as d:
            d.ecrire("devops.yaml", FICHIER)
            filieres = charger_filieres(d.chemin, _titres())
        self.assertEqual(len(filieres), 1)
        filiere = filieres[0]
        self.assertEqual(filiere.cle, "devops")
        self.assertEqual([m.rang for m in filiere.membres], [1, 2])
        self.assertEqual(filiere.membres[0].cle, "10-culture-devops-et-agilite")
        self.assertEqual(filiere.membres[1].titre, "Systèmes et réseaux pour l'exploitation")

    def test_le_rang_suit_la_position_et_non_l_ordre_alphabetique(self):
        inverse = FICHIER.replace(
            "  - 10-culture-devops-et-agilite\n  - 11-systemes-et-reseaux\n",
            "  - 11-systemes-et-reseaux\n  - 10-culture-devops-et-agilite\n")
        with _Dossier() as d:
            d.ecrire("devops.yaml", inverse)
            filiere = charger_filieres(d.chemin, _titres())[0]
        self.assertEqual([m.cle for m in filiere.membres],
                         ["11-systemes-et-reseaux", "10-culture-devops-et-agilite"])

    def test_un_membre_inconnu_est_refuse(self):
        """Une filière qui cite un parcours absent afficherait une ligne morte."""
        with _Dossier() as d:
            d.ecrire("devops.yaml", FICHIER + "  - 99-parcours-fantome\n")
            with self.assertRaises(FiliereSourceInvalide) as leve:
                charger_filieres(d.chemin, _titres())
        self.assertIn("99-parcours-fantome", str(leve.exception))

    def test_un_yaml_casse_est_refuse_avec_le_nom_du_fichier(self):
        with _Dossier() as d:
            d.ecrire("devops.yaml", "membres: [a, b\n")
            with self.assertRaises(FiliereSourceInvalide) as leve:
                charger_filieres(d.chemin, _titres())
        self.assertIn("devops.yaml", str(leve.exception))

    def test_un_champ_manquant_est_refuse(self):
        for champ in ("cle", "titre", "couverture", "membres"):
            tronque = "\n".join(l for l in FICHIER.splitlines()
                                if not l.startswith(f"{champ}:")) + "\n"
            with self.subTest(champ=champ), _Dossier() as d:
                d.ecrire("devops.yaml", tronque)
                with self.assertRaises((FiliereSourceInvalide, FiliereInvalide)):
                    charger_filieres(d.chemin, _titres())

    def test_un_dossier_vide_ne_donne_aucune_filiere(self):
        """Une plateforme sans filière reste une plateforme valide."""
        with _Dossier() as d:
            self.assertEqual(charger_filieres(d.chemin, _titres()), [])

    def test_deux_filieres_ne_peuvent_pas_partager_une_cle(self):
        with _Dossier() as d:
            d.ecrire("devops.yaml", FICHIER)
            d.ecrire("autre.yaml", FICHIER)
            with self.assertRaises(FiliereSourceInvalide):
                charger_filieres(d.chemin, _titres())

    def test_un_parcours_ne_peut_appartenir_qu_a_une_filiere(self):
        """Sinon le catalogue ne saurait pas sous quelle carte le ranger."""
        seconde = FICHIER.replace("cle: devops", "cle: autre").replace(
            "titre: Filière DevOps", "titre: Autre filière")
        with _Dossier() as d:
            d.ecrire("devops.yaml", FICHIER)
            d.ecrire("autre.yaml", seconde)
            with self.assertRaises(FiliereSourceInvalide) as leve:
                charger_filieres(d.chemin, _titres())
        self.assertIn("10-culture-devops-et-agilite", str(leve.exception))


class TestFilieresLivrees(unittest.TestCase):
    """Le contenu réellement livré, chargé par le vrai chargeur."""

    def test_le_dossier_livre_se_charge(self):
        from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier
        titres = {f.stem: p.title
                  for f, p in zip(sorted(PARCOURS_DIR.glob("*.yaml")),
                                  charger_dossier(PARCOURS_DIR))}
        filieres = charger_filieres(FILIERES_DIR, titres)
        self.assertEqual([f.cle for f in filieres], ["agents-ia", "devops", "vibecoding"])
        self.assertEqual([f.nombre for f in filieres], [4, 9, 10])
        self.assertEqual(filieres[1].rang_lisible(9), "9 sur 9")
        self.assertEqual(filieres[2].rang_lisible(10), "10 sur 10")


if __name__ == "__main__":
    unittest.main()
