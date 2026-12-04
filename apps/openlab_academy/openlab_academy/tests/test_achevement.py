"""Cas d'usage : une séance ne se déclare achevée que si tout ce qu'elle porte est fait.

Le LMS sait déjà enchaîner les leçons dans l'ordre : son réglage `enforce_lesson_completion`
verrouille la suivante tant que la précédente n'est pas « Complete », et il le tient côté serveur.
Ce qu'il ne sait pas, c'est **exiger** : il écrit « Complete » dès que l'apprenant clique sur
« terminé », quel que soit son quiz et son livrable.

C'est ce clic qu'on intercepte. Si le quiz n'est pas réussi au score exigé ou si le livrable n'est
pas déposé, la progression ne s'écrit pas — et le verrou natif, qui ne lit que cette progression,
garde la leçon suivante fermée sans qu'on ait à la fermer nous-mêmes.

**L'avis n'est pas de ce lot.** Il ne ferme pas la séance : l'apprenant la termine et l'envoie
normalement. C'est l'ouverture de la séance *suivante* qu'il ferme, et c'est là qu'on le demande.

Rien ici ne touche Frappe : le dépôt est un double.
"""
import unittest

from openlab_academy.application.achevement import (AutoriserAchevement, DepotProgression,
                                                   seance_a_noter, seance_suivante)
from openlab_academy.domain.parcours import Evaluations
from openlab_academy.domain.progression import AVIS, LIVRABLE, QUIZ, SeanceVerrouillee


class DepotDouble(DepotProgression):
    def __init__(self, evaluations=Evaluations.COMPLETES, quiz=None, livrable=False, avis=False):
        self._evaluations, self._quiz, self._livrable, self._avis = evaluations, quiz, livrable, avis

    def evaluations_de(self, lecon):
        return self._evaluations

    def meilleur_score(self, apprenant, lecon):
        return self._quiz

    def livrable_depose(self, apprenant, lecon):
        return self._livrable

    def avis_depose(self, apprenant, lecon):
        return self._avis


class TestLeClicSurTermine(unittest.TestCase):
    def test_tout_fait_passe(self):
        AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=True), score_min=100).executer("a", "l")

    def test_quiz_insuffisant_refuse(self):
        depot = DepotDouble(quiz=80, livrable=True, avis=True)
        with self.assertRaises(SeanceVerrouillee) as refus:
            AutoriserAchevement(depot, score_min=100).executer("a", "l")
        self.assertIn("quiz", str(refus.exception).lower())

    def test_quiz_jamais_tente_refuse(self):
        depot = DepotDouble(quiz=None, livrable=True, avis=True)
        with self.assertRaises(SeanceVerrouillee):
            AutoriserAchevement(depot, score_min=100).executer("a", "l")

    def test_le_score_exige_vient_du_reglage(self):
        """80 % passe si le réglage dit 80 : rien n'est écrit en dur."""
        AutoriserAchevement(DepotDouble(quiz=80, livrable=True, avis=True), score_min=80).executer("a", "l")

    def test_livrable_non_depose_refuse(self):
        with self.assertRaises(SeanceVerrouillee) as refus:
            AutoriserAchevement(DepotDouble(quiz=100, livrable=False, avis=True), score_min=100).executer("a", "l")
        self.assertIn("livrable", str(refus.exception).lower())

    def test_la_note_du_livrable_n_est_pas_demandee(self):
        """Le dépôt suffit : le dépôt double n'expose même pas de note."""
        AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=True), score_min=100).executer("a", "l")

    def test_l_avis_manquant_n_empeche_pas_de_terminer(self):
        """Le travail est fait : la séance se termine et s'envoie. L'avis se demande au passage suivant."""
        AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=False), score_min=100).executer("a", "l")

    def test_l_avis_manquant_ferme_la_seance_suivante(self):
        autorisation = AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=False), score_min=100)
        self.assertTrue(autorisation.avis_manquant("a", "l"))
        with self.assertRaises(SeanceVerrouillee) as refus:
            autorisation.exiger_avis("a", "l")
        self.assertIn("avis", str(refus.exception).lower())

    def test_l_avis_donne_ouvre_la_suivante(self):
        autorisation = AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=True), score_min=100)
        self.assertFalse(autorisation.avis_manquant("a", "l"))
        autorisation.exiger_avis("a", "l")  # ne lève pas

    def test_seance_de_quiz_seul_n_attend_pas_de_livrable(self):
        depot = DepotDouble(evaluations=Evaluations.QUIZ, quiz=100, livrable=False, avis=True)
        AutoriserAchevement(depot, score_min=100).executer("a", "l")

    def test_seance_sans_evaluation_se_termine_du_seul_clic(self):
        """Rien à rendre : le clic *est* la lecture, et il suffit. L'avis viendra au passage suivant."""
        depot = DepotDouble(evaluations=Evaluations.AUCUNE, quiz=None, livrable=False, avis=False)
        AutoriserAchevement(depot, score_min=100).executer("a", "l")


