import pathlib
import tempfile
import unittest

import yaml

from openlab_academy.domain.parcours import Annonce, Niveau, Parcours
from openlab_academy.domain.reglages import Reglages
from openlab_academy.infrastructure.yaml_source import (PARCOURS_DIR, FormatInvalide, _Lecteur, _SansDoublon,
                                                       charger_dossier, depuis_dict)
from openlab_academy.tests.fabriques import parcours_brut


class TestConversion(unittest.TestCase):
    def test_conversion_vers_le_domaine(self):
        p = depuis_dict(parcours_brut(), "t.yaml")
        self.assertEqual(p.blocs[0].modules[0].num, "01")
        self.assertEqual(p.portfolio[0].niveau, Niveau.GUIDE)
        self.assertEqual(p.portfolio[0].objectifs, ("o",))
        self.assertIsNone(p.capstone.apres_module)
        self.assertEqual(p.card_gradient, "Blue")

    def test_reglages_injectes_par_defaut(self):
        p = depuis_dict(parcours_brut(), "t.yaml", Reglages(heures_par_module=6))
        self.assertEqual((p.projets_attendus, p.heures_par_module), (10, 6))

    def test_parametres_du_parcours_surchargent_les_reglages(self):
        brut = parcours_brut()
        brut["parametres"] = {"projets_par_portfolio": 3, "heures_par_module": 10}
        brut["portfolio"] = brut["portfolio"][:3]
        p = depuis_dict(brut, "t.yaml", Reglages())
        self.assertEqual((p.projets_attendus, p.heures_par_module, len(p.portfolio)), (3, 10, 3))

    def test_reglages_des_exercices_injectes_par_defaut(self):
        p = depuis_dict(parcours_brut(), "t.yaml",
                        Reglages(delai_exercices_minutes=45, tentatives_max=2, score_min=80))
        e = p.exercices
        self.assertEqual((e.delai_minutes, e.tentatives_max, e.score_min), (45, 2, 80))

    def test_exercices_regles_par_le_parcours(self):
        brut = parcours_brut()
        brut["parametres"] = {"delai_exercices_minutes": 15, "tentatives_max": 5, "score_min": 70}
        e = depuis_dict(brut, "t.yaml", Reglages()).exercices
        self.assertEqual((e.delai_minutes, e.tentatives_max, e.score_min), (15, 5, 70))

    def test_delai_nul_accepte_pour_ouvrir_les_exercices_tout_de_suite(self):
        """Un parcours qui enchaîne cours et exercice le même soir exige l'ouverture immédiate."""
        brut = parcours_brut()
        brut["parametres"] = {"delai_exercices_minutes": 0}
        self.assertEqual(depuis_dict(brut, "t.yaml").exercices.delai_minutes, 0)

    def test_delai_negatif_refuse(self):
        """Un parcours qui ne dit rien omet la clé ; la sentinelle « non réglé » n'appartient qu'à la base."""
        brut = parcours_brut()
        brut["parametres"] = {"delai_exercices_minutes": -1}
        with self.assertRaisesRegex(FormatInvalide,
                                    r"parametres\.delai_exercices_minutes doit valoir au moins 0"):
            depuis_dict(brut, "t.yaml")

    def test_score_hors_bornes_refuse(self):
        brut = parcours_brut()
        brut["parametres"] = {"score_min": 120}
        with self.assertRaisesRegex(FormatInvalide, "score_min entre 1 et 100"):
            depuis_dict(brut, "t.yaml")

    def test_parametre_inconnu_refuse(self):
        brut = parcours_brut()
        brut["parametres"] = {"bonus": 1}
        with self.assertRaisesRegex(FormatInvalide, r"t\.yaml: parametres\.bonus inconnu"):
            depuis_dict(brut, "t.yaml")

    def test_parametre_non_entier_refuse(self):
        brut = parcours_brut()
        brut["parametres"] = {"heures_par_module": "huit"}
        with self.assertRaisesRegex(FormatInvalide, r"parametres\.heures_par_module doit être un entier"):
            depuis_dict(brut, "t.yaml")

    def test_parametres_doivent_etre_un_dictionnaire(self):
        brut = parcours_brut()
        brut["parametres"] = ["heures_par_module"]
        with self.assertRaisesRegex(FormatInvalide, r"parametres doit être un dictionnaire"):
            depuis_dict(brut, "t.yaml")

    def test_cles_de_lancement_lues(self):
        brut = parcours_brut()
        brut.update(gratuit=True, acces_limite_a_la_cohorte=True, mise_en_avant=True)
        p = depuis_dict(brut, "t.yaml")
        self.assertEqual((p.gratuit, p.acces_limite_a_la_cohorte, p.mise_en_avant), (True, True, True))

    def test_cles_de_lancement_absentes_valent_faux(self):
        p = depuis_dict(parcours_brut(), "t.yaml")
        self.assertEqual((p.gratuit, p.acces_limite_a_la_cohorte, p.mise_en_avant), (False, False, False))

    def test_nombre_de_questions_propre_au_parcours(self):
        """Un parcours fixe lui-même la taille de ses quiz : un rappel quotidien n'a pas la même épreuve
        qu'une séance de trois heures."""
        brut = parcours_brut()
        brut["parametres"] = {"questions_par_quiz": 0}
        self.assertEqual(depuis_dict(brut, "t.yaml").questions_par_quiz, 0)

    def test_progression_sequentielle_lue(self):
        """Parcours quotidien : la leçon du jour n'ouvre qu'après celle de la veille."""
        brut = parcours_brut()
        brut["progression_sequentielle"] = True
        self.assertTrue(depuis_dict(brut, "t.yaml").progression_sequentielle)
        self.assertFalse(depuis_dict(parcours_brut(), "t.yaml").progression_sequentielle)

    def test_progression_sequentielle_non_booleenne_refusee(self):
        brut = parcours_brut()
        brut["progression_sequentielle"] = "oui"
        with self.assertRaisesRegex(FormatInvalide, "progression_sequentielle doit être un booléen"):
            depuis_dict(brut, "t.yaml")

    def test_cle_de_lancement_non_booleenne_refusee(self):
        for valeur in (1, "oui"):
            brut = parcours_brut()
            brut["gratuit"] = valeur
            with self.subTest(valeur), self.assertRaisesRegex(FormatInvalide, "gratuit doit être un booléen"):
                depuis_dict(brut, "t.yaml")

    def test_sans_portfolio_si_zero_projet(self):
        brut = parcours_brut()
        brut["parametres"] = {"projets_par_portfolio": 0, "heures_par_module": 3}
        del brut["portfolio"]
        p = depuis_dict(brut, "t.yaml")
        modules = sum(len(b.modules) for b in p.blocs)
        self.assertEqual(p.portfolio, ())
        self.assertEqual(p.charge_horaire(), modules * 3 + p.capstone.duree_h)

    def test_portfolio_vide_refuse_si_projets_attendus(self):
        brut = parcours_brut()
        brut["portfolio"] = []
        with self.assertRaisesRegex(FormatInvalide, "portfolio manquant"):
            depuis_dict(brut, "t.yaml")

    def test_numero_de_module_numerique_normalise(self):
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["num"] = 1
        for pr in brut["portfolio"]:
            pr["apres_module"] = 1
        self.assertEqual(depuis_dict(brut, "t.yaml").portfolio[0].apres_module, "1")

    def test_champ_manquant_localise(self):
        brut = parcours_brut()
        del brut["blocs"][0]["modules"][0]["livrable"]
        with self.assertRaisesRegex(FormatInvalide, r"t\.yaml: blocs\[0\]\.modules\[0\]\.livrable manquant"):
            depuis_dict(brut, "t.yaml")

    def test_liste_vide_refusee(self):
        brut = parcours_brut()
        brut["portfolio"][2]["criteres_acceptation"] = []
        with self.assertRaisesRegex(FormatInvalide, r"portfolio\[2\]\.criteres_acceptation manquant"):
            depuis_dict(brut, "t.yaml")

    def test_exigences_specifiques_vides_acceptees_mais_cle_obligatoire(self):
        brut = parcours_brut()
        del brut["capstone"]["exigences_specifiques"]
        with self.assertRaisesRegex(FormatInvalide, r"capstone\.exigences_specifiques manquant"):
            depuis_dict(brut, "t.yaml")

    def test_element_de_liste_non_texte_refuse(self):
        brut = parcours_brut()
        brut["portfolio"][1]["criteres_acceptation"] = ["ok", {"Deux réservations": "une seule réussit"}]
        with self.assertRaisesRegex(FormatInvalide, r"portfolio\[1\]\.criteres_acceptation\[1\] doit être un texte"):
            depuis_dict(brut, "t.yaml")

    def test_niveau_inconnu(self):
        brut = parcours_brut()
        brut["portfolio"][0]["niveau"] = "facile"
        with self.assertRaisesRegex(FormatInvalide, r"portfolio\[0\]\.niveau 'facile' inconnu"):
            depuis_dict(brut, "t.yaml")

    def test_duree_non_entiere(self):
        brut = parcours_brut()
        brut["portfolio"][0]["duree_h"] = "douze"
        with self.assertRaisesRegex(FormatInvalide, r"portfolio\[0\]\.duree_h doit être un entier"):
            depuis_dict(brut, "t.yaml")

    def test_invariant_du_domaine_prefixe_par_la_source(self):
        brut = parcours_brut()
        brut["portfolio"].pop()
        with self.assertRaisesRegex(FormatInvalide, r"t\.yaml: portfolio: 10 projets attendus, 9 trouvés"):
            depuis_dict(brut, "t.yaml")

    def test_racine_non_dictionnaire(self):
        with self.assertRaisesRegex(FormatInvalide, r"t\.yaml: le fichier doit contenir un parcours"):
            depuis_dict(["pas", "un", "parcours"], "t.yaml")


