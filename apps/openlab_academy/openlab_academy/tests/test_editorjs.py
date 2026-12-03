import json
import unittest

from openlab_academy.domain.parcours import Extrait, Figure, Module, Question, Section, Tableau
from openlab_academy.domain.reglages import CritereBareme, Reglages
from openlab_academy.infrastructure import editorjs
from openlab_academy.tests.fabriques import projet


REGLAGES = Reglages()


def blocs(contenu: str) -> list[dict]:
    return json.loads(contenu)["blocks"]


def texte(contenu: str) -> str:
    return json.dumps(blocs(contenu), ensure_ascii=False)


class TestRenduModule(unittest.TestCase):
    def test_structure_et_devoir_embarque(self):
        b = blocs(editorjs.lecon_module(Module("01", "M", "Le contenu", "Le livrable"), "DEV-1", 8))
        self.assertEqual([x["type"] for x in b], ["header", "paragraph", "paragraph", "header", "paragraph", "assignment"])
        self.assertEqual(b[1]["data"]["text"], "Le contenu")
        self.assertEqual(b[-1]["data"], {"assignment": "DEV-1"})

    def test_travaux_pratiques_rendus_entre_le_contenu_et_le_livrable(self):
        m = Module("01", "M", "Le contenu", "Le livrable", travaux_pratiques="Déroulé de la séance")
        b = blocs(editorjs.lecon_module(m, "DEV-1", 3))
        self.assertEqual([x["type"] for x in b],
                         ["header", "paragraph", "paragraph", "header", "paragraph", "header", "paragraph",
                          "assignment"])
        self.assertEqual(b[3]["data"]["text"], "Travaux pratiques")
        self.assertEqual(b[4]["data"]["text"], "Déroulé de la séance")
        self.assertEqual(b[5]["data"]["text"], "Livrable")

    def test_travaux_pratiques_decoupes_en_paragraphes(self):
        m = Module("01", "M", "c", "l",
                   travaux_pratiques="Déroulé.\nDéfi : agir.\n\nIndices : lire.")
        b = blocs(editorjs.lecon_module(m, "D", 3))
        self.assertEqual([x["type"] for x in b],
                         ["header", "paragraph", "paragraph", "header", "paragraph", "paragraph", "paragraph",
                          "header", "paragraph", "assignment"])
        self.assertEqual([x["data"]["text"] for x in b[4:7]], ["Déroulé.", "Défi : agir.", "Indices : lire."])

    def test_lien_de_l_archive_en_fin_de_travaux_pratiques(self):
        m = Module("01", "M", "c", "l", travaux_pratiques="Déroulé.", archive="socle.zip")
        b = blocs(editorjs.lecon_module(m, "D", 3, archive_url="/private/files/socle.zip"))
        self.assertEqual([x["type"] for x in b],
                         ["header", "paragraph", "paragraph", "header", "paragraph", "paragraph", "header",
                          "paragraph", "assignment"])
        self.assertIn('<a href="/private/files/socle.zip">socle.zip</a>', b[5]["data"]["text"])

    def test_aucun_lien_sans_adresse_servie(self):
        m = Module("01", "M", "c", "l", travaux_pratiques="Déroulé.", archive="socle.zip")
        self.assertNotIn("socle.zip", texte(editorjs.lecon_module(m, "D", 3)))

    def test_adresse_d_archive_non_servie_refusee(self):
        """OWASP A03 : seule une adresse de fichier privé du site est transformée en lien."""
        m = Module("01", "M", "c", "l", travaux_pratiques="Déroulé.", archive="socle.zip")
        for url in ("javascript:alert(1)", "https://ailleurs.example/socle.zip", "/private/files/../secrets.zip",
                    "/files/socle.zip"):
            with self.subTest(url), self.assertRaises(ValueError):
                editorjs.lecon_module(m, "D", 3, archive_url=url)

    def test_archive_livree_meme_sans_deroule_de_seance(self):
        """Le dépôt du jour reste téléchargeable quand la séance n'a pas de déroulé écrit."""
        m = Module("01", "M", "c", "l", archive="depot-python-j01.zip")
        b = blocs(editorjs.lecon_module(m, "D", 3, archive_url="/private/files/depot-python-j01.zip"))
        self.assertEqual([x["type"] for x in b],
                         ["header", "paragraph", "paragraph", "header", "paragraph", "header",
                          "paragraph", "assignment"])
        self.assertIn('<a href="/private/files/depot-python-j01.zip">depot-python-j01.zip</a>',
                      b[4]["data"]["text"])

    def test_lien_de_l_atelier_apres_celui_de_l_archive(self):
        m = Module("01", "M", "c", "l", archive="depot.zip", atelier=True)
        b = blocs(editorjs.lecon_module(m, "D", 3, archive_url="/private/files/depot.zip",
                                        atelier_url="/atelier?lecon=22072"))
        self.assertIn("depot.zip", b[4]["data"]["text"])
        self.assertIn('<a href="/atelier?lecon=22072">', b[5]["data"]["text"])

    def test_aucun_atelier_pour_une_seance_qui_ne_le_declare_pas(self):
        """Une séance qui demande un serveur ne peut pas tourner dans le navigateur."""
        m = Module("01", "M", "c", "l", archive="depot.zip")
        rendu = texte(editorjs.lecon_module(m, "D", 3, archive_url="/private/files/depot.zip",
                                            atelier_url="/atelier?lecon=22072"))
        self.assertNotIn("atelier", rendu)

    def test_adresse_d_atelier_etrangere_refusee(self):
        """OWASP A03 : seule la page d'atelier du site est transformée en lien."""
        m = Module("01", "M", "c", "l", archive="depot.zip", atelier=True)
        for url in ("javascript:alert(1)", "https://ailleurs.example/atelier?lecon=1",
                    "/atelier?lecon=22072&amp;x=1", "/atelier"):
            with self.subTest(url), self.assertRaises(ValueError):
                editorjs.lecon_module(m, "D", 3, archive_url="/private/files/depot.zip", atelier_url=url)

    def test_aucune_section_travaux_pratiques_sans_contenu(self):
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", travaux_pratiques="   "), "D", 3))
        self.assertNotIn("Travaux pratiques", rendu)

    def test_travaux_pratiques_echappes(self):
        """OWASP A03 : le support de séance est une donnée, jamais du HTML actif."""
        rendu = texte(editorjs.lecon_module(
            Module("01", "M", "c", "l", travaux_pratiques="<script>alert(1)</script>"), "D", 3))
        self.assertNotIn("<script>", rendu)
        self.assertIn("&lt;script&gt;", rendu)

    def test_xss_neutralise(self):
        """OWASP A03 : aucun HTML actif issu des données."""
        rendu = editorjs.lecon_module(Module("01", "M", "<script>alert(1)</script>", '<img onerror="x">'), "D", 8)
        self.assertNotIn("<script>", texte(rendu))
        self.assertNotIn("<img", texte(rendu))
        self.assertIn("&lt;script&gt;", texte(rendu))



