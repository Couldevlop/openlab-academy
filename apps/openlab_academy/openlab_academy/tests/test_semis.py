"""Ce que le semis doit garantir au-delà de publier le contenu.

Le verrou de progression du LMS vit sur le parcours, dans `enforce_lesson_completion`, et le dépôt
le réécrit à chaque publication depuis le fichier, où il vaut faux par défaut. L'administration,
elle, le décide une fois pour toute la plateforme. Les deux se sont contredits en silence : la case
restait cochée dans la console pendant que les parcours republiés, eux, ne verrouillaient plus
rien, et personne ne pouvait le voir sans interroger la base.

`after_install` et `after_migrate` reposaient déjà le verrou après le semis. Ce qui manquait est que
`run` le fasse lui-même, puisque c'est la commande qu'on lance pour republier un parcours, et la
seule que lance quelqu'un qui ne migre pas.
"""
import pathlib
import tempfile

import frappe
import yaml
from frappe.tests.utils import FrappeTestCase

from openlab_academy.entrypoints import seed

TITRE = "Parcours d'épreuve du semis"


def annonce_brute(**autres):
    """Le plus petit fichier de parcours que le chargeur accepte."""
    d = {"statut": "a_venir", "domaine": "ia", "title": TITRE,
         "short_introduction": "Bientôt", "description": "<p>Bientôt.</p>",
         "tags": ["Épreuve"], "card_gradient": "Blue"}
    d.update(autres)
    return d


class TestLeSemisReposeLeVerrou(FrappeTestCase):
    """Le semis ne doit pas pouvoir désarmer une décision d'administration sans un mot."""

    def tearDown(self):
        frappe.db.rollback()

    def _semer(self, **champs):
        with tempfile.TemporaryDirectory() as dossier:
            pathlib.Path(dossier, "epreuve.yaml").write_text(
                yaml.safe_dump(annonce_brute(**champs), allow_unicode=True), encoding="utf-8")
            return seed.run(dossier, commit=False)

    def _verrou(self, titre=TITRE):
        return int(frappe.db.get_value("LMS Course", {"title": titre},
                                       "enforce_lesson_completion") or 0)

    def test_un_parcours_qui_ne_demande_rien_sort_du_semis_verrouille(self):
        """Le cas qui a mordu : le fichier ne déclare pas le verrou, l'administration l'exige."""
        frappe.db.set_single_value("Reglages OpenLab Academy", "progression_verrouillee", 1)
        self.assertEqual(self._semer(), {TITRE: "cree"})
        self.assertEqual(self._verrou(), 1,
                         "le semis a laissé le parcours ouvert alors que l'administration verrouille")

    def test_le_verrou_est_repose_sur_les_parcours_deja_en_catalogue(self):
        """Republier un parcours remet son drapeau à zéro : les anciens doivent être rattrapés aussi."""
        frappe.db.set_single_value("Reglages OpenLab Academy", "progression_verrouillee", 1)
        self._semer()
        frappe.db.set_value("LMS Course", {"title": TITRE}, "enforce_lesson_completion", 0,
                            update_modified=False)
        self._semer()
        self.assertEqual(self._verrou(), 1)

    def test_l_administration_qui_ouvre_la_progression_est_respectee(self):
        """L'interrupteur fait foi dans les deux sens : décoché, le semis n'enferme personne."""
        frappe.db.set_single_value("Reglages OpenLab Academy", "progression_verrouillee", 0)
        self._semer()
        self.assertEqual(self._verrou(), 0)

    def test_aucun_parcours_de_la_plateforme_ne_reste_ouvert(self):
        """La garantie telle qu'un administrateur la lit : après un semis, plus aucune exception."""
        frappe.db.set_single_value("Reglages OpenLab Academy", "progression_verrouillee", 1)
        self._semer()
        ouverts = frappe.get_all("LMS Course", {"enforce_lesson_completion": 0}, pluck="name")
        self.assertEqual(ouverts, [], f"parcours restés ouverts après le semis : {ouverts}")
