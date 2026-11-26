"""La fabrique de compte apprenant, et elle seule.

Ce code vivait dans `entrypoints/gratuites.py`, au service des tests utilisateurs. L'inscription
publique en a besoin aussi, et deux fabriques auraient divergé sur ce qui compte : la longueur
minimale du mot de passe, le rôle accordé, et le refus de réinitialiser un compte existant. Elle
descend donc d'un étage, là où les deux appelants la trouvent.

**Un compte existant est rendu tel quel, jamais réinitialisé.** C'était déjà la règle pour
l'administration ; depuis une route publique elle devient une protection : sans elle, connaître
l'adresse d'un apprenant suffirait à lui chasser son compte en demandant une inscription à son nom.

**Le mot de passe passe par le document, et non par une écriture directe** : seul ce chemin
déclenche la politique de robustesse du site. Et le plancher de longueur est tenu ici, parce que
celui du site est désactivé par défaut (`minimum_password_score` à zéro) et que « 123 » y
passerait.
"""
import frappe
from frappe import _
from frappe.utils import sha256_hash

ROLE_APPRENANT = "LMS Student"
LONGUEUR_MINIMALE = 12
VALIDITE_HEURES = 72


def mot_de_passe_tire() -> str:
    """Un mot de passe qui franchit une politique de robustesse exigeante.

    `frappe.generate_hash` ne rend que des caractères hexadécimaux : long mais pauvre, il peut être
    recalé par un contrôle qui réclame plusieurs familles de caractères, et la création échouerait
    alors sans que personne n'ait rien demandé de faible. On compose donc explicitement.
    """
    return frappe.generate_hash(length=14) + "-Ol9#"


def _normalisee(adresse: str) -> str:
    return (adresse or "").strip().casefold() if isinstance(adresse, str) else ""


def compte_existe(adresse: str) -> bool:
    """Ce compte existe-t-il ? La comparaison ignore la casse et les espaces de bord."""
    propre = _normalisee(adresse)
    return bool(propre) and bool(frappe.db.exists("User", propre))


def creer(adresse: str, nom: str, prenom: str = "", mot_de_passe: str = "") -> tuple[str, bool]:
    """Crée un compte apprenant utilisable tout de suite, ou rend celui qui existe déjà.

    Rend `(identifiant du compte, créé ou non)`. Le mot de passe n'est jamais rendu : qui doit le
    connaître le reçoit par un lien de première connexion, pas par une valeur de retour qui finirait
    dans une réponse d'API ou dans un journal.
    """
    propre = _normalisee(adresse)
    nom_de_famille = (nom or "").strip() if isinstance(nom, str) else ""
    if not propre or not nom_de_famille:
        frappe.throw(_("Un compte demande une adresse électronique et un nom."),
                     frappe.ValidationError)
    if frappe.db.exists("User", propre):
        return propre, False

    secret = mot_de_passe.strip() if isinstance(mot_de_passe, str) and mot_de_passe.strip() \
        else mot_de_passe_tire()
    if len(secret) < LONGUEUR_MINIMALE:
        frappe.throw(_("Un mot de passe de moins de {0} caractères est refusé.").format(
            LONGUEUR_MINIMALE), frappe.ValidationError)
    premier = (prenom or "").strip()
    compte = frappe.get_doc({
        "doctype": "User", "email": propre, "first_name": premier or nom_de_famille,
        "last_name": nom_de_famille if premier else "",
        "enabled": 1, "user_type": "Website User", "send_welcome_email": 0,
        "new_password": secret, "roles": [{"role": ROLE_APPRENANT}]})
    compte.flags.no_welcome_mail = True
    # `ignore_permissions` est délibéré : l'appelant a déjà établi son droit d'ouvrir ce compte, et
    # le rôle accordé est écrit en dur — ce chemin ne peut donc pas servir à s'élever. Qui a créé le
    # compte reste lisible : Frappe inscrit l'auteur dans `owner`.
    compte.insert(ignore_permissions=True)
    return propre, True


def preparer() -> None:
    """Pose la durée de validité d'un lien de première connexion, et la pose pour de bon.

    Frappe laisse ce réglage à zéro par défaut, et zéro ne veut pas dire « une heure » : il veut
    dire *jamais d'expiration*. Un lien qui ouvre un compte, envoyé par courriel, ne doit pas rester
    valide indéfiniment — une boîte consultée deux ans plus tard le rendrait encore. Le réglage est
    donc écrit à l'installation et à chaque migration, et `lien_de_premiere_connexion` refuse de
    fabriquer un lien si le site ne le porte pas.
    """
    frappe.db.set_single_value("System Settings", "reset_password_link_expiry_duration",
                               VALIDITE_HEURES * 3600)


def lien_de_premiere_connexion(adresse: str, heures: int = VALIDITE_HEURES) -> str:
    """L'adresse où la personne choisit son mot de passe. À usage unique, et bornée dans le temps.

    C'est la clé de réinitialisation de Frappe : elle s'invalide dès qu'elle a servi, ce qui est
    exactement ce qu'on veut d'un lien envoyé par courriel.

    **La clé est enregistrée hachée**, parce que c'est ainsi que Frappe la relit
    (`_get_user_for_update_password` cherche `sha256_hash(key)`) : une clé écrite en clair ne
    retrouverait aucun compte, et le lien serait mort-né. L'écrire hachée veut dire de surcroît
    qu'une base lue par un tiers ne lui livre pas de lien utilisable.

    **L'adresse vient de la configuration du site, pas de la requête.** `allow_header_override`
    à faux : sans lui, Frappe accepterait l'en-tête `Host` de la requête, et un appel forgé depuis
    la route publique mettrait le domaine de son auteur dans le lien envoyé par courriel. C'est la
    précaution que prend Frappe lui-même dans `_reset_password`.

    **La fenêtre est refusée si le site ne la tient pas.** La borne de validité n'est pas gardée
    ici : Frappe la lit dans `System Settings.reset_password_link_expiry_duration` au moment où la
    clé sert. Accepter `heures` sans vérifier ce réglage serait promettre une expiration que
    personne n'applique — on vérifie donc, et on refuse plutôt que de livrer un lien éternel.
    """
    propre = _normalisee(adresse)
    if not compte_existe(propre):
        frappe.throw(_("Ce compte n'existe pas."), frappe.DoesNotExistError)
    borne = frappe.utils.cint(
        frappe.db.get_single_value("System Settings", "reset_password_link_expiry_duration"))
    if not borne or borne > heures * 3600:
        # Une seule chaîne, et non deux littéraux accolés : Python les concatène avant l'appel, si bien
        # que la clé réelle est la phrase entière alors que l'extracteur n'en voit que le premier morceau.
        frappe.throw(_("La durée de validité des liens de connexion n'est pas en place sur ce site : aucun lien n'est émis."),
                     frappe.ValidationError)
    compte = frappe.get_doc("User", propre)
    cle = frappe.generate_hash()
    compte.db_set("reset_password_key", sha256_hash(cle), update_modified=False)
    compte.db_set("last_reset_password_key_generated_on", frappe.utils.now_datetime(),
                  update_modified=False)
    return frappe.utils.get_url(f"/update-password?key={cle}", allow_header_override=False)
