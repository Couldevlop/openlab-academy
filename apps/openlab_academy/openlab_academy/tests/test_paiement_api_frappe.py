"""API du paiement : virements et délais (intendant, administrateur) ; dossier, choix du mode et paiement de
l'apprenant (le sien seulement) ; intendance, fiche, export et résumé (droits, indicateurs, filtres)."""
import datetime
import io
import json
from unittest import mock

import frappe
import openpyxl
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_days, add_to_date, getdate, now_datetime, nowdate

from openlab_academy.domain.dossier_paiement import Statut, statut
from openlab_academy.domain.paiement_mobile import OPERATEURS
from openlab_academy.domain.echeancier import dixieme_suivant
from openlab_academy.entrypoints import paiement, paiement_api
from openlab_academy.infrastructure.depot_dossiers_frappe import DepotDossiersFrappe, PagesPaiementFrappe
from openlab_academy.infrastructure.tableaux_paiement_frappe import TableauxPaiementFrappe
from openlab_academy.tests.http_simule import Reponse
from openlab_academy.tests.menage import effacer_jetables
from openlab_academy.tests.sans_lancement import sans_phase_de_lancement
from openlab_academy.tests.test_paiement_cinetpay_frappe import BASE, CLE, SECRET, SITE, CinetPaySimule
from openlab_academy.tests.test_paiement_donnees_frappe import ELEVE, cours, tarif, utilisateur
from openlab_academy.tests.test_paiement_inscription_frappe import cohorte, dossier_de, inscrire

INTENDANT = "intendant.virements@openlab.test"
PAIEMENT = "Paiement OpenLab"
JOURNAL = "Journal Paiement OpenLab"
DOSSIER = "Dossier Paiement OpenLab"


def agent(email: str, role: str) -> str:
    if not frappe.db.exists("User", email):
        frappe.get_doc({"doctype": "User", "email": email, "first_name": "Agent", "send_welcome_email": 0,
                        "roles": [{"role": role}]}).insert(ignore_permissions=True)
    return email


def aujourd_hui() -> datetime.date:
    return getdate(nowdate())


class Base(FrappeTestCase):
    def setUp(self):
        sans_phase_de_lancement(self)
        utilisateur()
        self.cours = cours("Parcours virements")
        tarif(self.cours).insert(ignore_permissions=True)
        inscrire(cohorte(self.cours))
        self.dossier = dossier_de(self.cours)
        self.intendant = agent(INTENDANT, "Intendant OpenLab")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def statut(self):
        d = DepotDossiersFrappe().charger(ELEVE, self.cours)
        return statut(d.dossier, aujourd_hui())

    def virer(self, **champs):
        args = {"dossier": self.dossier, "montant": 10000, "reference": "VIR-2026-001",
                "date_paiement": nowdate(), "motif": "Virement reçu"} | champs
        return paiement_api.enregistrer_versement(**args)

    def journal(self, action):
        return frappe.get_all(JOURNAL, {"dossier": self.dossier, "action": action},
                              ["acteur", "motif", "avant", "apres"], order_by="creation")


class TestDroits(Base):
    def test_apprenant_refuse(self):
        frappe.set_user(utilisateur())
        with self.assertRaises(frappe.PermissionError):
            self.virer()
        with self.assertRaises(frappe.PermissionError):
            paiement_api.accorder_delai(self.dossier, add_days(nowdate(), 5), "Motif")
        frappe.set_user("Administrator")
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])
        self.assertEqual(self.journal("versement_enregistre") + self.journal("delai_accorde"), [])
        self.assertEqual(self.statut(), Statut.EN_RETARD)

    def test_visiteur_refuse(self):
        frappe.set_user("Guest")
        with self.assertRaises(frappe.PermissionError):
            self.virer()

    def test_autres_roles_du_bureau_refuses(self):
        frappe.set_user(agent("moderateur.virements@openlab.test", "Moderator"))
        with self.assertRaises(frappe.PermissionError):
            self.virer()

    def test_points_reserves_aux_connectes_et_en_post(self):
        for f in (paiement_api.enregistrer_versement, paiement_api.accorder_delai):
            with self.subTest(f=f.__name__):
                self.assertNotIn(f, frappe.guest_methods)
                self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[f], ["POST"])


