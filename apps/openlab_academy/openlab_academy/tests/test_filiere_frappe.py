"""La filière persistée : publication, visibilité, et le contournement qu'elle ne doit pas ouvrir.

Ces cas ne tournent que dans le conteneur, parce qu'ils portent sur la persistance. Le plus
important d'entre eux n'est pas fonctionnel mais de sécurité : `lms.lms.utils.enroll_in_program`
est exposé au web et n'exige qu'une chose, que le programme soit publié. Publier le nôtre
laisserait n'importe quel utilisateur connecté se déclarer membre de la filière sans facturation.
Le test le vérifie plutôt que de s'en remettre au commentaire qui l'explique.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.application.publier_filieres import PublierFilieres, Statut
from openlab_academy.domain.filiere import Filiere, Membre
from openlab_academy.infrastructure import depot_filieres_frappe as depot
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours

CLE = "filiere-test"


class TestFiliereFrappe(FrappeTestCase):
    def setUp(self):
        depot.preparer()
        self.depot_cours = DepotFrappe(commit=False)
        self.depot = depot.DepotFilieresFrappe()
        self.cours = [self.depot_cours.creer(parcours(title=f"Parcours filière {n}"))
                      for n in ("A", "B")]

    def tearDown(self):
        frappe.db.rollback()

    def _filiere(self, membres=("a", "b")) -> Filiere:
        return Filiere(cle=CLE, titre="Parcours de test", introduction="Deux sous-parcours.",
                       couverture="couverture-filiere-devops.svg", domaine="systeme",
                       teinte="Orange",
                       membres=tuple(Membre(m, m.upper(), r)
                                     for r, m in enumerate(membres, 1)))

    def test_creation_puis_republication_ne_duplique_pas(self):
        """Le seed tourne à chaque migration : publier deux fois doit laisser une seule filière."""
        filiere = self._filiere()
        identifiant = self.depot.creer(filiere, self.cours)
        self.assertEqual(self.depot.trouver(CLE), identifiant)

        self.depot.remplacer(identifiant, filiere, self.cours)
        self.assertEqual(frappe.db.count(depot.DOCTYPE, {depot.CLE: CLE}), 1)
        lignes = frappe.get_all("LMS Program Course", {"parent": identifiant}, ["course"],
                                order_by="idx asc")
        self.assertEqual([l.course for l in lignes], self.cours)

    def test_l_ordre_des_membres_est_celui_de_la_filiere(self):
        identifiant = self.depot.creer(self._filiere(), list(reversed(self.cours)))
        lignes = frappe.get_all("LMS Program Course", {"parent": identifiant}, ["course"],
                                order_by="idx asc")
        self.assertEqual([l.course for l in lignes], list(reversed(self.cours)))

    def test_le_programme_reste_non_publie_en_amont(self):
        """Publier le programme ouvrirait `enroll_in_program` : adhésion gratuite, sans facture."""
        identifiant = self.depot.creer(self._filiere(), self.cours)
        self.assertEqual(frappe.db.get_value(depot.DOCTYPE, identifiant, "published"), 0)
        self.assertEqual(frappe.db.get_value(depot.DOCTYPE, identifiant, depot.PUBLIEE), 1)

    def test_l_adhesion_directe_est_refusee(self):
        from lms.lms.utils import validate_program_enrollment

        identifiant = self.depot.creer(self._filiere(), self.cours)
        with self.assertRaises(frappe.ValidationError):
            validate_program_enrollment(identifiant)
        self.assertEqual(frappe.db.count("LMS Program Member", {"parent": identifiant}), 0)

    def test_la_couverture_est_jointe_et_publique(self):
        identifiant = self.depot.creer(self._filiere(), self.cours)
        self.depot.joindre_couverture(identifiant, "couverture-filiere-devops.svg")
        adresse = frappe.db.get_value(depot.DOCTYPE, identifiant, depot.IMAGE)
        self.assertTrue(adresse.startswith("/files/"), adresse)
        fichier = frappe.get_all("File", {"attached_to_doctype": depot.DOCTYPE,
                                          "attached_to_name": identifiant}, ["is_private"])
        self.assertEqual([f.is_private for f in fichier], [0])

    def test_seul_un_sous_parcours_publie_entre_dans_la_filiere(self):
        """Un parcours retiré du catalogue ne doit pas rester listé sur la page de filière."""
        frappe.db.set_value("LMS Course", self.cours[1], "published", 0)
        trouves = self.depot.cours_de(["10-culture-devops-et-agilite"])
        self.assertNotIn(self.cours[1], trouves.values())

    def test_un_titre_change_renomme_le_document(self):
        """Le cas réellement rencontré : le YAML dit « Parcours DevOps », le site affiche l'ancien.

        `LMS Program` se nomme d'après son titre, et Frappe réaligne le titre sur le nom à chaque
        enregistrement : écrire `doc.title` ne suffit pas, la valeur revient. Le dépôt doit donc
        renommer, et rendre l'identifiant à jour pour que la couverture ne se joigne pas à un
        document disparu.
        """
        ancien = self.depot.creer(self._filiere(), self.cours)
        self.assertEqual(ancien, "Parcours de test")

        renommee = Filiere(cle=CLE, titre="Parcours de test renomme",
                           introduction="Deux sous-parcours.",
                           couverture="couverture-filiere-devops.svg", domaine="systeme",
                           teinte="Orange",
                           membres=tuple(Membre(m, m.upper(), r)
                                         for r, m in enumerate(("a", "b"), 1)))
        nouveau = self.depot.remplacer(ancien, renommee, self.cours)

        self.assertEqual(nouveau, "Parcours de test renomme")
        self.assertEqual(frappe.db.get_value(depot.DOCTYPE, nouveau, "title"),
                         "Parcours de test renomme")
        self.assertFalse(frappe.db.exists(depot.DOCTYPE, ancien))
        self.assertEqual(frappe.db.count(depot.DOCTYPE, {depot.CLE: CLE}), 1)
        lignes = frappe.get_all("LMS Program Course", {"parent": nouveau}, ["course"],
                                order_by="idx asc")
        self.assertEqual([l.course for l in lignes], self.cours)


class TestPublicationFiliere(FrappeTestCase):
    def setUp(self):
        depot.preparer()

    def tearDown(self):
        frappe.db.rollback()

    def test_une_filiere_sans_membre_publie_est_ignoree(self):
        filiere = Filiere(cle="vide-test", titre="Parcours vide", introduction="Rien.",
                          couverture="couverture-filiere-devops.svg", domaine="systeme",
                          teinte="Orange", membres=(Membre("absent", "Absent", 1),))
        statuts = PublierFilieres(depot.DepotFilieresFrappe(), lambda _: None).executer([filiere])
        self.assertEqual(statuts["Parcours vide"], Statut.IGNORE)
        self.assertIsNone(frappe.db.get_value(depot.DOCTYPE, {depot.CLE: "vide-test"}, "name"))
