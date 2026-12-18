"""Offre groupée : plusieurs parcours vendus d'un bloc, un seul prix, un seul paiement, un seul dossier.

Le dossier naît sur le premier parcours de l'offre (le porteur) et fige la liste des parcours couverts : un
changement ultérieur de l'offre dans la console ne délie aucun dossier déjà ouvert."""
import unittest
from dataclasses import replace
from datetime import date

from openlab_academy.application.gratuites import AccorderGratuite
from openlab_academy.application.inscriptions import (
    BLOC_SEULEMENT, PLUSIEURS_PAYANTS, InscriptionRefusee, facturation, parcours_facture)
from openlab_academy.application.paiements import (
    HORS_OFFRE, UN_SEUL_PAIEMENT, ChoisirMode, DossierHorsOffre, OperationRefusee, OuvrirDossier)
from openlab_academy.application.ports_paiement import DossierEnregistre, ReglagesPaiement
from openlab_academy.domain.dossier_paiement import Dossier, bloque
from openlab_academy.domain.echeancier import Mode
from openlab_academy.domain.offre_groupee import OffreGroupee, OffreInvalide

VIBE = OffreGroupee("Vibecoding VII à X", 15000, ("vii", "viii", "ix", "x"))
AUJOURDHUI = date(2027, 1, 4)


class Gratuits:
    def __init__(self, *gratuits):
        self.gratuits = set(gratuits)

    def gratuit(self, cours):
        return cours in self.gratuits


class Offres:
    def __init__(self, *offres):
        self.offres = offres

    def de_parcours(self, cours):
        return next((o for o in self.offres if cours in o.parcours), None)


class TestLOffre(unittest.TestCase):
    def test_le_premier_parcours_porte_le_dossier(self):
        self.assertEqual(VIBE.porteur, "vii")

    def test_un_seul_paiement_du_prix_entier_le_jour_de_l_inscription(self):
        self.assertEqual([(e.date_limite, e.montant) for e in VIBE.echeances(AUJOURDHUI)], [(AUJOURDHUI, 15000)])

    def test_le_tarif_fige_vaut_le_prix_dans_tous_les_modes(self):
        t = VIBE.tarif()
        self.assertEqual({t.frais_inscription, t.une_fois, t.deux_tranches, t.mensuel}, {15000})

    def test_une_offre_valide_passe(self):
        VIBE.valider()

    def test_les_offres_invalides_sont_refusees(self):
        for prix, parcours in ((0, ("a", "b")), (15002, ("a", "b")), (15000, ("a",)), (15000, ("a", "a")),
                               (-5, ("a", "b"))):
            with self.subTest(prix=prix, parcours=parcours), self.assertRaises(OffreInvalide):
                OffreGroupee("o", prix, parcours).valider()


class TestFacturation(unittest.TestCase):
    def test_une_cohorte_qui_porte_toute_l_offre_facture_l_offre(self):
        f = facturation(Gratuits(), Offres(VIBE), ("vii", "viii", "ix", "x"))
        self.assertEqual((f.cours, f.offre), ("vii", VIBE))

    def test_l_ordre_des_parcours_de_la_cohorte_ne_change_pas_le_porteur(self):
        self.assertEqual(facturation(Gratuits(), Offres(VIBE), ("x", "ix", "viii", "vii")).cours, "vii")

    def test_un_parcours_de_l_offre_ne_se_vend_pas_seul(self):
        with self.assertRaisesRegex(InscriptionRefusee, "offre groupée"):
            facturation(Gratuits(), Offres(VIBE), ("viii",))
        self.assertIn("offre groupée", BLOC_SEULEMENT)

    def test_une_cohorte_qui_ne_porte_qu_une_partie_de_l_offre_est_refusee(self):
        with self.assertRaises(InscriptionRefusee):
            facturation(Gratuits(), Offres(VIBE), ("viii", "ix", "x"))

    def test_un_membre_redevenu_gratuit_dans_la_console_ferme_l_offre(self):
        """VII coché gratuit : les payants ne couvrent plus l'offre, rien ne se vend en silence à moitié."""
        with self.assertRaises(InscriptionRefusee):
            facturation(Gratuits("vii"), Offres(VIBE), ("vii", "viii", "ix", "x"))

    def test_deux_payants_hors_offre_restent_refuses(self):
        with self.assertRaisesRegex(InscriptionRefusee, "plusieurs parcours payants"):
            facturation(Gratuits(), Offres(VIBE), ("a", "b"))
        self.assertIn("plusieurs parcours payants", PLUSIEURS_PAYANTS)

    def test_sans_offre_rien_ne_change(self):
        f = facturation(Gratuits("mooc"), Offres(), ("mooc", "payant"))
        self.assertEqual((f.cours, f.offre), ("payant", None))
        self.assertEqual(parcours_facture(Gratuits("mooc"), ("mooc", "payant")), "payant")
        self.assertIsNone(facturation(Gratuits(), Offres(), ()).cours)


