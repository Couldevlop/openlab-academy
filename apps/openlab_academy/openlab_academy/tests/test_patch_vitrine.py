"""Le correctif de la vitrine : il remplace nos anciens mots, jamais ceux de l'administrateur."""
import frappe
from frappe.tests.utils import FrappeTestCase

from openlab_academy.domain.vitrine import ASSISTANCE_INITIALE, FAQ_INITIALE
from openlab_academy.infrastructure import vitrine_frappe
from openlab_academy.patches import vitrine_sans_heure_fixe as patch

NOUVELLE = next(q.reponse for q in FAQ_INITIALE if q.question == patch.QUESTION)


class TestVitrineSansHeureFixe(FrappeTestCase):
    def tearDown(self):
        frappe.db.rollback()

    def poser(self, reponse: str, assistance: str) -> None:
        doc = frappe.get_single(vitrine_frappe.DOCTYPE)
        doc.set("questions", [{"question": patch.QUESTION, "reponse": reponse, "ordre": 1, "publiee": 1}])
        doc.set(vitrine_frappe.CHAMP_ASSISTANCE, assistance)
        doc.save(ignore_permissions=True)

    def etat(self) -> tuple[str, str]:
        return vitrine_frappe.questions()[0].reponse, vitrine_frappe.courriel_assistance()

    def test_l_ancienne_reponse_et_l_adresse_vide_sont_remplacees(self):
        self.poser(patch.ANCIENNE_REPONSE, "")
        patch.execute()
        self.assertEqual(self.etat(), (NOUVELLE, ASSISTANCE_INITIALE))

    def test_ce_que_l_administrateur_a_ecrit_reste(self):
        self.poser("Le samedi matin.", "aide@openlab.test")
        patch.execute()
        self.assertEqual(self.etat(), ("Le samedi matin.", "aide@openlab.test"))
