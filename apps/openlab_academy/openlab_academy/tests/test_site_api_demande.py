"""Les deux routes publiques de l'inscription, éprouvées en visiteur anonyme.

Ces tests s'exécutent en `Guest`, et c'est le point : en Administrator ils emprunteraient un chemin
que la production ne prend jamais, et les droits ne prouveraient rien.

Trois propriétés sont gardées ici.

**La réponse de la demande est constante.** Qu'une adresse ait déjà un compte ou non, la route
répond la même chose. Autrement, elle devient un moyen de savoir qui est inscrit à l'académie.

**La route n'écrit qu'une demande.** Aucun compte ne naît d'un POST anonyme ; seule la confirmation
par courriel en crée un.

**Les refus ne disent pas pourquoi.** Un jeton invalide, expiré ou déjà servi reçoivent le même
message : distinguer les cas ferait de cette route un oracle.

Ce que ces tests **ne** mesurent pas, et qui se vérifie à la main sur la pile : la limite de débit,
la méthode imposée et l'ouverture aux visiteurs. Les trois sont portées par des décorateurs que
Frappe n'applique qu'à une vraie requête HTTP (`if not frappe.request: return fn(...)`) ; un appel
Python direct les traverse sans les toucher.
"""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.entrypoints.site_api import confirmer_demande, demander_inscription
from openlab_academy.infrastructure.depot_dossiers_frappe import CHAMP_GRATUIT
from openlab_academy.infrastructure.reglages_source_frappe import DOCTYPE as DOCTYPE_REGLAGES
from openlab_academy.infrastructure.demandes_frappe import DOCTYPE, empreinte
from openlab_academy.tests.test_courriels_inscription import _un_compte_sortant

ADRESSE_CONNUE = "deja.connue@exemple.ci"
TITRE_ESSAI = "Parcours d essai des routes"


def _sans_validation(cas) -> None:
    """Neutralise la validation de transaction pour la duree du test.

    La confirmation valide sa prise de jeton : il le faut, sans quoi l'annulation de transaction
    d'un refus ressusciterait le jeton. Mais en test cette validation survit au `rollback` de la
    classe, et le compte cree reste en base : le test suivant prendrait alors la branche « compte
    existant » et ne mesurerait plus rien. La regle elle-meme est eprouvee la ou elle vit, sur le
    cas d'usage et ses doubles (`test_accueillir_un_apprenant`).
    """
    import unittest.mock

    patch = unittest.mock.patch.object(frappe.db, "commit")
    patch.start()
    cas.addCleanup(patch.stop)


def _inscriptions(ouvertes: bool) -> None:
    """Ouvre ou ferme les inscriptions publiques du site.

    Ce banc les laisse suspendues ; sans cette bascule, tous ces tests ne mesureraient que la
    suspension. Et la fermeture est elle-même un cas à éprouver : un lien de confirmation ne doit
    pas rouvrir une fenêtre fermée depuis.
    """
    doc = frappe.get_single(DOCTYPE_REGLAGES)
    doc.inscriptions_ouvertes = 1 if ouvertes else 0
    # La phase de lancement masque tout parcours hors de sa liste, et `refuser_inscription` refuse
    # alors l'inscription : un parcours d'essai y resterait inaccessible.
    doc.phase_lancement = 0
    doc.save(ignore_permissions=True)