class TestAdressesCliquables(unittest.TestCase):
    """Une séance cite ses sources : l'adresse écrite dans le parcours devient un lien, et rien d'autre."""

    def test_adresse_d_un_paragraphe_rendue_en_lien(self):
        section = Section("Sources", ("L'article est sur https://arxiv.org/abs/2210.03629 depuis 2022.",))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertIn('<a href=\\"https://arxiv.org/abs/2210.03629\\" target=\\"_blank\\" '
                      'rel=\\"nofollow noopener noreferrer\\">https://arxiv.org/abs/2210.03629</a>', rendu)

    def test_adresse_d_une_cellule_de_tableau_rendue_en_lien(self):
        tableau = Tableau("Sources", ("Source", "Adresse"),
                          (("ReAct", "https://arxiv.org/abs/2210.03629"),))
        section = Section("Sources", ("Les voici.",), tableaux=(tableau,))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertIn('href=\\"https://arxiv.org/abs/2210.03629\\"', rendu)

    def test_ponctuation_finale_laissee_hors_du_lien(self):
        section = Section("S", ("Tout est sur https://exemple.ci/a, puis sur https://exemple.ci/b.",))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertIn('href=\\"https://exemple.ci/a\\"', rendu)
        self.assertIn('href=\\"https://exemple.ci/b\\"', rendu)
        self.assertNotIn('href=\\"https://exemple.ci/b.\\"', rendu)

    def test_seul_https_devient_un_lien(self):
        """OWASP A03 : ni javascript:, ni data:, ni file:, ni http en clair ; le texte reste du texte.

        La même règle que `html_blocs`, pour qu'une leçon retouchée dans l'éditeur riche garde exactement
        les liens qu'elle avait : deux politiques différentes feraient disparaître des sources en silence."""
        for adresse in ("javascript:alert(1)", "data:text/html;base64,PHA+", "file:///etc/passwd",
                        "ftp://exemple.ci/a", "http://exemple.ci/a"):
            section = Section("S", (f"Voir {adresse} pour la suite.",))
            rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
            self.assertNotIn("<a href", rendu, adresse)

    def test_aucune_evasion_d_attribut_par_une_adresse_fabriquee(self):
        """OWASP A03 : guillemet, chevron et espace ferment l'adresse, ils n'entrent jamais dans l'attribut."""
        section = Section("S", ('Voir https://exemple.ci/a"onmouseover="alert(1) et '
                                "https://exemple.ci/b'x et https://exemple.ci/c<script>.",))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertIn('href=\\"https://exemple.ci/a\\"', rendu)
        self.assertIn('href=\\"https://exemple.ci/b\\"', rendu)
        self.assertIn('href=\\"https://exemple.ci/c\\"', rendu)
        self.assertNotIn("onmouseover", rendu.split("</a>")[0])
        self.assertNotIn("<script>", rendu)

    def test_le_code_d_un_extrait_n_est_jamais_transforme_en_lien(self):
        """Dans un extrait, une adresse est du code : elle se recopie, elle ne se clique pas."""
        extrait = Extrait("Appel", "python", 'requests.get("https://exemple.ci/a")')
        section = Section("S", ("Voici le code.",), extraits=(extrait,))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertNotIn("<a href", rendu)

    def test_le_titre_d_une_section_n_est_jamais_transforme_en_lien(self):
        section = Section("https://exemple.ci/a", ("Texte.",))
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l", cours=(section,)), "D", 3))
        self.assertNotIn("<a href", rendu)