class TestVirement(Base):
    def test_intendant_enregistre_le_dossier_est_debloque_et_journalise_sous_son_nom(self):
        frappe.set_user(self.intendant)
        self.virer()
        frappe.set_user("Administrator")
        p = frappe.get_doc(PAIEMENT, {"dossier": self.dossier})
        self.assertEqual((p.moyen, p.statut, p.montant, p.reference, p.auteur, p.cle),
                         ("virement", "confirme", 10000, "VIR-2026-001", self.intendant, "virement|VIR-2026-001"))
        self.assertEqual(getdate(p.date_paiement), aujourd_hui())
        self.assertEqual(self.statut(), Statut.A_JOUR)
        (ligne,) = self.journal("versement_enregistre")
        self.assertEqual((ligne.acteur, ligne.motif), (self.intendant, "Virement reçu"))
        self.assertEqual(json.loads(ligne.avant), {"paye": 0, "statut": "en_retard"})
        self.assertEqual(json.loads(ligne.apres)["paye"], 10000)

    def test_administrateur_journalise_sous_son_propre_nom(self):
        frappe.set_user(self.intendant)
        self.virer(reference="VIR-I")
        frappe.set_user("Administrator")
        self.virer(reference="VIR-A", montant=5000)
        self.assertEqual([j.acteur for j in self.journal("versement_enregistre")], [self.intendant, "Administrator"])
        self.assertEqual(frappe.db.get_value(PAIEMENT, {"reference": "VIR-A"}, "auteur"), "Administrator")

    def test_requete_http_montant_en_chaine_de_chiffres(self):
        self.virer(montant="10000", reference="  VIR-HTTP ")
        self.assertEqual(frappe.db.get_value(PAIEMENT, {"dossier": self.dossier}, ["montant", "reference"]),
                         (10000, "VIR-HTTP"))

    def test_reference_en_double_refusee_et_rien_de_plus_n_est_ecrit(self):
        self.virer()
        with self.assertRaisesRegex(frappe.ValidationError, "Cette référence de versement est déjà enregistrée."):
            self.virer(montant=5000)
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}, pluck="montant"), [10000])
        self.assertEqual(len(self.journal("versement_enregistre")), 1)

    def test_reference_en_double_concurrente_traduite(self):
        """L'unicité en base prime si le contrôle préalable ne voit pas encore l'autre saisie."""
        self.virer()
        reel = frappe.db.exists
        with mock.patch.object(frappe.db, "exists",
                               side_effect=lambda dt, *a, **k: False if dt == PAIEMENT else reel(dt, *a, **k)):
            with self.assertRaisesRegex(frappe.ValidationError, "déjà enregistrée"):
                self.virer(montant=5000)
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}, pluck="montant"), [10000])
        self.assertEqual(len(self.journal("versement_enregistre")), 1)

    def test_motif_obligatoire_et_rien_n_est_ecrit(self):
        for motif in ("", "   "):
            with self.subTest(motif=motif), self.assertRaisesRegex(frappe.ValidationError, "Le motif est obligatoire."):
                self.virer(motif=motif)
        args = {"dossier": self.dossier, "montant": 10000, "reference": "VIR-SANS-MOTIF", "date_paiement": nowdate()}
        with self.assertRaisesRegex(frappe.ValidationError, "Le motif est obligatoire."):
            paiement_api.enregistrer_versement(**args)
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])
        self.assertEqual(self.journal("versement_enregistre"), [])

    def test_saisies_invalides_refusees(self):
        cas = {"montant": [0, -5, 12.5, "abc", "1e3", "-5", True, None], "reference": ["", "  ", "x" * 141],
               "date_paiement": [add_days(nowdate(), 1), "pas-une-date", ""]}
        for champ, valeurs in cas.items():
            for v in valeurs:
                with self.subTest(champ=champ, v=v), self.assertRaises(frappe.ValidationError):
                    self.virer(**{champ: v})
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])

    def test_montant_superieur_au_reste_du_refuse_et_rien_n_est_ecrit(self):
        with self.assertRaisesRegex(frappe.ValidationError, r"supérieur au reste dû \(100 000 FCFA\)"):
            self.virer(montant=1000000)
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])
        self.assertEqual(self.journal("versement_enregistre"), [])
        self.virer(montant=100000)
        self.assertEqual(self.statut(), Statut.SOLDE)

    def test_date_hors_format_iso_refusee(self):
        """« 10/12/2025 » n'est jamais deviné (10 décembre ou 12 octobre) : seule la forme AAAA-MM-JJ est lue."""
        for jour in ("10/12/2025", "12 oct. 2025", "2025.10.12"):
            with self.subTest(jour=jour), self.assertRaisesRegex(frappe.ValidationError, "date"):
                self.virer(date_paiement=jour)
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])

    def test_dossier_inconnu_ou_dispense_refuse(self):
        with self.assertRaisesRegex(frappe.ValidationError, "Aucun dossier"):
            self.virer(dossier="inexistant")
        frappe.db.set_value(DOSSIER, self.dossier, "dispense", 1)
        with self.assertRaisesRegex(frappe.ValidationError, "dispensé"):
            self.virer()
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])


class TestVersementMobileMoney(Base):
    """Le chemin principal du lancement : pas de passerelle, donc l'intendance saisit chaque reglement.

    Ce qui est verifie ici est ce qu'aucun test en memoire ne peut voir : le moyen arrive bien en base,
    la cle d'unicite le porte, et l'acces s'ouvre pour de vrai.
    """

    def test_un_versement_orange_money_ouvre_l_acces_et_dit_son_moyen(self):
        frappe.set_user(self.intendant)
        self.virer(moyen="orange", reference="OM-99812", motif="Capture recue par WhatsApp")
        frappe.set_user("Administrator")
        paiements = frappe.get_all(PAIEMENT, {"dossier": self.dossier}, ["moyen", "reference", "statut", "cle"])
        self.assertEqual([(p.moyen, p.reference, p.statut, p.cle) for p in paiements],
                         [("orange", "OM-99812", "confirme", "orange|OM-99812")])
        self.assertEqual(self.statut(), Statut.A_JOUR)
        self.assertEqual(frappe.parse_json(self.journal("versement_enregistre")[0].apres)["moyen"], "orange")

    def test_chaque_operateur_annonce_est_saisissable(self):
        frappe.set_user(self.intendant)
        for moyen in OPERATEURS:
            with self.subTest(moyen=moyen):
                self.virer(moyen=moyen, reference=f"TX-{moyen}", montant=1000)
        frappe.set_user("Administrator")
        self.assertEqual(sorted(frappe.get_all(PAIEMENT, {"dossier": self.dossier}, pluck="moyen")),
                         sorted(OPERATEURS))

    def test_la_meme_reference_chez_deux_operateurs_ne_se_gene_pas(self):
        frappe.set_user(self.intendant)
        self.virer(moyen="mtn", reference="77001", montant=4000)
        self.virer(moyen="wave", reference="77001", montant=6000)
        frappe.set_user("Administrator")
        self.assertEqual(sorted(frappe.get_all(PAIEMENT, {"dossier": self.dossier}, pluck="cle")),
                         ["mtn|77001", "wave|77001"])

    def test_un_moyen_que_l_agent_ne_constate_pas_est_refuse_et_rien_n_est_ecrit(self):
        frappe.set_user(self.intendant)
        # une valeur qui n'est meme pas une chaine est arretee par le controle de type de Frappe,
        # avant notre cas d'usage : les deux refus conviennent, l'essentiel est qu'il n'y ait pas d'ecriture
        for moyen in ("cinetpay", "especes", "ORANGE", "", None, 7, "orange; drop"):
            with self.subTest(moyen=moyen), self.assertRaises((frappe.ValidationError, frappe.FrappeTypeError)):
                self.virer(moyen=moyen, reference=f"REF-{moyen}")
        frappe.set_user("Administrator")
        self.assertEqual(frappe.get_all(PAIEMENT, {"dossier": self.dossier}), [])
        self.assertEqual(self.journal("versement_enregistre"), [])


