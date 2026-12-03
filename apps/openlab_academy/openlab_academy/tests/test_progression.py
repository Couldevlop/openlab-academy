"""Domaine : ce qui débloque la leçon suivante, et ce qui débloque le sous-parcours suivant.

Deux verrous, et ils ne portent pas sur la même chose.

**Verrou A, de leçon à leçon.** Tout ce que la séance porte doit être à 100 % : le quiz au score
exigé, le livrable **déposé**. La note du livrable n'entre pas en ligne de compte — elle arrive d'un
correcteur humain, parfois des jours plus tard, et faire attendre l'apprenant devant la leçon suivante
pour une note punirait son rythme au lieu de son travail.

**Verrou B, d'un sous-parcours au suivant.** Là, et là seulement, les notes comptent : toutes celles
des livrables du sous-parcours doivent être publiées. Une mauvaise note ne ferme rien non plus ; elle
déclenche un conseil de reprise, détaillé ailleurs.

Règles pures, sans base : c'est ce qui décide de ce qu'un apprenant peut faire, et cela doit pouvoir
être mis en défaut sans conteneur.
"""
import unittest

from openlab_academy.domain import progression

from openlab_academy.domain.parcours import Evaluations
from openlab_academy.domain.progression import (AVIS, LIVRABLE, QUIZ, AvisInvalide, EtatSeance,
                                                SeanceVerrouillee, SousParcoursVerrouille, manques,
                                                seance_acquise, travail_acheve, valider_etoiles,
                                                verifier_seance_suivante, verifier_sous_parcours_suivant)


def etat(**kwargs) -> EtatSeance:
    base = {"evaluations": Evaluations.COMPLETES, "quiz_reussi": False,
            "livrable_depose": False, "lue": False, "avis_depose": True}
    base.update(kwargs)
    return EtatSeance(**base)


class TestSeanceComplete(unittest.TestCase):
    """Quiz et livrable : il faut les deux."""

    def test_quiz_et_livrable_acquis(self):
        self.assertTrue(seance_acquise(etat(quiz_reussi=True, livrable_depose=True)))

    def test_quiz_seul_ne_suffit_pas(self):
        self.assertFalse(seance_acquise(etat(quiz_reussi=True)))

    def test_livrable_seul_ne_suffit_pas(self):
        self.assertFalse(seance_acquise(etat(livrable_depose=True)))

    def test_la_note_du_livrable_n_est_jamais_demandee(self):
        """Le dépôt suffit : un apprenant qui dépose à 23 h continue à 23 h 01."""
        self.assertTrue(seance_acquise(etat(quiz_reussi=True, livrable_depose=True)))


class TestSeancePartielle(unittest.TestCase):
    def test_quiz_seul_declare(self):
        self.assertTrue(seance_acquise(etat(evaluations=Evaluations.QUIZ, quiz_reussi=True)))

    def test_quiz_seul_declare_sans_quiz_reussi(self):
        self.assertFalse(seance_acquise(etat(evaluations=Evaluations.QUIZ)))

    def test_un_livrable_non_declare_n_est_pas_exige(self):
        """La séance ne porte qu'un quiz : exiger un livrable qu'elle n'a pas bloquerait tout le monde."""
        self.assertTrue(seance_acquise(etat(evaluations=Evaluations.QUIZ, quiz_reussi=True,
                                            livrable_depose=False)))

    def test_livrable_seul_declare(self):
        self.assertTrue(seance_acquise(etat(evaluations=Evaluations.LIVRABLE, livrable_depose=True)))


class TestSeanceSansEvaluation(unittest.TestCase):
    """Révision, atelier : rien à valider. Sans porte de sortie, elle bloquerait tout le monde pour toujours."""

    def test_lue_suffit(self):
        self.assertTrue(seance_acquise(etat(evaluations=Evaluations.AUCUNE, lue=True)))

    def test_non_lue_ne_suffit_pas(self):
        self.assertFalse(seance_acquise(etat(evaluations=Evaluations.AUCUNE)))


