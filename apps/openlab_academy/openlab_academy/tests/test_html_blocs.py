"""Conversion entre les blocs EditorJS d'une rubrique et le HTML de l'éditeur riche qui l'ouvre."""
import unittest

from openlab_academy.infrastructure import html_blocs


def bloc(type_, **data):
    return {"type": type_, "data": data}


TITRE = bloc("header", text="Contenu du module", level=2)
PARAGRAPHE = bloc("paragraph", text="Un paragraphe avec <b>du gras</b> et un <a href=\"/files/x.pdf\">lien</a>.")
LISTE = bloc("list", style="unordered", items=[{"content": "Premier", "items": []},
                                               {"content": "Second", "items": []}])
LISTE_ORDONNEE = bloc("list", style="ordered", items=[{"content": "Un", "items": []}])
TABLEAU = bloc("table", withHeadings=True, content=[["Critère", "Poids"], ["Démo", "40 %"]])
CODE = bloc("codeBox", code="x = 1\nprint(x)", language="python")
IMAGE = bloc("image", url="/private/files/schema.svg", caption="Une légende",
             withBorder=False, withBackground=False, stretched=False)
DEVOIR = bloc("assignment", assignment="DEV-1")
QUIZ = bloc("quiz", quiz="QUIZ-1")

TOUS = [TITRE, PARAGRAPHE, LISTE, LISTE_ORDONNEE, TABLEAU, CODE, IMAGE, DEVOIR, QUIZ]  # tout ce qu'une rubrique produit


class TestAllerRetour(unittest.TestCase):
    def test_chaque_bloc_revient_identique(self):
        for b in TOUS:
            with self.subTest(b["type"]):
                self.assertEqual(html_blocs.vers_blocs(html_blocs.vers_html([b])), [b])

    def test_une_rubriques_entiere_revient_identique(self):
        self.assertEqual(html_blocs.vers_blocs(html_blocs.vers_html(TOUS)), TOUS)

    def test_bloc_hors_rubrique_n_entre_pas_dans_l_editeur(self):
        """Un type de bloc qu'une rubrique ne produit pas (vidéo d'ouverture, intégration) n'est pas du texte à
        éditer : il ne traverse pas l'éditeur, faute de quoi un repère libre permettrait de forger un bloc dont
        le texte échapperait à la liste blanche."""
        inattendu = bloc("embed", service="youtube", source="https://www.youtube.com/watch?v=aaaaaaaaaaa")
        self.assertEqual(html_blocs.vers_html([inattendu]), "")
        self.assertEqual(html_blocs.vers_blocs(html_blocs.vers_html([inattendu])), [])

    def test_repere_forge_sur_un_type_rendu_refuse(self):
        forge = ('<p data-bloc="paragraph" data-cle="paragraph" '
                 'data-valeur="&lt;img src=x onerror=alert(1)&gt;">x</p>')
        self.assertEqual(html_blocs.vers_blocs(forge), [])
        self.assertEqual(html_blocs.vers_blocs('<p data-bloc="quiz" data-cle="text" data-valeur="Q1">x</p>'), [])
        self.assertEqual(html_blocs.vers_blocs('<p data-bloc="quiz" data-cle="quiz" data-valeur="Q 1 &lt;b&gt;">x</p>'), [])


class TestVersHtml(unittest.TestCase):
    def test_titres_selon_le_niveau(self):
        self.assertEqual(html_blocs.vers_html([TITRE]), "<h2>Contenu du module</h2>")
        self.assertEqual(html_blocs.vers_html([bloc("header", text="Partie", level=3)]), "<h3>Partie</h3>")

    def test_liste_et_tableau_lisibles(self):
        self.assertEqual(html_blocs.vers_html([LISTE]), "<ul><li>Premier</li><li>Second</li></ul>")
        self.assertIn("<th>Critère</th>", html_blocs.vers_html([TABLEAU]))
        self.assertIn("<td>Démo</td>", html_blocs.vers_html([TABLEAU]))

    def test_exercice_rendu_en_repere_non_editable(self):
        self.assertEqual(html_blocs.vers_html([DEVOIR]),
                         '<p data-bloc="assignment" data-cle="assignment" data-valeur="DEV-1">'
                         'Devoir : DEV-1</p>')