class TestDelai(Base):
    def test_delai_debloque_journalise_avant_apres_sous_le_nom_de_l_acteur(self):
        jusqu_au = add_days(nowdate(), 10)
        frappe.set_user(self.intendant)
        paiement_api.accorder_delai(self.dossier, jusqu_au, "Salaire versé le 5")
        frappe.set_user("Administrator")
        self.assertEqual(getdate(frappe.db.get_value(DOSSIER, self.dossier, "delai_jusqu_au")), getdate(jusqu_au))
        self.assertEqual(self.statut(), Statut.A_JOUR)
        (ligne,) = self.journal("delai_accorde")
        self.assertEqual((ligne.acteur, ligne.motif), (self.intendant, "Salaire versé le 5"))
        self.assertEqual(json.loads(ligne.avant), {"delai_jusqu_au": None, "statut": "en_retard"})
        self.assertEqual(json.loads(ligne.apres), {"delai_jusqu_au": str(getdate(jusqu_au)), "statut": "a_jour"})

    def test_administrateur_journalise_sous_son_nom(self):
        paiement_api.accorder_delai(self.dossier, add_days(nowdate(), 3), "Geste commercial")
        self.assertEqual([j.acteur for j in self.journal("delai_accorde")], ["Administrator"])

    def test_delai_passe_ou_sans_motif_refuse(self):
        for jusqu_au, motif in ((nowdate(), "M"), (add_days(nowdate(), -1), "M"), ("n'importe quoi", "M"),
                                (add_days(nowdate(), 5), ""), (add_days(nowdate(), 5), "   ")):
            with self.subTest(jusqu_au=jusqu_au, motif=motif), self.assertRaises(frappe.ValidationError):
                paiement_api.accorder_delai(self.dossier, jusqu_au, motif)
        self.assertIsNone(frappe.db.get_value(DOSSIER, self.dossier, "delai_jusqu_au"))
        self.assertEqual(self.journal("delai_accorde"), [])

    def test_delai_borne_a_la_fin_de_la_cohorte_plus_90_jours(self):
        fin = DepotDossiersFrappe().charger(ELEVE, self.cours).fin
        with self.assertRaisesRegex(frappe.ValidationError, r"fin de la cohorte \+ 90 jours"):
            paiement_api.accorder_delai(self.dossier, str(add_days(fin, 91)), "Geste")
        self.assertIsNone(frappe.db.get_value(DOSSIER, self.dossier, "delai_jusqu_au"))
        paiement_api.accorder_delai(self.dossier, str(add_days(fin, 90)), "Geste")
        self.assertEqual(getdate(frappe.db.get_value(DOSSIER, self.dossier, "delai_jusqu_au")), add_days(fin, 90))

    def test_dossier_dispense_refuse(self):
        frappe.db.set_value(DOSSIER, self.dossier, "dispense", 1)
        with self.assertRaisesRegex(frappe.ValidationError, "dispensé"):
            paiement_api.accorder_delai(self.dossier, add_days(nowdate(), 5), "M")


AUTRE = "autre.paiement@example.ci"
TROISIEME = "troisieme.paiement@example.ci"
INTRUS = "intrus.paiement@example.ci"
TELEPHONE = "+2250700000001"
API_LECTURE = ("mon_dossier", "intendance", "fiche", "export_intendance", "resume")
API_ECRITURE = ("choisir_mode", "payer")


def regler(**champs):
    r = frappe.get_single("Reglages Paiement OpenLab")
    r.update({"jour_echeance": 10, "delais_rappel": "7,3,1", "inscription_tardive_mois": 2,
              "cinetpay_site_id": SITE, "cinetpay_api_key": CLE, "cinetpay_secret": SECRET,
              "cinetpay_url_notification_base": BASE + "/", **champs})
    r.save(ignore_permissions=True)


def appeler(nom, utilisateur, **args):
    """Appel comme le ferait la requête HTTP : Frappe ne transmet que les paramètres de la signature."""
    frappe.set_user(utilisateur)
    try:
        return frappe.call(getattr(paiement_api, nom), **args)
    finally:
        frappe.set_user("Administrator")


