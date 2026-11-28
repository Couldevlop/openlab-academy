"""Points d'API du site public : l'offre d'un parcours, et l'inscription.

`offre` est une lecture, ouverte aux visiteurs sans compte : c'est tout l'intérêt d'une façade — montrer
le prix et les dates à qui hésite encore. Elle n'écrit rien, et ne dit « déjà inscrit » qu'à propos de
l'utilisateur de la session.

`inscrire` écrit, et exige donc une session, un POST et le jeton CSRF que Frappe réclame de lui-même.
**L'apprenant inscrit est toujours celui de la session**, jamais un paramètre : sans cela, n'importe qui
inscrirait n'importe qui. Et la cohorte n'est pas davantage reçue — le cas d'usage la choisit, et sa
signature ne laisse aucune place pour en passer une.

Le nom du parcours vient du client : c'est la seule valeur qu'il fournit. Il n'est jamais interpolé dans
une requête brute (lecture par nom exact), et un parcours retiré du catalogue est traité comme
inexistant.

**Le site est une vitrine, et « en préparation » n'est plus un secret** : un parcours masqué par la
phase de lancement répond ici comme ailleurs — voir `parcours_du_catalogue`. Ce qui reste refusé n'est
pas l'existence du parcours, mais ce qui engagerait : son contenu de séance, et l'inscription elle-même
tant que `Reglages OpenLab Academy` ne l'a pas réouverte.

**Deux routes de plus, et elles sont ouvertes aux visiteurs.**

`demander_inscription` n'ecrit **qu'une demande inerte** : aucun compte n'en nait, aucun droit n'en
decoule. C'est la protection principale du chemin — qui ne possede pas la boite ne franchit rien.
Elle **repond toujours la meme chose**, qu'une adresse ait deja un compte ou non : une reponse qui
differerait ferait de cette route un moyen de savoir qui est inscrit a l'academie.

`confirmer_demande` cree le compte. Le jeton y est pris en une seule ecriture conditionnelle, avant
toute creation, et ses refus ne disent jamais pourquoi : invalide, expire ou deja servi recoivent le
meme message, pour que la route ne renseigne personne.

**Le jeton CSRF ne protege ni l'une ni l'autre.** Frappe ne le valide pas pour une session `Guest`,
faute de session a proteger. Ce qui les protege est la limite de debit, la validation des entrees,
et le fait que la premiere n'ecrive qu'une demande.
"""
import frappe
from frappe import _
from frappe.rate_limiter import rate_limit

from openlab_academy.application.accueillir_un_apprenant import (AccueilImpossible,
                                                                 AccueillirUnApprenant)
from openlab_academy.application.inscrire_au_parcours import InscriptionImpossible, InscrireAuParcours
from openlab_academy.domain.demande_inscription import (Demande, DemandeInvalide, Statut,
                                                        adresse_normalisee, nom_valide)
from openlab_academy.entrypoints import lms
from openlab_academy.infrastructure import comptes_frappe, courriels_inscription
from openlab_academy.infrastructure.demandes_frappe import DepotDemandesFrappe, empreinte
from openlab_academy.infrastructure.depot_dossiers_frappe import (ParcoursGratuitsFrappe,
                                                                  ReglagesPaiementFrappe)
from openlab_academy.infrastructure.inscriptions_frappe import (AccesParcoursFrappe, CohortesPubliquesFrappe, InscripteurFrappe,
                                                                ReglagesInscriptionFrappe,
                                                                TarifsPublicsFrappe)

HEURE = 60 * 60
LIMITE_LECTURE = 240      # la page en fait un appel ; large, mais pas une porte ouverte au balayage
LIMITE_INSCRIPTION = 20   # s'inscrire vingt fois en une heure n'a pas de sens honnête
LIMITE_DEMANDE = 5        # cinq demandes par heure et par adresse IP : au-dela, c'est du balayage
LONGUEUR_TELEPHONE = 40
PAGE_CONFIRMATION = "/confirmer-inscription?j={0}"


def _usage() -> InscrireAuParcours:
    return InscrireAuParcours(
        cohortes=CohortesPubliquesFrappe(),
        inscripteur=InscripteurFrappe(),
        gratuits=ParcoursGratuitsFrappe(),
        acces=AccesParcoursFrappe(),
        tarifs=TarifsPublicsFrappe(),
        reglages=ReglagesInscriptionFrappe(ReglagesPaiementFrappe()),
        aujourd_hui=frappe.utils.getdate)


