"""Règles d'une demande d'inscription : ce qu'on accepte d'enregistrer, et ce qu'on refuse.

Deux règles portent tout le reste.

La première est la normalisation de l'adresse. « Awa@Exemple.CI » et « awa@exemple.ci » sont la
même personne, et si on ne le dit pas ici, deux comptes naissent pour elle — un à la demande, un à
la confirmation suivante. La comparaison se fait donc toujours sur la forme normalisée, jamais sur
ce que le visiteur a tapé.

La seconde est que la recevabilité se revérifie **à la confirmation**, et pas seulement à la
réception. Trente jours peuvent séparer les deux : la fenêtre d'inscription a pu se refermer, et un
clic sur un lien vieux d'un mois ne doit pas ouvrir une porte qui s'est fermée entre-temps.
"""
import datetime
import unittest

from openlab_academy.domain.demande_inscription import (Demande, DemandeInvalide, Statut,
                                                        adresse_normalisee, nom_valide, recevable)

AUJOURD_HUI = datetime.date(2026, 11, 23)


def _demande(statut: Statut = Statut.RECUE,
             recue_le: datetime.date = AUJOURD_HUI) -> Demande:
    return Demande(parcours="python-pour-la-data", nom="Kone", courriel="awa@exemple.ci",
                   telephone="+2250700000000", statut=statut, recue_le=recue_le)


class TestAdresse(unittest.TestCase):
    def test_une_adresse_est_comparee_sans_casse_ni_espaces(self):
        self.assertEqual(adresse_normalisee("  Awa@Exemple.CI "), "awa@exemple.ci")

    def test_une_adresse_sans_arobase_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            adresse_normalisee("awa.exemple.ci")

    def test_une_adresse_vide_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            adresse_normalisee("   ")


class TestNom(unittest.TestCase):
    def test_un_nom_est_debarrasse_de_ses_espaces(self):
        self.assertEqual(nom_valide("  Kone  "), "Kone")

    def test_un_nom_vide_est_refuse(self):
        with self.assertRaises(DemandeInvalide):
            nom_valide("  ")

    def test_un_nom_demesure_est_refuse(self):
        with self.assertRaises(DemandeInvalide):
            nom_valide("K" * 141)


class TestRecevabilite(unittest.TestCase):
    def test_une_demande_du_jour_pendant_les_inscriptions_passe(self):
        recevable(_demande(), inscriptions_ouvertes=True, aujourd_hui=AUJOURD_HUI,
                  jours_de_validite=30)

    def test_une_demande_recue_pendant_une_suspension_est_refusee(self):
        with self.assertRaises(DemandeInvalide):
            recevable(_demande(), inscriptions_ouvertes=False, aujourd_hui=AUJOURD_HUI,
                      jours_de_validite=30)

    def test_une_demande_passee_de_trente_jours_est_expiree(self):
        vieille = _demande(recue_le=datetime.date(2026, 10, 1))
        with self.assertRaises(DemandeInvalide) as e:
            recevable(vieille, inscriptions_ouvertes=True, aujourd_hui=AUJOURD_HUI,
                      jours_de_validite=30)
        self.assertIn("expir", str(e.exception).lower())

    def test_une_demande_du_dernier_jour_de_validite_passe_encore(self):
        limite = _demande(recue_le=AUJOURD_HUI - datetime.timedelta(days=30))
        recevable(limite, inscriptions_ouvertes=True, aujourd_hui=AUJOURD_HUI,
                  jours_de_validite=30)

    def test_une_demande_deja_confirmee_ne_se_confirme_pas_deux_fois(self):
        with self.assertRaises(DemandeInvalide):
            recevable(_demande(statut=Statut.CONFIRMEE), inscriptions_ouvertes=True,
                      aujourd_hui=AUJOURD_HUI, jours_de_validite=30)

    def test_une_demande_refusee_ne_se_rouvre_pas(self):
        with self.assertRaises(DemandeInvalide):
            recevable(_demande(statut=Statut.REFUSEE), inscriptions_ouvertes=True,
                      aujourd_hui=AUJOURD_HUI, jours_de_validite=30)


if __name__ == "__main__":
    unittest.main()