class BaseLecture(FrappeTestCase):
    """Trois apprenants dans une même cohorte ; jeu à jour, en retard, soldé (dates relatives au jour du site)."""

    def setUp(self):
        sans_phase_de_lancement(self)
        regler()
        self.cours = cours("Parcours lecture paiement")
        tarif(self.cours).insert(ignore_permissions=True)
        self.cohorte = cohorte(self.cours)
        self.dossiers = {}
        for email in (utilisateur(), utilisateur(AUTRE), utilisateur(TROISIEME)):
            inscrire(self.cohorte, email)
            self.dossiers[email] = dossier_de(self.cours, email)
        utilisateur(INTRUS)
        self.intendant = agent(INTENDANT, "Intendant OpenLab")

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def jeu_de_trois(self):
        """À jour (ELEVE, 55 000), en retard (AUTRE, 0), soldé (TROISIEME, 100 000), virements du jour."""
        j = aujourd_hui()
        for email, mode in ((ELEVE, "deux_tranches"), (AUTRE, "mensuel"), (TROISIEME, "une_fois")):
            d = frappe.get_doc(DOSSIER, self.dossiers[email])
            d.mode = mode
            d.set("echeances", [{"date_limite": add_days(j, -30), "montant": 10000, "libelle": "Frais d'inscription"},
                                {"date_limite": add_days(j, -5), "montant": 45000, "libelle": "Échéance"},
                                {"date_limite": add_days(j, 10), "montant": 45000, "libelle": "Échéance"}])
            d.save(ignore_permissions=True)
        self.virement(ELEVE, 55000, "VIR-LECT-A")
        self.virement(TROISIEME, 100000, "VIR-LECT-C")

    def virement(self, email, montant, reference):
        paiement.enregistrer_versement(self.intendant, self.dossiers[email], montant, reference, aujourd_hui(),
                                       "Virement reçu")


class TestDroitsLecture(BaseLecture):
    def test_methodes_http_et_jamais_ouvertes_aux_visiteurs(self):
        for nom, methodes in [(n, ["GET"]) for n in API_LECTURE] + [(n, ["POST"]) for n in API_ECRITURE]:
            with self.subTest(nom=nom):
                f = getattr(paiement_api, nom)
                self.assertNotIn(f, frappe.guest_methods)
                self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[f], methodes)

    def test_visiteur_refuse_partout(self):
        args = {"mon_dossier": {"cours": self.cours},
                "choisir_mode": {"cours": self.cours, "mode": "mensuel", "telephone": TELEPHONE},
                "payer": {"cours": self.cours}, "intendance": {}, "fiche": {"dossier": self.dossiers[ELEVE]},
                "export_intendance": {}, "resume": {}}
        for nom, a in args.items():
            with self.subTest(nom=nom), mock.patch("requests.post") as post:
                with self.assertRaises(frappe.PermissionError):
                    appeler(nom, "Guest", **a)
                post.assert_not_called()
        self.assertEqual(frappe.db.get_value(DOSSIER, self.dossiers[ELEVE], "mode"), "une_fois")

    def test_apprenant_et_correcteurs_refuses_aux_vues_agents(self):
        utilisateurs = (ELEVE, agent("correcteur.lecture@openlab.test", "Batch Evaluator"),
                        agent("moderateur.lecture@openlab.test", "Moderator"))
        args = {"intendance": {}, "fiche": {"dossier": self.dossiers[AUTRE]}, "export_intendance": {}, "resume": {}}
        for u in utilisateurs:
            for nom, a in args.items():
                with self.subTest(u=u, nom=nom), self.assertRaises(frappe.PermissionError):
                    appeler(nom, u, **a)

    def test_intendant_et_administrateur_admis(self):
        for u in (self.intendant, "Administrator"):
            for nom, a in {"intendance": {}, "fiche": {"dossier": self.dossiers[AUTRE]}, "resume": {}}.items():
                with self.subTest(u=u, nom=nom):
                    self.assertIsInstance(appeler(nom, u, **a), dict)


class TestMonDossier(BaseLecture):
    def test_son_propre_dossier(self):
        v = appeler("mon_dossier", ELEVE, cours=self.cours)
        self.assertEqual((v["cours"], v["titre"], v["mode"], v["statut"], v["paye"], v["reste"]),
                         (self.cours, "Parcours lecture paiement", "une_fois", "en_retard", 0, 100000))
        self.assertEqual(v["tarif"], {"frais_inscription": 10000, "une_fois": 100000, "deux_tranches": 110000,
                                      "mensuel": 120000})
        self.assertEqual(v["echeances"], [{"date_limite": str(aujourd_hui()), "montant": 10000,
                                           "libelle": "Frais d'inscription", "couverte": False},
                                          {"date_limite": str(dixieme_suivant(aujourd_hui(), 10)), "montant": 90000,
                                           "libelle": "Échéance", "couverte": False}])
        self.assertEqual(v["prochaine"], {"date_limite": str(aujourd_hui()), "montant": 10000})
        self.assertTrue(v["paiement_en_ligne"])

    def test_instructions_de_virement_des_reglages_et_blocage(self):
        regler(instructions_virement="")
        self.assertEqual(appeler("mon_dossier", ELEVE, cours=self.cours)["instructions_virement"], "")
        regler(instructions_virement="Banque Atlantique, IBAN CI93 0000 0000\nMotif : votre e-mail")
        v = appeler("mon_dossier", ELEVE, cours=self.cours)
        self.assertEqual(v["instructions_virement"], "Banque Atlantique, IBAN CI93 0000 0000\nMotif : votre e-mail")
        self.assertTrue(v["bloque"])  # frais d'inscription du jour impayés

    def test_aucun_secret_ni_coordonnee_d_un_autre(self):
        frappe.db.set_value(DOSSIER, self.dossiers[AUTRE], "telephone", "+2250799999999")
        texte = json.dumps(appeler("mon_dossier", ELEVE, cours=self.cours), default=str)
        for interdit in (CLE, SECRET, SITE, "+2250799999999", AUTRE, TROISIEME):
            self.assertNotIn(interdit, texte)

    def test_paiement_en_ligne_non_configure(self):
        regler(cinetpay_api_key="")
        self.assertFalse(appeler("mon_dossier", ELEVE, cours=self.cours)["paiement_en_ligne"])
        regler(cinetpay_url_notification_base="")
        self.assertFalse(appeler("mon_dossier", ELEVE, cours=self.cours)["paiement_en_ligne"])

    def test_un_autre_apprenant_ne_lit_jamais_ce_dossier(self):
        """Un utilisateur ou un dossier passé en paramètre est ignoré : seul compte l'utilisateur de la session."""
        frappe.db.set_value(DOSSIER, self.dossiers[ELEVE], "telephone", TELEPHONE)
        v = appeler("mon_dossier", AUTRE, cours=self.cours, apprenant=ELEVE, dossier=self.dossiers[ELEVE])
        self.assertEqual(v["telephone"], "")
        with self.assertRaises(frappe.DoesNotExistError):
            appeler("mon_dossier", INTRUS, cours=self.cours, apprenant=ELEVE)

    def test_parcours_invalide_ou_sans_dossier(self):
        for c in ("", "x" * 141, None):
            with self.subTest(c=c), self.assertRaises((frappe.ValidationError, frappe.FrappeTypeError)):
                appeler("mon_dossier", ELEVE, cours=c)
        with self.assertRaises(frappe.DoesNotExistError):
            appeler("mon_dossier", ELEVE, cours="parcours-inexistant")


