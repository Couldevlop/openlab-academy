"""La porte d'entrée de la note : `noter_lecon`.

C'est le seul endroit où une valeur venue du navigateur entre dans la base pour cette
fonctionnalité, et c'est aussi ce qui ouvre la séance suivante. Deux raisons de l'éprouver pièce
par pièce plutôt que de lui faire confiance.

Ce qui est tenu ici :

- **l'apprenant vient de la session, jamais du corps de la requête** — sinon un inscrit noterait à
  la place d'un autre, et la séance suivante s'ouvrirait toute seule pour quelqu'un qui n'a rien
  fait (OWASP A01) ;
- **la note est validée par le domaine** — 1 à 5, et rien d'autre, quelle que soit la forme reçue ;
- **la leçon doit être terminée** — on note ce qu'on a fait ; demandée avant, la note recueille une
  humeur, pas un avis ;
- **un second dépôt ne remplace pas le premier** — deux demandes pour une même page ne doivent pas
  faire d'une note hésitante la note finale.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.progression import AVIS
from openlab_academy.entrypoints.avis import etat_de_la_lecon, noter_lecon
from openlab_academy.infrastructure.depot_frappe import DepotFrappe
from openlab_academy.infrastructure.progression_frappe import DOCTYPE_AVIS
from openlab_academy.tests.fabriques import parcours

TITRE = "Parcours de test avis"
APPRENANT = "Administrator"


class TestNoterUneLecon(FrappeTestCase):
    def setUp(self):
        self.cours = DepotFrappe(commit=False).creer(parcours(title=TITRE))
        self.lecon = frappe.get_all("Course Lesson", {"course": self.cours},
                                    pluck="name", order_by="creation")[0]
        frappe.get_doc({"doctype": "LMS Enrollment", "course": self.cours,
                        "member": APPRENANT, "member_type": "Student"}).insert(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def terminer(self):
        """Marque la leçon « Complete », comme le fait le LMS quand le travail est fait."""
        frappe.get_doc({"doctype": "LMS Course Progress", "course": self.cours,
                        "lesson": self.lecon, "member": APPRENANT,
                        "status": "Complete"}).insert(ignore_permissions=True)

    def notes_posees(self):
        return frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon, "apprenant": APPRENANT},
                              pluck="etoiles")

    # --- ce qui est refusé ---------------------------------------------------
    def test_un_visiteur_ne_note_pas(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            noter_lecon(self.lecon, 4)

    def test_une_lecon_inconnue_est_refusee(self):
        """Le nom vient du navigateur : il n'est jamais pris pour argent comptant.

        Deux barrières, et la première n'est pas la nôtre : l'annotation `lecon: str` du décorateur
        `whitelist` fait rejeter par Frappe tout ce qui n'est pas une chaîne, avant que la fonction
        ne s'exécute. Le test accepte donc l'un ou l'autre refus — ce qui compte est qu'aucune de ces
        valeurs n'atteigne la base.
        """
        self.terminer()
        refus = (frappe.exceptions.ValidationError, frappe.exceptions.FrappeTypeError)
        for valeur in ("lecon-qui-n-existe-pas", "", None, 42):
            with self.subTest(valeur), self.assertRaises(refus):
                noter_lecon(valeur, 4)
        self.assertEqual(self.notes_posees(), [])

    def test_une_note_hors_bornes_est_refusee(self):
        self.terminer()
        for valeur in (0, 6, -1, 99, "abc", "", None, "4.5"):
            with self.subTest(valeur), self.assertRaises(frappe.exceptions.ValidationError):
                noter_lecon(self.lecon, valeur)
        self.assertEqual(self.notes_posees(), [])

    def test_une_lecon_non_terminee_ne_se_note_pas(self):
        """L'avis vient après la séance. Demandé avant, il note l'humeur du moment."""
        with self.assertRaises(frappe.exceptions.ValidationError):
            noter_lecon(self.lecon, 5)
        self.assertEqual(self.notes_posees(), [])

    # --- ce qui passe --------------------------------------------------------
    def test_la_note_est_enregistree(self):
        self.terminer()
        self.assertEqual(noter_lecon(self.lecon, 4)["etoiles"], 4)
        self.assertEqual(self.notes_posees(), [4])

    def test_une_note_ecrite_en_texte_est_acceptee(self):
        """Le navigateur envoie du JSON : une note peut arriver en chaîne. Le domaine la ramène."""
        self.terminer()
        self.assertEqual(noter_lecon(self.lecon, "3")["etoiles"], 3)

    def test_un_second_depot_ne_remplace_pas_le_premier(self):
        self.terminer()
        noter_lecon(self.lecon, 5)
        seconde = noter_lecon(self.lecon, 1)
        self.assertEqual((seconde["etoiles"], seconde.get("deja")), (5, True))
        self.assertEqual(self.notes_posees(), [5])

    def test_les_points_coches_sont_enregistres_un_par_un(self):
        """Une case par proposition : l'équipe les compte depuis la console, sans rien écrire."""
        self.terminer()
        noter_lecon(self.lecon, 4, ["sujet", "rythme"])
        pose = frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon},
                              ["point_sujet", "point_explications", "point_exemples",
                               "point_attentes", "point_rythme"])[0]
        self.assertEqual((pose.point_sujet, pose.point_rythme), (1, 1))
        self.assertEqual((pose.point_explications, pose.point_exemples, pose.point_attentes), (0, 0, 0))

    def test_un_avis_sans_aucune_case_passe(self):
        """Un apprenant qui n'a rien apprécié doit pouvoir le dire : c'est le signal le plus utile."""
        self.terminer()
        noter_lecon(self.lecon, 1, [])
        pose = frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon}, ["etoiles", "point_sujet"])[0]
        self.assertEqual((pose.etoiles, pose.point_sujet), (1, 0))

    def test_un_point_inconnu_est_refuse_et_rien_n_est_ecrit(self):
        """Les codes viennent du navigateur : ils ne sont jamais pris tels quels."""
        self.terminer()
        with self.assertRaises(frappe.exceptions.ValidationError):
            noter_lecon(self.lecon, 4, ["sujet", "inventé"])
        self.assertEqual(self.notes_posees(), [])

    def test_les_points_arrives_en_texte_json_sont_lus(self):
        """Un envoi en formulaire porterait la liste en texte : on ne perd pas l'avis sur une forme."""
        self.terminer()
        noter_lecon(self.lecon, 3, '["exemples"]')
        self.assertEqual(frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon},
                                        pluck="point_exemples"), [1])

    def test_la_note_est_portee_au_compte_de_la_session(self):
        """Rien dans l'appel ne désigne l'apprenant : il vient de la session, et de là seulement."""
        self.terminer()
        noter_lecon(self.lecon, 2)
        pose = frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon}, ["apprenant", "cours"])
        self.assertEqual([(a.apprenant, a.cours) for a in pose], [(APPRENANT, self.cours)])


