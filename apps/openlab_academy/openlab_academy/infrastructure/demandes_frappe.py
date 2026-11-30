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

    def consommer(self, empreinte_jeton: str) -> tuple[str, Demande] | None:
        """Prend le jeton, et ne le donne qu'à un seul appelant. Rend la demande, ou rien.

        **C'est la seule lecture dont une confirmation a le droit de partir.** Lire d'abord puis
        écrire ensuite laisse une fenêtre entre les deux : deux clics simultanés — un double clic,
        un lien préchargé par le client de messagerie — y passent tous les deux et font naître deux
        comptes. L'écriture conditionnelle ferme la fenêtre : `WHERE empreinte_jeton = …` est
        évalué par la base sous verrou de ligne, et une seule des deux requêtes touche une ligne.
        Qui n'en touche aucune a perdu, et n'obtient rien.

        Le statut passe à `confirmee` ici même : c'est le prix de l'atomicité. La suite peut
        encore refuser la demande — `refuser` repasse alors dessus — mais le jeton, lui, a déjà
        servi, et c'est exactement ce qu'on veut d'un lien à usage unique.
        """
        if not empreinte_jeton:
            return None
        trouve = self._par_empreinte(empreinte_jeton)
        if trouve is None:
            return None
        nom, demande = trouve
        # `set_value` écrit par nom de document : il ne saurait pas porter la condition. La requête
        # est donc écrite ici, avec la condition dans le `WHERE`.
        frappe.db.sql(
            f"update `tab{DOCTYPE}` set statut=%s, motif='', empreinte_jeton='', modified=%s "
            "where name=%s and empreinte_jeton=%s and statut=%s",
            (Statut.CONFIRMEE.value, frappe.utils.now(), nom, empreinte_jeton,
             Statut.RECUE.value))
        if frappe.db.sql("select row_count()")[0][0] != 1:
            return None
        return nom, demande

    def par_empreinte(self, empreinte_jeton: str) -> tuple[str, Demande] | None:
        """La demande que ce jeton désigne, sans la consommer. Pour lire, et pour les tests.

        Une confirmation ne passe jamais par ici : elle emploie `consommer`, qui seul ferme la
        fenêtre entre la lecture et l'écriture.
        """
        return self._par_empreinte(empreinte_jeton) if empreinte_jeton else None

    def refuser(self, nom: str, motif: str) -> None:
        """Passe la demande à `refusee` et garde le motif. Le jeton est déjà consommé."""
        # Écriture directe, et non par le document : une demande tranchée n'a aucune règle de
        # validation à rejouer, et l'empreinte doit partir dans la même requête que le statut —
        # sans quoi un jeton resterait valide le temps d'un échec entre les deux.
        frappe.db.set_value(DOCTYPE, nom, {"statut": Statut.REFUSEE.value, "motif": motif,
                                           "empreinte_jeton": ""}, update_modified=True)

    def _par_empreinte(self, empreinte_jeton: str) -> tuple[str, Demande] | None:
        ligne = frappe.db.get_value(
            DOCTYPE, {"empreinte_jeton": empreinte_jeton},
            ["name", "parcours", "nom", "courriel", "telephone", "statut", "recue_le"],
            as_dict=True)
        if ligne is None:
            return None
        return ligne.name, Demande(parcours=ligne.parcours, nom=ligne.nom, courriel=ligne.courriel,
                                   telephone=ligne.telephone or "", statut=Statut(ligne.statut),
                                   recue_le=ligne.recue_le)