class Depot:
    def __init__(self):
        self.dossiers, self.cree = {}, None

    def charger(self, apprenant, cours):
        return self.dossiers.get((apprenant, cours))

    def creer(self, d):
        self.cree = d
        self.dossiers[(d.apprenant, d.cours)] = DossierEnregistre(
            "D1", "REF1", d.apprenant, d.cours, d.mode, "", d.tarif, date(2027, 1, 4), date(2027, 4, 4),
            Dossier(d.echeances, 0, frais_inscription=d.tarif.frais_inscription), d.inscription,
            offre=d.offre, couverts=d.couverts)
        return "D1"

    def fixer_telephone(self, nom, telephone):
        self.telephone = telephone


class SansTarif:
    def charger(self, cours):
        return None


class Reglages:
    def charger(self):
        return ReglagesPaiement()


def ouvrir(depot):
    return OuvrirDossier(depot, SansTarif(), Reglages(), lambda: AUJOURDHUI)


class TestLeDossierDeLOffre(unittest.TestCase):
    def setUp(self):
        self.depot = Depot()
        ouvrir(self.depot).executer("a@x.ci", "vii", "lot", AUJOURDHUI, date(2027, 4, 4), offre=VIBE)
        self.d = self.depot.charger("a@x.ci", "vii")

    def test_le_dossier_fige_l_offre_et_ses_parcours(self):
        self.assertEqual((self.depot.cree.offre, self.depot.cree.couverts), (VIBE.nom, VIBE.parcours))
        self.assertEqual(self.d.mode, Mode.UNE_FOIS)

    def test_le_prix_de_l_offre_suffit_sans_tarif_de_parcours(self):
        self.assertEqual(self.d.dossier.total, 15000)

    def test_l_acces_s_ouvre_au_paiement(self):
        """Comme des frais d'inscription : impayé, bloqué dès le premier jour ; payé, ouvert jusqu'au bout."""
        self.assertTrue(bloque(self.d.dossier, AUJOURDHUI))
        paye = replace(self.d.dossier, paye=15000)
        self.assertFalse(bloque(paye, AUJOURDHUI))
        self.assertFalse(bloque(paye, date(2027, 4, 4)))

    def test_un_dossier_existant_n_est_pas_rouvert(self):
        self.assertEqual(ouvrir(self.depot).executer("a@x.ci", "vii", "lot", AUJOURDHUI, AUJOURDHUI, offre=VIBE),
                         "D1")

    def test_un_dossier_anterieur_hors_offre_refuse_l_inscription(self):
        """Le réutiliser laisserait VIII à X sans dossier, donc jamais bloqués : refusé, l'intendance tranche."""
        depot = Depot()
        depot.dossiers[("b@x.ci", "vii")] = replace(self.d, apprenant="b@x.ci", offre="", couverts=())
        with self.assertRaisesRegex(DossierHorsOffre, "hors de l'offre"):
            ouvrir(depot).executer("b@x.ci", "vii", "lot", AUJOURDHUI, AUJOURDHUI, offre=VIBE)
        self.assertIn("intendance", HORS_OFFRE)

    def test_aucun_autre_mode_que_le_paiement_unique(self):
        choisir = ChoisirMode(self.depot, lambda *a: None, lambda: AUJOURDHUI)
        for mode in (Mode.DEUX_TRANCHES, Mode.MENSUEL):
            with self.subTest(mode=mode), self.assertRaisesRegex(OperationRefusee, "un seul paiement"):
                choisir.executer("a@x.ci", "vii", mode.value, "+2250700000000")
        self.assertIn("un seul paiement", UN_SEUL_PAIEMENT)
        choisir.executer("a@x.ci", "vii", Mode.UNE_FOIS.value, "+2250700000000")  # le téléphone seul, permis


class DepotGroupe(Depot):
    """Le dossier de l'offre se trouve aussi par ses parcours couverts, comme dans l'adaptateur Frappe."""

    def charger(self, apprenant, cours):
        return next((d for (a, _), d in self.dossiers.items() if a == apprenant and cours in (d.cours, *d.couverts)),
                    None)

    def dispenser(self, nom):
        self.dispenses = getattr(self, "dispenses", []) + [nom]


class Gratuites:
    def __init__(self):
        self.offerts = set()

    def accordee(self, apprenant, cours):
        return (apprenant, cours) in self.offerts

    def accorder(self, apprenant, cours, acteur, motif=""):
        self.offerts.add((apprenant, cours))


class TestOffrirUnParcoursDeLOffre(unittest.TestCase):
    def setUp(self):
        self.depot = DepotGroupe()
        ouvrir(self.depot).executer("a@x.ci", "vii", "lot", AUJOURDHUI, date(2027, 4, 4), offre=VIBE)

    def accorder(self, cours):
        AccorderGratuite(Gratuites(), self.depot, lambda *a: None, lambda: AUJOURDHUI).executer(
            "admin", "a@x.ci", cours, habilite=True)
        return getattr(self.depot, "dispenses", [])

    def test_offrir_un_module_ne_donne_pas_tout_le_bloc(self):
        self.assertEqual(self.accorder("viii"), [])

    def test_offrir_le_porteur_offre_l_offre(self):
        self.assertEqual(self.accorder("vii"), ["D1"])


if __name__ == "__main__":
    unittest.main()
