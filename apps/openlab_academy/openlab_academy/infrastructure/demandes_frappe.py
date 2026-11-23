"""Le dépôt des demandes d'inscription, côté Frappe. La seule classe qui connaisse le doctype.

Deux choix tiennent ce fichier, et ils sont tous deux de sécurité.

**Le jeton n'est jamais écrit en clair.** Seule son empreinte l'est, et la lecture se fait par
empreinte : une base lue par un tiers — une sauvegarde égarée, un accès en lecture au bureau — ne
lui livre aucun lien de confirmation utilisable. La fonction d'empreinte vit ici plutôt que chez
l'appelant, pour que le dépôt et son appelant ne puissent pas en employer deux différentes.

**L'empreinte disparaît dès que la demande est tranchée**, confirmée comme refusée. C'est ce qui
rend le jeton à usage unique, sans colonne « déjà servi » à tenir : un lien rejoué ne retrouve plus
rien. La demande, elle, reste — avec son statut et son motif, pour que l'intendance puisse lire ce
qui s'est passé.
"""
import hashlib

import frappe

from openlab_academy.domain.demande_inscription import Demande, Statut, adresse_normalisee

DOCTYPE = "Demande Inscription OpenLab"


def empreinte(jeton: str) -> str:
    """L'empreinte d'un jeton. Le dépôt et ses appelants n'en connaissent pas d'autre."""
    return hashlib.sha256((jeton or "").encode("utf-8")).hexdigest()


class DepotDemandesFrappe:
    def deposer(self, demande: Demande, empreinte_jeton: str) -> str:
        """Enregistre la demande et rend le nom du document.

        L'adresse est normalisée au passage : c'est là que se joue le doublon, et une demande
        enregistrée sous sa forme brute échapperait plus tard à toute comparaison.
        """
        document = frappe.get_doc({
            "doctype": DOCTYPE,
            "parcours": demande.parcours,
            "nom": demande.nom,
            "courriel": adresse_normalisee(demande.courriel),
            "telephone": demande.telephone,
            "statut": demande.statut.value,
            "recue_le": demande.recue_le,
            "empreinte_jeton": empreinte_jeton,
        })
        document.insert(ignore_permissions=True)
        return document.name

    def par_empreinte(self, empreinte_jeton: str) -> tuple[str, Demande] | None:
        """La demande que ce jeton désigne, ou rien. Une empreinte vide ne désigne jamais rien."""
        if not empreinte_jeton:
            return None
        ligne = frappe.db.get_value(
            DOCTYPE, {"empreinte_jeton": empreinte_jeton},
            ["name", "parcours", "nom", "courriel", "telephone", "statut", "recue_le"],
            as_dict=True)
        if ligne is None:
            return None
        return ligne.name, Demande(parcours=ligne.parcours, nom=ligne.nom, courriel=ligne.courriel,
                                   telephone=ligne.telephone or "", statut=Statut(ligne.statut),
                                   recue_le=ligne.recue_le)

    def confirmer(self, nom: str) -> None:
        """Passe la demande à `confirmee` et consomme son jeton."""
        self._trancher(nom, Statut.CONFIRMEE, "")

    def refuser(self, nom: str, motif: str) -> None:
        """Passe la demande à `refusee`, garde le motif et consomme son jeton."""
        self._trancher(nom, Statut.REFUSEE, motif)

    def _trancher(self, nom: str, statut: Statut, motif: str) -> None:
        # Écriture directe, et non par le document : une demande tranchée n'a aucune règle de
        # validation à rejouer, et l'empreinte doit partir dans la même requête que le statut —
        # sans quoi un jeton resterait valide le temps d'un échec entre les deux.
        frappe.db.set_value(DOCTYPE, nom, {"statut": statut.value, "motif": motif,
                                           "empreinte_jeton": ""}, update_modified=True)
