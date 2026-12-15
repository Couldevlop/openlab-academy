"""Gardes des dessins d'explicatif : la table couvre le script, et chaque figure se relit.

Les deux defauts que ce module attrape sont muets. Une note d'image sans entree dans la table fait
echouer le montage, mais seulement apres la transcription et le calage, c'est a dire au bout de la
chaine ; et une entree qui nomme une figure absente du registre passe le montage pour finir en
image cassee dans le rendu, ce qu'on ne voit qu'en regardant le film jusqu'au bout.

Ecrit en `unittest`, et non en `pytest` : la chaine d'integration lance
`python -m unittest discover -s outils/video/tests`. Un fichier ecrit en `pytest` y est collecte sans
erreur et ses cas ne sont jamais executes — la garde existe, elle est verte en local, et elle ne
protege rien. Constate ici meme : 193 cas en `unittest` contre 223 en `pytest`.
"""
from __future__ import annotations

import pathlib
import re
import sys
import tempfile
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))
sys.path.insert(0, str(RACINE.parents[1] / "docs" / "Ressources" / "schemas"))

import dessins  # noqa: E402
import monter_voix_off  # noqa: E402
# Les seances et les videos de presentation : meme forme, meme chaine de montage.
VOIX_OFF = monter_voix_off.scripts_montables()

# Les mots dont l'orthographe sans accent a ete posee une fois, et refusee a la relecture. La regle
# du depot est generale : tout le texte vu par un apprenant est en francais, accents compris. Une
# figure y echappait, parce qu'elle est ecrite dans du code source ou les accents se perdent vite.
#
# N'entre ici qu'un mot dont la forme sans accent n'existe pas en francais. « il se versionne » et
# « il donne » sont des verbes corrects : les inscrire rendrait la garde fausse, et on la
# desactiverait au premier faux positif.
SANS_ACCENT_INTERDITS = frozenset((
    "resume", "role", "criteres", "termine", "eligible", "verifie", "verifiable", "critere",
    "decrits", "schema", "racontes", "payee", "ecrite", "frequence", "empeche", "modele",
    "consequence", "reelle", "reussite", "reussit", "coute", "premiere", "arrete",
))


def notes_du_script(cle: str) -> list[str]:
    """Les notes d'image du script, dans l'ordre : ce que le montage cherchera dans la table."""
    blocs = [b for c, _, _, b in VOIX_OFF if c == cle]
    assert blocs, f"script inconnu : {cle}"
    return [note for _titre, _lignes, note in blocs[0]]


def mots_affiches(nom: str) -> set[str]:
    """Les mots du texte rendu, titre compris, en minuscules et sans ponctuation.

    Les noms de fichiers sont retires avant le decoupage : `resume.prompt.md` s'ecrit sans accent
    parce que c'est un nom de fichier, et le compter comme du francais rendrait la garde illisible.
    """
    svg = dessins.FIGURES[nom]().rendre()
    textes = re.findall(r">([^<>]+)</text>", svg) + re.findall(r"<title>([^<]*)</title>", svg)
    sans_fichiers = [re.sub(r"\S+\.\S+", " ", texte) for texte in textes]
    return {m.lower() for texte in sans_fichiers for m in re.findall(r"[^\W\d_]+", texte, re.UNICODE)}


class TestLaTableDesDessins(unittest.TestCase):
    def test_elle_couvre_toutes_les_notes_du_script(self):
        """Une note sans dessin rend un fond nu : le montage le refuse, mais tout a la fin."""
        for cle, table in dessins.TABLES.items():
            with self.subTest(cle=cle):
                self.assertEqual(list(table), notes_du_script(cle))

    def test_elle_ne_nomme_que_des_figures_connues(self):
        """Un nom de fichier sans figure derriere passe le montage et casse l'image dans le film."""
        for cle, table in dessins.TABLES.items():
            for note, fichier in table.items():
                with self.subTest(cle=cle, note=note[:40]):
                    self.assertIn(fichier, dessins.FIGURES)

    def test_toutes_les_figures_du_registre_servent(self):
        """Une figure que personne ne montre est du code mort, et se repere ici."""
        servies = {f for table in dessins.TABLES.values() for f in table.values()}
        self.assertEqual(set(dessins.FIGURES), servies)