class TestChoisirMode(BaseLecture):
    def test_mode_choisi_au_jour_d_echeance_regle_et_journalise(self):
        regler(jour_echeance=5)
        v = appeler("choisir_mode", ELEVE, cours=self.cours, mode="mensuel", telephone="+225 07 00 00 00 01")
        self.assertEqual((v["mode"], v["telephone"]), ("mensuel", TELEPHONE))
        self.assertGreater(len(v["echeances"]), 2)
        self.assertTrue(all(getdate(e["date_limite"]).day == 5 for e in v["echeances"][1:]))
        (j,) = frappe.get_all(JOURNAL, {"dossier": self.dossiers[ELEVE], "action": "mode"}, ["acteur"])
        self.assertEqual(j.acteur, ELEVE)

    def test_n_agit_que_sur_son_propre_dossier(self):
        appeler("choisir_mode", AUTRE, cours=self.cours, mode="mensuel", telephone=TELEPHONE,
                apprenant=ELEVE, dossier=self.dossiers[ELEVE])
        apres = frappe.get_doc(DOSSIER, self.dossiers[ELEVE])
        self.assertEqual((apres.mode, apres.telephone, len(apres.echeances)), ("une_fois", None, 2))
        self.assertEqual(frappe.db.get_value(DOSSIER, self.dossiers[AUTRE], ["mode", "telephone"]),
                         ("mensuel", TELEPHONE))
        with self.assertRaises(frappe.DoesNotExistError):
            appeler("choisir_mode", INTRUS, cours=self.cours, mode="mensuel", telephone=TELEPHONE)

    def en_retard(self):
        """Deux tranches, frais payés, tranche échue il y a 5 jours impayée : bloqué."""
        j = aujourd_hui()
        d = frappe.get_doc(DOSSIER, self.dossiers[ELEVE])
        d.mode = "deux_tranches"
        d.telephone = "+2250700000099"
        d.set("echeances", [{"date_limite": add_days(j, -30), "montant": 10000, "libelle": "Frais d'inscription"},
                            {"date_limite": add_days(j, -5), "montant": 50000, "libelle": "Échéance"},
                            {"date_limite": add_days(j, 40), "montant": 50000, "libelle": "Échéance"}])
        d.save(ignore_permissions=True)
        self.virement(ELEVE, 10000, "VIR-RETARD-1")
        return self.etat()

    def etat(self):
        d = frappe.get_doc(DOSSIER, self.dossiers[ELEVE])
        return d.mode, [(str(e.date_limite), e.montant, e.libelle) for e in d.echeances]

    def test_meme_mode_ne_change_que_le_telephone_et_le_blocage_demeure(self):
        mode, echeances = self.en_retard()
        self.assertTrue(appeler("mon_dossier", ELEVE, cours=self.cours)["bloque"])
        v = appeler("choisir_mode", ELEVE, cours=self.cours, mode="deux_tranches", telephone="+225 05 01 02 03 04")
        self.assertEqual(self.etat(), (mode, echeances))
        self.assertEqual(frappe.db.get_value(DOSSIER, self.dossiers[ELEVE], "telephone"), "+2250501020304")
        self.assertEqual((v["statut"], v["bloque"], v["telephone"]), ("en_retard", True, "+2250501020304"))
        self.assertFalse(frappe.get_all(JOURNAL, {"dossier": self.dossiers[ELEVE], "action": "mode"}))

    def test_changement_de_mode_en_retard_refuse_rien_ne_change(self):
        avant = self.en_retard()
        with self.assertRaisesRegex(frappe.ValidationError, "Réglez d'abord l'échéance en retard, ou contactez"):
            appeler("choisir_mode", ELEVE, cours=self.cours, mode="mensuel", telephone=TELEPHONE)
        self.assertEqual(self.etat(), avant)
        self.assertEqual(frappe.db.get_value(DOSSIER, self.dossiers[ELEVE], "telephone"), "+2250700000099")
        self.assertTrue(appeler("mon_dossier", ELEVE, cours=self.cours)["bloque"])

    def test_saisies_refusees(self):
        for mode, tel in (("gratuit", TELEPHONE), ("mensuel", "0700"), ("mensuel", None), (None, TELEPHONE)):
            with self.subTest(mode=mode, tel=tel),                     self.assertRaises((frappe.ValidationError, frappe.FrappeTypeError)):
                appeler("choisir_mode", ELEVE, cours=self.cours, mode=mode, telephone=tel)
        self.assertEqual(frappe.db.get_value(DOSSIER, self.dossiers[ELEVE], "mode"), "une_fois")