def parcours_du_catalogue(nom) -> str:
    """Le parcours demandé, s'il existe et s'il est au catalogue public.

    **Le masquage de la phase de lancement ne s'applique plus ici, et c'est une décision.** Cette
    fonction traitait un parcours masqué comme inexistant, pour qu'un visiteur n'apprenne pas qu'un
    parcours se prépare. Le site est devenu une vitrine : l'existence et le programme des parcours à
    venir sont l'argument de vente, et un catalogue de neuf entrées dont huit sont cachées se lit
    comme un catalogue d'une entrée. La précaution protégeait un secret que nous ne gardons plus.

    Ce qui reste fermé, et que les tests exigent : le corps des séances, que la fiche ne sert jamais
    (elle n'affiche que des titres) ; l'accès à `/lms/courses/<nom>`, toujours gouverné par les
    règles du LMS ; et le masquage lui-même, qui continue de s'appliquer **dans le LMS** pour
    l'apprenant connecté — seule la façade publique s'en affranchit.

    **`published` reste l'interrupteur.** Le relever aussi aurait ressuscité les parcours que
    `lancement.retirer_parcours_echus` dépublie chaque nuit, et rendu public tout brouillon commencé
    dans l'administration. C'est le seul moyen qui reste de retirer une page du site.

    C'est ici, et non dans les pages, que le filtre doit vivre : l'API est la porte la plus exposée, et
    une page qui filtrerait de son côté finirait par diverger de l'API qui ne le ferait pas.
    """
    if not isinstance(nom, str) or not nom:
        return ""
    return nom if frappe.db.get_value("LMS Course", nom, "published") else ""


def _apprenant() -> str:
    """L'utilisateur de la session, ou rien s'il s'agit d'un visiteur. Jamais un paramètre."""
    utilisateur = frappe.session.user
    return "" if utilisateur in ("Guest", None) else utilisateur


@frappe.whitelist(allow_guest=True, methods=["GET"])
@rate_limit(limit=LIMITE_LECTURE, seconds=HEURE)
def offre(parcours: str) -> dict:
    """Ce que la page du parcours montre. Une lecture : aucune écriture, pour personne."""
    cours = parcours_du_catalogue(parcours)
    if not cours:
        frappe.throw(_("Ce parcours n'existe pas."), frappe.DoesNotExistError)
    return _usage().offre(cours, _apprenant()).en_dict()


@frappe.whitelist(methods=["POST"])
@rate_limit(limit=LIMITE_INSCRIPTION, seconds=HEURE)
def inscrire(parcours: str) -> dict:
    """Inscrit l'utilisateur de la session au parcours, et dit où aller ensuite.

    Les refus du domaine (`InscriptionImpossible`) et ceux que les `doc_events` lèvent en chemin
    (`ValidationError` : inscription tardive, tarif absent, règle de cohorte) remontent tous en message
    lisible. Le visiteur doit comprendre pourquoi ; il n'a pas à lire une trace.
    """
    cours = parcours_du_catalogue(parcours)
    if not cours:
        frappe.throw(_("Ce parcours n'existe pas."), frappe.DoesNotExistError)
    try:
        return {"destination": _usage().executer(cours, _apprenant())}
    except InscriptionImpossible as refus:
        frappe.throw(str(refus), frappe.ValidationError)


class _CatalogueDuSite:
    """Le catalogue, vu par le cas d'usage d'accueil : existence et fenêtre d'inscription.

    Les deux questions passent par ce qui sert déjà la fiche publique — `parcours_du_catalogue` et
    l'offre calculée par `InscrireAuParcours`. Un second calcul aurait fini par dire « ouvert » là
    où la page dit « fermé ».
    """

    def existe(self, cours: str) -> bool:
        return bool(parcours_du_catalogue(cours))

    def inscriptions_ouvertes(self, cours: str) -> bool:
        """Ouvert veut dire : la fenêtre accepte, **et** l'inscription aboutirait.

        Le masquage de la phase de lancement est relu, du point de vue d'un visiteur. La vitrine
        montre les parcours masqués — c'est son rôle — mais `refuser_inscription` les refuse à
        l'inscription. Sans cette relecture, une demande partirait, un courriel aussi, et le clic
        échouerait tout au bout : la personne aurait fait trois pas pour rien.
        """
        if not bool(_usage().offre(cours, "").etat.ouverte):
            return False
        return lms.refus_pour("Guest", cours) is None


class _InscripteurDuSite:
    """L'inscription par le chemin ordinaire, celui de la fiche.

    Il passe par `InscrireAuParcours`, et non par une inscription directe au parcours : un parcours
    payant doit ouvrir sa cohorte et son dossier de paiement. Inscrire à cóté aurait donné un
    accès payant sans dossier.
    """

    def inscrire(self, apprenant: str, cours: str) -> str:
        return _usage().executer(cours, apprenant)


