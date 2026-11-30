"""La gratuité d'un parcours se décide dans l'administration, et la republication ne la rétablit pas.

La case « Parcours gratuit (MOOC) » naît du fichier du parcours (`gratuit: true`). Mais la gratuité
n'est pas du contenu : c'est une décision commerciale, et celle du lancement a une fin. La formation
d'ouverture est offerte ; elle pourra devenir payante. Décochée dans l'administration, la case y
restait jusqu'à la publication suivante, qui la recochait sans rien dire : le parcours redevenait
gratuit à l'insu de celui qui l'avait rendu payant.

Une marque posée à l'enregistrement met donc le fichier en retrait pour cette case seule, comme la
case des retouches le fait pour le contenu d'une séance. Décochée à son tour, le fichier reprend la
main à la publication suivante. Les deux chemins de publication sont éprouvés ici : la republication
complète d'un parcours sans inscrits, et la mise à jour d'un parcours qui en a.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.reglages import Reglages
from openlab_academy.entrypoints import install
from openlab_academy.infrastructure import gratuite_administree_frappe as administree
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.menage import effacer_jetables, jetable

TITRE = "Parcours gratuite administree essai"
PAYANT = "Parcours payant au fichier essai"


def depot() -> DepotFrappe:
    return DepotFrappe(commit=False, reglages=Reglages())


def parcours_nu(titre: str, **autres):
    """Un parcours sans portfolio : la case de gratuité ne dépend pas du contenu, et publier dix projets
    de portfolio avec leurs grilles coûtait une minute par test."""
    return parcours(title=titre, portfolio=(), projets_attendus=0, **autres)


class TestGratuiteAdministree(FrappeTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        if not frappe.db.exists("Custom Field", {"dt": "LMS Course", "fieldname": administree.CHAMP}):
            install.preparer_parcours_gratuits()  # DDL : valide la transaction, comme toute pose de champ

    def setUp(self):
        self.parcours = parcours_nu(TITRE, gratuit=True)
        self.cours = jetable(depot().creer(self.parcours))

    def tearDown(self):
        frappe.db.rollback()

    def gratuit(self, cours: str | None = None) -> int:
        return int(frappe.db.get_value("LMS Course", cours or self.cours, CHAMP_GRATUIT) or 0)

    def decider(self, gratuit: bool) -> None:
        """La case cochée ou décochée dans l'administration, par le chemin du formulaire."""
        doc = frappe.get_doc("LMS Course", self.cours)
        doc.set(CHAMP_GRATUIT, int(gratuit))
        doc.save(ignore_permissions=True)

    def test_la_publication_pose_la_gratuite_et_ne_decide_rien(self):
        self.assertEqual(self.gratuit(), 1)
        self.assertFalse(administree.decidee(self.cours),
                         "la publication n'est pas une décision de l'administration")

    def test_decochee_dans_l_administration_elle_le_reste_apres_republication(self):
        self.decider(False)
        self.assertTrue(administree.decidee(self.cours))
        depot().remplacer(self.cours, self.parcours)
        self.assertEqual(self.gratuit(), 0)

    def test_decochee_elle_le_reste_aussi_sur_un_parcours_qui_a_des_inscrits(self):
        """`completer` est le chemin d'un parcours conservé tel quel : il pose les drapeaux sans republier."""
        self.decider(False)
        depot().completer(self.cours, self.parcours)
        self.assertEqual(self.gratuit(), 0)

    def test_recochee_dans_l_administration_la_gratuite_tient_aussi(self):
        self.decider(False)
        self.decider(True)
        depot().remplacer(self.cours, self.parcours)
        self.assertEqual(self.gratuit(), 1)
        self.assertTrue(administree.decidee(self.cours))

    def test_marque_retiree_le_fichier_reprend_la_main(self):
        self.decider(False)
        frappe.db.set_value("LMS Course", self.cours, administree.CHAMP, 0)
        depot().remplacer(self.cours, self.parcours)
        self.assertEqual(self.gratuit(), 1)

    def test_un_parcours_muet_dans_le_fichier_laisse_la_case_telle_quelle(self):
        """Règle d'avant, inchangée : le fichier qui ne demande rien n'efface pas le choix de l'administration."""
        p = parcours_nu(PAYANT)
        cours = jetable(depot().creer(p))
        self.assertEqual(self.gratuit(cours), 0)
        frappe.db.set_value("LMS Course", cours, CHAMP_GRATUIT, 1)
        depot().remplacer(cours, p)
        self.assertEqual(self.gratuit(cours), 1)
        self.assertFalse(administree.decidee(cours))


def tearDownModule():
    effacer_jetables()