class TestLeRefusDeLaSeanceSuivante(unittest.TestCase):
    def test_une_seance_acquise_laisse_passer(self):
        verifier_seance_suivante(etat(quiz_reussi=True, livrable_depose=True))  # ne lève pas

    def test_le_refus_dit_ce_qui_manque(self):
        """Un refus muet envoie l'apprenant chercher. Le message nomme chaque pièce qui manque."""
        with self.assertRaises(SeanceVerrouillee) as refus:
            verifier_seance_suivante(etat(quiz_reussi=True))
        self.assertIn("livrable", str(refus.exception).lower())
        self.assertNotIn("quiz", str(refus.exception).lower())

    def test_le_refus_nomme_les_deux_pieces_quand_les_deux_manquent(self):
        with self.assertRaises(SeanceVerrouillee) as refus:
            verifier_seance_suivante(etat())
        message = str(refus.exception).lower()
        self.assertIn("quiz", message)
        self.assertIn("livrable", message)


class TestLeVerrouDuSousParcours(unittest.TestCase):
    """Les séances acquises d'abord, les notes ensuite."""

    def test_tout_acquis_et_toutes_les_notes_laissent_passer(self):
        verifier_sous_parcours_suivant(seances_acquises=True, livrables_declares=3, notes_publiees=3)

    def test_une_note_manquante_ferme(self):
        with self.assertRaises(SousParcoursVerrouille):
            verifier_sous_parcours_suivant(seances_acquises=True, livrables_declares=3, notes_publiees=2)

    def test_un_sous_parcours_sans_livrable_laisse_passer_s_il_est_acheve(self):
        verifier_sous_parcours_suivant(seances_acquises=True, livrables_declares=0, notes_publiees=0)

    def test_un_sous_parcours_sans_livrable_ou_rien_n_a_ete_fait_reste_ferme(self):
        """Sans cette condition, un sous-parcours sans livrable ouvrirait le suivant sans un geste."""
        with self.assertRaises(SousParcoursVerrouille):
            verifier_sous_parcours_suivant(seances_acquises=False, livrables_declares=0, notes_publiees=0)

    def test_les_seances_passent_avant_les_notes_dans_le_refus(self):
        with self.assertRaises(SousParcoursVerrouille) as refus:
            verifier_sous_parcours_suivant(seances_acquises=False, livrables_declares=3, notes_publiees=0)
        self.assertIn("séance", str(refus.exception).lower())

    def test_on_compte_les_livrables_declares_pas_les_deposes(self):
        """Un livrable jamais déposé doit quand même être noté : sinon ne rien rendre ouvrirait la suite."""
        with self.assertRaises(SousParcoursVerrouille) as refus:
            verifier_sous_parcours_suivant(seances_acquises=True, livrables_declares=5, notes_publiees=2)
        self.assertIn("3", str(refus.exception))


class TestLeBoutonEtLePopup(unittest.TestCase):
    """Le bouton s'allume quand le travail est fini ; le popup, lui, réclame l'avis.

    Si l'avis comptait comme un manque pour le bouton, celui-ci resterait gris à jamais : l'apprenant
    ne peut donner son avis qu'en cliquant, et il ne peut pas cliquer tant qu'il n'a pas donné son
    avis. Le travail et l'avis sont donc deux questions distinctes.
    """

    def test_le_bouton_s_allume_des_que_le_travail_est_fini(self):
        self.assertTrue(travail_acheve(etat(quiz_reussi=True, livrable_depose=True, avis_depose=False)))

    def test_le_bouton_reste_gris_tant_qu_il_manque_du_travail(self):
        self.assertFalse(travail_acheve(etat(quiz_reussi=True, avis_depose=False)))

    def test_le_travail_acheve_ne_suffit_pas_a_passer(self):
        """Le bouton s'allume, mais le serveur réclame encore l'avis."""
        pose = etat(quiz_reussi=True, livrable_depose=True, avis_depose=False)
        self.assertTrue(travail_acheve(pose))
        self.assertFalse(seance_acquise(pose))