class TestChargementDossier(unittest.TestCase):
    def _charger(self, **fichiers):
        with tempfile.TemporaryDirectory() as d:
            for nom, texte in fichiers.items():
                pathlib.Path(d, nom).write_text(texte, encoding="utf-8")
            return charger_dossier(pathlib.Path(d))

    def test_fichiers_charges_dans_l_ordre(self):
        a, b = parcours_brut(), parcours_brut()
        a["title"], b["title"] = "A", "B"
        lot = self._charger(**{"02-b.yaml": yaml.safe_dump(b), "01-a.yaml": yaml.safe_dump(a), "notes.txt": "x"})
        self.assertEqual([p.title for p in lot], ["A", "B"])

    def test_tag_python_jamais_execute_avec_un_chemin_posix(self):
        """OWASP A08, sur le chemin que la CI voit : le conteneur n'est pas Windows.

        Le cas Windows ci dessous échoue plus tôt, au scanner : le chemin de son dossier
        temporaire ouvre une séquence d'échappement invalide dans une chaîne entre
        guillemets, et le document ne se lit même pas jusqu'au tag. Il ne prouve donc
        rien du refus de désérialisation lui même, et le garde des clés en double a failli
        passer dessus : il attrapait aussi le tag non sûr, qui aurait alors été annoncé comme
        une faute de frappe. Ce test là atteint le constructeur pour de bon.
        """
        with self.assertRaisesRegex(FormatInvalide, r"x\.yaml: YAML invalide ou non sûr"):
            self._charger(**{"x.yaml": '!!python/object/apply:os.system ["touch /tmp/openlab"]'})

    def test_tag_python_jamais_execute(self):
        """OWASP A08 : désérialisation non sûre refusée."""
        temoin = pathlib.Path(tempfile.gettempdir(), "openlab_pwned")
        temoin.unlink(missing_ok=True)
        with self.assertRaisesRegex(FormatInvalide, r"x\.yaml: YAML invalide ou non sûr"):
            self._charger(**{"x.yaml": f'!!python/object/apply:os.system ["touch {temoin}"]'})
        self.assertFalse(temoin.exists())

    def test_une_cle_declaree_deux_fois_est_refusee(self):
        """YAML garde silencieusement la dernière : une figure posée au mauvais endroit disparaît.

        Le cas s'est produit : une section portait déjà `figures`, un second bloc `figures` a été
        ajouté au dessus de son texte, et c'est le premier qui a été perdu, sans un mot. Rien dans
        le rendu ne le signalait, et le compte de figures de la séance restait juste par ailleurs.
        """
        with self.assertRaisesRegex(FormatInvalide, r"x\.yaml: la clé « figures » est déclarée"):
            self._charger(**{"x.yaml": "title: T\nfigures: [a]\nfigures: [b]\n"})

    def test_une_cle_de_fusion_reste_acceptee(self):
        """`<<` n'est pas une clé en double : PyYAML l'aplatit avant de construire le bloc.

        Le garde des doublons a d'abord lu le bloc brut, et refusait alors tout document portant
        une ancre fusionnée, ce que PyYAML accepte depuis toujours. Aucun parcours livré n'en
        porte, et rien ne l'aurait dit.
        """
        fusion = "commun: &c {title: T, duree: 3}\nparcours: {<<: *c, title: U}\n"
        self.assertEqual(yaml.load(fusion, Loader=_SansDoublon)["parcours"],
                         {"title": "U", "duree": 3})

    def test_une_cle_non_hachable_reste_une_erreur_de_format(self):
        """Une clé composite sort en FormatInvalide, et non en TypeError brute."""
        composite = "? [a, b]\n: c\n"
        with self.assertRaises(FormatInvalide):
            self._charger(**{"x.yaml": composite})

    def test_yaml_malforme(self):
        with self.assertRaisesRegex(FormatInvalide, r"x\.yaml: YAML invalide"):
            self._charger(**{"x.yaml": "title: [non fermé"})

    def test_reglages_transmis_au_chargement(self):
        a = parcours_brut()
        lot = self._charger_avec(Reglages(heures_par_module=5), **{"a.yaml": yaml.safe_dump(a)})
        self.assertEqual(lot[0].heures_par_module, 5)

    def _charger_avec(self, reglages, **fichiers):
        with tempfile.TemporaryDirectory() as d:
            for nom, texte in fichiers.items():
                pathlib.Path(d, nom).write_text(texte, encoding="utf-8")
            return charger_dossier(pathlib.Path(d), reglages)

    def test_parcours_livres_valides(self):
        lot = charger_dossier(PARCOURS_DIR)
        self.assertTrue(lot)
        complets = [p for p in lot if isinstance(p, Parcours)]
        # neuf parcours entiers, plus les quatre parties du parcours Agents IA. Le parcours
        # d'un bloc dont ces quatre parties sont tirées n'est plus là : il vit dans `sources/`,
        # que ce `glob` ne descend pas, pour que le catalogue ne porte pas deux fois la même
        # matière. Voir `data/parcours/sources/LISEZ-MOI.md`.
        self.assertEqual(len(complets), 12)
        for p in complets:
            # Un parcours complet porte dix projets ; le parcours de lancement et le parcours
            # quotidien n'en portent aucun ; un sous-parcours en porte un nombre réduit,
            # proportionné à ses huit séances. Dans les trois cas, le portfolio livré doit être
            # exactement celui que le parcours annonce : c'est le compte annoncé qui fait foi, et un
            # écart signifie qu'une fiche promet un travail qui n'existe pas.
            self.assertEqual(len(p.portfolio), p.projets_attendus, p.title)
            self.assertIn(p.projets_attendus, (0, 3, 10), p.title)
        annonces = {p.title: p for p in lot if isinstance(p, Annonce)}
        self.assertEqual(sorted(annonces), [
            "Ansible, configuration et architecture",
            "Cloud computing et services managés",
            "Docker et conteneurisation",
            "Git, GitLab CI et GitHub Actions",
            "Ingénieur Cybersécurité I",
            "Ingénieur Cybersécurité II",
            "Kubernetes et orchestration",
            "Rust pour l'infrastructure de l'IA",
            "Supervision, observabilité et DevSecOps",
            "Terraform et infrastructure as code",
            "Vibecoding I : la culture IA dont un développeur a besoin",
            "Vibecoding II : prompting, contexte et prise en main de Claude Code",
            "Vibecoding III : de l'idée au MVP, cadrage produit et interface",
            "Vibecoding IV : construire l'application, du formulaire à la base",
            "Vibecoding IX : déploiement, exploitation et observabilité",
            "Vibecoding V : industrialiser l'agent, skills, subagents, hooks et plugins",
            "Vibecoding VI : architecture, qualité et tests qui prouvent quelque chose",
            "Vibecoding VII : sécurité du code, des données et de la chaîne agentique",
            "Vibecoding VIII : audits en fonctionnement, API et chaîne de contrôles",
            "Vibecoding X : finalisation, preuves et soutenance",
        ])
        # Le plan annoncé est facultatif, mais quand il existe il doit être entier : une fiche qui
        # montre trois blocs sur cinq laisse croire à un parcours trois fois plus court qu'il n'est,
        # et c'est le gros chiffre de la carte du catalogue qui porte le mensonge.
        rust = annonces["Rust pour l'infrastructure de l'IA"]
        self.assertEqual(len(rust.programme), 5)
        self.assertEqual(rust.seances, 20)
        self.assertTrue(all(b.seances for b in rust.programme))


