"""Monter un explicatif de voix off : une bande son, des dessins posés dessus, l'habillage autour.

La séance 01 est filmée. Les séances 02 et 03 ne le sont pas : il n'y a qu'une voix et des dessins.
La composition `seance` ne sait pas faire cela — elle attend une prise vidéo — d'où une seconde
composition, et ce module qui lui prépare ses propriétés.

Ce qui est tenu ici, et pourquoi chaque point a coûté quelque chose :

* **les instants viennent de la prise**, par `reperes.py`, et non des repères écrits dans le script ;
* **ils sont comptés depuis le début de la bande**, pas depuis le début du rendu : le générique et le
  carton passent avant, et les confondre poserait chaque dessin quatre secondes et demie trop tôt ;
* **le film tient sous deux minutes habillé**, et le refus est bruyant — la séance 02 sort à 1 min 58,
  donc la marge est de deux secondes, et personne ne regarde un rendu jusqu'au bout avant de publier ;
* **les dessins sont passés par leur seul nom**, jamais par un chemin de disque : Remotion télécharge
  les ressources d'une composition, et une URL `file:` échoue à la lecture — leçon déjà payée sur la
  vidéo de séance, inscrite dans `test_montage.py` ;
* **toute durée de séquence entre dans le total du rendu**, sans quoi la fin est tronquée en silence.
"""
import pathlib
import json
import re
import sys
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import monter_voix_off  # noqa: E402

# Un script de deux blocs, de la forme de `voix_off.VOIX_OFF`.
BLOCS = (
    ("0:00 – 0:10 · Un", ["La première phrase du film."], "Dessin A"),
    ("0:10 – 0:20 · Deux", ["La seconde phrase, plus loin."], "Dessin B"),
)
BANDE = ((0.0, "La première phrase du film."), (9.5, "La seconde phrase, plus loin."))
DUREE = 20.0
DESSINS = {"Dessin A": "s02-01.svg", "Dessin B": "s02-02.svg"}


def _proprietes(duree=DUREE, blocs=BLOCS, bande=BANDE, dessins=None):
    return monter_voix_off.proprietes(
        titre="Les modèles de langage, de l'intérieur", parcours="Parcours de test",
        mention="Séance 02 · Introduction", audio="1.2.voix.m4a", duree_audio=duree,
        blocs=blocs, bande=bande, dessins=dessins if dessins is not None else DESSINS)


class TestLesProprietesDuFilm(unittest.TestCase):
    def test_la_duree_de_la_bande_est_transmise(self):
        """La composition refuse de rendre sans elle, plutôt que de tronquer le film."""
        self.assertEqual(_proprietes()["dureeAudio"], DUREE)

    def test_chaque_dessin_porte_l_instant_pris_sur_la_prise(self):
        vues = _proprietes()["vues"]
        self.assertEqual([(v["debut"], v["fin"]) for v in vues], [(0.0, 9.5), (9.5, DUREE)])

    def test_les_instants_sont_comptes_depuis_la_bande_et_non_depuis_le_rendu(self):
        """Le générique et le carton passent avant la bande. Les y ajouter ici les ajouterait deux
        fois — la composition décale déjà la séquence entière — et chaque dessin arriverait tard."""
        self.assertEqual(_proprietes()["vues"][0]["debut"], 0.0)

    def test_chaque_vue_porte_le_fichier_du_dessin_et_non_un_chemin(self):
        """Remotion télécharge les ressources : une URL `file:` échoue à la lecture."""
        for vue in _proprietes()["vues"]:
            with self.subTest(vue["fichier"]):
                self.assertNotIn("/", vue["fichier"])
                self.assertNotIn("\\", vue["fichier"])

    def test_chaque_vue_porte_le_titre_de_son_bloc(self):
        """Il s'affiche à l'écran : le dessin seul ne dit pas de quoi parle le passage."""
        self.assertEqual([v["titre"] for v in _proprietes()["vues"]], ["Un", "Deux"])

    def test_le_nom_de_la_bande_est_transmis_sans_son_dossier(self):
        self.assertEqual(_proprietes()["audio"], "1.2.voix.m4a")


