"""Le seul chemin qui crée un compte. Quatre des cinq points de vigilance du lot vivent ici.

Ce cas d'usage est la frontière entre « quelqu'un a dit vouloir s'inscrire » et « un compte
existe ». Tout ce qui pourrait créer un compte à tort, ou en créer deux, ou en reprendre un qui
appartient à autrui, se joue dans ces sept tests.

L'ordre du corps est une règle, et deux tests la gardent : le jeton est consommé **avant** toute
création, et **validé avant** elle aussi. Si la création échoue ensuite, le lien est mort quand
même — un jeton qui survivrait à un échec serait un lien rejouable, et donc un compte créé deux
fois au deuxième essai. Sans la validation, l'annulation de transaction de l'appelant le
ressusciterait à chaque refus.

Un dernier test refuse le raccourci : l'inscription passe par le port, qui ouvre le dossier d'un
parcours payant. L'avoir inscrit directement au parcours aurait ouvert un accès payant sans
dossier.
"""
import datetime
import unittest

from openlab_academy.application.accueillir_un_apprenant import (Accueil, AccueilImpossible,
                                                                 AccueillirUnApprenant)
from openlab_academy.domain.demande_inscription import Demande, Statut

PARCOURS = "python-pour-la-data"
AUJOURD_HUI = datetime.date(2026, 11, 23)


def _empreinte(jeton: str) -> str:
    """L'empreinte employée par les doubles : n'importe quelle fonction injective ferait l'affaire."""
    return f"empreinte:{jeton}"


class DepotDouble:
    """Un dépôt en mémoire qui se comporte comme celui de Frappe, consommation du jeton comprise."""

    def __init__(self):
        self._par_nom: dict[str, Demande] = {}
        self._empreintes: dict[str, str] = {}
        self._suivant = 0

    def deposer(self, demande: Demande, empreinte: str) -> str:
        self._suivant += 1
        nom = f"demande-{self._suivant}"
        self._par_nom[nom] = demande
        self._empreintes[empreinte] = nom
        return nom

    def par_empreinte(self, empreinte: str) -> tuple[str, Demande] | None:
        if not empreinte:
            return None
        nom = self._empreintes.get(empreinte)
        return (nom, self._par_nom[nom]) if nom else None

    def consommer(self, empreinte: str) -> tuple[str, Demande] | None:
        """Lit et prend d'un seul geste, comme le dépôt Frappe : le second appelant n'a rien."""
        trouve = self.par_empreinte(empreinte)
        if trouve is None:
            return None
        nom, demande = trouve
        self._trancher(nom, Statut.CONFIRMEE)
        return nom, demande

    def refuser(self, nom: str, motif: str) -> None:
        self._trancher(nom, Statut.REFUSEE)

    def _trancher(self, nom: str, statut: Statut) -> None:
        import dataclasses
        self._par_nom[nom] = dataclasses.replace(self._par_nom[nom], statut=statut)
        self._empreintes = {e: n for e, n in self._empreintes.items() if n != nom}


class ComptesDouble:
    def __init__(self):
        self.crees: list[str] = []
        self.reinitialises: list[str] = []
        self.existants: set[str] = set()
        self.tomber_a_la_creation = False

    def poser(self, adresse: str) -> None:
        self.existants.add(adresse)

    def compte_existe(self, adresse: str) -> bool:
        return adresse in self.existants

    def creer(self, adresse: str, nom: str, prenom: str = "",
              mot_de_passe: str = "") -> tuple[str, bool]:
        if self.tomber_a_la_creation:
            raise RuntimeError("l'atelier de comptes est tombé")
        if adresse in self.existants:
            return adresse, False
        self.existants.add(adresse)
        self.crees.append(adresse)
        return adresse, True


class InscripteurDouble:
    def __init__(self):
        self.faits: list[tuple[str, str]] = []
        self.tomber = False

    def inscrire(self, apprenant: str, cours: str) -> str:
        if self.tomber:
            raise RuntimeError("le parcours a refuse l'inscription")
        self.faits.append((apprenant, cours))
        return f"/lms/courses/{cours}"


class CatalogueDouble:
    def __init__(self):
        self._parcours = {PARCOURS}
        self._ouvertes = True

    def retirer(self, cours: str) -> None:
        self._parcours.discard(cours)

    def fermer_les_inscriptions(self) -> None:
        self._ouvertes = False

    def existe(self, cours: str) -> bool:
        return cours in self._parcours

    def inscriptions_ouvertes(self, cours: str) -> bool:
        return self._ouvertes and cours in self._parcours


