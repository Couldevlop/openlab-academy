"""Les deux correctifs qui cochent une case sur un site déjà en service.

Un défaut de champ ne vaut que pour un document créé après lui. L'écran de réglages est un *single*
déjà créé sur tout site en service : une case ajoutée y arrive à zéro, c'est-à-dire décochée, alors
que le domaine, la description du champ et un site neuf disent tous « cochée ». D'où ces deux
correctifs, de forme identique, qui posent la valeur et la reportent.

Ils n'avaient aucun test — vingt instructions à zéro pour cent. Ce n'est pas une ligne de couverture :
un correctif de migration **ne tourne qu'une fois, sur des sites qu'on ne voit pas**. Il n'a pas de
seconde chance, et le lire ne dit pas ce qu'il fait d'un site réel.

Trois décisions valent d'être figées ici :

1. **le réglage est posé sans condition**, et c'est voulu. Avant le correctif la case n'existait pas :
   un zéro trouvé en base est celui que la plateforme écrit en créant la colonne, pas un choix
   d'administrateur. Un correctif qui respecterait ce zéro ne ferait jamais rien ;
2. **la valeur est reportée**, pas seulement écrite. Cochée dans l'écran et sans effet sur les
   parcours ou sur les redirections, elle serait un mensonge visible ;
3. **un champ absent arrête le correctif sans erreur.** Les correctifs tournent avant la synchro du
   schéma sur certains sites ; échouer là bloquerait la migration entière pour une case.

Le mélange `SansAbimerLeBanc` est indispensable : ces cas écrivent sur des documents uniques que
nulle fixture ne remplace, et une validation glissée dans le passage ferait perdre au site ses
réglages pour de bon.
"""
from unittest import mock

import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.patches import activer_catalogue_unique, verrouiller_la_progression
from openlab_academy.tests.garde_banc import SansAbimerLeBanc

REGLAGES = "Reglages OpenLab Academy"


class _Socle(SansAbimerLeBanc, FrappeTestCase):
    """La case est remise à zéro avant chaque cas : c'est l'état d'un site qui n'a pas migré."""

    correctif = None
    champ = ""

    def setUp(self):
        super().setUp()
        frappe.db.set_single_value(REGLAGES, self.champ, 0)
        frappe.clear_cache(doctype=REGLAGES)

    def tearDown(self):
        frappe.db.rollback()
        frappe.clear_cache(doctype=REGLAGES)
        super().tearDown()

    def pose(self) -> int:
        return int(frappe.db.get_single_value(REGLAGES, self.champ) or 0)


class TestLeCorrectifDuCatalogueUnique(_Socle):
    correctif = activer_catalogue_unique
    champ = "catalogue_unique"

    def test_la_case_est_cochee(self):
        self.correctif.execute()
        self.assertEqual(self.pose(), 1)

    def test_la_valeur_est_reportee_sur_les_redirections_du_site(self):
        """Cochée sans redirection, la case serait un mensonge : la liste du LMS remonterait à plat."""
        self.correctif.execute()
        sources = [l.source for l in frappe.get_single("Website Settings").get("route_redirects")]
        self.assertTrue(any("courses" in (s or "") for s in sources),
                        f"aucune redirection du catalogue posée : {sources}")

    def test_un_champ_absent_arrete_le_correctif_sans_erreur(self):
        """Les correctifs tournent avant la synchro du schéma sur certains sites."""
        with mock.patch.object(frappe.db, "exists", return_value=None) as absent:
            self.correctif.execute()
        self.assertTrue(absent.called)

    def test_un_champ_absent_ne_touche_a_rien(self):
        avant = self.pose()
        with mock.patch.object(frappe.db, "exists", return_value=None):
            self.correctif.execute()
        self.assertEqual(self.pose(), avant)


class TestLeCorrectifDuVerrouDeProgression(_Socle):
    correctif = verrouiller_la_progression
    champ = "progression_verrouillee"

    def test_la_case_est_cochee(self):
        self.correctif.execute()
        self.assertEqual(self.pose(), 1)

    def test_le_verrou_est_reporte_sur_chaque_parcours(self):
        """Le verrou est un réglage du LMS posé parcours par parcours : un seul interrupteur, mais
        autant d'écritures. Coché dans l'écran et absent des parcours, il n'enfermerait rien."""
        self.correctif.execute()
        ouverts = frappe.get_all("LMS Course", {"enforce_lesson_completion": 0}, pluck="name")
        self.assertEqual(ouverts, [], f"parcours restés ouverts : {ouverts}")

    def test_un_champ_absent_arrete_le_correctif_sans_erreur(self):
        with mock.patch.object(frappe.db, "exists", return_value=None) as absent:
            self.correctif.execute()
        self.assertTrue(absent.called)

    def test_un_champ_absent_ne_touche_a_rien(self):
        avant = self.pose()
        with mock.patch.object(frappe.db, "exists", return_value=None):
            self.correctif.execute()
        self.assertEqual(self.pose(), avant)
