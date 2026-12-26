"""Les parties de Vibecoding réécrites s'adressent à des non-développeurs.

L'apprenant pilote un agent : il lui dit quoi faire en français et vérifie le résultat à l'écran.
Il ne lit ni n'écrit une ligne de code. Ces tests le gardent sur tout ce que la leçon affiche :
aucun extrait de code, aucun fragment entre accents graves, aucune commande écrite en clair, ni
dans la prose, ni dans les quiz, ni dans les tableaux, ni dans le texte des schémas.
"""
import pathlib
import re
import unittest

from openlab_academy.domain.parcours import Parcours
from openlab_academy.infrastructure.yaml_source import PARCOURS_DIR, charger_dossier
from openlab_academy.tests.test_typographie import _textes_du_parcours

# les parties concernées ; I et III à VI suivront, et s'ajouteront ici
PARTIES = ("Vibecoding II ", "Vibecoding VII ", "Vibecoding VIII ", "Vibecoding IX ",
           "Vibecoding X ")
# les parties où chaque séance montre des prompts écrits en entier, avec leur résultat
AVEC_PROMPTS = ("Vibecoding II ",)
PROMPTS_PAR_SEANCE = 3
RESSOURCES = pathlib.Path(PARCOURS_DIR).parent / "ressources"

# ce qui trahit du code ou une commande, même écrit sans accents graves
INTERDITS = (
    r"`",
    r"(^|\s)\$ ",
    r"\b(pip|npm|npx|pytest|kubectl|helm|sudo|chmod|curl|wget)\b",
    r"\bgit (add|commit|push|pull|rm|clone|log|diff|reset|checkout|rebase)\b",
    r"\bdocker (run|build|compose|exec)\b",
    r"\bpython\d? -",
    r"\b[\w-]+\.(py|sh|ts|js|sql|toml|ini|cfg)\b",
    r"\b(SELECT|INSERT INTO|UPDATE \w+ SET|DELETE FROM)\b",
    r"(^|\n)\s*(def|import|from \w+ import|class) ",
    r"\{\s*\"",
    r"\w\(\)",
    r"(^|[\s(«])--?[a-z][\w-]*",  # une option de ligne de commande
    r"\b[a-z]+_[a-z_]+\b",  # un identifiant en snake_case : aucun mot français n'en a
    r"\b[a-z]+[A-Z]\w*\b",  # un identifiant en camelCase
)
MOTIF = re.compile("|".join(f"(?:{m})" for m in INTERDITS), re.MULTILINE)
TEXTE_SVG = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def _parties():
    return [p for p in charger_dossier(PARCOURS_DIR)
            if isinstance(p, Parcours) and p.title.startswith(PARTIES)]


def _seances(p: Parcours):
    return [m for bloc in p.blocs for m in bloc.modules]


def _porteurs(p: Parcours):
    for m in _seances(p):
        yield m
        yield from m.cours
    yield p.capstone
    yield from p.capstone.cours


class TestSansCode(unittest.TestCase):
    def test_toutes_les_parties_sont_chargees(self):
        self.assertEqual(len(_parties()), len(PARTIES))

    def test_aucun_extrait_de_code(self):
        for p in _parties():
            for porteur in _porteurs(p):
                with self.subTest(parcours=p.title[:20], ou=getattr(porteur, "titre", "")
                                  or getattr(porteur, "title", "")):
                    self.assertEqual(porteur.extraits, ())

    def test_chaque_seance_montre_des_prompts_et_leur_resultat(self):
        """Retirer le code ne suffit pas : après la méthode, l'apprenant doit voir le bon prompt écrit."""
        for p in _parties():
            if not p.title.startswith(AVEC_PROMPTS):
                continue
            for m in _seances(p):
                with self.subTest(parcours=p.title[:20], seance=m.num):
                    self.assertGreaterEqual(sum(len(s.prompts) for s in m.cours), PROMPTS_PAR_SEANCE)

    def test_aucune_commande_ni_fragment_de_code_dans_le_texte(self):
        for p in _parties():
            for texte in _textes_du_parcours(p):
                trouve = MOTIF.search(texte or "")
                with self.subTest(parcours=p.title[:20], extrait=(texte or "")[:80]):
                    self.assertIsNone(trouve, trouve and trouve.group(0))

    def test_aucun_code_dessine_dans_les_schemas(self):
        for p in _parties():
            for porteur in _porteurs(p):
                for f in porteur.figures:
                    if not f.nom.endswith(".svg"):
                        continue
                    svg = (RESSOURCES / f.nom).read_text(encoding="utf-8")
                    for texte in TEXTE_SVG.findall(svg):
                        trouve = MOTIF.search(texte)
                        with self.subTest(figure=f.nom, texte=texte[:60]):
                            self.assertIsNone(trouve, trouve and trouve.group(0))


if __name__ == "__main__":
    unittest.main()
