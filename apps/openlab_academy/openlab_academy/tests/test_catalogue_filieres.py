"""Le regroupement du catalogue : neuf cartes qui n'en font qu'une.

Fonction pure, cartes en entrée, cartes en sortie. C'est volontaire : le reste du catalogue parle
à la base, et ne s'éprouve donc que dans le conteneur. Le regroupement, lui, porte la décision
qu'un visiteur verra — combien de cartes, dans quel ordre, avec quel compte — et cette décision
doit pouvoir être mise en défaut sans base de données.
"""
import unittest

from openlab_academy.domain.filiere import Filiere, Membre
from openlab_academy.domain.etats import BIENTOT, LIBRE, OUVERTE, PREPARATION
from openlab_academy.www.regroupement import regrouper_par_filiere


def _filiere(cle="devops", membres=("a", "b", "c")) -> Filiere:
    return Filiere(cle=cle, titre="Parcours DevOps", introduction="Trois sous-parcours.",
                   couverture="couverture-filiere-devops.svg", domaine="systeme",
                   teinte="Orange",
                   membres=tuple(Membre(m, m.upper(), r) for r, m in enumerate(membres, 1)))


def _carte(nom, titre=None, **extra) -> dict:
    return {"name": nom, "title": titre or nom.upper(), "domaine_libelle": "Systèmes",
            "domaine_teinte": "#2890c8", "etat": OUVERTE,
            "etat_libelle": "Inscriptions ouvertes", "seances": 10, "prix": "", **extra}