def critere_brut(code="clarte", poids=100, **autres):
    return {"code": code, "libelle": "Clarté", "poids": poids,
            "niveaux": [{"libelle": "Faible"}, {"libelle": "Bon", "descripteur": "Bien", "points": 5}], **autres}


CORRECTION_BRUTE = {"etapes": [{"etape": "formateur", "active": True, "delai_heures": 24, "expiration": "escalader"}],
                    "nb_pairs": 1}


class TestGrilleEtCorrection(unittest.TestCase):
    def test_sans_grille_ni_correction(self):
        p = depuis_dict(parcours_brut(), "t.yaml")
        m = p.blocs[0].modules[0]
        self.assertEqual((m.grille_cas, m.correction_cas, m.grille_livrable, m.correction_livrable),
                         (None, None, None, None))
        self.assertEqual((p.portfolio[0].grille, p.capstone.correction), (None, None))

    def test_travaux_pratiques_facultatifs_du_module(self):
        self.assertEqual(depuis_dict(parcours_brut(), "t.yaml").blocs[0].modules[0].travaux_pratiques, "")
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["travaux_pratiques"] = "Déroulé de la séance"
        self.assertEqual(depuis_dict(brut, "t.yaml").blocs[0].modules[0].travaux_pratiques,
                         "Déroulé de la séance")

    def test_archive_facultative_du_module(self):
        self.assertEqual(depuis_dict(parcours_brut(), "t.yaml").blocs[0].modules[0].archive, "")
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["archive"] = "socle-ia-agentique-v0.2.1.zip"
        self.assertEqual(depuis_dict(brut, "t.yaml").blocs[0].modules[0].archive,
                         "socle-ia-agentique-v0.2.1.zip")

    def test_archive_hors_nom_de_fichier_refusee(self):
        """OWASP A01 : le nom vient du fichier de parcours, jamais un chemin."""
        for nom in ("../secrets.zip", "dossier/socle.zip", "socle.zip\n", "socle.exe"):
            brut = parcours_brut()
            brut["blocs"][0]["modules"][0]["archive"] = nom
            with self.subTest(nom), self.assertRaisesRegex(FormatInvalide, r"archive"):
                depuis_dict(brut, "t.yaml")

    def test_video_facultative_du_module(self):
        self.assertEqual(depuis_dict(parcours_brut(), "t.yaml").blocs[0].modules[0].video, "")
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["video"] = "06-ia-agentique/s01-intro.mp4"
        self.assertEqual(depuis_dict(brut, "t.yaml").blocs[0].modules[0].video,
                         "06-ia-agentique/s01-intro.mp4")

    def test_video_en_adresse_complete_acceptee(self):
        """Une vidéo peut être hébergée ailleurs : l'adresse passe telle quelle, en https seulement."""
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["video"] = "https://video.openlab.ci/s01-intro.mp4"
        self.assertEqual(depuis_dict(brut, "t.yaml").blocs[0].modules[0].video,
                         "https://video.openlab.ci/s01-intro.mp4")

    def test_video_hors_regle_de_nommage_refusee(self):
        """OWASP A01 : le chemin vient du fichier de parcours ; il ne doit pouvoir désigner que l'atelier.

        Et la règle de nommage de `docs/produire-une-video.md` décide de toute la chaîne de montage :
        un chemin qui s'en écarte publierait un lecteur que le script de vérification ne saurait pas
        contrôler."""
        for chemin in ("../../etc/passwd", "/06-ia-agentique/s01-intro.mp4", "06-ia-agentique/../s01.mp4",
                       "06-ia-agentique/s01-intro.mkv", "intro.mp4", "s01-intro.mp4",
                       "06-ia-agentique/s01-causerie.mp4", "06 ia/s01-intro.mp4",
                       "06-IA-agentique/s01-intro.mp4", "http://video.openlab.ci/s01-intro.mp4",
                       "javascript:alert(1)", "06-ia-agentique/s01-intro.mp4" + chr(10)):
            brut = parcours_brut()
            brut["blocs"][0]["modules"][0]["video"] = chemin
            with self.subTest(chemin), self.assertRaisesRegex(FormatInvalide, r"video"):
                depuis_dict(brut, "t.yaml")

    def test_video_de_demo_numerotee_acceptee(self):
        for chemin in ("01-developpeur-python/s03-demo-1.mp4", "01-developpeur-python/s12-demo-10.mp4"):
            brut = parcours_brut()
            brut["blocs"][0]["modules"][0]["video"] = chemin
            with self.subTest(chemin):
                self.assertEqual(depuis_dict(brut, "t.yaml").blocs[0].modules[0].video, chemin)

    def test_grille_et_correction_d_un_module(self):
        brut = parcours_brut()
        m = brut["blocs"][0]["modules"][0]
        m.update(grille_mise_en_situation=[critere_brut(controles=["c1"])], correction_mise_en_situation=CORRECTION_BRUTE,
                 grille_livrable=[critere_brut("autre")], correction_livrable=CORRECTION_BRUTE)
        module = depuis_dict(brut, "t.yaml").blocs[0].modules[0]
        critere = module.grille_cas.criteres[0]
        self.assertEqual((critere.code, critere.description, critere.controles), ("clarte", "Clarté", ("c1",)))
        self.assertEqual([(n.libelle, n.descripteur, n.points) for n in critere.niveaux],
                         [("Faible", "Faible", 0), ("Bon", "Bien", 5)])
        self.assertEqual(module.correction_cas.nb_pairs, 1)
        self.assertEqual(module.grille_livrable.criteres[0].code, "autre")
        self.assertEqual(module.correction_livrable.nb_pairs, 1)

    def test_grille_et_correction_d_un_projet(self):
        brut = parcours_brut()
        brut["portfolio"][0].update(grille=[critere_brut()], correction=CORRECTION_BRUTE)
        brut["capstone"].update(grille=[critere_brut()])
        p = depuis_dict(brut, "t.yaml")
        self.assertEqual(p.portfolio[0].grille.criteres[0].poids, 100)
        self.assertEqual(p.portfolio[0].correction.nb_pairs, 1)
        self.assertIsNotNone(p.capstone.grille)

    def test_grille_invalide_message_clair(self):
        cas = [
            ("pas une liste", "x", r"t\.yaml: portfolio\[0\]\.grille doit être une liste"),
            ("poids 90", [critere_brut(poids=90)], r"portfolio\[0\]\.grille invalide : grille : total 90 %"),
            ("vide", [], r"portfolio\[0\]\.grille invalide : la grille n'a aucun critère"),
            ("critere texte", ["x"], r"grille\[0\] doit être un critère"),
            ("niveaux faux", [{**critere_brut(), "niveaux": ["x"]}], r"grille\[0\]\.niveaux doit être une liste"),
            ("poids texte", [critere_brut(poids="x")], r"grille\[0\]\.poids doit être un entier"),
            ("code manquant", [{k: v for k, v in critere_brut().items() if k != "code"}], r"grille\[0\]\.code manquant"),
            ("niveau unique", [{**critere_brut(), "niveaux": [{"libelle": "A"}]}], r"au moins 2 niveaux"),
        ]
        for nom, grille, message in cas:
            brut = parcours_brut()
            brut["portfolio"][0]["grille"] = grille
            with self.subTest(nom), self.assertRaisesRegex(FormatInvalide, message):
                depuis_dict(brut, "t.yaml")

    def test_booleens_refuses_ou_un_entier_est_attendu(self):
        brut = parcours_brut()
        brut["portfolio"][0]["duree_h"] = True
        with self.assertRaisesRegex(FormatInvalide, "duree_h doit être un entier"):
            depuis_dict(brut, "t.yaml")
        brut = parcours_brut()
        brut["parametres"] = {"heures_par_module": True}
        with self.assertRaisesRegex(FormatInvalide, "doit être un entier"):
            depuis_dict(brut, "t.yaml")
        brut = parcours_brut()
        brut["portfolio"][0]["grille"] = [critere_brut(poids=True)]
        with self.assertRaisesRegex(FormatInvalide, "poids doit être un entier"):
            depuis_dict(brut, "t.yaml")
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["quiz"][0]["bonnes"] = [True]
        with self.assertRaisesRegex(FormatInvalide, "bonnes doit être une liste"):
            depuis_dict(brut, "t.yaml")

    def test_correction_invalide_message_clair(self):
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["correction_livrable"] = {"etapes": [{"etape": "zzz"}]}
        with self.assertRaisesRegex(FormatInvalide, r"t\.yaml: blocs\[0\]\.modules\[0\]\.correction_livrable invalide"):
            depuis_dict(brut, "t.yaml")


