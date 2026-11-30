"""La page publique d'une filière : ce qu'elle montre, et ce qu'elle refuse de montrer.

Ces cas ne tournent que dans le conteneur : la page lit la base à chaque ligne — la filière, ses
sous-parcours, leur offre, leur famille. Les mettre en défaut sans base reviendrait à éprouver des
simulacres.

Deux décisions comptent plus que l'affichage, et ce sont des décisions de sécurité :

1. **une filière absente, non publiée, ou dont aucun sous-parcours n'est visible rend la même
   réponse** — « n'existe pas ». La différence entre deux réponses apprendrait à un visiteur
   qu'une filière se prépare ;
2. **les sous-parcours passent par le filtre du catalogue**. Sans cela, la page serait un
   contournement : un parcours caché s'y lirait par son titre, son introduction et son prix.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.filiere import Filiere, Membre
from openlab_academy.infrastructure import depot_filieres_frappe as depot
from openlab_academy.infrastructure import domaines_frappe
from openlab_academy.infrastructure import reglages_source_frappe as reglages_source
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours
from openlab_academy.tests.sans_lancement import sans_parcours_limites, sans_phase_de_lancement
from openlab_academy.www import filiere_publique

CLE = "filiere-publique-test"


class Contexte:
    """Ce que Frappe passe à `get_context` : un porteur d'attributs, et rien de plus."""


class Base(FrappeTestCase):
    """Une filière publiée de deux sous-parcours publiés, sur un site dont rien n'est caché."""

    def setUp(self):
        sans_phase_de_lancement(self)
        sans_parcours_limites(self)
        domaines_frappe.preparer()
        depot.preparer()
        self.cours = [DepotFrappe(commit=False).creer(parcours(title=f"Sous-parcours {n}"))
                      for n in ("I", "II")]
        self.filiere = depot.DepotFilieresFrappe().creer(self._filiere(), self.cours)
        frappe.form_dict = frappe._dict()

    def tearDown(self):
        frappe.form_dict = frappe._dict()
        frappe.db.rollback()

    def _filiere(self, cle=CLE, domaine="systeme") -> Filiere:
        return Filiere(cle=cle, titre="Filière de test", introduction="Deux sous-parcours.",
                       couverture="couverture-filiere-devops.svg", domaine=domaine,
                       teinte="Orange",
                       membres=tuple(Membre(m, m.upper(), r)
                                     for r, m in enumerate(("i", "ii"), 1)))

    def _ouvrir_les_inscriptions(self) -> None:
        """La façade ne prend aucune inscription tant que la case n'est pas cochée, et elle naît
        décochée : sur un site neuf, aucun parcours n'est « ouvert », pas même un gratuit. Un test
        qui compte les ouverts doit donc poser lui-même cette condition, au lieu de la tenir de
        l'état du banc où il se trouve."""
        reglages = frappe.get_single(reglages_source.DOCTYPE)
        reglages.inscriptions_ouvertes = 1
        reglages.save(ignore_permissions=True)
        frappe.clear_document_cache(reglages_source.DOCTYPE, reglages_source.DOCTYPE)

    def _rendre(self, cle=CLE) -> Contexte:
        """La page, telle que Frappe l'appelle : la clé vient de l'URL, pas d'un argument."""
        frappe.form_dict = frappe._dict(filiere=cle)
        contexte = Contexte()
        filiere_publique.get_context(contexte)
        return contexte