def _un_parcours(publie: int = 1) -> str:
    """Un parcours d'essai, offert : sans tarif ni cohorte, un parcours payant serait « ferme ».

    La gratuite n'est pas une facilite ici : elle isole ce qu'on mesure. Le chemin payant a ses
    propres regles — cohorte d'accueil, tarif du jour, dossier — et elles sont deja eprouvees
    ailleurs. Ce qui s'eprouve ici est la demande et sa confirmation.
    """
    existant = frappe.db.get_value("LMS Course", {"title": TITRE_ESSAI})
    if not existant:
        existant = frappe.get_doc({"doctype": "LMS Course", "title": TITRE_ESSAI,
                                   "published": publie, "short_introduction": "i",
                                   "description": "d",
                                   "instructors": [{"instructor": "Administrator"}]}
                                  ).insert(ignore_permissions=True).name
    # La gratuité passe par le document, et non par une écriture directe : c'est le crochet de
    # sauvegarde qui décoche « inscription autonome désactivée » quand un parcours devient gratuit.
    # Écrite en base à côté, la case resterait cochée et le LMS refuserait l'inscription.
    doc = frappe.get_doc("LMS Course", existant)
    doc.published = publie
    doc.set(CHAMP_GRATUIT, 1)
    # « Inscription autonome désactivée » est posée ici aussi, et volontairement : le crochet qui la
    # décoche ne le fait qu'au moment où un parcours *devient* gratuit, et un parcours d'essai déjà
    # marqué gratuit ne repasse jamais par cette transition. Sans elle, le LMS refuse l'inscription
    # directe et ce n'est pas ce qu'on mesure.
    doc.disable_self_learning = 0
    doc.save(ignore_permissions=True)
    return existant