class TestRenduProjet(unittest.TestCase):
    def test_enonce_complet(self):
        rendu = texte(editorjs.lecon_projet(projet(exigences_specifiques=("Spécifique",)), "D", REGLAGES))
        for attendu in ("Guidé", "~12 h", "Contexte", "Fonctionnalités attendues", "Critères d'acceptation",
                        "couverture ≥ 70 %", "Spécifique", "Fonctionnel : 40 %", "Documentation : 10 %"):
            self.assertIn(attendu, rendu)
        self.assertEqual(blocs(editorjs.lecon_projet(projet(), "D", REGLAGES))[-1]["data"], {"assignment": "D"})

    def test_cours_du_projet_rendu_en_sections_apres_le_contexte(self):
        """Le capstone se prepare : son guide de realisation se lit en sections titrees, comme une seance."""
        section = Section("Cadrer avant de coder", ("Un paragraphe.", "Un autre."),
                          tableaux=(Tableau("T", ("A",), (("1",),)),),
                          extraits=(Extrait("E", "python", "x = 1"),))
        b = blocs(editorjs.lecon_projet(projet(cours=(section,)), "D", REGLAGES))
        titres = [x["data"]["text"] for x in b if x["type"] == "header"]
        self.assertEqual(titres[:3], ["Contexte", "Cadrer avant de coder", "Objectifs"])
        niveau = next(x["data"]["level"] for x in b if x["data"].get("text") == "Cadrer avant de coder")
        self.assertEqual(niveau, 3)
        types = [x["type"] for x in b]
        self.assertIn("table", types)
        self.assertIn("codeBox", types)

    def test_figures_du_projet_servies_par_url(self):
        section = Section("S", ("p",), figures=(Figure("schema.svg", "Une legende"),))
        p = projet(cours=(section,), figures=(Figure("ouverture.svg", "Ouverture"),))
        self.assertEqual([f.nom for f in p.toutes_les_figures], ["ouverture.svg", "schema.svg"])
        b = blocs(editorjs.lecon_projet(p, "D", REGLAGES,
                                        figures_urls={"schema.svg": "/private/files/s.svg",
                                                     "ouverture.svg": "/private/files/o.svg"}))
        images = [x for x in b if x["type"] == "image"]
        self.assertEqual([i["data"]["url"] for i in images], ["/private/files/o.svg", "/private/files/s.svg"])

    def test_listes_au_format_attendu_par_nested_list(self):
        """Le LMS rend les listes avec @editorjs/nested-list : chaque entree est un objet {content, items}.
        Une chaine nue s'affiche 'undefined' dans la lecon."""
        listes = [b for b in blocs(editorjs.lecon_projet(projet(), "D", REGLAGES)) if b["type"] == "list"]
        self.assertTrue(listes)
        for bloc in listes:
            for entree in bloc["data"]["items"]:
                self.assertIsInstance(entree, dict)
                self.assertIsInstance(entree.get("content"), str)
                self.assertEqual(entree.get("items"), [])

    def test_xss_neutralise_dans_toutes_les_listes(self):
        p = projet(contexte="<svg onload=x>", objectifs=("<b>o</b>",), stack=("<i>s</i>",),
                   criteres_acceptation=("<a href=javascript:x>",))
        rendu = texte(editorjs.lecon_projet(p, "D", REGLAGES))
        for interdit in ("<svg", "<b>o", "<i>", "<a href"):
            self.assertNotIn(interdit, rendu)

    def test_exigences_et_bareme_lus_dans_les_reglages(self):
        reglages = Reglages(exigences_communes=("Exigence maison",),
                            bareme=(CritereBareme("Démo", 70), CritereBareme("<Code>", 30)))
        rendu = texte(editorjs.lecon_projet(projet(), "D", reglages))
        self.assertIn("Exigence maison", rendu)
        self.assertNotIn("couverture ≥ 70 %", rendu)
        self.assertIn("Démo : 70 %", rendu)
        self.assertIn("&lt;Code&gt; : 30 %", rendu)


