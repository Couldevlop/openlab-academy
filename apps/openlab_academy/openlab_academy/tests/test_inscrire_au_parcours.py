"""Le cas d'usage de l'inscription depuis le site public : ce que la page montre, et ce qu'elle fait.

Deux exigences gouvernent tout ce fichier.

La première : **le visiteur n'envoie qu'un nom de parcours**. Il ne choisit pas sa cohorte, ne dit pas si
le parcours est gratuit, ne fournit pas de tarif. Tout cela est relu côté serveur. Un formulaire bricolé
ne doit pouvoir rien obtenir de plus qu'un formulaire honnête.

La seconde : **l'offre montrée et l'inscription faite reposent sur le même calcul**. Une page qui annonce
« ouvert » et une inscription qui refuse, c'est un visiteur perdu ; l'inverse, c'est une place vendue deux
fois.
"""
import datetime
import unittest

from openlab_academy.application.inscrire_au_parcours import (InscriptionImpossible, InscrireAuParcours,
                                                              Offre)
from openlab_academy.domain.inscription_ouverte import (FERMEE_COMPLETE, FERMEE_RETIREE, OUVERTE,
                                                        SUSPENDUE, Candidate)

AUJOURD_HUI = datetime.date(2026, 11, 21)
COURS = "fondamentaux-de-la-data-science"
APPRENANT = "awa.kone@exemple.ci"


def candidate(**remplacements) -> Candidate:
    valeurs = {"identifiant": "LOT-001", "titre": "Promo 1", "debut": AUJOURD_HUI + datetime.timedelta(14),
               "fin": AUJOURD_HUI + datetime.timedelta(120), "places": 30, "inscrits": 4,
               "publiee": True, "libre": False}
    valeurs.update(remplacements)
    return Candidate(**valeurs)


class CohortesFeintes:
    def __init__(self, par_cours=None):
        self._par_cours = par_cours or {}

    def candidates(self, cours):
        return tuple(self._par_cours.get(cours, ()))


class InscripteurFeint:
    def __init__(self, deja=()):
        self.cohortes_faites = []
        self.parcours_faits = []
        self._deja = set(deja)

    def deja_inscrit(self, apprenant, cours):
        return (apprenant, cours) in self._deja

    def a_la_cohorte(self, apprenant, cohorte, cours):
        self.cohortes_faites.append((apprenant, cohorte, cours))

    def au_parcours(self, apprenant, cours):
        self.parcours_faits.append((apprenant, cours))


class GratuitsFeints:
    def __init__(self, gratuits=()):
        self._gratuits = set(gratuits)

    def gratuit(self, cours):
        return cours in self._gratuits


class AccesFeints:
    def __init__(self, limites=()):
        self._limites = set(limites)

    def limite_a_la_cohorte(self, cours):
        return cours in self._limites


class TarifsFeints:
    def __init__(self, par_cours=None):
        self._par_cours = par_cours or {}

    def montant(self, cours):
        return self._par_cours.get(cours)


class ReglagesFeints:
    def __init__(self, mois=2, suspendues=False):
        self.mois = mois
        self.suspendues = suspendues

    def inscription_tardive_mois(self):
        return self.mois

    def inscriptions_suspendues(self):
        return self.suspendues


def cas(cohortes=None, gratuits=(), tarifs=None, deja=(), mois=2, suspendues=False, limites=()):
    inscripteur = InscripteurFeint(deja)
    usage = InscrireAuParcours(
        cohortes=CohortesFeintes({COURS: [candidate()]} if cohortes is None else cohortes),
        inscripteur=inscripteur,
        gratuits=GratuitsFeints(gratuits),
        acces=AccesFeints(limites),
        tarifs=TarifsFeints({COURS: 250000} if tarifs is None else tarifs),
        reglages=ReglagesFeints(mois, suspendues),
        aujourd_hui=lambda: AUJOURD_HUI)
    return usage, inscripteur