class TestCeQuiEstRefuse(unittest.TestCase):
    def test_un_film_qui_depasserait_deux_minutes_habille_est_refuse(self):
        """La marge réelle est de deux secondes sur la séance 02 : le garde-fou n'est pas théorique."""
        trop = monter_voix_off.LIMITE_FILM_S - monter_voix_off.habillage_s() + 0.5
        with self.assertRaises(monter_voix_off.FilmTropLong) as refus:
            _proprietes(duree=trop)
        self.assertIn("2 min", str(refus.exception))

    def test_un_film_juste_sous_la_limite_passe(self):
        juste = monter_voix_off.LIMITE_FILM_S - monter_voix_off.habillage_s() - 0.5
        self.assertEqual(_proprietes(duree=juste)["dureeAudio"], juste)

    def test_un_explicatif_de_presentation_a_droit_a_trois_minutes_de_voix(self):
        """La vidéo qui ouvre un sous-parcours dure de deux à trois minutes : la limite des
        séances, deux minutes habillées, refusait toutes les prises enregistrées pour elle."""
        limite = monter_voix_off.limite_du_film("IA.III.explicatif")
        self.assertEqual(limite, 180.0 + monter_voix_off.habillage_s())
        duree = 141.0  # la prise de la partie III d'Agents IA
        props = monter_voix_off.proprietes(
            titre="Partie III", parcours="Parcours de test", mention="Partie III",
            audio="IA.III.explicatif.m4a", duree_audio=duree, blocs=BLOCS, bande=BANDE,
            dessins=DESSINS, limite=limite)
        self.assertEqual(props["dureeAudio"], duree)

    def test_une_seance_garde_ses_deux_minutes(self):
        self.assertEqual(monter_voix_off.limite_du_film("I.2.voix"), monter_voix_off.LIMITE_FILM_S)

    def test_un_explicatif_au_dela_de_trois_minutes_de_voix_est_refuse(self):
        limite = monter_voix_off.limite_du_film("IA.II.explicatif")
        with self.assertRaises(monter_voix_off.FilmTropLong) as refus:
            monter_voix_off.proprietes(
                titre="Partie II", parcours="Parcours de test", mention="Partie II",
                audio="a.m4a", duree_audio=181.0, blocs=BLOCS, bande=BANDE, dessins=DESSINS,
                limite=limite)
        self.assertIn("3 min", str(refus.exception))

    def test_un_bloc_sans_dessin_est_refuse(self):
        """Un dessin manquant rendrait un fond nu pendant vingt secondes, sans erreur."""
        with self.assertRaises(monter_voix_off.DessinManquant) as refus:
            _proprietes(dessins={"Dessin A": "s02-01.svg"})
        self.assertIn("Deux", str(refus.exception))

    def test_une_bande_qui_ne_porte_pas_le_script_est_refusee(self):
        """Le refus vient de `reperes.py` et n'est pas rattrapé ici : il nomme le bloc fautif."""
        import reperes
        with self.assertRaises(reperes.CalageImpossible):
            _proprietes(bande=((0.0, "Rien de ce que le script annonce."),))