class TestPageTrouvee(Base):
    def test_la_page_porte_la_filiere_et_ses_sous_parcours(self):
        contexte = self._rendre()

        self.assertEqual(contexte.cle, CLE)
        self.assertEqual(contexte.titre, "Filière de test")
        self.assertEqual(contexte.introduction, "Deux sous-parcours.")
        self.assertEqual(contexte.nombre, 2)
        self.assertEqual(contexte.title, "Filière de test")
        self.assertEqual(contexte.no_cache, 1)
        self.assertEqual(contexte.lien_parcours, "/parcours")

    def test_les_cartes_suivent_l_ordre_de_la_table_et_portent_leur_rang(self):
        """L'ordre vient d'`idx`, la colonne que l'amont maintient : c'est la progression décidée
        dans le YAML, et un visiteur qui lit « 2 sur 2 » en premier ne sait plus par où commencer."""
        cartes = self._rendre().cartes

        self.assertEqual([c["name"] for c in cartes], self.cours)
        self.assertEqual([c["rang"] for c in cartes], [1, 2])
        self.assertEqual([c["rang_lisible"] for c in cartes], ["1 sur 2", "2 sur 2"])
        self.assertEqual([c["lien"] for c in cartes],
                         [f"/parcours/{nom}" for nom in self.cours])

    def test_l_ordre_de_la_table_prime_sur_celui_du_catalogue(self):
        """Le catalogue rend les parcours du plus récent au plus ancien : l'inverse de la filière,
        dont les parties se suivent. Sans le tri final, la partie II s'afficherait en tête."""
        depot.DepotFilieresFrappe().remplacer(self.filiere, self._filiere(),
                                              list(reversed(self.cours)))

        self.assertEqual([c["name"] for c in self._rendre().cartes], list(reversed(self.cours)))

    def test_la_couverture_affichee_est_l_adresse_du_fichier_joint(self):
        """Et non le nom du fichier source : la page sert une adresse à un navigateur. Tant que
        rien n'est joint, elle est vide — le gabarit retombe alors sur sa couleur de famille."""
        self.assertEqual(self._rendre().couverture, "")

        frappe.db.set_value(depot.DOCTYPE, self.filiere, depot.IMAGE, "/files/couverture.svg")

        self.assertEqual(self._rendre().couverture, "/files/couverture.svg")

    def test_la_famille_du_domaine_donne_le_libelle_et_la_teinte(self):
        famille = domaines_frappe.par_cle()["systeme"]
        contexte = self._rendre()

        self.assertEqual(contexte.famille, famille.libelle)
        self.assertEqual(contexte.teinte, famille.teinte)

    def test_un_domaine_inconnu_laisse_la_famille_vide_plutot_que_de_lever(self):
        """Un domaine retiré de l'administration ne doit pas rendre la page introuvable : la
        filière reste, elle perd sa couleur."""
        frappe.db.set_value(depot.DOCTYPE, self.filiere, depot.DOMAINE, "domaine-disparu")

        contexte = self._rendre()

        self.assertEqual((contexte.famille, contexte.teinte), ("", ""))

    def test_les_seances_se_comptent_sur_la_filiere_entiere(self):
        contexte = self._rendre()

        self.assertEqual(contexte.seances, sum(c.get("seances", 0) for c in contexte.cartes))

    def test_un_sous_parcours_gratuit_compte_parmi_les_ouverts(self):
        """`etat_de` rend « libre » pour un parcours gratuit et ouvert, « ouvert » pour un payant.
        Ne compter que « ouvert » faisait disparaître la ligne entière d'une filière de
        sous-parcours gratuits — celle d'Agents IA, justement. Fermés, ils ne comptent pas."""
        self._ouvrir_les_inscriptions()

        self.assertEqual(self._rendre().ouverts, 0)

        frappe.db.set_value("LMS Course", self.cours[0], CHAMP_GRATUIT, 1)

        self.assertEqual(self._rendre().ouverts, 1)


class TestPageRefusee(Base):
    """Trois situations, une seule réponse : « n'existe pas »."""

    def test_sans_cle_dans_l_url(self):
        frappe.form_dict = frappe._dict()
        with self.assertRaises(frappe.DoesNotExistError):
            filiere_publique.get_context(Contexte())

    def test_une_cle_inconnue(self):
        with self.assertRaises(frappe.DoesNotExistError):
            self._rendre("filiere-qui-n-existe-pas")

    def test_une_filiere_non_publiee(self):
        """Non publiée veut dire « se prépare » : la page doit se taire, et non l'annoncer."""
        frappe.db.set_value(depot.DOCTYPE, self.filiere, depot.PUBLIEE, 0)

        with self.assertRaises(frappe.DoesNotExistError):
            self._rendre()

    def test_une_filiere_dont_aucun_sous_parcours_n_est_visible(self):
        """Elle promettrait une progression vide, et laisserait lire des parcours dépubliés."""
        for nom in self.cours:
            frappe.db.set_value("LMS Course", nom, "published", 0)

        with self.assertRaises(frappe.DoesNotExistError):
            self._rendre()

    def test_une_filiere_sans_aucun_sous_parcours(self):
        """Le même refus, par l'autre chemin : la table est vide, et non ses lignes invisibles."""
        frappe.db.delete("LMS Program Course", {"parent": self.filiere})

        with self.assertRaises(frappe.DoesNotExistError):
            self._rendre()

    def test_un_sous_parcours_cache_ne_se_lit_pas_par_la_page(self):
        """Le cœur du contournement : la page ne doit pas servir ce que le catalogue refuse."""
        frappe.db.set_value("LMS Course", self.cours[1], "published", 0)

        cartes = self._rendre().cartes

        self.assertEqual([c["name"] for c in cartes], [self.cours[0]])
        self.assertEqual([c["rang_lisible"] for c in cartes], ["1 sur 1"])