class TestUnNonInscrit(FrappeTestCase):
    """Le même parcours, mais personne n'y est inscrit : la note doit être refusée.

    La classe est à part parce que son absence d'inscription *est* le cas : le socle au-dessus
    inscrit l'apprenant dans son `setUp`, et l'y désinscrire ensuite reviendrait à éprouver un
    chemin que la base ne connaît pas.

    Sans cette barrière, qui devinait un nom de leçon pouvait noter un parcours qu'il n'a pas acheté.
    """

    def setUp(self):
        self.cours = DepotFrappe(commit=False).creer(parcours(title=TITRE + " sans inscrit"))
        self.lecon = frappe.get_all("Course Lesson", {"course": self.cours},
                                    pluck="name", order_by="creation")[0]

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_il_ne_note_pas(self):
        with self.assertRaises(frappe.PermissionError):
            noter_lecon(self.lecon, 4)

    def test_et_rien_n_est_ecrit(self):
        """Le refus doit précéder l'écriture, pas la suivre."""
        with self.assertRaises(frappe.PermissionError):
            noter_lecon(self.lecon, 4)
        self.assertEqual(frappe.get_all(DOCTYPE_AVIS, {"lecon": self.lecon}, pluck="name"), [])


class TestCeQueLaPageApprendDUneLecon(FrappeTestCase):
    """`etat_de_la_lecon` : ce qui reste à faire, rendu par le serveur et non deviné par la page.

    Ce point d'entrée ne dessine qu'un bouton et un popup, et c'est ce qui le rend facile à
    sous-estimer : il rend l'avancement de celui qui demande. Il n'avait aucun test.

    Deux choses s'y tiennent, et la seconde est la plus fine :

    * **un refus est muet, pas en erreur** — un visiteur ou une leçon inconnue reçoit un état vide,
      parce qu'un bouton absent vaut mieux qu'une page en échec ;
    * **l'avis ne compte pas comme du travail** — il ferme l'ouverture de la suivante, pas la leçon
      elle-même. Les confondre grisait le bouton d'une séance dont tout le travail était rendu.
    """

    VIDE = {"manques": [], "travail_acheve": False, "avis_requis": False}

    def setUp(self):
        self.cours = DepotFrappe(commit=False).creer(parcours(title=TITRE + " etat"))
        self.lecon = frappe.get_all("Course Lesson", {"course": self.cours},
                                    pluck="name", order_by="creation")[0]
        frappe.get_doc({"doctype": "LMS Enrollment", "course": self.cours,
                        "member": APPRENANT, "member_type": "Student"}).insert(ignore_permissions=True)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def test_un_visiteur_n_apprend_rien(self):
        frappe.set_user("Guest")
        self.assertEqual(etat_de_la_lecon(self.lecon), self.VIDE)

    def test_une_lecon_inconnue_rend_un_etat_vide_et_non_une_erreur(self):
        """Le nom vient de l'adresse : une page qui échoue sur un nom tordu est une page de moins."""
        for valeur in ("lecon-qui-n-existe-pas", ""):
            with self.subTest(valeur):
                self.assertEqual(etat_de_la_lecon(valeur), self.VIDE)

    def test_le_refus_ne_laisse_filtrer_aucun_titre(self):
        """L'état d'un visiteur est exactement celui d'une leçon inconnue : rien à comparer."""
        frappe.set_user("Guest")
        self.assertNotIn(TITRE, str(etat_de_la_lecon(self.lecon)))

    def test_une_lecon_dont_le_travail_reste_a_faire_le_dit(self):
        etat = etat_de_la_lecon(self.lecon)
        self.assertFalse(etat["travail_acheve"])
        self.assertTrue(etat["manques"])

    def test_l_avis_ne_compte_pas_comme_du_travail(self):
        """Il est annoncé à part, par `avis_requis` : le bouton et le popup ne sont pas la même porte."""
        etat = etat_de_la_lecon(self.lecon)
        self.assertEqual(etat["avis_requis"], AVIS in etat["manques"])
        self.assertEqual(etat["travail_acheve"], not [m for m in etat["manques"] if m != AVIS])