class _InscripteurConfirme:
    """Le même chemin, mais **en qualité de l'apprenant** : c'est lui qui s'inscrit.

    Vu au navigateur, et invisible autrement : une confirmation venue d'un courriel s'exécute en
    session `Guest`, et le LMS refuse alors l'inscription à une cohorte — « You must be a Moderator,
    Batch Evaluator, or this batch's instructor to enroll users. » Sa règle est que l'auteur du
    document soit le membre lui-même, ou quelqu'un qui encadre la cohorte ; `ignore_permissions` ne
    la lève pas, parce que ce n'est pas un contrôle de droits mais une validation.

    Prendre la session de l'apprenant dit la vérité du geste : la personne vient de prouver qu'elle
    possède cette boîte, et c'est elle qui s'inscrit. Le droit est **restreint**, jamais élargi : on
    passe de `Guest` à un apprenant ordinaire, et tout ce que le LMS refuse à un apprenant reste
    refusé. L'autorisation, elle, a été établie avant, par le jeton consommé en une écriture.
    """

    def inscrire(self, apprenant: str, cours: str) -> str:
        precedent = frappe.session.user
        frappe.set_user(apprenant)
        try:
            return _usage().executer(cours, apprenant)
        finally:
            frappe.set_user(precedent)


def _accueil() -> AccueillirUnApprenant:
    return AccueillirUnApprenant(
        demandes=DepotDemandesFrappe(), comptes=comptes_frappe,
        inscripteur=_InscripteurConfirme(),
        catalogue=_CatalogueDuSite(), empreinte=empreinte, aujourd_hui=frappe.utils.getdate,
        valider=frappe.db.commit)


def _parcours_exige(parcours) -> str:
    cours = parcours_du_catalogue(parcours)
    if not cours:
        frappe.throw(_("Ce parcours n'existe pas."), frappe.DoesNotExistError)
    return cours


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=LIMITE_DEMANDE, seconds=HEURE)
def demander_inscription(parcours: str = "", nom: str = "", courriel: str = "",
                         telephone: str = "") -> dict:
    """Enregistre une demande d'inscription, et dépose le courriel qui la fera confirmer.

    **Rend toujours `{"recu": True}`**, quelle que soit l'issue : qu'une adresse ait déjà un compte,
    qu'une demande existe déjà pour elle, la réponse ne bouge pas. C'est ce qui empêche de se
    servir de cette route pour savoir qui est inscrit.

    Le parcours vient de l'URL de la page et passe par `parcours_du_catalogue`, comme les routes
    voisines : un parcours retiré est traité comme inexistant. Les champs sont bornés — le nom par
    le domaine, le téléphone ici, parce qu'un numéro mal saisi ne doit pas faire perdre une
    inscription.

    **Tous les paramètres ont une valeur par défaut**, et ce n'est pas une facilité : sans elle, un
    appel auquel il manque un champ sort en `TypeError`, et Frappe répond à un visiteur anonyme par
    une trace Python nommant les fichiers de l'application. Avec elle, l'appel mal formé reçoit le
    refus ordinaire, comme un champ vide.
    """
    cours = _parcours_exige(parcours)
    if not _CatalogueDuSite().inscriptions_ouvertes(cours):
        frappe.throw(_("Les inscriptions à ce parcours ne sont pas ouvertes."),
                     frappe.ValidationError)
    try:
        adresse, nom_propre = adresse_normalisee(courriel), nom_valide(nom)
    except DemandeInvalide as refus:
        # Le message du domaine ne nomme aucun compte, et ne reprend pas l'adresse saisie.
        frappe.throw(str(refus), frappe.ValidationError)
    numero = (telephone or "").strip()[:LONGUEUR_TELEPHONE] if isinstance(telephone, str) else ""

    jeton = frappe.generate_hash(length=48)
    DepotDemandesFrappe().deposer(
        Demande(parcours=cours, nom=nom_propre, courriel=adresse, telephone=numero,
                statut=Statut.RECUE, recue_le=frappe.utils.getdate()), empreinte(jeton))
    lien = frappe.utils.get_url(PAGE_CONFIRMATION.format(jeton), allow_header_override=False)
    courriels_inscription.envoyer_confirmation(
        adresse, frappe.db.get_value("LMS Course", cours, "title") or cours, lien)
    return {"recu": True}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=LIMITE_DEMANDE, seconds=HEURE)
def confirmer_demande(jeton: str = "") -> dict:
    """Confirme la demande que ce jeton désigne : le compte naît ici, et nulle part ailleurs.

    Le refus ne dit jamais pourquoi. Un jeton inconnu, expiré ou déjà servi reçoivent le même
    message : les distinguer apprendrait à qui essaie quelles demandes existent et depuis quand.
    """
    try:
        accueil = _accueil().confirmer(jeton if isinstance(jeton, str) else "")
    except AccueilImpossible as refus:
        frappe.throw(str(refus), frappe.ValidationError)
    titre = frappe.db.get_value("LMS Course", accueil.parcours, "title") or accueil.parcours
    lien = (comptes_frappe.lien_de_premiere_connexion(accueil.apprenant)
            if accueil.compte_cree
            else frappe.utils.get_url("/login", allow_header_override=False))
    courriels_inscription.envoyer_bienvenue(accueil.apprenant, titre, lien,
                                            compte_existant=not accueil.compte_cree)
    return {"destination": accueil.destination}
