"""Illustrations rapportées du web : présentes, entières, sous licence admise, et créditées à l'écran.

Contrepartie hors réseau de `docs/Ressources/illustrations.py`. Le script vérifie la licence au
moment du téléchargement, en interrogeant la source ; ici on vérifie ce que le dépôt livre : le
fichier est là, entier, sa licence figure dans la liste admise, une ligne le crédite, et toute
figure sourcée citée par une séance porte son crédit à la fin de sa légende.

Le catalogue est lu dans `data/ressources/illustrations.json`, **pas** dans `docs/`. Le banc Frappe
ne reçoit que `apps/openlab_academy` : un test qui serait allé chercher le catalogue dans `docs/`
aurait été rouge dans le conteneur, c'est à dire précisément là où la suite complète tourne.

Pourquoi le crédit dans la légende : CC BY et CC BY-SA demandent l'attribution là où l'image est
vue. Le fichier de crédits n'est pas servi aux apprenants, une section de cours n'accepte que les
clés `titre`, `texte`, `figures`, `tableaux` et `code`, et une figure n'a que `nom` et `legende`.
La fin de la légende est le seul endroit où le crédit atteint le lecteur.
"""
import hashlib
import json
import pathlib
import re
import unittest

from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier

RESSOURCES = pathlib.Path(__file__).resolve().parents[1] / "data" / "ressources"
CATALOGUE = RESSOURCES / "illustrations.json"
CREDITS = RESSOURCES / "CREDITS-ILLUSTRATIONS.md"
TAILLE_MINIMALE = 4096  # en deçà, le téléchargement a été tronqué et la figure est illisible

# La liste des licences réutilisables est écrite ici, en code, et non relue du catalogue : une
# liste d'autorisation qui vient du fichier qu'elle contrôle ne contrôle rien, puisqu'il suffirait
# d'y ajouter « Tous droits réservés » pour que la vérification passe. Le catalogue est donc
# confronté à cette liste là, et toute ouverture à une nouvelle licence se voit dans un diff de
# code, relu, et non dans une ligne de données.
LICENCES_REUTILISABLES = frozenset({
    "CC BY 4.0", "CC BY-SA 4.0", "CC BY-SA 3.0", "CC BY 3.0", "CC BY-SA 2.5", "CC0",
    "Domaine public", "Public domain",
})


def _credit_attendu(entree: dict) -> str:
    """La règle du crédit visible, réécrite ici pour pouvoir confronter celle du catalogue.

    Elle est volontairement dupliquée depuis `docs/Ressources/illustrations.py` : si le test
    réutilisait la valeur enregistrée, il vérifierait qu'une chaîne est égale à elle même. Les
    deux écritures doivent dire la même chose, et c'est ce que `test_le_credit_enregistre_suit_la_regle`
    vérifie.
    """
    return f"{entree['oeuvre']}, {entree.get('auteur_court') or entree['auteur']}, {entree['licence']}"


