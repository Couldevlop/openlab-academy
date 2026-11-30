"""Domaine du paiement mobile : aucune dépendance à Frappe, rien à préparer."""
import unittest
from urllib.parse import parse_qs, urlparse

from openlab_academy.domain.paiement_mobile import (OPERATEURS, PaiementMobile, chiffres,
                                                    lien_whatsapp, message, operateurs, vue)

TITRE = "IA agentique : concevoir & maîtriser les agents"
DOSSIER = "7K4C8V84"
REFERENCE = "OL-7K4C-8V84"


def _mobile(numero="+225 07 49 43 92 03", liste="orange,mtn,wave", whatsapp=True):
    return PaiementMobile(numero=numero, operateurs=operateurs(liste), whatsapp=whatsapp)


class TestNumero(unittest.TestCase):
    def test_le_numero_est_reduit_a_ses_chiffres(self):
        """« wa.me » refuse le « + », les espaces et la ponctuation."""
        for brut in ("+225 07 49 43 92 03", "225-07.49.43.92.03", "(225) 0749439203"):
            with self.subTest(brut=brut):
                self.assertEqual(chiffres(brut), "2250749439203")

    def test_un_numero_vide_ou_absurde_ne_donne_rien(self):
        for brut in ("", None, "   ", "sans chiffre"):
            with self.subTest(brut=brut):
                self.assertEqual(chiffres(brut), "")

    def test_rien_d_autre_que_des_chiffres_ne_sort_dans_le_lien(self):
        """Un numéro mal saisi dans les réglages ne doit pas pouvoir allonger l'URL."""
        sale = _mobile(numero="+225 0749439203?text=autre&x=1")
        lien = lien_whatsapp(sale, DOSSIER, TITRE, 50000)
        self.assertEqual(urlparse(lien).path, "/22507494392031")
        self.assertEqual(list(parse_qs(urlparse(lien).query)), ["text"])


class TestOperateurs(unittest.TestCase):
    def test_seuls_les_operateurs_connus_passent(self):
        self.assertEqual(operateurs("orange, mtn, inconnu, wave"), ("orange", "mtn", "wave"))

    def test_l_ordre_ne_depend_pas_de_la_saisie(self):
        """Sinon la page change d'aspect selon l'humeur du réglage."""
        self.assertEqual(operateurs("wave,mtn,orange"), operateurs("orange,mtn,wave"))

    def test_les_doublons_et_la_casse_sont_absorbes(self):
        self.assertEqual(operateurs("Orange, ORANGE , orange"), ("orange",))

    def test_separateurs_tolerés(self):
        self.assertEqual(operateurs("orange; wave"), ("orange", "wave"))

    def test_rien_demande_rien_rendu(self):
        for brut in ("", None, "  ", "inconnu"):
            with self.subTest(brut=brut):
                self.assertEqual(operateurs(brut), ())


class TestReferenceEtMessage(unittest.TestCase):
    def test_le_message_porte_la_reference_et_le_montant(self):
        texte = message(DOSSIER, TITRE, 50000)
        self.assertIn(REFERENCE, texte)
        self.assertIn("50 000 FCFA", texte)
        self.assertIn(TITRE, texte)

    def test_le_message_n_affirme_pas_que_le_paiement_est_verifie(self):
        """Il annonce un versement ; seul un agent le constate."""
        self.assertNotIn("confirmé", message(DOSSIER, TITRE, 1000))


class TestLienWhatsapp(unittest.TestCase):
    def test_le_message_survit_a_l_encodage(self):
        """Un « & » non encodé couperait le texte en deux au milieu du titre."""
        lien = lien_whatsapp(_mobile(), DOSSIER, TITRE, 50000)
        texte = parse_qs(urlparse(lien).query)["text"][0]
        self.assertEqual(texte, message(DOSSIER, TITRE, 50000))
        self.assertIn("&", texte)

    def test_pas_de_lien_si_le_numero_n_est_pas_sur_whatsapp(self):
        self.assertEqual(lien_whatsapp(_mobile(whatsapp=False), DOSSIER, TITRE, 1000), "")

    def test_pas_de_lien_sans_numero(self):
        self.assertEqual(lien_whatsapp(_mobile(numero=""), DOSSIER, TITRE, 1000), "")


class TestVue(unittest.TestCase):
    def test_la_vue_complete(self):
        v = vue(_mobile(), DOSSIER, TITRE, 50000)
        self.assertTrue(v["propose"])
        self.assertEqual([o["cle"] for o in v["operateurs"]], ["orange", "mtn", "wave"])
        self.assertEqual([o["nom"] for o in v["operateurs"]], [OPERATEURS[c] for c in ("orange", "mtn", "wave")])
        self.assertEqual(v["reference"], REFERENCE)
        self.assertEqual(v["montant"], 50000)
        self.assertTrue(v["lien_whatsapp"].startswith("https://wa.me/2250749439203?text="))

    def test_sans_operateur_le_bloc_ne_parait_pas(self):
        """Un numéro seul ne dit pas par où payer : la page n'a alors rien à montrer."""
        v = vue(_mobile(liste=""), DOSSIER, TITRE, 50000)
        self.assertFalse(v["propose"])
        self.assertEqual((v["numero"], v["operateurs"], v["lien_whatsapp"]), ("", [], ""))

    def test_sans_numero_le_bloc_ne_parait_pas(self):
        self.assertFalse(vue(_mobile(numero=""), DOSSIER, TITRE, 50000)["propose"])

    def test_sans_whatsapp_le_bloc_parait_mais_sans_lien(self):
        """On peut très bien recevoir par mobile money sans être joignable sur WhatsApp."""
        v = vue(_mobile(whatsapp=False), DOSSIER, TITRE, 50000)
        self.assertTrue(v["propose"])
        self.assertEqual(v["lien_whatsapp"], "")
        self.assertTrue(v["numero"])


class TestSansReference(unittest.TestCase):
    def test_sans_reference_rien_n_est_propose(self):
        """Un versement qu'on ne saura pas rattacher est pire que pas de versement du tout."""
        for absente in ("", None, "   "):
            with self.subTest(absente=absente):
                v = vue(_mobile(), absente, TITRE, 50000)
                self.assertFalse(v["propose"])
                self.assertEqual((v["numero"], v["reference"], v["lien_whatsapp"]), ("", "", ""))
