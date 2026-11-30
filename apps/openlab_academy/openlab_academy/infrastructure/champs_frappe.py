"""Les champs personnalisés posés sur les doctypes du LMS.

Poser un champ est un geste d'infrastructure : il parle à Frappe, pas au métier. Il vivait dans
`entrypoints.install`, ce qui obligeait l'infrastructure à remonter vers la couche d'entrée pour
s'en servir — une dépendance à contresens, et un cycle d'imports qu'il fallait différer à l'appel.
"""
import frappe


def telle_qu_enregistree(valeur) -> str:
    """La valeur telle que Frappe l'écrira, pour la comparer à celle qui est en base.

    Frappe filtre le HTML des champs texte à l'enregistrement : une description qui annonce
    « /filiere/<clé> » revient « /filiere/&lt;clé&gt; ». Comparée telle quelle à la valeur déclarée
    ici, elle montre un écart que nul enregistrement ne comble : le champ était réécrit à chaque
    migration. Or `Custom Field.on_update` appelle `frappe.db.updatedb`, qui valide la transaction —
    le `commit=False` des migrations ne tenait donc plus, et les suites de test qui comptent sur
    l'annulation écrivaient pour de bon sur le site.
    """
    from frappe.utils import sanitize_html

    if isinstance(valeur, str) and ("<" in valeur or ">" in valeur):
        return sanitize_html(valeur)
    return str(valeur)


def champ_personnalise(doctype: str, nom: str, proprietes: dict) -> None:
    """Crée le champ personnalisé, ou remet ses propriétés à jour s'il existe déjà."""
    from frappe.custom.doctype.custom_field.custom_field import create_custom_field

    existant = frappe.db.get_value("Custom Field", {"dt": doctype, "fieldname": nom})
    if existant:
        champ = frappe.get_doc("Custom Field", existant)
        if any(str(champ.get(k)) != telle_qu_enregistree(v) for k, v in proprietes.items()):
            champ.update(proprietes)
            champ.save(ignore_permissions=True)
    else:
        create_custom_field(doctype, {"fieldname": nom, **proprietes})