class TestIllustrationsSourcees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        donnees = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        cls.figures = donnees["figures"]
        cls.licences_du_catalogue = donnees["licences_admises"]
        cls.credits = CREDITS.read_text(encoding="utf-8")

    def test_chaque_illustration_est_livree_et_entiere(self):
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                fichier = RESSOURCES / entree["nom"]
                self.assertTrue(fichier.exists(), "fichier absent du dossier des ressources")
                self.assertGreater(fichier.stat().st_size, TAILLE_MINIMALE, "fichier tronqué")

    def test_le_fichier_livre_est_celui_qui_a_ete_verifie(self):
        """L'empreinte ferme la porte au remplacement discret d'une figure par une autre.

        Sans elle, « sous licence vérifiée » ne vaudrait que pour le nom du fichier : n'importe
        quelle image déposée à la place passerait pour l'originale, licence comprise.
        """
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn("empreinte", entree, "empreinte absente du catalogue")
                relevee = hashlib.sha256((RESSOURCES / entree["nom"]).read_bytes()).hexdigest()
                self.assertEqual(relevee, entree["empreinte"])

    def test_aucune_licence_hors_de_la_liste_admise(self):
        """Une licence inconnue vaut une image non réutilisable : le catalogue ne la porte pas."""
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn(entree["licence"], LICENCES_REUTILISABLES)

    def test_la_liste_du_catalogue_ne_s_ouvre_pas_toute_seule(self):
        """Le catalogue ne peut pas s'autoriser une licence que le code n'admet pas.

        Sans ce test, ajouter une ligne au `licences_admises` du fichier de données suffirait à
        faire entrer n'importe quelle image : le script, lui, lit bien cette liste là.
        """
        self.assertLessEqual(set(self.licences_du_catalogue), LICENCES_REUTILISABLES,
                             "le catalogue admet une licence que le code ne reconnaît pas")

    def test_le_credit_enregistre_suit_la_regle(self):
        """Le crédit stocké est confronté à la règle, et n'est jamais vide.

        Une légende contient toujours la chaîne vide : sans ce contrôle, un crédit effacé du
        catalogue rendrait la vérification des légendes silencieusement inutile.
        """
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertTrue(entree.get("credit", "").strip(), "crédit vide dans le catalogue")
                self.assertEqual(entree["credit"], _credit_attendu(entree))
                for champ in ("oeuvre", "auteur", "licence", "adresse"):
                    self.assertTrue(str(entree.get(champ, "")).strip(), f"{champ} manquant")

    def test_chaque_illustration_a_sa_ligne_de_credit(self):
        for entree in self.figures:
            with self.subTest(entree["nom"]):
                self.assertIn(f"`{entree['nom']}`", self.credits)
                self.assertIn(entree["auteur"].split(",")[0], self.credits)

    def test_toute_figure_sourcee_citee_porte_son_credit_dans_sa_legende(self):
        """Le crédit suit l'image jusqu'à l'écran de l'apprenant, séance par séance."""
        par_nom = {e["nom"]: e for e in self.figures}
        posees = set()
        for parcours in charger_dossier(PARCOURS_DIR):
            # le dossier porte aussi des annonces, qui n'ont ni blocs ni figures
            if not getattr(parcours, "blocs", None):
                continue
            for figure, legende in self._figures(parcours):
                # le préfixe suffit d'ordinaire, mais une figure sourcée renommée hors convention
                # doit être rattrapée aussi : les deux conditions sont donc réunies
                if figure not in par_nom and not figure.startswith("source-"):
                    continue
                with self.subTest(parcours=parcours.title[:40], figure=figure):
                    self.assertIn(figure, par_nom, "figure sourcée absente du catalogue")
                    attendu = _credit_attendu(par_nom[figure])
                    self.assertTrue(legende.rstrip().endswith(attendu)
                                    or attendu + "," in legende or attendu + " " in legende,
                                    "la légende ne finit pas par le crédit : " + attendu)
                    posees.add(figure)
        # une figure rapportée, créditée et montrée nulle part est un octet livré pour rien : le
        # catalogue n'est pas une réserve, il décrit ce que les séances montrent vraiment
        self.assertEqual(sorted(posees), sorted(par_nom),
                         "illustrations sourcées livrées mais citées par aucune séance")

    @staticmethod
    def _figures(parcours):
        sections = []
        for bloc in parcours.blocs:
            for module in bloc.modules:
                sections.extend(module.cours)
        if parcours.capstone:
            sections.extend(parcours.capstone.cours)
            for figure in parcours.capstone.figures:
                yield figure.nom, figure.legende
        for section in sections:
            for figure in section.figures:
                yield figure.nom, figure.legende


SOURCEES_PAR_SEANCE = 3
PARCOURS_AU_PLANCHER = ("Vibecoding ", "Agents IA ")


class TestPlancherSourcees(unittest.TestCase):
    """Chaque séance des parcours Vibecoding et Agents IA montre au moins trois figures publiées, pas redessinées.

    Demande de l'utilisateur, le 13 décembre 2026 : au moins trois images trouvées sur le web par
    séance. Le relevé de ce jour en comptait 26 pour 53 séances, et 30 séances n'en avaient aucune.
    Étendue au parcours Agents IA le 15 décembre 2026, à la demande de l'utilisateur.
    Seules comptent les figures du catalogue (`source-*`), donc sous licence vérifiée et créditées,
    et une même figure ne compte qu'une fois dans une séance.
    """

    @staticmethod
    def _seances():
        for parcours in charger_dossier(PARCOURS_DIR):
            if not parcours.title.startswith(PARCOURS_AU_PLANCHER) or not getattr(parcours, "blocs", None):
                continue
            for bloc in parcours.blocs:
                for module in bloc.modules:
                    noms = [f.nom for s in module.cours for f in s.figures if f.nom.startswith("source-")]
                    yield f"{parcours.title.split(' :')[0]} · {module.title[:50]}", noms

    def test_trois_figures_sourcees_distinctes_par_seance(self):
        seances = list(self._seances())
        self.assertGreaterEqual(len(seances), 53 + 18, "les parcours Vibecoding et Agents IA n'ont pas été trouvés en entier")
        for seance, noms in seances:
            with self.subTest(seance=seance):
                self.assertGreaterEqual(len(set(noms)), SOURCEES_PAR_SEANCE, noms)