class TestDureeModule(unittest.TestCase):
    def test_duree_affichee_selon_les_reglages(self):
        rendu = texte(editorjs.lecon_module(Module("01", "M", "c", "l"), "D", 6))
        self.assertIn("Format : ~6 h", rendu)


class TestConsignes(unittest.TestCase):
    def test_consigne_module(self):
        self.assertIn("Le &lt;livrable&gt;", editorjs.consigne_module(Module("01", "M", "c", "Le <livrable>")))

    def test_la_consigne_d_un_livrable_annonce_la_forme_que_le_formulaire_exige(self):
        """Le devoir est de type « URL » : le LMS refuse tout ce qui n'est pas http ou https, et
        son refus ne dit pas quoi faire. La consigne promettait « un lien ou un document » ; un
        apprenant a rendu du texte et n'a lu qu'« n'est pas une URL valide »."""
        consigne = editorjs.consigne_module(Module("01", "M", "c", "Le livrable"))

        self.assertIn("http ou https", consigne)
        self.assertIn("Un texte libre est refusé", consigne)
        self.assertNotIn("ou document.", consigne)

    def test_consigne_projet_echappee(self):
        c = editorjs.consigne_projet(projet(titre="<x>", criteres_acceptation=("a & b", "<c>")))
        self.assertIn("« &lt;x&gt; »", c)
        self.assertIn("<li>a &amp; b</li><li>&lt;c&gt;</li>", c)


