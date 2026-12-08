"""Les scripts de voix off : ce qui est dit, ce qui est montré, et la durée qu'on tient.

Ces vidéos-là ne montrent aucun visage. On enregistre une voix, et le montage pose dessus des
images et des dessins. Deux dérives coûtent une reprise, et aucune ne se voit à la lecture :

* un script qui déborde — « moins de deux minutes » est une contrainte de montage, pas un vœu, et
  on ne s'en aperçoit qu'une fois la voix enregistrée ;
* une ligne dite sans rien à montrer — le monteur découvre un trou au banc, et comble avec une
  image qui ne dit rien.

Les tests tiennent donc les deux, et confrontent les titres à ceux du parcours : un script écrit
pour une séance qui n'existe plus se tournerait pour rien.
"""
import pathlib
import re
import sys
import tempfile
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE))

import voix_off  # noqa: E402

try:  # python-docx est un moteur de rendu, pas une dependance de ce qui decide
    import docx  # noqa: F401
    RENDU_POSSIBLE = True
except ImportError:  # pragma: no cover - vrai sur la chaine, faux sur le poste
    RENDU_POSSIBLE = False


DATA = (RACINE.parents[1] / "apps" / "openlab_academy" / "openlab_academy" / "data" / "parcours")

# Les scripts ne tiennent pas dans un seul sous-parcours. La partie I se ferme sur son jalon, et la
# séance 04 ouvre la partie II : deux YAML, deux titres de parcours, et c'est précisément pour cela
# que le montage exige qu'on lui nomme le parcours à chaque fois.
PARCOURS_I = DATA / "19-agents-ia-comprendre.yaml"
PARCOURS_II = DATA / "20-agents-ia-construire.yaml"
# Une seconde filière vit dans la même table de scripts, sous le préfixe « VC. ». Ses titres se
# lisent dans son propre YAML, et l'oublier ici ferait échouer la confrontation des titres sur
# des séances qui existent pourtant.
VIBECODING_I = DATA / "23-vibecoding-culture-ia.yaml"
LIMITE = 120.0  # secondes : « moins de 2 min », la contrainte posée pour ces vidéos


def titres_du_parcours(*fichiers: pathlib.Path) -> set[str]:
    """Les titres des séances du parcours **et de son jalon**, lus dans son YAML.

    Le jalon n'est pas un module : il vit sous la clé `capstone`, et il se rend seul. Il porte
    pourtant une vidéo au même titre qu'une séance, et l'oublier ici le laisserait sans script
    sans que rien ne le signale.

    Lecture ligne à ligne plutôt qu'avec un analyseur YAML : cet outil ne partage pas les
    dépendances de l'application, et c'est le titre *écrit* qu'on veut confronter.
    """
    titres: set[str] = set()
    for fichier in (fichiers or (PARCOURS_I,)):
        titres |= _titres_d_un_yaml(fichier)
    return titres


def _titres_d_un_yaml(fichier: pathlib.Path) -> set[str]:
    lignes = fichier.read_text(encoding="utf-8").splitlines()
    titres: set[str] = set()
    for i, ligne in enumerate(lignes):
        if re.match(r"^      - num: \"\d+\"$", ligne) and i + 1 < len(lignes):
            suivante = lignes[i + 1].strip()
            if suivante.startswith("title:"):
                titres.add(suivante[len("title:"):].strip().strip('"'))
        if ligne == "capstone:" and i + 1 < len(lignes):
            suivante = lignes[i + 1].strip()
            if suivante.startswith("titre:"):
                titres.add(suivante[len("titre:"):].strip().strip('"'))
    return titres


class TestLaDureeTenue(unittest.TestCase):
    def test_chaque_film_tient_sous_deux_minutes(self):
        """« Moins de deux minutes » porte sur le film, pas sur la voix.

        L'habillage n'est pas gratuit : générique, carton et plaque de fin s'ajoutent de part et
        d'autre de la voix. Mesurer la seule voix laissait passer un script qui sort au montage
        au-delà de la limite — et on ne s'en aperçoit qu'une fois la prise enregistrée, donc trop
        tard pour couper une phrase.
        """
        for cle, _, _, blocs in voix_off.VOIX_OFF:
            with self.subTest(cle):
                self.assertLess(voix_off.duree_film(blocs), LIMITE)

    def test_le_cout_de_l_habillage_est_lu_dans_la_composition(self):
        """Lu dans `Seance.tsx`, et non recopié : deux copies d'une même durée finissent par diverger.

        Le piège est muet : une constante renommée dans la composition ferait lire zéro ici, et tous
        les scripts paraîtraient tenir. On exige donc d'en trouver trois, et une somme plausible.
        """
        self.assertEqual(voix_off.habillage_s(), 7.0)

    def test_une_composition_sans_ses_constantes_est_refusee_bruyamment(self):
        with tempfile.TemporaryDirectory() as dossier:
            muette = pathlib.Path(dossier) / "Seance.tsx"
            muette.write_text("export const AUTRE_CHOSE = 3;", encoding="utf-8")
            with self.assertRaises(voix_off.HabillageIntrouvable):
                voix_off.habillage_s(muette)

    def test_aucun_script_n_est_trop_court_pour_dire_quelque_chose(self):
        """Sous quarante secondes, la vidéo annonce sans rien enseigner : ce n'est pas le lot."""
        for cle, _, _, blocs in voix_off.VOIX_OFF:
            with self.subTest(cle):
                self.assertGreater(voix_off.duree_dite(blocs), 40.0)