class TestVersBlocs(unittest.TestCase):
    def test_paragraphe_simple(self):
        self.assertEqual(html_blocs.vers_blocs("<p>Du texte.</p>"),
                         [bloc("paragraph", text="Du texte.")])

    def test_balise_hors_liste_blanche_retiree_son_texte_conserve(self):
        self.assertEqual(html_blocs.vers_blocs("<p>Avant <span>dedans</span> après</p>"),
                         [bloc("paragraph", text="Avant dedans après")])

    def test_script_integralement_ecarte(self):
        self.assertEqual(html_blocs.vers_blocs("<p>Texte</p><script>alert(1)</script>"),
                         [bloc("paragraph", text="Texte")])

    def test_attribut_evenement_retire(self):
        rendu = html_blocs.vers_blocs('<p><b onmouseover="x()">gras</b></p>')
        self.assertEqual(rendu, [bloc("paragraph", text="<b>gras</b>")])

    def test_lien_javascript_refuse(self):
        rendu = html_blocs.vers_blocs('<p><a href="javascript:alert(1)">clic</a></p>')
        self.assertEqual(rendu, [bloc("paragraph", text="clic")])

    def test_lien_externe_en_https_garde(self):
        """Une séance cite ses sources : une adresse https survit à l'aller-retour par l'éditeur riche."""
        rendu = html_blocs.vers_blocs('<p><a href="https://arxiv.org/abs/2210.03629">ReAct</a></p>')
        self.assertEqual(rendu, [bloc("paragraph", text='<a href="https://arxiv.org/abs/2210.03629">ReAct</a>')])

    def test_lien_vers_un_hote_nu_garde(self):
        """Une spécification se cite parfois sans chemin : https://modelcontextprotocol.io est une source."""
        rendu = html_blocs.vers_blocs('<p><a href="https://modelcontextprotocol.io">MCP</a></p>')
        self.assertEqual(rendu, [bloc("paragraph", text='<a href="https://modelcontextprotocol.io">MCP</a>')])

    def test_lien_externe_en_http_refuse(self):
        """Seul https sort du site : une adresse en clair ne reste pas dans une leçon."""
        rendu = html_blocs.vers_blocs('<p><a href="http://ailleurs.example/x">clic</a></p>')
        self.assertEqual(rendu, [bloc("paragraph", text="clic")])

    def test_lien_de_schema_inconnu_refuse(self):
        """OWASP A03 : ni data:, ni file:, ni une adresse sans schéma qui ressemble à un chemin."""
        for adresse in ("data:text/html;base64,PHA+", "file:///etc/passwd", "ftp://ailleurs.example/x",
                        "https:/exemple.ci/a", "http://exemple.ci/a"):
            rendu = html_blocs.vers_blocs(f'<p><a href="{adresse}">clic</a></p>')
            self.assertEqual(rendu, [bloc("paragraph", text="clic")], adresse)

    def test_evasion_d_attribut_coupee_a_la_lecture(self):
        """OWASP A03 : le guillemet ferme l'attribut, le reste n'est pas un attribut gardé."""
        rendu = html_blocs.vers_blocs('<p><a href="https://exemple.ci/a"onmouseover="alert(1)">clic</a></p>')
        self.assertEqual(rendu, [bloc("paragraph", text='<a href="https://exemple.ci/a">clic</a>')])

    def test_image_hors_fichiers_prives_refusee(self):
        self.assertEqual(html_blocs.vers_blocs('<img src="https://ailleurs.example/x.svg">'), [])
        self.assertEqual(html_blocs.vers_blocs('<img src="/public/x.svg">'), [])

    def test_paragraphe_vide_ignore(self):
        self.assertEqual(html_blocs.vers_blocs("<p></p><p>  </p><p>Vrai</p>"),
                         [bloc("paragraph", text="Vrai")])

    def test_texte_nu_hors_balise_devient_un_paragraphe(self):
        """L'éditeur riche de Frappe laisse parfois une ligne sans balise : elle ne doit pas disparaître."""
        self.assertEqual(html_blocs.vers_blocs("Une ligne nue"),
                         [bloc("paragraph", text="Une ligne nue")])

    def test_caracteres_speciaux_echappes_une_seule_fois(self):
        self.assertEqual(html_blocs.vers_blocs("<p>a &amp; b &lt;c&gt;</p>"),
                         [bloc("paragraph", text="a &amp; b &lt;c&gt;")])

    def test_langage_de_code_inconnu_ramene_a_text(self):
        rendu = html_blocs.vers_blocs('<pre data-langage="brainfuck"><code>+++</code></pre>')
        self.assertEqual(rendu, [bloc("codeBox", code="+++", language="text")])

    def test_repere_d_exercice_relu(self):
        rendu = html_blocs.vers_blocs('<p data-bloc="quiz" data-cle="quiz" data-valeur="QUIZ-9">x</p>')
        self.assertEqual(rendu, [QUIZ | {"data": {"quiz": "QUIZ-9"}}])

    def test_repere_sans_valeur_ignore(self):
        self.assertEqual(html_blocs.vers_blocs('<p data-bloc="quiz" data-cle="quiz">x</p>'), [])