class TestCeQueLaPageMontre(unittest.TestCase):
    def test_un_parcours_payant_a_cohorte_ouverte_se_presente_avec_sa_session_et_son_prix(self):
        usage, _ = cas()
        offre = usage.offre(COURS, APPRENANT)
        self.assertEqual(offre.etat, OUVERTE)
        self.assertEqual(offre.session, "Promo 1")
        self.assertEqual(offre.places_restantes, 26)
        self.assertEqual(offre.montant, 250000)
        self.assertFalse(offre.gratuit)

    def test_un_parcours_gratuit_s_ouvre_sans_cohorte_ni_prix(self):
        """Un MOOC n'a pas de promotion : on s'y inscrit seul, et tout de suite."""
        usage, _ = cas(cohortes={COURS: []}, gratuits=(COURS,))
        offre = usage.offre(COURS, APPRENANT)
        self.assertEqual(offre.etat, OUVERTE)
        self.assertTrue(offre.gratuit)
        self.assertIsNone(offre.montant)
        self.assertEqual(offre.session, "")

    def test_sans_cohorte_ouverte_un_parcours_payant_est_ferme(self):
        usage, _ = cas(cohortes={COURS: [candidate(places=5, inscrits=5)]})
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, FERMEE_COMPLETE)

    def test_un_parcours_sans_aucune_cohorte_n_est_pas_encore_ouvert(self):
        usage, _ = cas(cohortes={COURS: []})
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, FERMEE_RETIREE)

    def test_un_parcours_payant_sans_tarif_n_est_pas_propose(self):
        """Garde-fou contre l'oubli du prix : le serveur refuserait l'inscription plus loin
        (`TarifAbsent`). Autant ne pas l'annoncer ouverte."""
        usage, _ = cas(tarifs={})
        offre = usage.offre(COURS, APPRENANT)
        self.assertFalse(offre.etat.ouverte)

    def test_un_apprenant_deja_inscrit_le_voit_dire(self):
        usage, _ = cas(deja=[(APPRENANT, COURS)])
        offre = usage.offre(COURS, APPRENANT)
        self.assertTrue(offre.deja_inscrit)

    def test_un_visiteur_sans_compte_voit_l_offre_sans_etre_dit_inscrit(self):
        """La page est publique : elle doit montrer prix et dates à qui n'a pas de compte, c'est tout
        l'intérêt d'une façade."""
        usage, _ = cas()
        offre = usage.offre(COURS, apprenant="")
        self.assertEqual(offre.etat, OUVERTE)
        self.assertEqual(offre.montant, 250000)
        self.assertFalse(offre.deja_inscrit)

    def test_l_offre_ne_nomme_jamais_la_cohorte_au_client(self):
        """Le titre de la session s'affiche ; son identifiant, non. Ce que le client ne connaît pas, il
        ne peut pas le falsifier."""
        usage, _ = cas()
        offre = usage.offre(COURS, APPRENANT)
        self.assertNotIn("LOT-001", str(offre.__dict__.values()))


class TestCeQueLInscriptionFait(unittest.TestCase):
    def test_un_parcours_payant_inscrit_a_la_cohorte_et_renvoie_au_paiement(self):
        """L'inscription à la cohorte suffit : le dossier de paiement naît d'elle, par les hooks."""
        usage, inscripteur = cas()
        destination = usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.cohortes_faites, [(APPRENANT, "LOT-001", COURS)])
        self.assertEqual(inscripteur.parcours_faits, [])
        self.assertEqual(destination, "/espace/paiement/fondamentaux-de-la-data-science")

    def test_un_parcours_gratuit_inscrit_directement_et_renvoie_au_cours(self):
        usage, inscripteur = cas(cohortes={COURS: []}, gratuits=(COURS,))
        destination = usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.parcours_faits, [(APPRENANT, COURS)])
        self.assertEqual(inscripteur.cohortes_faites, [])
        self.assertIn(COURS, destination)

    def test_la_cohorte_est_choisie_par_le_serveur_et_non_recue(self):
        """La signature elle-même l'interdit : `executer` ne prend pas de cohorte. C'est la barrière la
        plus solide — on ne peut pas falsifier un paramètre qui n'existe pas."""
        import inspect
        parametres = set(inspect.signature(InscrireAuParcours.executer).parameters)
        self.assertEqual(parametres, {"self", "cours", "apprenant"})

    def test_une_inscription_sur_un_parcours_ferme_est_refusee(self):
        usage, inscripteur = cas(cohortes={COURS: [candidate(places=5, inscrits=5)]})
        with self.assertRaises(InscriptionImpossible):
            usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.cohortes_faites, [])

    def test_une_inscription_sans_cohorte_est_refusee(self):
        usage, _ = cas(cohortes={COURS: []})
        with self.assertRaises(InscriptionImpossible):
            usage.executer(COURS, APPRENANT)

    def test_une_inscription_sans_compte_est_refusee(self):
        """Le garde-fou de dernier recours : la page n'offre le bouton qu'aux connectés, mais l'API ne
        s'y fie pas."""
        usage, inscripteur = cas()
        with self.assertRaises(InscriptionImpossible):
            usage.executer(COURS, apprenant="")
        self.assertEqual(inscripteur.cohortes_faites, [])

    def test_une_seconde_inscription_ne_cree_rien_et_mene_au_meme_endroit(self):
        """Un double clic, un retour arrière, un onglet rouvert : rien de tout cela ne doit créer une
        deuxième inscription."""
        usage, inscripteur = cas(deja=[(APPRENANT, COURS)])
        destination = usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.cohortes_faites, [])
        self.assertEqual(inscripteur.parcours_faits, [])
        self.assertTrue(destination)

    def test_un_parcours_payant_sans_tarif_refuse_l_inscription(self):
        usage, inscripteur = cas(tarifs={})
        with self.assertRaises(InscriptionImpossible):
            usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.cohortes_faites, [])

    def test_le_refus_dit_pourquoi(self):
        """Un message vide renvoie le visiteur sans rien lui apprendre."""
        usage, _ = cas(cohortes={COURS: [candidate(places=5, inscrits=5)]})
        with self.assertRaises(InscriptionImpossible) as refus:
            usage.executer(COURS, APPRENANT)
        self.assertIn("complète", str(refus.exception).lower())