class TestLAvisEstExige(unittest.TestCase):
    """L'avis est la dernière porte : on note la leçon qu'on vient de faire, pas le parcours.

    Il vient **après** le travail, jamais avant : un apprenant à qui l'on demande son avis sur une
    leçon qu'il n'a pas finie note son humeur. Dans l'ordre des manques, il est donc toujours dernier,
    et il n'apparaît que lorsque tout le reste est acquis — sans quoi le popup s'ouvrirait sur une
    leçon à moitié faite.
    """

    def test_tout_fait_mais_sans_avis_ne_passe_pas(self):
        self.assertFalse(seance_acquise(etat(quiz_reussi=True, livrable_depose=True, avis_depose=False)))

    def test_tout_fait_avec_avis_passe(self):
        self.assertTrue(seance_acquise(etat(quiz_reussi=True, livrable_depose=True, avis_depose=True)))

    def test_l_avis_ne_dispense_de_rien(self):
        self.assertFalse(seance_acquise(etat(avis_depose=True)))

    def test_l_avis_est_demande_en_dernier(self):
        """Tant qu'il reste du travail, le manque annoncé est le travail, pas l'avis."""
        self.assertEqual(manques(etat(avis_depose=False)), (QUIZ, LIVRABLE, AVIS))

    def test_une_seance_sans_evaluation_demande_aussi_l_avis(self):
        self.assertFalse(seance_acquise(etat(evaluations=Evaluations.AUCUNE, lue=True, avis_depose=False)))
        self.assertTrue(seance_acquise(etat(evaluations=Evaluations.AUCUNE, lue=True, avis_depose=True)))


class TestLaNoteEnEtoiles(unittest.TestCase):
    """Cinq étoiles, et rien d'autre : la valeur vient du navigateur, donc elle est vérifiée ici."""

    def test_les_notes_admises(self):
        for n in (1, 2, 3, 4, 5):
            self.assertEqual(valider_etoiles(n), n)

    def test_zero_refuse(self):
        """Zéro étoile n'est pas un avis : c'est un popup fermé sans répondre."""
        with self.assertRaises(AvisInvalide):
            valider_etoiles(0)

    def test_au_dela_de_cinq_refuse(self):
        with self.assertRaises(AvisInvalide):
            valider_etoiles(6)

    def test_texte_numerique_accepte(self):
        """Le navigateur envoie « 4 », pas 4."""
        self.assertEqual(valider_etoiles("4"), 4)

    def test_ce_qui_n_est_pas_un_nombre_refuse(self):
        for valeur in ("", None, "quatre", "3.5", []):
            with self.subTest(valeur=valeur), self.assertRaises(AvisInvalide):
                valider_etoiles(valeur)


class TestLesPointsDeLAvis(unittest.TestCase):
    """Après les étoiles, ce que l'apprenant a apprécié — et, par ce qu'il laisse vide, ce qu'il n'a
    pas apprécié. C'est ce creux qui dit à l'équipe où le travail porte.

    Les codes viennent du navigateur : ils sont vérifiés ici, jamais pris tels quels.
    """

    def test_les_cinq_propositions_sont_offertes(self):
        self.assertEqual(len(progression.POINTS), 5)
        self.assertEqual(len({c for c, _ in progression.POINTS}), 5)

    def test_chaque_proposition_porte_un_libelle(self):
        for code, libelle in progression.POINTS:
            with self.subTest(code):
                self.assertTrue(code and libelle.strip())

    def test_rien_coche_est_un_avis_valable(self):
        """Un apprenant qui n'a rien apprécié doit pouvoir le dire. Forcer une case fausserait tout."""
        self.assertEqual(progression.valider_points(None), ())
        self.assertEqual(progression.valider_points([]), ())

    def test_les_codes_connus_passent_dans_l_ordre_d_affichage(self):
        codes = [c for c, _ in progression.POINTS]
        self.assertEqual(progression.valider_points([codes[3], codes[0]]), (codes[0], codes[3]))

    def test_un_doublon_ne_compte_qu_une_fois(self):
        code = progression.POINTS[0][0]
        self.assertEqual(progression.valider_points([code, code]), (code,))

    def test_un_code_inconnu_est_refuse(self):
        for valeur in (["inventé"], ["sujet", "inventé"], [""], [None], [{"a": 1}]):
            with self.subTest(valeur), self.assertRaises(progression.AvisInvalide):
                progression.valider_points(valeur)

    def test_un_texte_n_est_pas_une_liste_de_points(self):
        """Sans ce refus, « sujet » se lirait caractère par caractère et ne cocherait rien."""
        for valeur in ("sujet", "", "sujet,explications"):
            with self.subTest(valeur), self.assertRaises(progression.AvisInvalide):
                progression.valider_points(valeur)