class TestBlocVideo(unittest.TestCase):
    ID = "dQw4w9WgXcQ"

    def test_youtube_watch_et_court(self):
        attendu = {"type": "embed", "data": {
            "service": "youtube", "source": f"https://www.youtube.com/watch?v={self.ID}", "embed": self.ID,
            "width": 580, "height": 320, "caption": ""}}
        for url in (f"https://www.youtube.com/watch?v={self.ID}", f"https://youtube.com/watch?v={self.ID}",
                    f"https://www.youtube.com/watch?v={self.ID}&t=42", f"https://youtu.be/{self.ID}"):
            with self.subTest(url=url):
                self.assertEqual(editorjs.bloc_video(url), attendu)

    def test_vimeo(self):
        self.assertEqual(editorjs.bloc_video("https://vimeo.com/123456789"), {"type": "embed", "data": {
            "service": "vimeo", "source": "https://vimeo.com/123456789",
            "embed": "https://player.vimeo.com/video/123456789", "width": 580, "height": 320, "caption": ""}})

    def test_url_d_integration_reconstruite_pas_recopiee(self):
        bloc = editorjs.bloc_video(f"https://www.youtube.com/watch?v={self.ID}&autoplay=1&x=<b>")
        self.assertNotIn("autoplay", json.dumps(bloc))
        self.assertNotIn("<b>", json.dumps(bloc))

    def test_fichier_local_et_distant(self):
        for url, ext in (("/files/cours/intro.mp4", "mp4"), ("https://cdn.exemple.ci/v/a-b_c.webm", "webm"),
                         ("/files/Cours.MP4", "mp4")):
            with self.subTest(url=url):
                self.assertEqual(editorjs.bloc_video(url), {"type": "upload", "data": {
                    "file_url": url, "file_type": ext, "quizzes": []}})

    def test_refus(self):
        for url in ("javascript:alert(1)", "http://exemple.ci/v.mp4", "data:video/mp4;base64,AA",
                    "https://www.youtube.com/watch?v=<script>", "", None, "   ", "intro.mp4", "files/intro.mp4",
                    "/files/../etc/passwd.mp4", "/files/a b.mp4", "/files/a.mp4?x=1", "/files/a.exe",
                    "https://exemple.ci/a.mp4?x=1", "https://exemple.ci/a.mp4#x", "https://u:p@exemple.ci/a.mp4",
                    "https://exemple.ci/a\"onerror=x.mp4", "https://exemple.ci/a.mp4\n",
                    "https://evil.com/watch?v=dQw4w9WgXcQ", "https://www.youtube.com.evil.com/watch?v=dQw4w9WgXcQ",
                    "https://evil.com/youtu.be/dQw4w9WgXcQ", "https://youtu.be/dQw4w9WgXcQ/x",
                    "https://youtu.be/dQw4w9WgXcQ12", "https://www.youtube.com/watch?v=dQw4w9WgXc",
                    "https://www.youtube.com/watch?v=dQw4w9WgXcQ&v=aaaaaaaaaaa", "http://www.youtube.com/watch?v=dQw4w9WgXcQ",
                    "https://vimeo.com/abc", "https://vimeo.com/123/456", "https://player.vimeo.com/video/123",
                    "https://www.youtube.com:8080/watch?v=dQw4w9WgXcQ", "https://dailymotion.com/video/x7", "/files/%2e%2e/x.mp4", "/files/%2E%2E/x.mp4", "/FILES/x.mp4",
                    "/files/x.ogg", "https://cdn.exemple.ci/x.ogg", "https://youtube.com@evil.example/watch?v=dQw4w9WgXcQ",
                    "HTTPS://WWW.YOUTUBE.COM/watch?v=dQw4w9WgXcQ", "HTTPS://cdn.exemple.ci/x.mp4"):
            with self.subTest(url=url):
                self.assertIsNone(editorjs.bloc_video(url))

    def test_insertion_en_tete(self):
        bloc = editorjs.bloc_video("/files/a.mp4")
        existant = editorjs.lecon_module(Module("01", "M", "c", "l"), "D", 8)
        rendu = json.loads(editorjs.avec_video_en_tete(existant, bloc))
        self.assertEqual(rendu["blocks"][0], bloc)
        self.assertEqual(rendu["blocks"][1:], json.loads(existant)["blocks"])
        self.assertEqual(rendu["version"], "2.29.0")

    def test_insertion_contenu_vide_ou_illisible(self):
        bloc = editorjs.bloc_video("/files/a.mp4")
        self.assertEqual([b for b in json.loads(editorjs.avec_video_en_tete(None, bloc))["blocks"]], [bloc])
        self.assertEqual(json.loads(editorjs.avec_video_en_tete("", bloc))["blocks"], [bloc])
        for brut in ("pas du json", "[1]", '{"blocks": "x"}', '{"time": 0}'):
            with self.subTest(brut=brut):
                self.assertEqual(editorjs.avec_video_en_tete(brut, bloc), brut)
        self.assertEqual(editorjs.avec_video_en_tete("{}", None), "{}")