class TestLesDeuxCheminsSAccordent(unittest.TestCase):
    """Ce que la page annonce et ce que l'inscription fait reposent sur le même calcul."""

    def test_ce_qui_est_annonce_ouvert_s_inscrit(self):
        for description, cohortes, gratuits, tarifs in (
                ("payant ouvert", {COURS: [candidate()]}, (), {COURS: 250000}),
                ("gratuit", {COURS: []}, (COURS,), {}),
                ("commencé depuis peu", {COURS: [candidate(debut=AUJOURD_HUI - datetime.timedelta(20))]},
                 (), {COURS: 250000}),
                ("une place restante", {COURS: [candidate(places=30, inscrits=29)]}, (), {COURS: 250000})):
            with self.subTest(description):
                usage, _ = cas(cohortes=cohortes, gratuits=gratuits, tarifs=tarifs)
                if usage.offre(COURS, APPRENANT).etat.ouverte:
                    usage.executer(COURS, APPRENANT)  # ne doit pas lever

    def test_ce_qui_est_annonce_ferme_ne_s_inscrit_pas(self):
        for description, cohortes, tarifs in (
                ("complet", {COURS: [candidate(places=5, inscrits=5)]}, {COURS: 250000}),
                ("aucune cohorte", {COURS: []}, {COURS: 250000}),
                ("retirée", {COURS: [candidate(publiee=False)]}, {COURS: 250000}),
                ("trop tard", {COURS: [candidate(debut=AUJOURD_HUI - datetime.timedelta(90))]},
                 {COURS: 250000}),
                ("sans tarif", {COURS: [candidate()]}, {})):
            with self.subTest(description):
                usage, _ = cas(cohortes=cohortes, tarifs=tarifs)
                self.assertFalse(usage.offre(COURS, APPRENANT).etat.ouverte)
                with self.assertRaises(InscriptionImpossible):
                    usage.executer(COURS, APPRENANT)

    def test_l_offre_est_une_lecture_et_n_inscrit_jamais_personne(self):
        """Afficher une page ne doit rien écrire. Une page vue par un robot d'indexation ne doit pas
        inscrire qui que ce soit."""
        usage, inscripteur = cas()
        for _ in range(3):
            usage.offre(COURS, APPRENANT)
        self.assertEqual((inscripteur.cohortes_faites, inscripteur.parcours_faits), ([], []))


class TestLOffreEstSereinementSerialisable(unittest.TestCase):
    def test_l_offre_se_rend_en_dictionnaire_pour_la_page(self):
        usage, _ = cas()
        rendu = usage.offre(COURS, APPRENANT).en_dict()
        self.assertEqual(rendu["etat"], "OUVERTE")
        self.assertEqual(rendu["message"], OUVERTE.message)
        self.assertEqual(rendu["montant"], 250000)
        self.assertNotIn("identifiant", rendu)

    def test_le_dictionnaire_ne_porte_que_des_valeurs_simples(self):
        """Il part en JSON vers la page : un objet de domaine qui s'y glisserait casserait à
        l'encodage, et le casse en production plutôt qu'en test."""
        usage, _ = cas()
        for cle, valeur in usage.offre(COURS, APPRENANT).en_dict().items():
            with self.subTest(cle):
                self.assertIsInstance(valeur, (str, int, bool, type(None)))