class TestRubriquesReelles(unittest.TestCase):
    """Garantie qui compte : ce que la publication écrit dans une partie se relit à l'identique après édition."""

    def test_aller_retour_sur_les_rubriques_d_une_seance(self):
        from openlab_academy.tests.test_editorjs import TestRubriques

        for rubrique in TestRubriques().rubriques():
            with self.subTest(rubrique.cle):
                blocs = list(rubrique.blocs)
                self.assertEqual(html_blocs.vers_blocs(html_blocs.vers_html(blocs)), blocs)

    def test_aller_retour_sur_les_rubriques_d_un_projet(self):
        from openlab_academy.infrastructure import editorjs
        from openlab_academy.domain.parcours import Figure, Section
        from openlab_academy.domain.reglages import Reglages
        from openlab_academy.tests.fabriques import projet

        p = projet(cours=(Section("Cadrer", ("Un paragraphe.",),
                                  figures=(Figure("schema.svg", "Une légende"),)),))
        for rubrique in editorjs.rubriques_projet(p, "D", Reglages(),
                                                  figures_urls={"schema.svg": "/private/files/schema.svg"}):
            with self.subTest(rubrique.cle):
                blocs = list(rubrique.blocs)
                self.assertEqual(html_blocs.vers_blocs(html_blocs.vers_html(blocs)), blocs)


class TestDecoupage(unittest.TestCase):
    """Un parcours publié avant les parties garde son contenu : ses rubriques se retrouvent en découpant la
    leçon telle qu'elle est en base, jamais en la régénérant depuis le fichier, qui a pu bouger depuis."""

    def test_une_rubrique_par_titre(self):
        from openlab_academy.infrastructure import editorjs
        rubriques = editorjs.decouper([
            TITRE, PARAGRAPHE,
            bloc("header", text="Première partie", level=3), bloc("paragraph", text="p"),
            bloc("header", text="Livrable", level=2), DEVOIR,
        ])
        self.assertEqual([(r.cle, r.titre) for r in rubriques],
                         [("contenu", "Contenu du module"), ("section-1", "Première partie"),
                          ("livrable", "Livrable")])

    def test_les_blocs_sont_conserves_a_l_identique(self):
        from openlab_academy.infrastructure import editorjs
        blocs = [TITRE, PARAGRAPHE, bloc("header", text="Livrable", level=2), DEVOIR]
        self.assertEqual([b for r in editorjs.decouper(blocs) for b in r.blocs], blocs)

    def test_blocs_avant_le_premier_titre(self):
        from openlab_academy.infrastructure import editorjs
        rubriques = editorjs.decouper([PARAGRAPHE, bloc("header", text="Contexte", level=2), PARAGRAPHE])
        self.assertEqual([(r.cle, r.titre) for r in rubriques],
                         [("entete", "Présentation"), ("contexte", "Contexte")])

    def test_titre_de_rubrique_en_texte_lisible(self):
        from openlab_academy.infrastructure import editorjs
        rubriques = editorjs.decouper([bloc("header", text="Ce que vous venez d&#x27;écrire", level=3),
                                       bloc("paragraph", text="p")])
        self.assertEqual(rubriques[0].titre, "Ce que vous venez d'écrire")
        self.assertEqual(rubriques[0].blocs[0]["data"]["text"], "Ce que vous venez d&#x27;écrire")

    def test_contenu_vide(self):
        from openlab_academy.infrastructure import editorjs
        self.assertEqual(editorjs.decouper([]), [])