class TestRubriques(unittest.TestCase):
    """Une séance se rend rubrique par rubrique : chacune s'édite seule dans l'application, et leur mise bout à
    bout redonne exactement la leçon."""

    MODULE = Module("03", "M", "Le contenu", "Le livrable",
                    quiz=(Question("Q ?", ("a", "b"), (1,), "Parce que a."),),
                    mise_en_situation="Un cas", travaux_pratiques="Déroulé.\nDéfi : agir.",
                    archive="socle.zip",
                    cours=(Section("Première partie", ("Un paragraphe.",)),
                           Section("Deuxième partie", ("Un autre.",),
                                   extraits=(Extrait("E", "python", "x = 1"),))),
                    tableaux=(Tableau("T", ("A",), (("1",),)),))

    def rubriques(self):
        return editorjs.rubriques_module(self.MODULE, "DEV-1", 8, "QUIZ-1", "CAS-1", REGLAGES.exercices,
                                         archive_url="/private/files/socle.zip")

    def _lecon(self):
        return editorjs.lecon_module(self.MODULE, "DEV-1", 8, "QUIZ-1", "CAS-1", REGLAGES.exercices,
                                     archive_url="/private/files/socle.zip")

    def test_cles_des_rubriques_d_une_seance(self):
        rubriques = editorjs.rubriques_module(self.MODULE, "DEV-1", 8, "QUIZ-1", "CAS-1", REGLAGES.exercices,
                                              archive_url="/private/files/socle.zip")
        self.assertEqual([r.cle for r in rubriques],
                         ["contenu", "section-1", "section-2", "travaux-pratiques", "livrable", "exercices",
                          "mise-en-situation"])
        self.assertEqual([r.titre for r in rubriques],
                         ["Contenu du module", "Première partie", "Deuxième partie", "Travaux pratiques",
                          "Livrable", "Exercices", "Mise en situation"])

    def test_les_rubriques_bout_a_bout_redonnent_la_lecon(self):
        rubriques = editorjs.rubriques_module(self.MODULE, "DEV-1", 8, "QUIZ-1", "CAS-1", REGLAGES.exercices,
                                              archive_url="/private/files/socle.zip")
        self.assertEqual([b for r in rubriques for b in r.blocs], blocs(self._lecon()))

    def test_aucune_rubrique_vide(self):
        for rubrique in editorjs.rubriques_module(Module("01", "M", "c", "l"), "DEV-1", 8):
            self.assertTrue(rubrique.blocs, rubrique.cle)

    def test_seance_sans_exercices_ni_travaux_pratiques(self):
        rubriques = editorjs.rubriques_module(Module("01", "M", "c", "l"), "DEV-1", 8)
        self.assertEqual([r.cle for r in rubriques], ["contenu", "livrable"])

    def test_seance_sans_livrable_n_affiche_ni_rubrique_ni_format(self):
        """Rappel du matin : pas de rendu attendu, donc pas de rubrique Livrable ni de répartition annoncée."""
        rubriques = editorjs.rubriques_module(Module("01", "M", "c", ""), None, 8, "QUIZ-1",
                                              exercices=REGLAGES.exercices)
        self.assertEqual([r.cle for r in rubriques], ["contenu", "exercices"])
        textes = [b.get("data", {}).get("text", "") for r in rubriques for b in r.blocs]
        self.assertFalse([t for t in textes if "Format :" in t])

    def test_assemblage_d_une_lecon_depuis_des_rubriques(self):
        rubriques = editorjs.rubriques_module(self.MODULE, "DEV-1", 8, "QUIZ-1", "CAS-1", REGLAGES.exercices,
                                              archive_url="/private/files/socle.zip")
        self.assertEqual(editorjs.assembler(rubriques), self._lecon())

    def test_cles_des_rubriques_d_un_projet(self):
        p = projet(cours=(Section("Cadrer", ("p",)),), figures=())
        rubriques = editorjs.rubriques_projet(p, "D", REGLAGES)
        self.assertEqual([r.cle for r in rubriques],
                         ["entete", "contexte", "section-1", "objectifs", "fonctionnalites", "stack",
                          "criteres", "exigences", "livrables", "bareme", "devoir"])
        # une rubrique sans en-tête affiché garde un nom lisible dans la liste des parties
        self.assertEqual([rubriques[0].titre, rubriques[-1].titre], ["Présentation", "Devoir final"])
        self.assertEqual([b for r in rubriques for b in r.blocs],
                         blocs(editorjs.lecon_projet(p, "D", REGLAGES)))