class TestLaSuspensionDesInscriptions(unittest.TestCase):
    """Le site est une vitrine tant que la conception des parcours n'est pas terminée.

    Le refus vit ici, dans le calcul unique que partagent `offre` et `executer` : un bouton caché
    dans le gabarit n'est pas une règle, et l'API est la porte la plus exposée.
    """

    def test_l_offre_annonce_la_suspension_plutot_qu_une_ouverture(self):
        usage, _ = cas(suspendues=True)
        offre = usage.offre(COURS, APPRENANT)
        self.assertEqual(offre.etat, SUSPENDUE)
        self.assertFalse(offre.en_dict()["ouverte"])

    def test_la_suspension_refuse_l_inscription(self):
        usage, inscripteur = cas(suspendues=True)
        with self.assertRaises(InscriptionImpossible) as refus:
            usage.executer(COURS, APPRENANT)
        self.assertEqual(str(refus.exception), SUSPENDUE.message)
        self.assertEqual((inscripteur.cohortes_faites, inscripteur.parcours_faits), ([], []))

    def test_la_suspension_passe_avant_la_gratuite(self):
        """Un parcours gratuit s'ouvre sans cohorte ni tarif : sans cette priorité, il resterait
        la seule porte ouverte de la façade."""
        usage, inscripteur = cas(cohortes={COURS: []}, gratuits=(COURS,), suspendues=True)
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, SUSPENDUE)
        with self.assertRaises(InscriptionImpossible):
            usage.executer(COURS, APPRENANT)
        self.assertEqual(inscripteur.parcours_faits, [])

    def test_la_suspension_passe_avant_l_absence_de_tarif(self):
        """Elle vaut pour tout le catalogue : un parcours payant sans prix ne doit pas répondre
        « pas encore ouvert » quand la vraie raison est ailleurs."""
        usage, _ = cas(tarifs={})
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, FERMEE_RETIREE)
        usage, _ = cas(tarifs={}, suspendues=True)
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, SUSPENDUE)

    def test_un_deja_inscrit_garde_son_acces(self):
        """La suspension ferme la porte d'entrée ; elle ne met personne dehors."""
        usage, _ = cas(deja=((APPRENANT, COURS),), suspendues=True)
        self.assertIn(COURS, usage.executer(COURS, APPRENANT))

    def test_sans_suspension_rien_ne_change(self):
        usage, _ = cas()
        self.assertEqual(usage.offre(COURS, APPRENANT).etat, OUVERTE)


class TestUneOffreFermeeNePromettRien(unittest.TestCase):
    """Un état fermé ne doit livrer ni session, ni dates, ni places restantes.

    L'API `offre` est ouverte aux visiteurs sans compte : c'est elle qui doit taire ces champs, pas
    le gabarit. Et les taire n'est pas qu'une précaution — un parcours dont le contenu n'est pas
    écrit n'a pas de session à annoncer, et des « places restantes » sur une cohorte qui n'accueille
    personne sont une promesse fausse.
    """

    def test_une_offre_suspendue_ne_dit_ni_session_ni_places(self):
        usage, _ = cas(suspendues=True)
        rendu = usage.offre(COURS, APPRENANT).en_dict()
        self.assertEqual(rendu["session"], "")
        self.assertEqual((rendu["debut"], rendu["fin"]), ("", ""))
        self.assertEqual(rendu["places_restantes"], 0)

    def test_une_cohorte_complete_ne_dit_pas_ses_places(self):
        """« Complet » suffit : le reste est le remplissage d'une session qui n'accueille plus."""
        usage, _ = cas(cohortes={COURS: [candidate(places=5, inscrits=5)]})
        rendu = usage.offre(COURS, APPRENANT).en_dict()
        self.assertEqual(rendu["etat"], "FERMEE_COMPLETE")
        self.assertEqual(rendu["session"], "")
        self.assertEqual(rendu["places_restantes"], 0)

    def test_une_offre_ouverte_dit_tout(self):
        usage, _ = cas()
        rendu = usage.offre(COURS, APPRENANT).en_dict()
        self.assertEqual(rendu["session"], "Promo 1")
        self.assertEqual(rendu["places_restantes"], 26)
        self.assertTrue(rendu["debut"] and rendu["fin"])

    def test_le_prix_reste_annonce_meme_ferme(self):
        """Le prix n'est pas une promesse de session : qui hésite doit savoir si c'est dans ses
        moyens, même avant l'ouverture. Une vitrine sans prix ne vend rien."""
        usage, _ = cas(cohortes={COURS: [candidate(places=5, inscrits=5)]})
        self.assertEqual(usage.offre(COURS, APPRENANT).en_dict()["montant"], 250000)

    def test_la_suspension_laisse_voir_le_prix(self):
        usage, _ = cas(suspendues=True)
        offre = usage.offre(COURS, APPRENANT)
        self.assertEqual(offre.etat, SUSPENDUE)
        self.assertEqual(offre.montant, 250000)

    def test_la_suspension_laisse_voir_la_gratuite(self):
        """Sinon un parcours gratuit en vitrine n'affiche ni « Gratuit » ni prix : une carte muette."""
        usage, _ = cas(cohortes={COURS: []}, gratuits=(COURS,), suspendues=True)
        offre = usage.offre(COURS, APPRENANT)
        self.assertEqual(offre.etat, SUSPENDUE)
        self.assertTrue(offre.gratuit)
        self.assertIsNone(offre.montant)