class TestLaCompositionDeVoixOff(unittest.TestCase):
    """Le TSX, lu comme source : ce que la chaîne peut vérifier sans lancer de navigateur."""

    def source(self, fichier: str) -> str:
        return (RACINE / "habillage" / "src" / fichier).read_text(encoding="utf-8")

    def test_la_composition_visee_est_celle_de_la_racine_remotion(self):
        """Les deux noms sont écrits de part et d'autre : s'ils divergent, Remotion échoue."""
        self.assertIn(f'id="{monter_voix_off.COMPOSITION}"', self.source("Racine.tsx"))

    def test_chaque_duree_de_sequence_est_comptee_dans_le_total(self):
        """Une séquence oubliée du total ne casse rien : elle tronque la plaque de fin.

        Le relevé porte sur tout le fichier et non sur le seul corps du rendu : les constantes y
        sont converties en images avant le `return`, et ne chercher qu'après ne relèverait rien —
        un test qui passe en ne garantissant plus rien, ce qui est le pire des deux états.

        Deux exceptions, et elles sont dans la composition pour de bonnes raisons : le bandeau se
        superpose au corps, et les volets chevauchent les jointures qu'ils relient. Les additionner
        allongerait le film d'un bandeau et de trois fondus au noir.
        """
        total = self.source("Racine.tsx").split("const totalVoixOff =")[1].split(";")[0]
        bruts = (mot.strip("{},;()*+ ") for mot in self.source("VoixOff.tsx").split())
        posees = {mot for mot in bruts if mot.startswith("DUREE_")}
        posees -= {"DUREE_BANDEAU_S", "DUREE_VOLET_S"}
        self.assertTrue(posees, "aucune duree relevee dans VoixOff.tsx")
        for constante in sorted(posees):
            with self.subTest(constante):
                self.assertIn(constante, total)

    def test_la_duree_de_la_bande_entre_aussi_dans_le_total(self):
        """Sans elle, le film serait long de son seul habillage : sept secondes."""
        total = self.source("Racine.tsx").split("const totalVoixOff =")[1].split(";")[0]
        self.assertIn("dureeAudio", total)

    def test_la_bande_et_les_dessins_commencent_apres_le_generique_et_le_carton(self):
        """Sans ce décalage, la voix démarre sous le générique et tous les dessins sont en avance."""
        corps = self.source("VoixOff.tsx").split("return (")[1]
        avant_la_bande = corps.split("<Audio")[0]
        self.assertIn("ouverture", avant_la_bande.split("<Sequence")[-1],
                      "la séquence qui porte la bande ne part pas de l'ouverture")

    def test_les_proprietes_passees_sont_exactement_celles_que_la_composition_attend(self):
        """Une clé en trop est ignorée par Remotion, sans un mot ; une clé manquante rend du vide."""
        corps = self.source("VoixOff.tsx").split("export type VoixOffProps = {")[1].split("\n};")[0]
        attendues = set(re.findall(r"^\s*(\w+)\??:", corps, re.M))
        self.assertEqual(set(_proprietes()), attendues)

    def test_le_mouvement_ne_vient_pas_d_une_transition_css(self):
        """Une `transition` ou une `animation` CSS ne se rend pas : elle s'anime en direct dans le
        Studio et sort figée du rendu, ce qui ne se voit qu'en regardant le fichier produit."""
        source = self.source("VoixOff.tsx")
        self.assertNotIn("transition:", source)
        self.assertNotIn("animation:", source)
        self.assertIn("useCurrentFrame", source)


if __name__ == "__main__":
    unittest.main()