class UrlDouteuse(CinetPaySimule):
    def __call__(self, url, json=None, **options):
        return Reponse(json={"code": "201", "data": {"payment_url": "http://pirate.example/p"}})


class TestPayer(BaseLecture):
    def payer(self, utilisateur=ELEVE, simule=None, **autres):
        simule = simule or CinetPaySimule()
        with mock.patch("requests.post", side_effect=simule):
            return appeler("payer", utilisateur, cours=self.cours, **autres), simule

    def paiements(self, email=ELEVE):
        return frappe.get_all(PAIEMENT, {"dossier": self.dossiers[email]}, ["name", "statut", "montant"])

    def test_url_rendue_par_cinetpay_jamais_celle_du_client(self):
        r, simule = self.payer(url="https://pirate.example/x", return_url="https://pirate.example/r")
        self.assertEqual(r, {"url": "https://checkout.cinetpay.com/p/1"})
        self.assertNotIn("pirate", json.dumps(simule.appels[0][1]))
        self.assertEqual([(p.statut, p.montant) for p in self.paiements()], [("en_attente", 10000)])

    def test_second_clic_dans_les_15_minutes_meme_transaction(self):
        premier, _ = self.payer()
        second, simule = self.payer()
        self.assertEqual(second, premier)
        self.assertEqual(simule.appels, [])
        self.assertEqual(len(self.paiements()), 1)

    def test_au_dela_de_15_minutes_nouvelle_transaction(self):
        self.payer()
        (p,) = self.paiements()
        frappe.db.set_value(PAIEMENT, p.name, "creation", add_to_date(now_datetime(), minutes=-16),
                            update_modified=False)
        _, simule = self.payer()
        self.assertEqual(len(simule.appels), 1)
        self.assertEqual(len(self.paiements()), 2)

    def test_un_autre_apprenant_ne_paie_jamais_ce_dossier(self):
        r, simule = self.payer(AUTRE, apprenant=ELEVE, dossier=self.dossiers[ELEVE])
        self.assertEqual(r["url"], "https://checkout.cinetpay.com/p/1")
        self.assertEqual(self.paiements(), [])
        self.assertEqual(len(self.paiements(AUTRE)), 1)
        self.assertEqual(simule.appels[0][1]["customer_email"], AUTRE)
        with self.assertRaises(frappe.DoesNotExistError):
            self.payer(INTRUS)

    def test_indisponible_ou_reponse_douteuse_message_sobre(self):
        for regle, simule in (({"cinetpay_api_key": ""}, None), ({}, UrlDouteuse())):
            regler(**regle)
            with self.subTest(regle=regle), mock.patch.object(paiement_api.frappe, "log_error") as consigne:
                with self.assertRaisesRegex(frappe.ValidationError, "^Le paiement en ligne n'est pas disponible"):
                    self.payer(simule=simule)
                consigne.assert_called_once()
                self.assertTrue(consigne.call_args.kwargs["defer_insert"])  # survit à l'annulation de la requête
                self.assertNotIn(CLE, str(consigne.call_args))

    def reference(self):
        return frappe.db.get_value(PAIEMENT, {"dossier": self.dossiers[ELEVE]}, "reference")

    def test_refus_constate_au_retour_oublie_le_lien(self):
        premier, _ = self.payer()
        reference = self.reference()
        self.assertEqual(PagesPaiementFrappe().lire(reference), premier["url"])
        frappe.set_user(ELEVE)
        with mock.patch("requests.post", side_effect=CinetPaySimule(statut="REFUSED")):
            paiement_api.retour_cinetpay(self.cours)
        frappe.set_user("Administrator")
        self.assertIsNone(PagesPaiementFrappe().lire(reference))
        self.assertEqual(frappe.db.get_value(PAIEMENT, {"reference": reference}, "statut"), "echoue")
        _, simule = self.payer()
        self.assertEqual(len(simule.appels), 1)  # nouveau lien, jamais l'ancien

    def test_annulation_constatee_par_la_tache_quotidienne_oublie_le_lien(self):
        self.payer()
        reference = self.reference()
        with mock.patch.object(frappe.local.db, "commit"),                 mock.patch("requests.post", side_effect=CinetPaySimule(statut="CANCELED")):
            paiement.reverifier_paiements()
        self.assertIsNone(PagesPaiementFrappe().lire(reference))
        self.assertEqual(frappe.db.get_value(PAIEMENT, {"reference": reference}, "statut"), "echoue")

    def test_rien_a_payer(self):
        frappe.db.set_value(DOSSIER, self.dossiers[ELEVE], "dispense", 1)
        with self.assertRaisesRegex(frappe.ValidationError, "Aucun montant"):
            self.payer()