class TestCeQuiManque(unittest.TestCase):
    """Le détail sert au bouton et au popup : le navigateur doit savoir quoi allumer."""

    def test_le_travail_restant_est_rendu_dans_l_ordre(self):
        etat = AutoriserAchevement(DepotDouble(quiz=0, livrable=False, avis=False), score_min=100).manques("a", "l")
        self.assertEqual(etat, (QUIZ, LIVRABLE, AVIS))

    def test_travail_fini_ne_laisse_que_l_avis(self):
        etat = AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=False), score_min=100).manques("a", "l")
        self.assertEqual(etat, (AVIS,))

    def test_le_travail_restant_ignore_l_avis(self):
        """Ce que le refus de « terminé » doit nommer : le travail seul, jamais la note."""
        autorisation = AutoriserAchevement(DepotDouble(quiz=0, livrable=False, avis=False), score_min=100)
        self.assertEqual(autorisation.travail_manquant("a", "l"), (QUIZ, LIVRABLE))

    def test_rien_ne_manque_au_travail_quand_il_est_fait(self):
        autorisation = AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=False), score_min=100)
        self.assertEqual(autorisation.travail_manquant("a", "l"), ())

    def test_rien_ne_manque_quand_tout_est_fait(self):
        etat = AutoriserAchevement(DepotDouble(quiz=100, livrable=True, avis=True), score_min=100).manques("a", "l")
        self.assertEqual(etat, ())


class TestLaSeanceDontOnDemandeLAvis(unittest.TestCase):
    """Ouvrir une séance demande l'avis de celle qui la précède — si elle est achevée.

    Pas de celle qu'on ouvre : on ne note pas une leçon qu'on n'a pas vue. Et pas non plus d'une
    précédente inachevée : le verrou natif la tient déjà fermée, et deux refus pour un même fait
    donneraient deux messages contradictoires.
    """

    ORDRE = ("l1", "l2", "l3")

    def test_la_precedente_achevee_est_celle_a_noter(self):
        self.assertEqual(seance_a_noter(self.ORDRE, {"l1"}, "l2"), "l1")

    def test_la_premiere_seance_n_en_a_aucune_avant_elle(self):
        self.assertIsNone(seance_a_noter(self.ORDRE, set(), "l1"))

    def test_une_precedente_inachevee_ne_se_note_pas(self):
        """Le verrou natif ferme déjà la suite : on ne redouble pas son refus."""
        self.assertIsNone(seance_a_noter(self.ORDRE, set(), "l2"))

    def test_une_seance_hors_du_parcours_ne_demande_rien(self):
        self.assertIsNone(seance_a_noter(self.ORDRE, {"l1"}, "ailleurs"))

    def test_un_parcours_sans_ordre_ne_demande_rien(self):
        """Plan vide : le verrou ne s'applique pas à cet apprenant, ou le parcours n'a pas de leçon."""
        self.assertIsNone(seance_a_noter((), set(), "l2"))

    def test_c_est_bien_la_voisine_immediate_et_pas_la_premiere(self):
        self.assertEqual(seance_a_noter(self.ORDRE, {"l1", "l2"}, "l3"), "l2")


class TestLaSeanceQuiSuit(unittest.TestCase):
    """Où mène le bouton « leçon suivante », et quand il n'y a nulle part où aller.

    L'adresse est rendue par le serveur, et non devinée dans la page : le navigateur ne connaît ni
    l'ordre des chapitres, ni les leçons qu'on lui cache. La lui faire calculer, c'est le laisser
    décider de ce qui vient après.
    """

    ORDRE = (("1-1", "lecon-01"), ("1-2", "lecon-02"), ("2-1", "lecon-03"))

    def test_la_suivante_est_rendue_avec_son_adresse(self):
        self.assertEqual(seance_suivante(self.ORDRE, "lecon-01"), "1-2")

    def test_elle_franchit_le_changement_de_chapitre(self):
        """Le dernier de son chapitre mène au premier du suivant : l'apprenant ne voit pas de mur."""
        self.assertEqual(seance_suivante(self.ORDRE, "lecon-02"), "2-1")

    def test_la_derniere_ne_mene_nulle_part(self):
        """Pas de bouton mort en fin de parcours : c'est le jalon qui prend la suite."""
        self.assertIsNone(seance_suivante(self.ORDRE, "lecon-03"))

    def test_une_lecon_hors_du_parcours_ne_mene_nulle_part(self):
        self.assertIsNone(seance_suivante(self.ORDRE, "lecon-inconnue"))

    def test_un_ordre_vide_ne_mene_nulle_part(self):
        self.assertIsNone(seance_suivante((), "lecon-01"))