class TestLesEtapesDUnDessin(unittest.TestCase):
    """Un dessin se construit pendant que la voix l'explique, trait par trait.

    Chaque etape porte l'amorce de son trait, c'est a dire la ligne du script qu'il dessine, et le
    montage la pose a l'instant ou cette ligne est prononcee sur la prise. Reparties a intervalle
    egal, les etapes derivaient : mesure sur la seance 03, « ne se verifie pas » etait dit a 27,8 s
    et son trait arrivait a 37 s.
    """

    # Un bloc de deux lignes, pour qu'un trait puisse se poser ailleurs qu'a son ouverture. Les
    # deux lignes sont dites dans le meme bloc : une amorce dite apres la coupe appartient au bloc
    # suivant, et `caler_etapes` la refuse — c'est le propos du test qui suit.
    BLOCS = (("0:00 – 0:10 · Un", ["La première phrase du film.",
                                   "Et sa suite, dite dans le même bloc."], "Dessin A"),
             ("0:10 – 0:20 · Deux", ["La seconde phrase, plus loin."], "Dessin B"))
    BANDE = ((0.0, "La première phrase du film."),
             (4.0, "Et sa suite, dite dans le même bloc."),
             (9.5, "La seconde phrase, plus loin."))
    ETAPES = {
        "s02-01.svg": [{"fichier": "s02-01.1.svg", "amorce": "La première phrase du film."},
                       {"fichier": "s02-01.2.svg", "amorce": "Et sa suite, dite dans le même bloc."}],
    }

    def _avec_etapes(self, etapes=None):
        return monter_voix_off.proprietes(
            titre="T", parcours="P", mention="M", audio="a.m4a", duree_audio=DUREE,
            blocs=self.BLOCS, bande=self.BANDE, dessins=DESSINS,
            etapes=self.ETAPES if etapes is None else etapes)

    def test_chaque_etape_est_posee_quand_sa_ligne_est_dite(self):
        """4 s est l'instant ou la bande dit la seconde ligne, et non la moitie du bloc."""
        vue = self._avec_etapes()["vues"][0]
        self.assertEqual([e["debut"] for e in vue["etapes"]], [0.0, 4.0])

    def test_la_premiere_etape_ouvre_le_bloc(self):
        vue = self._avec_etapes()["vues"][0]
        self.assertEqual(vue["etapes"][0]["debut"], vue["debut"])

    def test_une_amorce_que_la_prise_ne_dit_pas_arrete_le_montage(self):
        """La poser au hasard coute un remontage, et ne se voit qu'en regardant le film entier."""
        import reperes
        with self.assertRaises(reperes.CalageImpossible):
            self._avec_etapes({"s02-01.svg": [
                {"fichier": "s02-01.1.svg", "amorce": "La première phrase du film."},
                {"fichier": "s02-01.2.svg", "amorce": "une phrase que personne ne prononce"}]})

    def test_une_amorce_dite_apres_la_coupe_du_bloc_est_refusee(self):
        """Elle appartient au bloc suivant : son trait n'apparaitrait jamais a l'ecran."""
        import reperes
        with self.assertRaises(reperes.CalageImpossible):
            self._avec_etapes({"s02-01.svg": [
                {"fichier": "s02-01.1.svg", "amorce": "La première phrase du film."},
                {"fichier": "s02-01.2.svg", "amorce": "La seconde phrase, plus loin."}]})

    def test_sans_etapes_declarees_la_vue_garde_son_image_entiere(self):
        """Une figure encore sans decoupage ne doit pas disparaitre du film : elle reste fixe."""
        for vue in _proprietes()["vues"]:
            with self.subTest(vue["fichier"]):
                self.assertEqual(vue["etapes"],
                                 [{"fichier": vue["fichier"], "debut": vue["debut"]}])

    def test_aucune_etape_n_est_un_chemin_de_disque(self):
        """Remotion telecharge les ressources : une URL `file:` echoue a la lecture."""
        for vue in self._avec_etapes()["vues"]:
            for etape in vue["etapes"]:
                with self.subTest(etape["fichier"]):
                    self.assertNotIn("/", etape["fichier"])
                    self.assertNotIn("\\", etape["fichier"])

    def test_la_composition_declare_exactement_les_cles_d_une_vue(self):
        """Une cle en trop est ignoree sans un mot ; une cle manquante rend du vide."""
        source = (RACINE / "habillage" / "src" / "VoixOff.tsx").read_text(encoding="utf-8")
        corps = source.split("export type Vue = {")[1].split(chr(10) + "};")[0]
        attendues = set(re.findall(r"^\s*(\w+)\??:", corps, re.M))
        self.assertEqual(set(self._avec_etapes()["vues"][0]), attendues)

    def test_la_composition_declare_exactement_les_cles_d_une_etape(self):
        source = (RACINE / "habillage" / "src" / "VoixOff.tsx").read_text(encoding="utf-8")
        corps = source.split("export type Etape = {")[1].split(chr(10) + "};")[0]
        attendues = set(re.findall(r"^\s*(\w+)\??:", corps, re.M))
        self.assertEqual(set(self._avec_etapes()["vues"][0]["etapes"][0]), attendues)

    def test_la_composition_pose_les_etapes_sur_leur_instant(self):
        """Sans cela, les instants existent dans les proprietes et le dessin reste uniforme."""
        source = (RACINE / "habillage" / "src" / "VoixOff.tsx").read_text(encoding="utf-8")
        self.assertIn("etape.debut", source)
        self.assertIn("useCurrentFrame", source)