class TestIntendance(BaseLecture):
    def vue(self, **filtres):
        return appeler("intendance", self.intendant, **({"parcours": self.cours} | filtres))

    def test_indicateurs_exacts_sur_trois_dossiers(self):
        self.jeu_de_trois()
        v = self.vue()
        self.assertEqual(v["indicateurs"], {"encaisse_mois": 155000, "encours_30j": 90000,
                                            "en_retard": {"montant": 55000, "apprenants": 1}, "bloques": 1})
        lignes = {x["apprenant"]: x for x in v["lignes"]}
        self.assertEqual({k: (x["statut"], x["bloque"], x["paye"], x["total"]) for k, x in lignes.items()},
                         {ELEVE: ("a_jour", False, 55000, 100000), AUTRE: ("en_retard", True, 0, 100000),
                          TROISIEME: ("solde", False, 100000, 100000)})
        self.assertEqual(lignes[ELEVE]["prochaine"], {"date_limite": str(add_days(aujourd_hui(), 10)),
                                                      "montant": 45000})
        self.assertEqual((lignes[AUTRE]["nom"], lignes[AUTRE]["email"], lignes[AUTRE]["dossier"]),
                         ("Aya", AUTRE, self.dossiers[AUTRE]))
        self.assertNotIn("telephone", json.dumps(v))

    def test_statut_filtre_d_accord_avec_le_domaine(self):
        self.jeu_de_trois()
        frappe.db.set_value(DOSSIER, self.dossiers[TROISIEME], "dispense", 1)
        depot = DepotDossiersFrappe()
        for s in Statut:
            with self.subTest(statut=s):
                lignes = self.vue(statut=s.value)["lignes"]
                attendus = {e for e, n in self.dossiers.items()
                            if statut(depot.par_nom(n).dossier, aujourd_hui()) is s}
                self.assertEqual({x["apprenant"] for x in lignes}, attendus)
                self.assertTrue(all(x["statut"] == s.value for x in lignes))

    def test_filtres(self):
        self.jeu_de_trois()
        self.assertEqual([x["apprenant"] for x in self.vue(mode="mensuel")["lignes"]], [AUTRE])
        self.assertEqual(len(self.vue(cohorte=self.cohorte)["lignes"]), 3)
        self.assertEqual(self.vue(cohorte="autre-cohorte")["lignes"], [])
        j = aujourd_hui()
        self.assertEqual(len(self.vue(du=str(j), au=str(j))["lignes"]), 3)
        self.assertEqual(self.vue(du=str(add_days(j, 1)))["lignes"], [])
        self.assertEqual(self.vue(au=str(add_days(j, -1)))["lignes"], [])
        self.assertEqual(self.vue(statut="a_jour")["indicateurs"]["encaisse_mois"], 55000)

    def test_filtres_invalides_refuses(self):
        for f in ({"mode": "gratuit"}, {"statut": "rappel_envoye"}, {"du": "22/10/2026"}, {"au": "2026-02-30"},
                  {"du": "2026-10-02", "au": "2026-10-01"}, {"mode": "mensuel' OR 1=1 -- "}):
            with self.subTest(f=f), self.assertRaises(frappe.ValidationError):
                self.vue(**f)

    def test_filtre_bloque_partage_par_la_vue_et_l_export(self):
        self.jeu_de_trois()
        v = self.vue(statut="bloque")
        self.assertEqual([(x["apprenant"], x["bloque"]) for x in v["lignes"]], [(AUTRE, True)])
        self.assertEqual(v["indicateurs"]["bloques"], 1)
        frappe.local.response = frappe._dict()
        appeler("export_intendance", self.intendant, parcours=self.cours, statut="bloque")
        rangees = list(openpyxl.load_workbook(io.BytesIO(frappe.local.response["filecontent"])).active
                       .iter_rows(values_only=True))
        self.assertEqual([r[1] for r in rangees[1:]], [AUTRE])
        paiement.accorder_delai(self.intendant, self.dossiers[AUTRE], add_days(aujourd_hui(), 3), "Geste")
        self.assertEqual(self.vue(statut="bloque")["lignes"], [])

    def test_titre_de_la_cohorte_rendu_avec_son_identifiant(self):
        self.jeu_de_trois()
        titre = frappe.db.get_value("LMS Batch", self.cohorte, "title")
        self.assertTrue(titre)
        ligne = self.vue()["lignes"][0]
        self.assertEqual((ligne["cohorte"], ligne["cohorte_titre"]), (self.cohorte, titre))
        self.assertEqual(appeler("fiche", self.intendant, dossier=ligne["dossier"])["cohorte_titre"], titre)

    def test_rappel_envoye_pour_la_prochaine_echeance(self):
        self.jeu_de_trois()
        prochaine = add_days(aujourd_hui(), 10)
        for email, statut_rappel in ((ELEVE, "envoye"), (AUTRE, "envoye"), (TROISIEME, "echec")):
            frappe.get_doc({"doctype": "Rappel Paiement OpenLab", "dossier": self.dossiers[email],
                            "date_limite": prochaine, "jours_avant": 7, "canal": "email",
                            "statut": statut_rappel}).insert(ignore_permissions=True)
        frappe.get_doc({"doctype": "Rappel Paiement OpenLab", "dossier": self.dossiers[ELEVE],
                        "date_limite": prochaine, "jours_avant": 7, "canal": "sms",
                        "statut": "envoye"}).insert(ignore_permissions=True)
        lignes = {x["apprenant"]: x["rappel_envoye"] for x in self.vue()["lignes"]}
        # AUTRE attend encore ses frais (échéance passée) : le rappel de l'échéance suivante ne compte pas
        self.assertEqual(lignes, {ELEVE: True, AUTRE: False, TROISIEME: False})
        self.assertEqual(TableauxPaiementFrappe().rappels_envoyes(()), frozenset())

    def test_valeur_de_filtre_jamais_interpretee_en_sql(self):
        self.jeu_de_trois()
        self.assertEqual(self.vue(parcours=f"{self.cours}' OR '1'='1")["lignes"], [])