class TestAtelier(unittest.TestCase):
    """Clé `atelier:` : la séance s'exerce dans l'atelier de code du navigateur."""

    def _module(self, **cles):
        brut = {"num": "J01", "title": "T", "contenu": "c", "livrable": "l", **cles}
        return _Lecteur("essai.yaml", Reglages()).module(brut, "modules[0].")

    def test_absente_l_atelier_est_ferme(self):
        self.assertFalse(self._module().atelier)

    def test_atelier_declare_avec_une_archive(self):
        self.assertTrue(self._module(archive="depot.zip", atelier=True).atelier)

    def test_atelier_sans_archive_refuse(self):
        with self.assertRaises(FormatInvalide):
            self._module(atelier=True)

    def test_atelier_doit_etre_un_booleen(self):
        with self.assertRaises(FormatInvalide):
            self._module(archive="depot.zip", atelier="oui")

class TestSectionsDeCours(unittest.TestCase):
    """Une clé mal nommée dans une section faisait disparaître son contenu sans rien dire."""

    def _brut_avec_section(self, section: dict) -> dict:
        brut = parcours_brut()
        brut["blocs"][0]["modules"][0]["cours"] = [section]
        return brut

    def test_un_extrait_de_code_se_declare_sous_la_cle_code(self):
        p = depuis_dict(self._brut_avec_section(
            {"titre": "t", "texte": "p",
             "code": [{"titre": "c", "langage": "python", "source": "x = 1"}]}), "t.yaml")
        extrait = p.blocs[0].modules[0].cours[0].extraits[0]
        self.assertEqual((extrait.titre, extrait.langage, extrait.code), ("c", "python", "x = 1"))

    def test_une_cle_inconnue_dans_une_section_est_refusee(self):
        with self.assertRaises(FormatInvalide) as e:
            depuis_dict(self._brut_avec_section({"titre": "t", "texte": "p", "extraits": []}), "t.yaml")
        self.assertIn("extraits", str(e.exception))