class TestChaqueFigure(unittest.TestCase):
    def test_rend_un_svg_complet(self):
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                svg = faire().rendre()
                self.assertTrue(svg.startswith("<svg "))
                self.assertTrue(svg.rstrip().endswith("</svg>"))
                self.assertIn("<title>", svg)

    def test_est_reproductible(self):
        """Deux rendus donnent le meme octet : une correction se lit alors dans un diff."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                self.assertEqual(faire().rendre(), faire().rendre())

    def test_ne_porte_aucun_tiret_cadratin(self):
        """Interdit dans tout le texte vu par un apprenant, y compris dans une figure."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                self.assertNotIn("—", faire().rendre())

    def test_tient_dans_le_cadre_du_film(self):
        """La composition contient l'image dans 72 % de la hauteur : une figure plus haute que
        large y sort minuscule, et son texte devient illisible."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                figure = faire()
                self.assertGreaterEqual(figure.largeur / figure.hauteur, 1.3)

    def test_n_a_aucun_mot_francais_prive_de_ses_accents(self):
        for nom in dessins.FIGURES:
            with self.subTest(nom=nom):
                fautes = sorted(mots_affiches(nom) & SANS_ACCENT_INTERDITS)
                self.assertEqual(fautes, [], f"{nom} : {', '.join(fautes)} sans accent")

    def test_porte_des_accents(self):
        """Un garde-fou grossier, mais qui attrape une figure entiere ecrite sans accents."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                self.assertRegex(faire().rendre(), r"[àâäéèêëîïôöùûüç]")

    def test_porte_un_titre_en_francais(self):
        """Le titre est l'etiquette lue par un lecteur d'ecran : il ne se laisse pas en abrege."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                titre = faire().titre
                self.assertGreater(len(titre), 12)
                self.assertRegex(titre, r"[a-z]")


class TestLeTexteSuitLaVoix(unittest.TestCase):
    """La garde centrale : une couche de dessin est une ligne du script, mot pour mot.

    Sans elle, le texte affiche derive de ce qui est dit, et personne ne le voit avant de regarder
    le film en entier. C'est arrive sur cette seance : la figure du dernier bloc montrait un
    registre chiffre quand la voix annoncait la trame C.L.A.I.R. et la grille de controle, et la
    chute du deuxieme bloc affichait une phrase prononcee une minute plus tard.
    """

    def test_les_amorces_d_une_figure_sont_les_lignes_de_son_bloc(self):
        for cle, table in dessins.TABLES.items():
            blocs = [b for c, _, _, b in VOIX_OFF if c == cle][0]
            for _titre, lignes, note in blocs:
                with self.subTest(note=note[:40]):
                    self.assertEqual(dessins.AMORCES[table[note]], list(lignes))

    def test_chaque_figure_a_autant_d_etapes_que_son_bloc_a_de_lignes(self):
        """Une ligne sans trait passe inapercue : la voix parle et rien ne bouge a l'ecran."""
        for cle, table in dessins.TABLES.items():
            blocs = [b for c, _, _, b in VOIX_OFF if c == cle][0]
            for _titre, lignes, note in blocs:
                with self.subTest(note=note[:40]):
                    self.assertEqual(dessins.ETAPES[table[note]], len(lignes))

    def test_la_table_des_etapes_porte_fichier_et_amorce(self):
        for cle in dessins.TABLES:
            for fichier, etapes in dessins.table_des_etapes(cle).items():
                with self.subTest(fichier=fichier):
                    self.assertEqual([e["fichier"] for e in etapes],
                                     dessins.etapes_d_une_figure(fichier))
                    self.assertEqual([e["amorce"] for e in etapes], dessins.AMORCES[fichier])


class TestLesEtiquettesDeBarre(unittest.TestCase):
    """Une etiquette ne deborde jamais de sa barre : elle sort a cote, ou elle n'est pas posee.

    « … le reste du vocabulaire » debordait de sa barre dans le film de la seance 02, et le film
    etait en ligne quand on l'a vu. La trousse refuse un texte qui sort du dessin, jamais un texte
    qui sort de la boite ou on a voulu le mettre : c'est le seul debordement qu'aucune garde
    n'attrapait.
    """

    def test_une_etiquette_qui_tient_est_posee_dans_la_barre(self):
        d = dessins.Dessin(960, 540, "essai")
        dessins._etiquette_de_barre(d, 100, 50, 300, "Abidjan", taille=15, gras=False,
                                    couleur="s1")
        self.assertIn('x="116"', d.elements[0])

    def test_une_etiquette_trop_longue_sort_apres_la_barre(self):
        d = dessins.Dessin(960, 540, "essai")
        dessins._etiquette_de_barre(d, 100, 50, 160, "… le reste du vocabulaire", taille=15,
                                    gras=False, couleur="attenue")
        self.assertIn('x="276"', d.elements[0])

    def test_aucune_etiquette_du_classement_ne_deborde_de_sa_barre(self):
        """La garde porte sur les donnees reelles : un mot rallonge se deplacera tout seul."""
        for mot, longueur in dessins._CLASSEMENT:
            d = dessins.Dessin(960, 540, "essai")
            dessins._etiquette_de_barre(d, 50, 50, longueur, mot, taille=15, gras=False,
                                        couleur="attenue")
            depart = float(re.search(r'x="([\d.]+)"', d.elements[0]).group(1))
            fin = depart + dessins.largeur_estimee(mot, 15)
            dedans = depart < 50 + longueur
            self.assertFalse(dedans and fin > 50 + longueur,
                             f"« {mot} » commence dans sa barre et en sort : {fin:.0f} > "
                             f"{50 + longueur:.0f}")