class TestRegroupement(unittest.TestCase):
    def test_les_membres_cedent_la_place_a_une_carte_de_filiere(self):
        cartes = [_carte("a"), _carte("b"), _carte("c"), _carte("hors-filiere")]
        sortie = regrouper_par_filiere(cartes, [_filiere()], {"a": "a", "b": "b", "c": "c"})
        self.assertEqual(len(sortie), 2)
        titres = [c["title"] for c in sortie]
        self.assertIn("Parcours DevOps", titres)
        self.assertIn("HORS-FILIERE", titres)
        for membre in ("A", "B", "C"):
            self.assertNotIn(membre, titres)

    def test_la_carte_de_filiere_porte_son_compte_et_son_lien(self):
        sortie = regrouper_par_filiere([_carte("a"), _carte("b"), _carte("c")], [_filiere()],
                                       {"a": "a", "b": "b", "c": "c"})
        carte = next(c for c in sortie if c["title"] == "Parcours DevOps")
        self.assertEqual(carte["sous_parcours"], 3)
        self.assertEqual(carte["lien"], "/filiere/devops")
        self.assertTrue(carte["est_filiere"])
        self.assertEqual(carte["couverture"], "couverture-filiere-devops.svg")

    def test_la_carte_cumule_les_seances_de_ses_membres(self):
        """Le compte affiché doit être celui de la filière entière, sinon il sous-vend l'offre."""
        cartes = [_carte("a", seances=12), _carte("b", seances=10), _carte("c", seances=10)]
        sortie = regrouper_par_filiere(cartes, [_filiere()], {"a": "a", "b": "b", "c": "c"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertEqual(carte["seances"], 32)

    def test_la_carte_prend_la_place_du_premier_membre_rencontre(self):
        """L'ordre du catalogue est trié ailleurs ; le regroupement ne doit pas le bousculer."""
        cartes = [_carte("avant"), _carte("a"), _carte("b"), _carte("c"), _carte("apres")]
        sortie = regrouper_par_filiere(cartes, [_filiere()], {"a": "a", "b": "b", "c": "c"})
        self.assertEqual([c["title"] for c in sortie],
                         ["AVANT", "Parcours DevOps", "APRES"])

    def test_une_filiere_dont_aucun_membre_n_est_visible_ne_donne_pas_de_carte(self):
        """Parcours non publiés : la carte promettrait une page vide."""
        sortie = regrouper_par_filiere([_carte("hors-filiere")], [_filiere()], {})
        self.assertEqual([c["title"] for c in sortie], ["HORS-FILIERE"])

    def test_une_filiere_partiellement_visible_donne_une_carte_au_compte_reel(self):
        sortie = regrouper_par_filiere([_carte("a"), _carte("b")], [_filiere()],
                                       {"a": "a", "b": "b"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertEqual(carte["sous_parcours"], 2)

    def test_la_carte_porte_une_offre_meme_sans_prix(self):
        """Le gabarit de carte partagé lit `carte.offre.gratuit`, et Jinja lève sur un attribut
        absent. Une carte sans offre a rendu tout le catalogue inaccessible ; le pied se lit donc
        sur une offre neutre tant que la vente d'un bloc n'existe pas."""
        sortie = regrouper_par_filiere([_carte("a")], [_filiere()], {"a": "a"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertIn("offre", carte)
        self.assertFalse(carte["offre"]["gratuit"])

    def test_l_offre_est_ouverte_si_un_membre_l_est(self):
        cartes = [_carte("a", etat=BIENTOT), _carte("b", etat=OUVERTE)]
        sortie = regrouper_par_filiere(cartes, [_filiere()], {"a": "a", "b": "b"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertTrue(carte["offre"]["ouverte"])

    def test_sans_filiere_le_catalogue_est_inchange(self):
        cartes = [_carte("a"), _carte("b")]
        self.assertEqual(regrouper_par_filiere(cartes, [], {}), cartes)

    def test_l_etat_de_la_filiere_est_le_plus_avance_de_ses_membres(self):
        """Une filière dont un sous-parcours accueille des inscriptions est une filière où l'on
        peut entrer aujourd'hui : c'est cet état qu'elle annonce."""
        cartes = [_carte("a", etat=PREPARATION, etat_libelle="En préparation"),
                  _carte("b", etat=OUVERTE, etat_libelle="Inscriptions ouvertes"),
                  _carte("c", etat=BIENTOT, etat_libelle="Bientôt ouvert")]
        sortie = regrouper_par_filiere(cartes, [_filiere()], {"a": "a", "b": "b", "c": "c"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertEqual(carte["etat"], OUVERTE)
        self.assertEqual(carte["etat_libelle"], "Inscriptions ouvertes")

    def test_la_filiere_n_est_libre_que_si_tous_ses_membres_le_sont(self):
        """« Accès libre » sur une filière dont un seul sous-parcours est gratuit promettrait une
        gratuité que le visiteur ne trouverait pas au clic suivant."""
        melange = [_carte("a", etat=LIBRE, etat_libelle="Accès libre"),
                   _carte("b", etat=OUVERTE, etat_libelle="Inscriptions ouvertes"),
                   _carte("c", etat=BIENTOT, etat_libelle="Bientôt ouvert")]
        carte = next(c for c in regrouper_par_filiere(
            melange, [_filiere()], {"a": "a", "b": "b", "c": "c"}) if c["est_filiere"])
        self.assertEqual(carte["etat"], OUVERTE)
        self.assertFalse(carte["offre"]["gratuit"])

        tous = [_carte(n, etat=LIBRE, etat_libelle="Accès libre") for n in ("a", "b", "c")]
        carte = next(c for c in regrouper_par_filiere(
            tous, [_filiere()], {"a": "a", "b": "b", "c": "c"}) if c["est_filiere"])
        self.assertEqual(carte["etat"], LIBRE)
        self.assertTrue(carte["offre"]["gratuit"])

    def test_une_filiere_entierement_en_preparation_le_dit(self):
        cartes = [_carte(n, etat=PREPARATION, etat_libelle="En préparation")
                  for n in ("a", "b", "c")]
        carte = next(c for c in regrouper_par_filiere(
            cartes, [_filiere()], {"a": "a", "b": "b", "c": "c"}) if c["est_filiere"])
        self.assertEqual(carte["etat"], PREPARATION)
        self.assertFalse(carte["offre"]["ouverte"])

    def test_la_famille_est_celle_de_la_filiere_et_non_du_premier_membre(self):
        """La famille vient de la filière, résolue par l'appelant : la fonction reste pure."""
        sortie = regrouper_par_filiere([_carte("a", domaine_libelle="Autre")], [_filiere()],
                                       {"a": "a"},
                                       familles={"systeme": ("Systèmes", "#2890c8")})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertEqual(carte["domaine_libelle"], "Systèmes")
        self.assertEqual(carte["domaine_teinte"], "#2890c8")

    def test_sans_famille_connue_la_carte_herite_de_celle_du_premier_membre(self):
        """Une famille supprimée de l'administration ne doit pas vider la carte de sa couleur."""
        sortie = regrouper_par_filiere([_carte("a", domaine_libelle="Repli")], [_filiere()],
                                       {"a": "a"})
        carte = next(c for c in sortie if c["est_filiere"])
        self.assertEqual(carte["domaine_libelle"], "Repli")


if __name__ == "__main__":
    unittest.main()