class TestChaqueLigneADeQuoiEtreMontree(unittest.TestCase):
    def test_chaque_bloc_porte_son_image(self):
        """Sans indication d'image, le monteur comble le trou — et comble souvent mal."""
        for cle, _, _, blocs in voix_off.VOIX_OFF:
            for repere, _, image in blocs:
                with self.subTest(cle=cle, repere=repere):
                    self.assertTrue(image.strip())

    def test_une_ligne_porte_une_seule_phrase(self):
        """À l'enregistrement, deux phrases sur une ligne s'entendent collées."""
        fin_de_phrase = re.compile(r"[.!?…»]\s+[A-ZÀÉÈÎÔÇ]")
        for cle, _, _, blocs in voix_off.VOIX_OFF:
            for _, lignes, _ in blocs:
                for ligne in lignes:
                    with self.subTest(cle=cle, ligne=ligne):
                        self.assertIsNone(fin_de_phrase.search(ligne))

    def test_aucune_ligne_vide(self):
        for cle, _, _, blocs in voix_off.VOIX_OFF:
            for _, lignes, _ in blocs:
                with self.subTest(cle):
                    self.assertTrue(all(l.strip() for l in lignes))


class TestLesScriptsSuiventLeParcours(unittest.TestCase):
    def test_chaque_script_porte_le_titre_d_une_seance_du_parcours(self):
        """Un script écrit pour une séance disparue se tournerait pour rien."""
        titres = titres_du_parcours(PARCOURS_I, PARCOURS_II, VIBECODING_I)
        for cle, _, seance, _ in voix_off.VOIX_OFF:
            with self.subTest(cle):
                self.assertIn(seance, titres)

    def test_le_jalon_a_son_script(self):
        """Le jalon est ce qui se rend et se corrige : une consigne floue coûte des reprises."""
        couvertes = {seance for _, _, seance, _ in voix_off.VOIX_OFF}
        self.assertIn("Jalon I : le registre de prompts et le plafond de coût", couvertes)

    def test_les_seances_restantes_de_la_partie_I_sont_toutes_couvertes(self):
        """La séance 01 a sa vidéo face caméra ; tout le reste passe par la voix off, jalon compris.

        L'égalité ne tient plus depuis que la séance 04 est écrite : elle appartient au
        sous-parcours suivant, qui n'est pas encore couvert. C'est donc l'inclusion qui est tenue,
        et le manque est nommé plutôt que compté.
        """
        couvertes = {seance for _, _, seance, _ in voix_off.VOIX_OFF}
        attendues = (titres_du_parcours(PARCOURS_I)
                     - {"Histoire de l'IA agentique, de 1966 à aujourd'hui"})
        self.assertEqual(sorted(attendues - couvertes), [])

    def test_aucune_cle_en_double(self):
        cles = [cle for cle, *_ in voix_off.VOIX_OFF]
        self.assertEqual(sorted(cles), sorted(set(cles)))


class TestLaLigneDeCommande(unittest.TestCase):
    def test_un_drapeau_n_est_pas_pris_pour_un_dossier(self):
        """Même piège que pour les conducteurs : « --aide » créait un dossier de ce nom."""
        for drapeau in ("--aide", "-h", "--help"):
            with self.subTest(drapeau), tempfile.TemporaryDirectory() as vide:
                self.assertEqual(voix_off.main([drapeau]), 0)
                self.assertEqual(sorted(pathlib.Path(vide).iterdir()), [])

    @unittest.skipUnless(RENDU_POSSIBLE, "python-docx absent : le rendu ne peut pas etre "
                         "exerce, mais tout ce qui decide l a ete au-dessus")
    def test_un_dossier_donne_recoit_les_deux_fichiers_par_script(self):
        with tempfile.TemporaryDirectory() as dossier:
            self.assertEqual(voix_off.main([dossier]), 0)
            rendus = sorted(p.name for p in pathlib.Path(dossier).iterdir())
            self.assertEqual(len(rendus), 2 * len(voix_off.VOIX_OFF))
            for cle, *_ in voix_off.VOIX_OFF:
                self.assertIn(cle + ".voix.docx", rendus)
                self.assertIn(cle + ".prompteur.html", rendus)


if __name__ == "__main__":
    unittest.main()