class TestRouteDemande(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        _un_compte_sortant()
        _inscriptions(True)
        self.parcours = _un_parcours()
        if not frappe.db.exists("User", ADRESSE_CONNUE):
            frappe.get_doc({"doctype": "User", "email": ADRESSE_CONNUE, "first_name": "Deja",
                            "enabled": 1, "user_type": "Website User",
                            "send_welcome_email": 0}).insert(ignore_permissions=True)
        frappe.db.delete(DOCTYPE)
        frappe.db.delete("Email Queue")
        _sans_validation(self)
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_la_reponse_est_la_meme_pour_une_adresse_connue_et_une_inconnue(self):
        connue = demander_inscription(self.parcours, "Kone", ADRESSE_CONNUE)
        inconnue = demander_inscription(self.parcours, "Kone", "jamais.vue@exemple.ci")
        self.assertEqual(connue, inconnue)
        self.assertEqual(connue, {"recu": True})

    def test_aucun_compte_n_est_cree_par_la_route(self):
        avant = frappe.db.count("User")
        demander_inscription(self.parcours, "Kone", "jamais.vue@exemple.ci")
        self.assertEqual(frappe.db.count("User"), avant)

    def test_une_demande_est_ecrite_et_un_courriel_depose(self):
        demander_inscription(self.parcours, "Kone", "  Awa@Exemple.CI ")
        self.assertEqual(frappe.db.count(DOCTYPE, {"courriel": "awa@exemple.ci"}), 1)
        self.assertEqual(frappe.db.count("Email Queue"), 1)

    def test_un_parcours_inexistant_est_traite_comme_inexistant(self):
        with self.assertRaises(frappe.DoesNotExistError):
            demander_inscription("parcours-fantome", "Kone", "awa@exemple.ci")
        self.assertEqual(frappe.db.count(DOCTYPE), 0)

    def test_un_parcours_retire_du_catalogue_est_traite_comme_inexistant(self):
        frappe.set_user("Administrator")
        _un_parcours(publie=0)
        frappe.set_user("Guest")
        with self.assertRaises(frappe.DoesNotExistError):
            demander_inscription(self.parcours, "Kone", "awa@exemple.ci")

    def test_une_demande_pendant_une_suspension_est_refusee_sans_courriel(self):
        """Inutile de promettre par courriel ce que le clic refusera au bout du compte."""
        frappe.set_user("Administrator")
        _inscriptions(False)
        frappe.set_user("Guest")
        try:
            with self.assertRaises(frappe.ValidationError):
                demander_inscription(self.parcours, "Kone", "suspendue@exemple.ci")
        finally:
            frappe.set_user("Administrator")
            _inscriptions(True)
        self.assertEqual(frappe.db.count(DOCTYPE), 0)
        self.assertEqual(frappe.db.count("Email Queue"), 0)

    def test_une_adresse_invalide_est_refusee_sans_nommer_de_compte(self):
        with self.assertRaises(frappe.ValidationError) as e:
            demander_inscription(self.parcours, "Kone", "awa.exemple.ci")
        self.assertNotIn("@", str(e.exception))

    def test_un_nom_vide_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            demander_inscription(self.parcours, "   ", "awa@exemple.ci")

    def test_un_nom_demesure_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            demander_inscription(self.parcours, "K" * 400, "awa@exemple.ci")

    def test_un_telephone_demesure_est_borne_et_non_refuse(self):
        """Un numéro mal saisi ne doit pas faire perdre une inscription : il est tronqué."""
        demander_inscription(self.parcours, "Kone", "awa@exemple.ci", "0" * 200)
        garde = frappe.db.get_value(DOCTYPE, {"courriel": "awa@exemple.ci"}, "telephone")
        self.assertLessEqual(len(garde), 40)


class TestRouteConfirmation(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")
        _un_compte_sortant()
        _inscriptions(True)
        self.parcours = _un_parcours()
        frappe.db.delete(DOCTYPE)
        frappe.db.delete("Email Queue")
        _sans_validation(self)
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_un_jeton_invalide_ne_dit_pas_pourquoi(self):
        with self.assertRaises(frappe.ValidationError) as e:
            confirmer_demande("jeton-faux")
        message = str(e.exception).lower()
        for aveu in ("expir", "existe", "servi", "rejou", "inconnu"):
            with self.subTest(aveu=aveu):
                self.assertNotIn(aveu, message)

    def test_un_jeton_vide_est_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            confirmer_demande("")

    def test_un_jeton_rejoue_est_refuse_et_ne_fait_qu_un_compte(self):
        demander_inscription(self.parcours, "Kone", "bout@exemple.ci")
        jeton = _jeton_du_dernier_courriel()
        premiere = confirmer_demande(jeton)
        self.assertIn("destination", premiere)
        frappe.set_user("Guest")
        with self.assertRaises(frappe.ValidationError):
            confirmer_demande(jeton)
        self.assertEqual(frappe.db.count("User", {"name": "bout@exemple.ci"}), 1)

    def test_la_confirmation_cree_le_compte_et_inscrit(self):
        demander_inscription(self.parcours, "Kone", "accueil@exemple.ci")
        confirmer_demande(_jeton_du_dernier_courriel())
        self.assertTrue(frappe.db.exists("User", "accueil@exemple.ci"))
        self.assertIn("LMS Student", frappe.get_roles("accueil@exemple.ci"))
        self.assertEqual(frappe.db.get_value(DOCTYPE, {"courriel": "accueil@exemple.ci"},
                                             "statut"), "confirmee")
        self.assertEqual(frappe.db.count("Email Queue"), 2)

    def test_un_parcours_retire_entre_la_demande_et_le_clic_refuse_sans_creer(self):
        demander_inscription(self.parcours, "Kone", "retire@exemple.ci")
        jeton = _jeton_du_dernier_courriel()
        frappe.db.set_value("LMS Course", self.parcours, "published", 0)
        frappe.set_user("Guest")
        with self.assertRaises(frappe.ValidationError):
            confirmer_demande(jeton)
        self.assertFalse(frappe.db.exists("User", "retire@exemple.ci"))
        self.assertEqual(frappe.db.get_value(DOCTYPE, {"courriel": "retire@exemple.ci"},
                                             "statut"), "refusee")

    def test_une_fenetre_fermee_entre_la_demande_et_le_clic_refuse_sans_creer(self):
        demander_inscription(self.parcours, "Kone", "ferme@exemple.ci")
        jeton = _jeton_du_dernier_courriel()
        _inscriptions(False)
        frappe.set_user("Guest")
        try:
            with self.assertRaises(frappe.ValidationError):
                confirmer_demande(jeton)
        finally:
            frappe.set_user("Administrator")
            _inscriptions(True)
        self.assertFalse(frappe.db.exists("User", "ferme@exemple.ci"))
        self.assertEqual(frappe.db.get_value(DOCTYPE, {"courriel": "ferme@exemple.ci"},
                                             "statut"), "refusee")

    def test_le_jeton_n_est_jamais_stocke_en_clair(self):
        demander_inscription(self.parcours, "Kone", "clair@exemple.ci")
        jeton = _jeton_du_dernier_courriel()
        garde = frappe.db.get_value(DOCTYPE, {"courriel": "clair@exemple.ci"}, "empreinte_jeton")
        self.assertNotEqual(garde, jeton)
        self.assertEqual(garde, empreinte(jeton))


def _jeton_du_dernier_courriel() -> str:
    """Le jeton tel que la personne le reçoit : extrait du lien du courriel, pas de la base.

    Le message est un courriel complet, en « quoted-printable » : il se lit avec l'analyseur de la
    bibliothèque standard, et non à coups de remplacements — un retour à la ligne doux tombé au
    milieu du jeton suffirait sinon à en lire un faux.
    """
    import email
    import re

    # La session est rendue telle qu'elle a ete trouvee : cette aide s'emploie au milieu d'un
    # parcours anonyme, et la laisser en « Administrator » ferait passer pour un defaut du code ce
    # qui n'est qu'une trace du test.
    appelant = frappe.session.user
    frappe.set_user("Administrator")
    try:
        brut = frappe.get_all("Email Queue", fields=["message"],
                              order_by="creation desc")[0].message
    finally:
        frappe.set_user(appelant)
    message = email.message_from_string(brut)
    for partie in message.walk():
        if partie.get_content_type() != "text/plain":
            continue
        corps = partie.get_payload(decode=True).decode(partie.get_content_charset() or "utf-8")
        trouve = re.search(r"confirmer-inscription\?j=([0-9a-zA-Z]+)", corps)
        if trouve:
            return trouve.group(1)
    raise AssertionError("aucun lien de confirmation dans le dernier courriel")


class TestPageDeConfirmation(FrappeTestCase):
    """La page du lien : un chargement ne confirme rien.

    Un client de messagerie précharge les liens qu'il reçoit, et un antivirus de passerelle les
    ouvre pour les inspecter. Si le chargement confirmait, le jeton serait brûlé par un robot.
    """

    def setUp(self):
        frappe.set_user("Administrator")
        # Le compte d'envoi est pose ici, et pas seulement dans les classes qui lisent un courriel :
        # ces tests passent par la route, qui en depose un. Sans lui, la classe ne passait qu'en
        # s'appuyant sur un compte laisse en base par une autre suite — un test qui depend de ce
        # qu'une autre a oublie ne tient pas.
        _un_compte_sortant()
        _inscriptions(True)
        self.parcours = _un_parcours()
        frappe.db.delete(DOCTYPE)
        frappe.db.delete("Email Queue")
        _sans_validation(self)

    def _page(self, jeton: str) -> dict:
        from openlab_academy.www import confirmer_inscription
        frappe.form_dict = frappe._dict(j=jeton)
        contexte = frappe._dict()
        confirmer_inscription.get_context(contexte)
        return contexte

    def test_le_chargement_de_la_page_ne_confirme_rien(self):
        frappe.set_user("Guest")
        demander_inscription(self.parcours, "Kone", "page@exemple.ci")
        jeton = _jeton_du_dernier_courriel()
        self._page(jeton)
        self.assertFalse(frappe.db.exists("User", "page@exemple.ci"))
        self.assertEqual(frappe.db.get_value(DOCTYPE, {"courriel": "page@exemple.ci"},
                                             "statut"), "recue")

    def test_la_page_reporte_le_jeton_borne_en_longueur(self):
        contexte = self._page("a" * 500)
        self.assertEqual(len(contexte.jeton), 128)

    def test_un_lien_sans_jeton_ne_rend_pas_de_jeton(self):
        self.assertEqual(self._page("").jeton, "")


class TestUnAppelMalForme(FrappeTestCase):
    """Un champ manquant doit recevoir le refus ordinaire, et non une trace Python.

    Sans valeur par defaut, un appel incomplet sort en `TypeError` avant d'entrer dans la route, et
    Frappe repond a un visiteur anonyme par une pile nommant les fichiers de l'application. Observe
    au curl sur le banc, pas en test : la preuve est ici pour qu'il ne revienne pas.
    """

    def setUp(self):
        frappe.set_user("Administrator")
        _inscriptions(True)
        _sans_validation(self)
        frappe.set_user("Guest")

    def tearDown(self):
        frappe.set_user("Administrator")

    def test_la_demande_sans_aucun_champ_est_un_refus_ordinaire(self):
        with self.assertRaises(frappe.DoesNotExistError):
            demander_inscription()

    def test_la_confirmation_sans_jeton_est_un_refus_ordinaire(self):
        with self.assertRaises(frappe.ValidationError):
            confirmer_demande()


class TestLesDeuxGabaritsDuChemin(FrappeTestCase):
    r"""Les deux gabarits que le chemin traverse, compiles par Jinja.

    Un test de contexte ne dit rien du gabarit. Le defaut qui a motive cette classe ne se voyait
    nulle part ailleurs : `_('... n\'est plus valable ...')` dans un litteral Jinja, ou `\` est lu
    comme un antislash echappe et l'apostrophe refermait la chaine. Le contexte restait juste, les
    routes passaient, et la page entiere tombait en 500 au premier visiteur.

    La compilation est la bonne mesure : elle leve une `TemplateSyntaxError` sur ce defaut, sans
    dependre ni de la base ni du contexte web. Le rendu complet des pages d'authentification, lui,
    passe par une vraie requete dans `test_site_public` ; ces deux pages-ci se verifient en plus a
    la main dans un navigateur, ce que les tests ne remplacent pas.
    """

    GABARITS = (("confirmer_inscription", "confirmer-inscription.html"),
                ("parcours_public", "parcours-public.html"))

    @staticmethod
    def _source(module_nom: str, gabarit: str) -> str:
        import importlib
        import pathlib
        module = importlib.import_module("openlab_academy.www." + module_nom)
        return (pathlib.Path(module.__file__).parent / gabarit).read_text(encoding="utf-8")

    def test_les_deux_gabarits_compilent(self):
        jenv = frappe.get_jenv()
        for module_nom, gabarit in self.GABARITS:
            with self.subTest(gabarit=gabarit):
                jenv.parse(self._source(module_nom, gabarit))

    def test_aucun_litteral_jinja_ne_porte_d_apostrophe_droite(self):
        r"""La regle, plutot que le seul cas repare : `{{ _('... n\'est ...') }}` casse la page.

        Deux parades suffisent et sont admises ici : un litteral entre guillemets doubles, ou
        l'apostrophe typographique « ’ », qui ne ferme aucune chaine.
        """
        import re
        for module_nom, gabarit in self.GABARITS:
            source = self._source(module_nom, gabarit)
            for litteral in re.findall(r"_\('((?:[^']|\')*)'\)", source):
                with self.subTest(gabarit=gabarit, litteral=litteral[:40]):
                    self.assertNotIn("\'", litteral)

    def test_la_page_de_confirmation_porte_son_bouton_et_son_message(self):
        source = self._source("confirmer_inscription", "confirmer-inscription.html")
        self.assertIn('data-role="confirmer"', source)
        self.assertIn("data-refus=", source)
        self.assertIn("plus valable", source)

    def test_la_fiche_porte_le_formulaire_sous_sa_condition(self):
        source = self._source("parcours_public", "parcours-public.html")
        self.assertIn("peut_demander", source)
        self.assertIn('data-role="demande"', source)
        self.assertIn("<noscript>", source)