if __name__ == "__main__":
    unittest.main()


class TestUnParcoursGratuitLimiteASaCohorte(unittest.TestCase):
    """Gratuit **et** limité à sa cohorte : la gratuité ne doit plus ouvrir à elle seule.

    Un parcours gratuit s'ouvrait sans regarder ses cohortes — « un MOOC n'a pas de promotion ». La
    règle est juste tant que le parcours est vraiment libre. Avec `acces_limite_a_la_cohorte`, le
    contenu ne s'ouvre qu'aux dates de la cohorte : sans cohorte ouverte, la page annonçait
    « Les inscriptions sont ouvertes. » alors que la route refusait, et que le bouton, lui, était
    caché. Le visiteur lisait une porte ouverte devant un mur.

    Le cas s'est révélé sur la filière « Agents IA » : ses quatre parties héritent de
    `gratuit: true` et `acces_limite_a_la_cohorte: true`, et seule la première a une cohorte.

    Le chemin d'inscription, lui, ne change pas : un parcours gratuit s'inscrit en direct, sans
    passer par la cohorte. Seul l'état annoncé est corrigé.
    """

    def test_sans_cohorte_la_page_n_annonce_pas_ouvert(self):
        usage, _ = cas(cohortes={COURS: []}, gratuits=(COURS,), limites=(COURS,))
        offre = usage.offre(COURS, "")
        self.assertEqual(offre.etat, FERMEE_RETIREE)
        self.assertFalse(offre.en_dict()["ouverte"])
        self.assertTrue(offre.gratuit, "la gratuité reste affichée : elle n'est pas en cause")

    def test_sans_cohorte_l_inscription_est_refusee_avec_la_meme_phrase(self):
        usage, inscripteur = cas(cohortes={COURS: []}, gratuits=(COURS,), limites=(COURS,))
        with self.assertRaises(InscriptionImpossible) as leve:
            usage.executer(COURS, "awa@exemple.ci")
        self.assertEqual(str(leve.exception), FERMEE_RETIREE.message)
        self.assertEqual(inscripteur.parcours_faits, [])

    def test_avec_une_cohorte_ouverte_il_s_ouvre_et_s_inscrit_en_direct(self):
        usage, inscripteur = cas(gratuits=(COURS,), limites=(COURS,))
        self.assertEqual(usage.offre(COURS, "").etat, OUVERTE)
        usage.executer(COURS, "awa@exemple.ci")
        self.assertEqual(inscripteur.parcours_faits, [("awa@exemple.ci", COURS)],
                         "gratuit : inscription directe, jamais par la cohorte")
        self.assertEqual(inscripteur.cohortes_faites, [])

    def test_un_parcours_gratuit_non_limite_s_ouvre_toujours_sans_cohorte(self):
        """La règle d'origine tient : un vrai MOOC n'a pas besoin de promotion."""
        usage, _ = cas(cohortes={COURS: []}, gratuits=(COURS,))
        self.assertEqual(usage.offre(COURS, "").etat, OUVERTE)

    def test_la_suspension_prime_toujours(self):
        usage, _ = cas(gratuits=(COURS,), limites=(COURS,), suspendues=True)
        self.assertEqual(usage.offre(COURS, "").etat, SUSPENDUE)
