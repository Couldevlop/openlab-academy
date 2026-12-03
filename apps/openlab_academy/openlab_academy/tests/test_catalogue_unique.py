"""Catalogue unique : la liste du LMS renvoie au catalogue de l'académie, et c'est un réglage.

Le catalogue d'origine du LMS liste les cours à plat. Les treize sous-parcours des deux filières
(quatre « Agents IA », neuf « DevOps ») y remontent donc à côté des parcours autonomes, alors que
`/parcours` les range déjà sous une carte de filière (voir `regroupement.regrouper_par_filiere`).

**Rien n'est figé dans le code.** La bascule est une case de l'écran « Reglages OpenLab Academy », et
la redirection elle-même est posée dans Website Settings, où un administrateur peut la relire, la
corriger ou la retirer sans développeur. Décocher la case retire la redirection.

La redirection ne doit prendre que la **liste**. Une adresse de leçon commence par le même préfixe et
doit continuer d'ouvrir la leçon : c'est elle qui porte la vidéo de la séance.
"""
import re
import unittest

from openlab_academy.domain.reglages import Reglages

SOURCE = "/lms/courses"
CIBLE = "/parcours"


def _resoudre(source: str, chemin: str):
    """La résolution de Frappe, à l'identique (`frappe/website/path_resolver.py:149`) : la source est
    dépouillée de ses barres, ancrée par un `$`, confrontée au chemin sans barre de tête."""
    motif = source.strip("/ ") + "$"
    return re.match(motif, chemin.lstrip("/"))


class TestLaPorteeDeLaRedirection(unittest.TestCase):
    """Sur le motif seul : ce qui est pris, ce qui ne l'est pas. Aucun conteneur nécessaire."""

    def test_la_liste_est_prise(self):
        self.assertIsNotNone(_resoudre(SOURCE, "/lms/courses"))

    def test_une_adresse_de_lecon_n_est_pas_prise(self):
        """La leçon porte la vidéo de la séance : la rediriger la rendrait inatteignable."""
        for chemin in ("/lms/courses/agents-ia-i-comprendre-et-piloter-un-mod-le-de-langage",
                       "/lms/courses/agents-ia-i-comprendre-et-piloter-un-mod-le-de-langage/learn/1-1",
                       "/lms/courses/initiation-l-ia-comprendre-le-vocabulaire-et-savoir-juger/learn/1-1"):
            with self.subTest(chemin):
                self.assertIsNone(_resoudre(SOURCE, chemin))


class TestLeReglageDuDomaine(unittest.TestCase):
    def test_le_catalogue_unique_est_un_reglage(self):
        self.assertTrue(hasattr(Reglages(), "catalogue_unique"))

    def test_il_est_actif_par_defaut(self):
        """Le regroupement par filière est la présentation voulue : la bascule sert à y renoncer."""
        self.assertTrue(Reglages().catalogue_unique)

    def test_il_se_laisse_eteindre(self):
        self.assertFalse(Reglages(catalogue_unique=False).catalogue_unique)


class TestLaSynchronisationDeLaRedirection(unittest.TestCase):
    """Sur la fonction pure qui décide des lignes de Website Settings, sans base.

    Un administrateur peut relire et corriger ces lignes dans la console ; la synchronisation ne doit
    donc toucher **que** la sienne, et laisser intactes celles qu'il aurait ajoutées lui-même.
    """

    def setUp(self):
        from openlab_academy.infrastructure.redirections import redirections_du_catalogue
        self.calculer = redirections_du_catalogue

    def test_la_case_cochee_pose_la_redirection(self):
        lignes = self.calculer([], actif=True)
        self.assertEqual([(l["source"], l["target"]) for l in lignes], [(SOURCE, CIBLE)])

    def test_elle_est_temporaire(self):
        """302 et non 301 : un 301 est gardé par le navigateur et survivrait au décochage."""
        self.assertEqual(self.calculer([], actif=True)[0]["redirect_http_status"], 302)

    def test_la_case_decochee_la_retire(self):
        existantes = [{"source": SOURCE, "target": CIBLE, "redirect_http_status": 302}]
        self.assertEqual(self.calculer(existantes, actif=False), [])

    def test_elle_n_est_pas_posee_deux_fois(self):
        existantes = [{"source": SOURCE, "target": CIBLE, "redirect_http_status": 302}]
        self.assertEqual(len(self.calculer(existantes, actif=True)), 1)

    def test_les_redirections_de_l_administrateur_sont_gardees(self):
        sienne = {"source": "/ancien-blog", "target": "/journal", "redirect_http_status": 301}
        for actif in (True, False):
            with self.subTest(actif=actif):
                self.assertIn(sienne, self.calculer([dict(sienne)], actif=actif))

    def test_une_cible_corrigee_a_la_main_n_est_pas_ecrasee(self):
        """L'administrateur a le dernier mot : la ligne existe, on n'y retouche pas."""
        sienne = {"source": SOURCE, "target": "/catalogue", "redirect_http_status": 302}
        self.assertEqual(self.calculer([dict(sienne)], actif=True), [sienne])


