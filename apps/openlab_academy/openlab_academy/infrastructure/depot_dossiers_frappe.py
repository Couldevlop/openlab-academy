"""Adaptateurs Frappe du paiement : dossiers et paiements, tarifs, parcours gratuits, réglages."""
import datetime

import frappe
from frappe.utils import getdate, now_datetime

from openlab_academy.application.ports_paiement import (
    Client, DossierEnregistre, NouveauDossier, PaiementEnregistre, ReferenceDejaEnregistree, ReglagesPaiement)
from openlab_academy.domain.dossier_paiement import Dossier
from openlab_academy.domain.echeancier import Echeance, Mode, Tarif

DOSSIER = "Dossier Paiement OpenLab"
PAIEMENT = "Paiement OpenLab"
POINT = "enregistrer_versement"
REVERIFICATION_MAX = 500  # paiements revérifiés au plus par passage de la tâche quotidienne


def vers_dossier(echeances, paye: int, delai_jusqu_au, dispense, frais_inscription: int) -> Dossier:
    """Dossier du domaine à partir des lignes d'échéance et des champs enregistrés (une seule traduction)."""
    return Dossier(tuple(Echeance(getdate(e.date_limite), e.montant, e.libelle or "") for e in echeances), paye,
                   getdate(delai_jusqu_au) if delai_jusqu_au else None, bool(dispense),
                   frais_inscription=frais_inscription)


def _couverts(texte: str | None) -> tuple[str, ...]:
    return tuple(c.strip() for c in (texte or "").splitlines() if c.strip())


def _lignes(echeances) -> list[dict]:
    return [{"date_limite": e.date_limite, "montant": e.montant, "libelle": e.libelle} for e in echeances]