class TestFiche(BaseLecture):
    def test_fiche_complete_avec_telephone_paiements_rappels_et_journal(self):
        self.jeu_de_trois()
        frappe.db.set_value(DOSSIER, self.dossiers[ELEVE], "telephone", TELEPHONE)
        frappe.get_doc({"doctype": "Rappel Paiement OpenLab", "dossier": self.dossiers[ELEVE],
                        "date_limite": add_days(aujourd_hui(), 10), "jours_avant": 7, "canal": "sms",
                        "statut": "envoye"}).insert(ignore_permissions=True)
        paiement.accorder_delai(self.intendant, self.dossiers[ELEVE], add_days(aujourd_hui(), 3), "Geste")
        v = appeler("fiche", self.intendant, dossier=self.dossiers[ELEVE])
        self.assertEqual((v["apprenant"], v["email"], v["telephone"], v["statut"], v["paye"], v["arriere"]),
                         (ELEVE, ELEVE, TELEPHONE, "a_jour", 55000, 0))
        self.assertEqual(v["delai_jusqu_au"], str(add_days(aujourd_hui(), 3)))
        self.assertEqual([(p["moyen"], p["reference"], p["montant"], p["auteur"]) for p in v["paiements"]],
                         [("virement", "VIR-LECT-A", 55000, self.intendant)])
        self.assertEqual([(r["canal"], r["jours_avant"], r["statut"]) for r in v["rappels"]], [("sms", 7, "envoye")])
        self.assertEqual([(j["acteur"], j["action"]) for j in v["journal"]],
                         [(self.intendant, "delai_accorde"), (self.intendant, "versement_enregistre")])
        self.assertEqual(v["journal"][0]["motif"], "Geste")
        self.assertEqual(v["journal"][1]["apres"]["paye"], 55000)
        self.assertNotIn(CLE, json.dumps(v, default=str))

    def test_dossier_inconnu_404(self):
        with self.assertRaisesRegex(frappe.DoesNotExistError, "Aucun dossier"):
            appeler("fiche", self.intendant, dossier="inexistant")


class TestExport(BaseLecture):
    def test_classeur_lisible_et_formules_neutralisees(self):
        self.jeu_de_trois()
        frappe.db.set_value("User", AUTRE, "full_name", "=1+1")
        frappe.local.response = frappe._dict()
        self.assertIsNone(appeler("export_intendance", self.intendant, parcours=self.cours))
        r = frappe.local.response
        self.assertEqual(r["type"], "binary")
        self.assertEqual(r["filename"], f"intendance-paiements-{aujourd_hui()}.xlsx")
        feuille = openpyxl.load_workbook(io.BytesIO(r["filecontent"])).active
        rangees = list(feuille.iter_rows(values_only=True))
        self.assertEqual(rangees[0][:4], ("Dossier", "Apprenant", "Nom", "E-mail"))
        self.assertEqual(len(rangees), 4)
        autre = next(x for x in rangees if x[1] == AUTRE)
        self.assertEqual((autre[2], autre[12], autre[13]), ("'=1+1", "En retard", "oui"))
        self.assertTrue(all(c.data_type != "f" for ligne in feuille.iter_rows() for c in ligne))

    def test_filtre_invalide_refuse(self):
        with self.assertRaises(frappe.ValidationError):
            appeler("export_intendance", self.intendant, statut="tous")


class TestResume(BaseLecture):
    def test_resume_par_parcours_et_dernieres_actions(self):
        self.jeu_de_trois()
        for u in (self.intendant, "Administrator"):
            with self.subTest(u=u):
                v = appeler("resume", u)
                self.assertEqual(set(v), {"encaisse_mois", "evolution_pct", "taux_recouvrement", "retards",
                                          "bloques", "par_parcours", "modes", "dernieres_actions"})
                (ligne,) = [p for p in v["par_parcours"] if p["parcours"] == self.cours]
                self.assertEqual(ligne, {"parcours": self.cours, "titre": "Parcours lecture paiement", "inscrits": 3,
                                         "encaisse": 155000, "reste": 145000})
                self.assertGreaterEqual(v["encaisse_mois"], 155000)
                self.assertGreaterEqual(v["bloques"], 1)
                self.assertTrue(all(v["modes"][m] >= 1 for m in ("une_fois", "deux_tranches", "mensuel")))
                self.assertLessEqual(len(v["dernieres_actions"]), 5)
                derniere = v["dernieres_actions"][0]
                self.assertEqual((derniere["acteur"], derniere["action"]), (self.intendant, "versement_enregistre"))
                # apprenant et parcours nommés, pas seulement l'identifiant du dossier
                self.assertEqual((derniere["apprenant"], derniere["parcours"], derniere["titre"]),
                                 (TROISIEME, self.cours, "Parcours lecture paiement"))
                self.assertEqual(derniere["nom"], frappe.db.get_value("User", TROISIEME, "full_name"))


class TestAdaptateurTableaux(BaseLecture):
    def test_aucun_dossier_rien_d_encaisse_et_journal_illisible_rendu_tel_quel(self):
        t = TableauxPaiementFrappe()
        self.assertEqual(t.encaisse(aujourd_hui(), aujourd_hui(), ()), 0)
        frappe.get_doc({"doctype": JOURNAL, "dossier": self.dossiers[ELEVE], "acteur": "x", "action": "test",
                        "horodatage": now_datetime(), "avant": "pas du json", "apres": ""}
                       ).insert(ignore_permissions=True)
        (ligne,) = t.journal(self.dossiers[ELEVE], 5)
        self.assertEqual((ligne["avant"], ligne["apres"]), ("pas du json", {}))
        self.assertEqual((ligne["apprenant"], ligne["titre"]), (ELEVE, "Parcours lecture paiement"))
        self.assertEqual(t.journal("dossier-sans-journal", 5), ())


class TestJourCourant(FrappeTestCase):
    def test_date_du_site(self):
        self.assertEqual(paiement.jour_courant(), aujourd_hui())


def tearDownModule():
    """Les parcours d'essai ne restent pas dans le catalogue du banc, même si un point
    d'entrée a validé la transaction pendant un test."""
    effacer_jetables()