class TestLInjectionDansLeLms(unittest.TestCase):
    """L'habillage du SPA : le script n'est posé que si le réglage donne une destination.

    La redirection du serveur ne voit pas les navigations internes du LMS — le bouton « Cours » de son
    menu change l'adresse sans requête. Ce script-là les voit ; il n'a donc de sens que si la case est
    cochée, et il doit porter la destination que l'administrateur a réellement configurée.
    """

    def setUp(self):
        from openlab_academy.infrastructure.habillage import SCRIPT_CATALOGUE, injecter
        self.injecter, self.src = injecter, SCRIPT_CATALOGUE

    def test_sans_destination_aucun_script(self):
        """Case décochée : la liste du LMS reste celle du LMS, et rien n'est injecté."""
        self.assertNotIn(self.src, self.injecter("<head></head>", catalogue=None))

    def test_avec_destination_le_script_est_pose(self):
        html = self.injecter("<head></head>", catalogue=CIBLE)
        self.assertIn(self.src, html)
        self.assertIn(f'data-catalogue="{CIBLE}"', html)

    def test_la_destination_vient_du_reglage_et_non_du_code(self):
        """Cible corrigée à la main dans Website Settings : le script la suit."""
        self.assertIn('data-catalogue="/catalogue"', self.injecter("<head></head>", catalogue="/catalogue"))

    def test_il_n_est_pose_qu_une_fois(self):
        html = self.injecter(self.injecter("<head></head>", catalogue=CIBLE), catalogue=CIBLE)
        self.assertEqual(html.count(self.src), 1)

    def test_une_destination_est_echappee(self):
        """La destination traverse le serveur jusqu'à un attribut HTML : un guillemet la refermerait."""
        html = self.injecter("<head></head>", catalogue='/a"><script>alert(1)</script>')
        self.assertNotIn("<script>alert(1)</script>", html)

    def test_l_habillage_existant_est_intact(self):
        from openlab_academy.infrastructure.habillage import FEUILLE, SCRIPT_PAIEMENT
        html = self.injecter("<head></head>", catalogue=CIBLE)
        for morceau in (FEUILLE, SCRIPT_PAIEMENT):
            with self.subTest(morceau):
                self.assertIn(morceau, html)


class TestLaDestinationEstVerifiee(unittest.TestCase):
    """La destination part du réglage et finit dans `location.replace` du navigateur.

    Elle est déjà échappée à l'injection dans l'attribut ; il reste à refuser ce qui enverrait
    l'apprenant ailleurs que sur ce site, et ce qui le ferait tourner en rond.
    """

    def setUp(self):
        from openlab_academy.infrastructure.redirections import cible_sure
        self.verifier = cible_sure

    def test_un_chemin_du_site_passe(self):
        for bon in ("/parcours", "/catalogue", "/parcours?famille=ia"):
            with self.subTest(bon):
                self.assertEqual(self.verifier(bon), bon)

    def test_un_site_etranger_est_refuse(self):
        """Redirection ouverte (OWASP A01) : la destination ne doit pas quitter le site."""
        for mauvais in ("https://exemple.test/piege", "http://exemple.test", "//exemple.test",
                        "javascript:alert(1)", "\\exemple.test"):
            with self.subTest(mauvais):
                self.assertIsNone(self.verifier(mauvais))

    def test_un_chemin_relatif_est_refuse(self):
        self.assertIsNone(self.verifier("parcours"))

    def test_la_liste_elle_meme_est_refusee(self):
        """Elle se redirigerait sur elle-même : l'onglet tournerait sans fin."""
        for boucle in (SOURCE, SOURCE + "/", "lms/courses"):
            with self.subTest(boucle):
                self.assertIsNone(self.verifier(boucle))

    def test_le_vide_est_refuse(self):
        for rien in ("", "   ", None):
            with self.subTest(repr(rien)):
                self.assertIsNone(self.verifier(rien))