class TestCeQueLEditeurRendDeTravers(unittest.TestCase):
    """Les chemins défensifs du convertisseur. Aucun n'arrive dans un passage normal.

    Ils arrivent quand quelqu'un colle du HTML venu d'ailleurs dans l'éditeur du LMS — d'un
    traitement de texte, d'une page web, d'un courriel. C'est exactement le moment où un
    convertisseur doit tenir, et aucun de ces cas n'était éprouvé.

    Les trois premiers cas sont de la sécurité : `<script>`, `<style>` et `<iframe>` collés dans une
    rubrique ne doivent pas ressortir en base, où la leçon les rendrait au navigateur de chaque
    apprenant. La liste blanche de balises ne suffit pas — il faut aussi **jeter leur contenu**, ce
    qui est un chemin distinct dans l'analyseur.
    """

    def test_un_script_colle_dans_une_rubrique_disparait_avec_son_contenu(self):
        blocs = html_blocs.vers_blocs('<script>alert("xss")</script><p>Le vrai texte.</p>')
        self.assertNotIn("alert", str(blocs))
        self.assertEqual([b["type"] for b in blocs], ["paragraph"])

    def test_une_feuille_de_style_collee_disparait_avec_son_contenu(self):
        blocs = html_blocs.vers_blocs("<style>body{display:none}</style><p>Le vrai texte.</p>")
        self.assertNotIn("display", str(blocs))
        self.assertEqual([b["type"] for b in blocs], ["paragraph"])

    def test_un_cadre_distant_colle_disparait_avec_son_contenu(self):
        for balise in ("iframe", "object", "embed"):
            with self.subTest(balise):
                blocs = html_blocs.vers_blocs(
                    f'<{balise} src="https://ailleurs.test/x">dedans</{balise}><p>Texte.</p>')
                self.assertNotIn("ailleurs", str(blocs))
                self.assertNotIn("dedans", str(blocs))

    def test_une_balise_ignoree_qui_en_contient_une_autre_ne_laisse_rien_passer(self):
        """La sortie du mode « ignorer » se fait sur la balise qui l'a ouvert, et sur elle seule :
        une balise refermée plus tôt rouvrirait le passage au reste du script."""
        blocs = html_blocs.vers_blocs('<script><p>caché</p>alert(1)</script><p>Visible.</p>')
        self.assertNotIn("caché", str(blocs))
        self.assertNotIn("alert", str(blocs))
        self.assertEqual([b["data"]["text"] for b in blocs], ["Visible."])

    def test_un_saut_de_ligne_auto_ferme_est_tenu_pour_du_texte(self):
        """`<br/>` plutôt que `<br>` : les deux formes arrivent, selon l'éditeur d'origine."""
        blocs = html_blocs.vers_blocs("<p>Avant<br/>Après</p>")
        self.assertEqual([b["data"]["text"] for b in blocs], ["Avant<br>Après"])

    def test_une_balise_auto_fermee_ordinaire_est_refermee_aussitot(self):
        """`<p/>` ne laisse pas un paragraphe ouvert jusqu'à la fin de la rubrique."""
        blocs = html_blocs.vers_blocs("<p/><p>Un seul paragraphe.</p>")
        self.assertEqual([b["data"]["text"] for b in blocs], ["Un seul paragraphe."])

    def test_un_paragraphe_jamais_referme_est_quand_meme_pose(self):
        """Un éditeur rend parfois du HTML non refermé : le texte ne doit pas être perdu."""
        self.assertEqual([b["data"]["text"] for b in html_blocs.vers_blocs("<p>Sans fermeture")],
                         ["Sans fermeture"])

    def test_une_liste_vide_ne_devient_pas_un_bloc(self):
        """Un bloc de liste sans item s'affiche comme une puce creuse dans le LMS."""
        self.assertEqual(html_blocs.vers_blocs("<ul></ul><ul><li></li></ul>"), [])

    def test_une_liste_imbriquee_rejoint_l_item_qui_la_porte(self):
        """La forme canonique — la liste fille *dans* le `<li>` du parent — perdait tout.

        Pas seulement la liste fille : le `<li>` intérieur moissonnait le texte du parent, qui se
        retrouvait sans item à sa fermeture, et la liste entière était abandonnée. Un copier-coller
        de liste à deux niveaux disparaissait donc de la rubrique, sans erreur et sans trace.

        Seule la forme en frères — `</li>` puis `<ul>` — fonctionnait. Les deux arrivent, selon
        l'éditeur d'origine, et la canonique est la plus courante.
        """
        blocs = html_blocs.vers_blocs("<ul><li>Premier<ul><li>Dessous</li></ul></li></ul>")
        self.assertEqual(len(blocs), 1)
        items = blocs[0]["data"]["items"]
        self.assertEqual([i["content"] for i in items], ["Premier"])
        self.assertEqual([i["content"] for i in items[0]["items"]], ["Dessous"])

    def test_la_forme_en_freres_rend_le_meme_arbre_que_la_canonique(self):
        """Deux écritures du même texte : elles ne doivent pas donner deux résultats."""
        self.assertEqual(
            html_blocs.vers_blocs("<ul><li>Premier<ul><li>Dessous</li></ul></li></ul>"),
            html_blocs.vers_blocs("<ul><li>Premier</li><ul><li>Dessous</li></ul></ul>"))

    def test_trois_niveaux_tiennent_aussi(self):
        """Le rattachement est récursif ou il ne sert à rien : une sous-sous-liste arrive."""
        blocs = html_blocs.vers_blocs(
            "<ul><li>A<ul><li>B<ul><li>C</li></ul></li></ul></li></ul>")
        premier = blocs[0]["data"]["items"][0]
        self.assertEqual(premier["content"], "A")
        self.assertEqual(premier["items"][0]["content"], "B")
        self.assertEqual(premier["items"][0]["items"][0]["content"], "C")

    def test_un_tableau_sans_ligne_ne_devient_pas_un_bloc(self):
        self.assertEqual(html_blocs.vers_blocs("<table><tbody></tbody></table>"), [])

    def test_un_lien_qui_n_est_pas_interne_perd_son_adresse_mais_garde_son_texte(self):
        """Le texte de l'apprenant n'est pas jeté avec l'adresse : seule l'adresse est refusée."""
        blocs = html_blocs.vers_blocs('<p>Voir <a href="javascript:alert(1)">ici</a>.</p>')
        self.assertNotIn("javascript", str(blocs))
        self.assertIn("ici", blocs[0]["data"]["text"])

    def test_un_langage_de_code_inconnu_retombe_sur_du_texte_brut(self):
        """Il arrive dans l'attribut d'une balise, donc du navigateur : jamais pris tel quel."""
        blocs = html_blocs.vers_blocs(
            '<pre data-langage="brainfuck"><code>+++</code></pre>')
        self.assertEqual(blocs[0]["data"]["language"], "text")

    def test_un_bloc_de_code_vide_ne_devient_pas_un_bloc(self):
        self.assertEqual(html_blocs.vers_blocs("<pre><code>   </code></pre>"), [])


class TestCeQueLeRenduHtmlRefuse(unittest.TestCase):
    """L'autre sens : des blocs abîmés en base ne doivent pas casser l'affichage de la leçon."""

    def test_une_entree_de_liste_qui_n_est_pas_un_item_est_ecartee(self):
        rendu = html_blocs.vers_html([bloc("list", style="unordered",
                                           items=[{"content": "Bon", "items": []}, "abîmé", None])])
        self.assertIn("Bon", rendu)
        self.assertNotIn("abîmé", rendu)

    def test_un_tableau_sans_ligne_ne_rend_rien(self):
        """Une colonne abîmée à la main donne cela, et la leçon doit rester lisible."""
        for contenu in ([], None, ["pas une ligne"]):
            with self.subTest(contenu):
                self.assertEqual(html_blocs.vers_html([bloc("table", content=contenu)]), "")

    def test_une_image_hors_des_fichiers_prives_ne_rend_rien(self):
        """L'adresse vient de la base : une image distante ferait appeler un tiers par chaque page."""
        for url in ("https://ailleurs.test/x.png", "/files/x.png", "/private/files/x.exe", ""):
            with self.subTest(url):
                self.assertEqual(html_blocs.vers_html([bloc("image", url=url)]), "")