class TestLaCommandeDeRendu(unittest.TestCase):
    def test_elle_appelle_le_npx_du_poste(self):
        """Sous Windows, `npx` nu n'est pas un executable : `CreateProcess` ignore PATHEXT.

        L'echec tombe apres le calage, juste avant le rendu, et ne dit que « fichier introuvable »
        sans nommer lequel. Constate sur ce poste, un rendu entier perdu a cette ligne.
        """
        import pathlib as _p
        commande = monter_voix_off.commande_de_rendu(
            _p.Path("film.mp4"), _proprietes(), _p.Path("dessins"))
        attendu = "npx.cmd" if sys.platform == "win32" else "npx"
        self.assertEqual(commande[0], attendu)

    def test_les_proprietes_restent_un_argument_entier(self):
        """Elles portent du JSON et du texte francais : un passage par le shell les recouperait."""
        import pathlib as _p
        commande = monter_voix_off.commande_de_rendu(
            _p.Path("film.mp4"), _proprietes(), _p.Path("dessins"))
        props = [a for a in commande if a.startswith("--props=")]
        self.assertEqual(len(props), 1)
        self.assertIn('"vues"', props[0])


class TestLeNomDuParcours(unittest.TestCase):
    """Le parcours s'affiche quatre fois dans le film, et il n'a aucune valeur par defaut.

    Le premier montage de la seance 03 est sorti avec « Initiation a l'IA » en plaque de fin, parce
    que la commande portait ce nom en defaut et que personne ne l'avait passe : la video annoncait
    la suite dans un parcours qui n'est pas le sien. Un defaut est ici un mensonge silencieux, une
    seance sur quatre appartenant a un sous-parcours different ; l'absence d'argument doit donc
    arreter la commande, et non choisir a notre place.
    """

    def test_sans_parcours_la_commande_refuse(self):
        with self.assertRaises(SystemExit):
            monter_voix_off.main([
                "I.3.voix", "--audio", "a.m4a", "--vers", "v.mp4",
                "--transcription", "t.json", "--dessins", "d"])

    def test_la_commande_ne_porte_aucun_parcours_par_defaut(self):
        lignes = [l.strip() for l in (RACINE / "monter_voix_off.py").read_text(
            encoding="utf-8").splitlines() if "add_argument(\"--parcours\"" in l]
        self.assertEqual(len(lignes), 1, lignes)
        self.assertNotIn("default=", lignes[0])


class TestLeDecoupageLu(unittest.TestCase):
    """`_etapes_declarees` decide seule qu'une figure est animee ou fixe, et ne le dit jamais."""

    def _dossier(self):
        import tempfile, pathlib as _p
        self.brouillon = tempfile.TemporaryDirectory()
        self.addCleanup(self.brouillon.cleanup)
        return _p.Path(self.brouillon.name)

    def test_elle_lit_le_decoupage_pose_a_cote_des_dessins(self):
        dossier = self._dossier()
        decoupage = {"s02-01.svg": [{"fichier": "s02-01.1.svg", "amorce": "Une ligne."}]}
        (dossier / "I.2.voix.etapes.json").write_text(
            json.dumps(decoupage, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(monter_voix_off._etapes_declarees("I.2.voix", dossier), decoupage)

    def test_sans_fichier_de_decoupage_elle_ne_refuse_pas(self):
        """Un explicatif deja monte ne cesse pas de se monter parce qu'on a appris a animer."""
        self.assertEqual(monter_voix_off._etapes_declarees("I.2.voix", self._dossier()), {})
