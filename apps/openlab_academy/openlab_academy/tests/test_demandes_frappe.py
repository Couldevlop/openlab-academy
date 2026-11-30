"""Le dépôt des demandes d'inscription : ce que la base garde, et surtout ce qu'elle ne garde pas.

Une demande est inerte. Elle n'ouvre aucun droit, ne crée aucun compte, et le seul secret qu'elle
porte — le jeton envoyé par courriel — n'est jamais écrit en clair. Seule son empreinte est
enregistrée : une base lue par un tiers ne lui livre donc aucun lien de confirmation utilisable.

Et l'empreinte disparaît à la confirmation. C'est ce qui rend le jeton à usage unique : un lien
rejoué, préchargé par un client de messagerie ou suivi deux fois, ne retrouve plus rien.
"""
import datetime
import hashlib

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.demande_inscription import Demande, Statut
from openlab_academy.infrastructure.demandes_frappe import (DOCTYPE, DepotDemandesFrappe,
                                                            empreinte)


class TestDepotDemandes(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        self.depot = DepotDemandesFrappe()
        self.parcours = _un_parcours()

    def _demande(self, courriel: str = "depot@exemple.ci", statut: Statut = Statut.RECUE) -> Demande:
        return Demande(parcours=self.parcours, nom="Kone", courriel=courriel,
                       telephone="+2250100000000", statut=statut,
                       recue_le=datetime.date(2026, 11, 23))

    def test_une_demande_deposee_se_retrouve_par_son_empreinte(self):
        nom = self.depot.deposer(self._demande(), "empreinte-a")
        retrouve = self.depot.par_empreinte("empreinte-a")
        self.assertIsNotNone(retrouve)
        self.assertEqual(retrouve[0], nom)
        self.assertEqual(retrouve[1].courriel, "depot@exemple.ci")
        self.assertEqual(retrouve[1].statut, Statut.RECUE)
        self.assertEqual(retrouve[1].recue_le, datetime.date(2026, 11, 23))

    def test_une_empreinte_inconnue_ne_rend_rien(self):
        self.assertIsNone(self.depot.par_empreinte("jamais-deposee"))

    def test_une_empreinte_vide_ne_designe_jamais_rien(self):
        """Une demande tranchee a l'empreinte vide : sans cette garde, un jeton vide les retrouve."""
        self.depot.deposer(self._demande(), "empreinte-e")
        self.depot.consommer("empreinte-e")
        self.assertIsNone(self.depot.par_empreinte(""))
        self.assertIsNone(self.depot.par_empreinte(None))

    def test_l_empreinte_d_un_jeton_ne_laisse_pas_voir_le_jeton(self):
        self.assertNotIn("jeton-clair", empreinte("jeton-clair"))
        self.assertEqual(empreinte("jeton-clair"),
                         hashlib.sha256(b"jeton-clair").hexdigest())
        self.assertNotEqual(empreinte("jeton-clair"), empreinte("jeton-clai"))

    def test_le_jeton_n_est_jamais_stocke_en_clair(self):
        self.depot.deposer(self._demande(), empreinte("jeton-secret"))
        self.assertFalse(frappe.db.exists(DOCTYPE, {"empreinte_jeton": "jeton-secret"}))
        self.assertTrue(frappe.db.exists(DOCTYPE, {"empreinte_jeton": empreinte("jeton-secret")}))

    def test_une_demande_consommee_perd_son_empreinte(self):
        nom = self.depot.deposer(self._demande(), "empreinte-b")
        pris = self.depot.consommer("empreinte-b")
        self.assertIsNotNone(pris)
        self.assertEqual(pris[0], nom)
        self.assertIsNone(self.depot.par_empreinte("empreinte-b"))
        self.assertEqual(frappe.db.get_value(DOCTYPE, nom, "statut"), Statut.CONFIRMEE.value)

    def test_un_seul_appelant_obtient_le_jeton(self):
        """Deux clics simultanés ne font qu'un compte : la prise est une seule écriture, sous
        condition. Le second appelant ne touche aucune ligne, et n'obtient rien."""
        self.depot.deposer(self._demande(), "empreinte-course")
        self.assertIsNotNone(self.depot.consommer("empreinte-course"))
        self.assertIsNone(self.depot.consommer("empreinte-course"))

    def test_une_demande_deja_tranchee_ne_se_consomme_pas(self):
        """La condition porte aussi sur le statut : une demande traitée hors de ce chemin est
        hors d'atteinte, même si son empreinte y était restée."""
        nom = self.depot.deposer(self._demande(), "empreinte-f")
        frappe.db.set_value(DOCTYPE, nom, "statut", Statut.REFUSEE.value)
        self.assertIsNone(self.depot.consommer("empreinte-f"))

    def test_un_jeton_vide_ne_se_consomme_pas(self):
        self.assertIsNone(self.depot.consommer(""))

    def test_une_demande_refusee_porte_son_motif_et_perd_son_empreinte(self):
        nom = self.depot.deposer(self._demande(), "empreinte-c")
        self.depot.consommer("empreinte-c")
        self.depot.refuser(nom, "fenetre fermee")
        self.assertIsNone(self.depot.par_empreinte("empreinte-c"))
        document = frappe.db.get_value(DOCTYPE, nom, ["statut", "motif"], as_dict=True)
        self.assertEqual(document.statut, Statut.REFUSEE.value)
        self.assertEqual(document.motif, "fenetre fermee")

    def test_l_adresse_est_enregistree_normalisee(self):
        """Le doublon se joue ici : deux formes de la même adresse doivent se retrouver pareilles."""
        nom = self.depot.deposer(self._demande(courriel="  Awa@Exemple.CI "), "empreinte-d")
        self.assertEqual(frappe.db.get_value(DOCTYPE, nom, "courriel"), "awa@exemple.ci")


TITRE_ESSAI = "Parcours d essai des demandes"


def _un_parcours() -> str:
    """Un parcours d'essai, créé une fois : le champ `parcours` est un lien, il doit exister."""
    existant = frappe.db.get_value("LMS Course", {"title": TITRE_ESSAI})
    if existant:
        return existant
    return frappe.get_doc({"doctype": "LMS Course", "title": TITRE_ESSAI,
                           "short_introduction": "Essai", "description": "Essai", "published": 1,
                           "instructors": [{"instructor": "Administrator"}]}
                          ).insert(ignore_permissions=True).name