class TestLaVideoDuJalonDansLeFichier(unittest.TestCase):
    """La clé `video:` sur le jalon, lue comme celle d'une séance.

    Le lecteur ne juge pas : il traduit. La forme et l'interdiction faite aux projets du portfolio
    sont tenues par le domaine, et ce qui est éprouvé ici est que l'erreur du domaine ressort bien
    en `FormatInvalide` nommant la clé fautive — sinon l'auteur du fichier reçoit une trace de
    dataclass et doit deviner quelle ligne de son YAML est en cause.
    """

    JALON = "19-agents-ia-comprendre/jalon-intro.mp4"

    def test_la_cle_est_lue_sur_le_jalon(self):
        brut = parcours_brut()
        brut["capstone"]["video"] = self.JALON
        self.assertEqual(depuis_dict(brut, "t.yaml").capstone.video, self.JALON)

    def test_son_absence_ne_vaut_rien_et_non_une_erreur(self):
        self.assertEqual(depuis_dict(parcours_brut(), "t.yaml").capstone.video, "")

    def test_la_cle_sur_un_projet_du_portfolio_est_refusee_en_nommant_le_fichier(self):
        brut = parcours_brut()
        brut["portfolio"][0]["video"] = self.JALON
        with self.assertRaises(FormatInvalide) as refus:
            depuis_dict(brut, "t.yaml")
        self.assertIn("t.yaml", str(refus.exception))
        self.assertIn("seul le jalon", str(refus.exception))

    def test_une_forme_hors_regle_est_refusee_en_nommant_la_cle(self):
        brut = parcours_brut()
        brut["capstone"]["video"] = "jalon.mov"
        with self.assertRaises(FormatInvalide) as refus:
            depuis_dict(brut, "t.yaml")
        self.assertIn("video", str(refus.exception))
