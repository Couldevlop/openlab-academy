"""La filière : un ensemble ordonné de sous-parcours, vendu et présenté d'un bloc.

Les règles vérifiées ici ne sont pas des précautions de style. Une filière dont les rangs sautent
un numéro, ou en comptent deux fois le même, produit une page dont l'ordre dépend de l'ordre de
lecture des fichiers : l'apprenant ne voit pas la même progression d'une visite à l'autre. Et une
filière vide, ou qui référence un parcours absent, affiche une page de catalogue qui promet une
formation inexistante. Ces deux cas se détectent au chargement, pas en production.
"""
import unittest

from openlab_academy.domain.filiere import (Filiere, FiliereInvalide, Membre, TITRE_MAX,
                                            ordonner)


def _membres(nombre: int, depart: int = 1) -> tuple:
    return tuple(Membre(f"parcours-{r}", f"Sous-parcours {r}", r)
                 for r in range(depart, depart + nombre))


def _filiere(**remplacements) -> Filiere:
    champs = dict(cle="devops", titre="Parcours DevOps", introduction="Neuf sous-parcours.",
                  couverture="couverture-filiere-devops.svg", domaine="systeme",
                  teinte="Orange", membres=_membres(9))
    champs.update(remplacements)
    return Filiere(**champs)


class TestInvariants(unittest.TestCase):
    def test_une_filiere_bien_formee_passe(self):
        filiere = _filiere()
        self.assertEqual(filiere.cle, "devops")
        self.assertEqual(len(filiere.membres), 9)

    def test_une_filiere_sans_membre_est_refusee(self):
        """Une carte de catalogue qui n'ouvre sur rien est pire qu'une carte absente."""
        with self.assertRaises(FiliereInvalide):
            _filiere(membres=())

    def test_un_rang_en_double_est_refuse(self):
        doublon = _membres(2) + (Membre("parcours-x", "Doublon", 1),)
        with self.assertRaises(FiliereInvalide):
            _filiere(membres=doublon)

    def test_un_trou_dans_les_rangs_est_refuse(self):
        """Rangs 1, 2, 4 : le « 3 sur 4 » affiché serait faux, et un parcours manque."""
        troue = (Membre("a", "A", 1), Membre("b", "B", 2), Membre("c", "C", 4))
        with self.assertRaises(FiliereInvalide):
            _filiere(membres=troue)

    def test_les_rangs_commencent_a_un(self):
        with self.assertRaises(FiliereInvalide):
            _filiere(membres=_membres(3, depart=0))

    def test_un_parcours_cite_deux_fois_est_refuse(self):
        deux_fois = (Membre("a", "A", 1), Membre("a", "A", 2))
        with self.assertRaises(FiliereInvalide):
            _filiere(membres=deux_fois)

    def test_une_cle_non_sluggee_est_refusee(self):
        """La clé part dans une URL : elle n'accepte ni espace, ni accent, ni majuscule."""
        for mauvaise in ("Dev Ops", "devops/", "déviops", "DEVOPS", ""):
            with self.subTest(cle=mauvaise), self.assertRaises(FiliereInvalide):
                _filiere(cle=mauvaise)

    def test_un_titre_trop_long_est_refuse(self):
        with self.assertRaises(FiliereInvalide):
            _filiere(titre="F" * (TITRE_MAX + 1))

    def test_un_titre_vide_est_refuse(self):
        with self.assertRaises(FiliereInvalide):
            _filiere(titre="   ")

    def test_une_couverture_hors_charte_est_refusee(self):
        """Même règle que pour un parcours : un nom de fichier, pas un chemin ni une adresse."""
        for mauvaise in ("../secret.svg", "https://ailleurs/x.svg", "dossier/x.svg"):
            with self.subTest(couverture=mauvaise), self.assertRaises(FiliereInvalide):
                _filiere(couverture=mauvaise)


class TestOrdre(unittest.TestCase):
    def test_les_membres_sortent_tries_par_rang(self):
        melange = (Membre("c", "C", 3), Membre("a", "A", 1), Membre("b", "B", 2))
        self.assertEqual([m.cle for m in ordonner(melange)], ["a", "b", "c"])

    def test_la_filiere_expose_ses_membres_dans_l_ordre(self):
        filiere = _filiere(membres=(Membre("b", "B", 2), Membre("a", "A", 1)))
        self.assertEqual([m.rang for m in filiere.membres], [1, 2])

    def test_le_compte_est_celui_des_membres(self):
        self.assertEqual(_filiere(membres=_membres(4)).nombre, 4)


class TestRangLisible(unittest.TestCase):
    def test_le_rang_se_lit_sur_la_filiere(self):
        """« 3 sur 9 » doit venir des données : écrit à la main, il s'est périmé deux fois."""
        filiere = _filiere()
        self.assertEqual(filiere.rang_lisible(3), "3 sur 9")

    def test_un_rang_hors_filiere_est_refuse(self):
        with self.assertRaises(FiliereInvalide):
            _filiere().rang_lisible(99)


if __name__ == "__main__":
    unittest.main()
