"""Ce que la page a le droit de savoir d'une séance : `etat_de_la_seance`.

Ce point d'entrée ne fait que dessiner un bouton, et c'est précisément ce qui le rend facile à
sous-estimer. Il rend pourtant deux choses qui ne regardent pas n'importe qui : le titre des
leçons d'un parcours, et l'état d'avancement de celui qui demande.

Ce qui est tenu ici :

- **le refus passe avant toute lecture** — un parcours fermé, caché ou impayé ne dit pas davantage
  ici qu'ailleurs, et même l'existence d'un couple chapitre-leçon ne se devine pas par cet appel
  (OWASP A01) ;
- **l'inscription est exigée** — sans elle, qui devinait un nom de parcours obtenait ses titres de
  leçons et, leçon par leçon, l'avancement d'autrui ;
- **l'adresse de la suite vient du serveur** — le navigateur ne connaît ni l'ordre des chapitres,
  ni les leçons qu'on lui cache, et la lui faire calculer reviendrait à le laisser décider de ce
  qui s'ouvre ;
- **un refus est muet, pas en erreur** — cet appel ne sert qu'à dessiner un bouton, et un bouton
  absent vaut mieux qu'une page en échec.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.parcours import Bloc, Module
from openlab_academy.entrypoints.avis import etat_de_la_seance
from openlab_academy.infrastructure.contenus_parcours_frappe import seances_ordonnees
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.tests.fabriques import parcours

TITRE = "Parcours de test etat de seance"
APPRENANT = "Administrator"
VIDE = {"manques": [], "travail_acheve": False, "suivante": "", "titre_suivante": ""}

PREMIERE = "Première séance"
SECONDE = "Seconde séance"


class _Socle(FrappeTestCase):
    """Un parcours à deux séances : sans la seconde, « la suivante » n'a rien à désigner."""

    def setUp(self):
        self.cours = DepotFrappe(commit=False).creer(parcours(
            title=TITRE,
            blocs=(Bloc("B1", (Module("01", PREMIERE, "c", "l"),
                               Module("02", SECONDE, "c", "l"))),)))

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def _inscrire(self, membre=APPRENANT):
        frappe.get_doc({"doctype": "LMS Enrollment", "course": self.cours, "member": membre,
                        "member_type": "Student"}).insert(ignore_permissions=True)


class TestCeQuiEstRefuse(_Socle):
    def test_un_visiteur_n_obtient_rien(self):
        frappe.set_user("Guest")
        self.assertEqual(etat_de_la_seance(self.cours, 1, 1), VIDE)

    def test_un_non_inscrit_n_obtient_rien(self):
        """Sans cela, deviner un nom de parcours suffisait à en lire les titres et l'avancement."""
        self.assertEqual(etat_de_la_seance(self.cours, 1, 1), VIDE)

    def test_le_refus_ne_laisse_filtrer_aucun_titre(self):
        """Le rendu d'un non-inscrit est exactement celui d'un parcours vide : rien à comparer."""
        rendu = etat_de_la_seance(self.cours, 1, 1)
        self.assertNotIn(SECONDE, str(rendu))

    def test_un_parcours_inconnu_n_obtient_rien(self):
        self.assertEqual(etat_de_la_seance("parcours-qui-n-existe-pas", 1, 1), VIDE)

    def test_un_nom_de_parcours_vide_n_obtient_rien(self):
        """Un nom qui n'est pas du texte est déjà refusé par Frappe, sur l'annotation du
        paramètre : seul le texte vide atteint la fonction, et il doit rester muet."""
        self.assertEqual(etat_de_la_seance("", 1, 1), VIDE)

    def test_des_numeros_qui_ne_sont_pas_des_nombres_n_obtiennent_rien(self):
        """Les numéros viennent de l'adresse, donc du navigateur : ils ne sont jamais crus."""
        self._inscrire()
        for chapitre, numero in (("un", 1), (1, "deux"), (None, 1), (1, None)):
            with self.subTest(chapitre=chapitre, numero=numero):
                self.assertEqual(etat_de_la_seance(self.cours, chapitre, numero), VIDE)

    def test_un_couple_chapitre_lecon_inexistant_n_obtient_rien(self):
        self._inscrire()
        self.assertEqual(etat_de_la_seance(self.cours, 9, 9), VIDE)


class TestCeQuiEstRendu(_Socle):
    def setUp(self):
        super().setUp()
        self._inscrire()

    def test_la_premiere_seance_mene_a_la_seconde(self):
        """Le titre rendu est celui de la leçon, numéro compris : c'est lui que porte le bouton,
        et le numéro y situe l'apprenant dans le parcours."""
        rendu = etat_de_la_seance(self.cours, 1, 1)
        self.assertEqual(rendu["suivante"], "1-2")
        self.assertEqual(rendu["titre_suivante"], "02 · " + SECONDE)

    def test_la_derniere_seance_ne_mene_nulle_part(self):
        """Pas de bouton mort en fin de parcours : c'est le jalon qui prend la suite.

        La dernière n'est pas celle du dernier bloc : les projets du portfolio et le jalon ont
        chacun leur chapitre, et le LMS les enchaîne comme les autres."""
        derniere = seances_ordonnees(self.cours)[-1][0]
        chapitre, numero = derniere.split("-")
        rendu = etat_de_la_seance(self.cours, chapitre, numero)
        self.assertEqual(rendu["suivante"], "")
        self.assertEqual(rendu["titre_suivante"], "")

    def test_une_seance_dont_le_travail_reste_a_faire_le_dit(self):
        """Le bouton est gris, et son infobulle nomme ce qui manque : encore faut-il le rendre."""
        rendu = etat_de_la_seance(self.cours, 1, 1)
        self.assertFalse(rendu["travail_acheve"])
        self.assertTrue(rendu["manques"])

    def test_l_avis_ne_compte_pas_comme_du_travail(self):
        """L'avis ne ferme pas la séance : il ferme l'ouverture de la suivante, et pas ce bouton."""
        self.assertNotIn("avis", etat_de_la_seance(self.cours, 1, 1)["manques"])


class TestLOrdreDesSeances(_Socle):
    def test_les_seances_sont_rendues_dans_l_ordre_avec_leur_adresse(self):
        """L'adresse est celle que le LMS met dans l'URL, reconstruite depuis les `idx`.

        Le parcours ne s'arrête pas à ses blocs : chaque projet du portfolio et le jalon portent
        leur propre chapitre, et une leçon chacun. Les y oublier laisserait un bouton mort au
        bout du premier bloc."""
        adresses = [adresse for adresse, _ in seances_ordonnees(self.cours)]
        self.assertEqual(adresses[:2], ["1-1", "1-2"])
        self.assertGreater(len(adresses), 2, "les chapitres de projets manquent à l'appel")
        self.assertEqual(len(adresses), len(set(adresses)))
        rangs = [tuple(int(n) for n in a.split("-")) for a in adresses]
        self.assertEqual(rangs, sorted(rangs))

    def test_un_parcours_inconnu_n_a_aucune_seance(self):
        self.assertEqual(seances_ordonnees("parcours-qui-n-existe-pas"), ())