class TestLesEtapes(unittest.TestCase):
    """Une figure est une suite de couches : c'est ce qui la rend animee plutot que fixe."""

    def test_chaque_figure_declare_son_nombre_d_etapes(self):
        self.assertEqual(set(dessins.ETAPES), set(dessins.FIGURES))

    def test_une_etape_de_plus_ajoute_du_dessin_et_n_en_retire_jamais(self):
        """Une image qui se vide d'un plan a l'autre se lit comme une erreur, pas comme un propos."""
        for nom, faire in dessins.FIGURES.items():
            for rang in range(1, dessins.ETAPES[nom]):
                with self.subTest(nom=nom, rang=rang):
                    avant = faire(rang).elements
                    apres = faire(rang + 1).elements
                    self.assertEqual(apres[:len(avant)], avant)
                    self.assertGreater(len(apres), len(avant))

    def test_la_derniere_etape_est_l_image_complete(self):
        """Sans cela, le film s'arreterait avant la fin du dessin que la voix vient d'expliquer."""
        for nom, faire in dessins.FIGURES.items():
            with self.subTest(nom=nom):
                self.assertEqual(faire(dessins.ETAPES[nom]).rendre(), faire().rendre())

    def test_aucune_etape_n_est_vide(self):
        for nom, faire in dessins.FIGURES.items():
            for rang in range(1, dessins.ETAPES[nom] + 1):
                with self.subTest(nom=nom, rang=rang):
                    self.assertTrue(faire(rang).elements)

    def test_le_nom_d_une_etape_reste_un_svg(self):
        """Un fichier qui ne finit pas par .svg n'est pas servi comme une image, et sort blanc."""
        for nom in dessins.FIGURES:
            for etape in dessins.etapes_d_une_figure(nom):
                with self.subTest(etape=etape):
                    self.assertTrue(etape.endswith(".svg"))
                    self.assertNotEqual(etape, nom)

    def test_les_etapes_sont_dans_l_ordre_d_apparition(self):
        for nom in dessins.FIGURES:
            with self.subTest(nom=nom):
                etapes = dessins.etapes_d_une_figure(nom)
                self.assertEqual(len(etapes), dessins.ETAPES[nom])
                self.assertEqual(etapes[0], dessins.nom_d_etape(nom, 1))


class TestEcrire(unittest.TestCase):
    def test_pose_les_svg_et_les_tables(self):
        with tempfile.TemporaryDirectory() as brouillon:
            dossier = pathlib.Path(brouillon)
            ecrits = dessins.ecrire(dossier)
            self.assertTrue(ecrits)
            for cle, table in dessins.TABLES.items():
                self.assertTrue((dossier / f"{cle}.json").is_file())
                for fichier in table.values():
                    self.assertTrue((dossier / fichier).is_file())
                    for etape in dessins.etapes_d_une_figure(fichier):
                        self.assertTrue((dossier / etape).is_file(), etape)
            for chemin in ecrits:
                self.assertTrue(chemin.exists())

    def test_les_tables_ecrites_se_relisent_par_le_montage(self):
        """Meme lecture que le montage, pour que les deux ne divergent pas en silence."""
        with tempfile.TemporaryDirectory() as brouillon:
            dossier = pathlib.Path(brouillon)
            dessins.ecrire(dossier)
            for cle, table in dessins.TABLES.items():
                with self.subTest(cle=cle):
                    self.assertEqual(monter_voix_off._dessins_declares(cle, dossier), table)
                    self.assertEqual(monter_voix_off._etapes_declarees(cle, dossier),
                                     dessins.table_des_etapes(cle))


if __name__ == "__main__":
    unittest.main()


class TestLesVideosDePresentation(unittest.TestCase):
    def test_le_nombre_de_seances_affiche_est_celui_que_la_voix_dit(self):
        """« aucun compte n'est nécessaire » précède « La partie compte cinq séances » : lire le
        mot après le premier « compte » venu affichait « N'est séances de trois heures »."""
        import presentations
        for cle, _n, _t, blocs in presentations.scripts_de_voix():
            if cle not in dessins._RANGS_IA:
                continue
            _titre, lignes, note = blocs[1]
            dite = [l for l in lignes if l.startswith("La partie compte ")][0].split()[3]
            with self.subTest(cle=cle):
                self.assertIn(dite.capitalize(), mots_affiches(dessins.TABLES[cle][note]) | {
                    m.capitalize() for m in mots_affiches(dessins.TABLES[cle][note])})
                self.assertNotIn("n'est séances", dessins.FIGURES[dessins.TABLES[cle][note]]().rendre())