if __name__ == "__main__":
    unittest.main()


class TestLegendeVisibleParLApprenant(unittest.TestCase):
    """Le crédit n'est une attribution que s'il s'affiche, et le LMS cachait toutes les légendes.

    Relevé au navigateur le 28 novembre 2026, sur la séance 4 du parcours IA agentique : la feuille
    livrée par le LMS (`assets/lms/frontend/assets/index-*.css`) porte

        .embed-tool__caption, .cdx-simple-image__caption { display: none }

    et les onze légendes de la page, toutes renseignées, étaient invisibles. Rien ne le disait : le
    texte est bien dans le document, les tests ci-dessus le trouvent, et c'est le rendu seul qui
    l'escamote. Deux conséquences, dont la seconde est juridique : l'apprenant perdait la phrase qui
    explique chaque figure, et le crédit exigé par CC BY n'atteignait personne, alors que la
    doctrine de `docs/Ressources/illustrations.py` le dit « visible par l'apprenant ».

    Le contournement vit dans notre feuille, jamais dans celle du LMS, qu'une mise à jour
    écraserait. Il ne vise que la lecture (`contenteditable="false"`) : dans l'éditeur, une légende
    vide doit garder son comportement d'origine, sans quoi son texte d'invite s'afficherait.

    Ce test lit la règle ; il ne rend pas la page. Seul un passage au navigateur prouve qu'elle
    gagne encore contre la feuille du LMS, et c'est à refaire après chaque montée de version.
    """

    CSS = pathlib.Path(__file__).resolve().parents[1] / "public" / "css" / "openlab.css"

    def setUp(self):
        self.css = self.CSS.read_text(encoding="utf-8")
        self.blocs = [b for b in re.findall(r"[^{}]*cdx-simple-image__caption[^{]*\{[^}]*\}",
                                            self.css) if "display: block" in b]

    def test_les_deux_sortes_de_legendes_sont_visees(self):
        self.assertIn('.cdx-simple-image__caption[contenteditable="false"]', self.css)
        self.assertIn('.embed-tool__caption[contenteditable="false"]', self.css)

    def test_la_regle_existe_et_rend_la_legende_visible(self):
        self.assertTrue(self.blocs, "aucune règle ne rétablit l'affichage des légendes")

    def test_une_legende_vide_reste_cachee(self):
        """Sinon le « Enter a caption » de l'éditeur s'afficherait dans la leçon."""
        for bloc in self.blocs:
            self.assertIn(":not(:empty)", bloc)

    def test_la_legende_est_mise_en_forme_et_pas_seulement_affichee(self):
        for bloc in self.blocs:
            self.assertIn("font-size", bloc)
            self.assertIn("color", bloc)

    def test_la_legende_se_distingue_du_texte_dessine_dans_la_figure(self):
        """Visible ne suffit pas : il faut qu'on voie que c'est une légende.

        Les figures du parcours se terminent par une phrase explicative dessinée *dans* le SVG,
        en petit gris. Rétablie juste dessous, dans le même registre et sans séparation, la
        légende se lit comme la dernière ligne du dessin : l'apprenant ne sait plus où finit
        l'image et où commence le commentaire. Deux marques typographiques suffisent à trancher,
        et aucune ne demande de redessiner quoi que ce soit : l'italique, et un filet à gauche
        qui donne à la légende un bord que le dessin n'a pas.
        """
        for bloc in self.blocs:
            self.assertIn("font-style: italic", bloc,
                          "la légende doit se distinguer du texte dessiné dans la figure")
            self.assertIn("border-left", bloc,
                          "un filet à gauche sépare la légende du bas du dessin")