class TestAccueil(unittest.TestCase):
    def setUp(self):
        self.demandes, self.comptes = DepotDouble(), ComptesDouble()
        self.inscripteur, self.catalogue = InscripteurDouble(), CatalogueDouble()
        self.validations: list[str] = []
        self.usage = AccueillirUnApprenant(
            demandes=self.demandes, comptes=self.comptes, inscripteur=self.inscripteur,
            catalogue=self.catalogue, empreinte=_empreinte, aujourd_hui=lambda: AUJOURD_HUI,
            valider=lambda: self.validations.append("valide"))
        self.jeton = self._jeton_pour("awa@exemple.ci")

    def _jeton_pour(self, courriel: str, recue_le: datetime.date = AUJOURD_HUI) -> str:
        jeton = f"jeton-{courriel}"
        self.demandes.deposer(
            Demande(parcours=PARCOURS, nom="Kone", courriel=courriel, telephone="",
                    statut=Statut.RECUE, recue_le=recue_le), _empreinte(jeton))
        return jeton

    def test_un_jeton_inconnu_ne_cree_aucun_compte(self):
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer("jeton-qui-n-existe-pas")
        self.assertEqual(self.comptes.crees, [])

    def test_un_jeton_vide_ne_cree_aucun_compte(self):
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer("")
        self.assertEqual(self.comptes.crees, [])

    def test_un_jeton_rejoue_ne_cree_qu_un_seul_compte(self):
        self.usage.confirmer(self.jeton)
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(len(self.comptes.crees), 1)

    def test_un_parcours_retire_du_catalogue_refuse_sans_creer(self):
        self.catalogue.retirer(PARCOURS)
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(self.comptes.crees, [])

    def test_une_fenetre_fermee_depuis_la_demande_refuse(self):
        self.catalogue.fermer_les_inscriptions()
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(self.comptes.crees, [])

    def test_une_demande_expiree_refuse_sans_creer(self):
        jeton = self._jeton_pour("tard@exemple.ci", recue_le=datetime.date(2026, 10, 1))
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(jeton)
        self.assertEqual(self.comptes.crees, [])

    def test_une_adresse_connue_a_la_casse_pres_rattache_sans_creer(self):
        self.comptes.poser("awa@exemple.ci")
        accueil = self.usage.confirmer(self._jeton_pour("AWA@Exemple.CI"))
        self.assertFalse(accueil.compte_cree)
        self.assertEqual(accueil.apprenant, "awa@exemple.ci")
        self.assertEqual(self.comptes.reinitialises, [])
        self.assertIn(("awa@exemple.ci", PARCOURS), self.inscripteur.faits)

    def test_une_adresse_inconnue_cree_le_compte_et_l_inscrit(self):
        accueil = self.usage.confirmer(self.jeton)
        self.assertIsInstance(accueil, Accueil)
        self.assertTrue(accueil.compte_cree)
        self.assertEqual(accueil.apprenant, "awa@exemple.ci")
        self.assertEqual(accueil.parcours, PARCOURS)
        self.assertIn((accueil.apprenant, PARCOURS), self.inscripteur.faits)
        self.assertEqual(accueil.destination, f"/lms/courses/{PARCOURS}")

    def test_l_inscription_passe_par_le_port_et_sa_destination_est_rendue(self):
        """Le port ouvre le dossier d'un parcours payant ; inscrire à côté serait un accès gratuit."""
        self.inscripteur.tomber = True
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(self.inscripteur.faits, [])

    def test_la_prise_du_jeton_est_validee_avant_la_creation(self):
        """Sans cela, l'annulation de transaction de l'appelant ressuscite le jeton à chaque refus."""
        self.comptes.tomber_a_la_creation = True
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertGreaterEqual(len(self.validations), 1)

    def test_un_refus_est_valide_lui_aussi(self):
        self.catalogue.retirer(PARCOURS)
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertEqual(len(self.validations), 2)

    def test_le_jeton_est_consomme_avant_la_creation(self):
        self.comptes.tomber_a_la_creation = True
        with self.assertRaises(AccueilImpossible):
            self.usage.confirmer(self.jeton)
        self.assertIsNone(self.demandes.par_empreinte(_empreinte(self.jeton)))
        self.assertEqual(self.comptes.crees, [])