class DepotDossiersFrappe:
    def charger(self, apprenant: str, cours: str) -> DossierEnregistre | None:
        """Le dossier du parcours, ou celui de l'offre groupée qui le couvre : VIII se bloque avec le dossier porté
        par VII. Les parcours couverts sont figés sur le dossier, jamais relus dans l'offre."""
        nom = frappe.db.get_value(DOSSIER, {"apprenant": apprenant, "cours": cours})
        if not nom:
            nom = next((n for n, couverts in self._groupes(apprenant) if cours in couverts), None)
        return self.par_nom(nom)

    def cours_de(self, apprenant: str) -> tuple[str, ...]:
        propres = frappe.get_all(DOSSIER, {"apprenant": apprenant}, pluck="cours")
        couverts = [c for _, cs in self._groupes(apprenant) for c in cs]
        return tuple(dict.fromkeys([*propres, *couverts]))

    @staticmethod
    def _groupes(apprenant: str) -> list[tuple[str, tuple[str, ...]]]:
        if not frappe.db.has_column(DOSSIER, "parcours_couverts"):  # code déployé, site pas encore migré
            return []
        lignes = frappe.get_all(DOSSIER, filters={"apprenant": apprenant, "parcours_couverts": ["is", "set"]},
                                fields=["name", "parcours_couverts"], order_by="creation")
        return [(ligne.name, _couverts(ligne.parcours_couverts)) for ligne in lignes]

    def par_nom(self, nom: str | None) -> DossierEnregistre | None:
        if not nom or not frappe.db.exists(DOSSIER, nom):
            return None
        d = frappe.get_doc(DOSSIER, nom)
        lot = frappe.db.get_value("LMS Batch", d.cohorte, ["start_date", "end_date"], as_dict=True)
        inscription = getdate(d.date_inscription or d.creation)  # repli si la cohorte a été supprimée
        tarif = Tarif(d.frais_inscription, d.prix_une_fois, d.prix_deux_tranches, d.prix_mensuel)
        dossier = vers_dossier(d.echeances, self.paye(nom), d.delai_jusqu_au, d.dispense, d.frais_inscription)
        return DossierEnregistre(nom, d.reference or "", d.apprenant, d.cours, Mode(d.mode or Mode.UNE_FOIS), d.telephone or "", tarif,
                                 getdate(lot.start_date) if lot else inscription,
                                 getdate(lot.end_date) if lot else inscription, dossier, inscription,
                                 d.get("offre_groupee") or "", _couverts(d.get("parcours_couverts")))

    def creer(self, d: NouveauDossier) -> str:
        return frappe.get_doc({
            "doctype": DOSSIER, "apprenant": d.apprenant, "cours": d.cours, "cohorte": d.cohorte,
            "mode": d.mode.value, "date_inscription": d.inscription, "frais_inscription": d.tarif.frais_inscription,
            "prix_une_fois": d.tarif.une_fois, "prix_deux_tranches": d.tarif.deux_tranches,
            "prix_mensuel": d.tarif.mensuel, "echeances": _lignes(d.echeances),
            "offre_groupee": d.offre or None, "parcours_couverts": "\n".join(d.couverts),
        }).insert(ignore_permissions=True).name

    def remplacer_echeances(self, nom: str, mode: Mode, echeances: tuple[Echeance, ...]) -> None:
        d = frappe.get_doc(DOSSIER, nom)
        d.mode = mode.value
        d.set("echeances", _lignes(echeances))
        d.save(ignore_permissions=True)

    def fixer_telephone(self, nom: str, telephone: str) -> None:
        frappe.db.set_value(DOSSIER, nom, "telephone", telephone)

    def paye(self, nom: str) -> int:
        return sum(frappe.get_all(PAIEMENT, {"dossier": nom, "statut": "confirme"}, pluck="montant"))

    def fixer_delai(self, nom: str, d) -> None:
        frappe.db.set_value(DOSSIER, nom, "delai_jusqu_au", d)

    def a_dispenser(self, cours: str) -> tuple[str, ...]:
        """Dossiers à dispenser quand le parcours devient gratuit ; jamais ceux d'une offre groupée, qui vendent
        aussi les autres parcours de l'offre."""
        return tuple(frappe.get_all(DOSSIER, {"cours": cours, "dispense": 0, "offre_groupee": ["is", "not set"]},
                                    pluck="name", order_by="creation"))

    def dispenser(self, nom: str) -> None:
        frappe.db.set_value(DOSSIER, nom, "dispense", 1)

    def retablir(self, nom: str) -> None:
        """Dispense retirée : le dossier redevient dû tel qu'il est, échéances d'origine comprises."""
        frappe.db.set_value(DOSSIER, nom, "dispense", 0)

    def client(self, apprenant: str) -> Client:
        u = frappe.db.get_value("User", apprenant, ["first_name", "last_name", "email"], as_dict=True) or {}
        return Client(nom=u.get("last_name") or "", prenom=u.get("first_name") or "", email=u.get("email") or "")

    def creer_paiement(self, dossier: str, montant: int, moyen: str, reference: str, statut: str) -> str:
        return frappe.get_doc({"doctype": PAIEMENT, "dossier": dossier, "montant": montant, "moyen": moyen,
                               "reference": reference, "statut": statut}).insert(ignore_permissions=True).name

    def enregistrer_versement(self, dossier: str, montant: int, moyen: str, reference: str, date_paiement,
                              auteur: str) -> None:
        if frappe.db.exists(PAIEMENT, {"cle": f"{moyen}|{reference}"}):
            raise ReferenceDejaEnregistree(reference)
        messages = len(frappe.local.message_log)
        frappe.db.savepoint(POINT)
        try:
            frappe.get_doc({"doctype": PAIEMENT, "dossier": dossier, "montant": montant, "moyen": moyen,
                            "reference": reference, "statut": "confirme", "auteur": auteur,
                            "date_paiement": datetime.datetime.combine(date_paiement, datetime.time())}
                           ).insert(ignore_permissions=True)
        except frappe.UniqueValidationError:  # même référence saisie en même temps par un autre agent
            frappe.db.rollback(save_point=POINT)
            del frappe.local.message_log[messages:]
            raise ReferenceDejaEnregistree(reference) from None

    def _verrouiller(self, moyen: str, reference: str):
        """Ligne du paiement verrouillée jusqu'à la fin de la transaction : deux notifications simultanées
        de la même transaction se suivent au lieu de se croiser."""
        return frappe.db.get_value(PAIEMENT, {"cle": f"{moyen}|{reference}"}, ["name", "statut"], as_dict=True,
                                   for_update=True)

    def paiement(self, moyen: str, reference: str) -> PaiementEnregistre | None:
        p = frappe.db.get_value(PAIEMENT, {"cle": f"{moyen}|{reference}"}, ["name", "dossier", "montant", "statut"],
                                as_dict=True)
        return PaiementEnregistre(p.name, p.dossier, p.montant, p.statut) if p else None

    def confirmer_paiement(self, moyen: str, reference: str, montant: int) -> bool:
        p = self._verrouiller(moyen, reference)
        if not p or p.statut == "confirme":
            return False
        frappe.db.set_value(PAIEMENT, p.name, {"statut": "confirme", "montant": montant,
                                               "date_paiement": now_datetime()})
        return True

    def paiement_en_attente_recent(self, dossier: str, moyen: str, montant: int, depuis) -> str | None:
        return frappe.db.get_value(PAIEMENT, {"dossier": dossier, "moyen": moyen, "montant": montant,
                                              "statut": "en_attente", "creation": (">=", depuis)},
                                   "reference", order_by="creation desc")

    def paiements_en_attente(self, dossier: str, moyen: str, limite: int) -> tuple[str, ...]:
        return tuple(frappe.get_all(PAIEMENT, {"dossier": dossier, "moyen": moyen, "statut": "en_attente"},
                                    pluck="reference", order_by="creation desc", limit=limite))

    def paiements_en_attente_depuis(self, moyen: str, depuis) -> tuple[str, ...]:
        return tuple(frappe.get_all(PAIEMENT, {"moyen": moyen, "statut": "en_attente", "creation": (">=", depuis)},
                                    pluck="reference", order_by="creation desc", limit=REVERIFICATION_MAX))

    def marquer_echoue(self, moyen: str, reference: str) -> None:
        p = self._verrouiller(moyen, reference)
        if p and p.statut == "en_attente":
            frappe.db.set_value(PAIEMENT, p.name, "statut", "echoue")


