"""Les tâches planifiées vues de l'écran d'administration : décidées sans serveur, donc éprouvées sans site."""
import unittest

from openlab_academy import hooks
from openlab_academy.domain.taches import TACHES, TacheInconnue, statut, tache


def methodes_planifiees() -> set[str]:
    """Toutes les méthodes que `hooks.scheduler_events` confie au planificateur, quelle que soit leur fréquence."""
    vues: set[str] = set()
    for frequence, valeur in hooks.scheduler_events.items():
        listes = valeur.values() if frequence == "cron" else [valeur]
        for liste in listes:
            vues.update(liste)
    return vues


class TestLeCatalogue(unittest.TestCase):
    def test_il_nomme_toutes_les_taches_planifiees_et_rien_d_autre(self):
        """Une tâche ajoutée aux hooks sans entrer ici serait invisible à l'écran ; une tâche du catalogue
        absente des hooks offrirait un bouton « Lancer » sur une méthode que rien ne planifie."""
        self.assertEqual({t.methode for t in TACHES}, methodes_planifiees())

    def test_chaque_tache_se_lit_en_francais(self):
        for t in TACHES:
            with self.subTest(methode=t.methode):
                self.assertTrue(t.libelle and t.role and t.frequence)

    def test_une_tache_se_retrouve_par_sa_methode(self):
        premiere = TACHES[0]
        self.assertIs(tache(premiere.methode), premiere)

    def test_une_methode_hors_catalogue_est_refusee(self):
        """Le bouton « Lancer » ne doit jamais devenir un moyen d'exécuter n'importe quelle fonction."""
        for intrus in ("frappe.utils.backups.new_backup", "", "openlab_academy.entrypoints.seed.run"):
            with self.subTest(intrus=intrus), self.assertRaises(TacheInconnue):
                tache(intrus)


class TestLeStatut(unittest.TestCase):
    def test_le_journal_de_frappe_se_lit_en_toutes_lettres(self):
        self.assertEqual(statut("Complete"), "reussie")
        self.assertEqual(statut("Failed"), "echec")
        self.assertEqual(statut("Start"), "en_cours")

    def test_sans_journal_la_tache_n_a_jamais_tourne(self):
        self.assertEqual(statut(None), "jamais")
        self.assertEqual(statut(""), "jamais")

    def test_un_statut_inattendu_n_est_pas_pris_pour_une_reussite(self):
        self.assertEqual(statut("Queued"), "inconnu")