class PagesPaiementFrappe:
    """Pages de paiement CinetPay retenues dans le cache du site, par référence de transaction (jamais une URL
    venue du client)."""

    @staticmethod
    def _cle(reference: str) -> str:
        return f"openlab_academy:page_paiement:{reference}"

    def lire(self, reference: str) -> str | None:
        url = frappe.cache.get_value(self._cle(reference))
        return url if isinstance(url, str) else None

    def retenir(self, reference: str, url: str, secondes: int) -> None:
        frappe.cache.set_value(self._cle(reference), url, expires_in_sec=secondes)

    def oublier(self, reference: str) -> None:
        frappe.cache.delete_value(self._cle(reference))


class TarifsFrappe:
    def charger(self, cours: str) -> Tarif | None:
        t = frappe.db.get_value("Tarif Parcours OpenLab", cours,
                                ["frais_inscription", "prix_une_fois", "prix_deux_tranches", "prix_mensuel"])
        return Tarif(*t) if t else None


CHAMP_GRATUIT = "parcours_gratuit"  # champ personnalisé de LMS Course (entrypoints/install)


class ParcoursGratuitsFrappe:
    def gratuit(self, cours: str) -> bool:
        return bool(frappe.db.get_value("LMS Course", cours, CHAMP_GRATUIT))


class InscriptionsFrappe:
    def inscrit(self, apprenant: str, cours: str) -> bool:
        """Inscription à une cohorte du parcours, ou au parcours lui-même (autonomie)."""
        if frappe.db.exists("LMS Enrollment", {"member": apprenant, "course": cours}):
            return True
        lots = frappe.get_all("Batch Course", {"course": cours}, pluck="parent")
        return bool(lots) and bool(frappe.db.exists("LMS Batch Enrollment", {"member": apprenant, "batch": ["in", lots]}))


    def via_cohorte(self, membre: str, cours: str, cohorte: str | None, en_cours: bool) -> bool:
        """Inscription au parcours créée par une cohorte : celle-ci porte le parcours, et le membre y est inscrit (ou
        l'est en ce moment même : drapeau posé par le LMS, côté serveur, pendant l'enregistrement de l'inscription
        à la cohorte)."""
        if not cohorte or not frappe.db.exists("Batch Course", {"parent": cohorte, "course": cours}):
            return False
        return en_cours or bool(frappe.db.exists("LMS Batch Enrollment", {"batch": cohorte, "member": membre}))

    def cohorte(self, cohorte: str) -> tuple[tuple[str, ...], datetime.date, datetime.date]:
        """(parcours dans l'ordre de la cohorte, début, fin)."""
        cours = tuple(frappe.get_all("Batch Course", {"parent": cohorte}, pluck="course", order_by="idx"))
        lot = frappe.db.get_value("LMS Batch", cohorte, ["start_date", "end_date"], as_dict=True)
        return cours, getdate(lot.start_date), getdate(lot.end_date)


class ReglagesPaiementFrappe:
    def charger(self) -> ReglagesPaiement:
        def valeur(champ, defaut):
            return int(frappe.db.get_single_value("Reglages Paiement OpenLab", champ) or defaut)
        delais = frappe.db.get_single_value("Reglages Paiement OpenLab", "delais_rappel") or "7,3,1"
        return ReglagesPaiement(valeur("jour_echeance", 10), valeur("inscription_tardive_mois", 2),
                                tuple(int(m) for m in delais.split(",")))  # validés à l'enregistrement
