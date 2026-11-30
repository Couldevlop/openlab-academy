"""Page publique /filiere/<clé> : la carte d'une filière ouverte, et ses sous-parcours dans l'ordre.

La clé vient de l'URL. Elle n'est jamais interpolée dans une requête brute — lecture par filtre
exact — ni dans du HTML non échappé, l'autoéchappement de Jinja étant désactivé dans l'app. Une
filière absente ou non publiée est traitée comme inexistante plutôt que signalée : la différence
entre deux réponses ne doit pas apprendre à un visiteur qu'une filière se prépare.

Les sous-parcours passent par `catalogue_public.parcours_visibles`, le même filtre que le catalogue.
Un parcours caché ou fermé ne fuite donc pas par cette page, qui serait sans cela un contournement
du catalogue.
"""
import frappe
from frappe import _

from openlab_academy.application.visibilite import CATALOGUE
from openlab_academy.infrastructure import domaines_frappe
from openlab_academy.infrastructure import depot_filieres_frappe as depot
from openlab_academy.www import catalogue_public

no_cache = 1


def _sous_parcours(programme: str) -> list:
    """Les cours de la filière, dans l'ordre de la table, prêts pour une carte.

    L'ordre vient de `idx` : c'est la colonne que l'amont maintient quand la table est réécrite, et
    c'est elle qui porte la progression décidée dans le YAML.
    """
    lignes = frappe.get_all("LMS Program Course", {"parent": programme},
                            ["course", "idx"], order_by="idx asc", ignore_permissions=True)
    noms = [l.course for l in lignes]
    if not noms:
        return []

    visibles = catalogue_public.parcours_visibles()
    par_nom = {p["name"]: p for p in visibles}
    retenus = [par_nom[n] for n in noms if n in par_nom]
    if not retenus:
        return []

    cartes = catalogue_public.pour_les_cartes(catalogue_public.avec_offre(retenus))
    ordre = {nom: rang for rang, nom in enumerate(noms)}
    cartes.sort(key=lambda c: ordre.get(c["name"], len(ordre)))
    for rang, carte in enumerate(cartes, start=1):
        carte["rang"] = rang
        carte["rang_lisible"] = f"{rang} sur {len(cartes)}"
        carte["lien"] = catalogue_public.lien_de(carte["name"])
    return cartes


def get_context(context) -> None:
    context.no_cache = 1
    context.catalogue = CATALOGUE
    context.lien_parcours = "/parcours"

    cle = frappe.form_dict.get("filiere")
    programme = frappe.db.get_value(
        depot.DOCTYPE, {depot.CLE: cle, depot.PUBLIEE: 1},
        ["name", "title", depot.INTRODUCTION, depot.DOMAINE, depot.TEINTE, depot.IMAGE],
        as_dict=True) if cle else None
    if not programme:
        raise frappe.DoesNotExistError

    cartes = _sous_parcours(programme.name)
    if not cartes:
        # Une filière publiée dont aucun sous-parcours n'est visible n'a rien à montrer : la page
        # promettrait une progression vide. Elle se comporte alors comme une filière absente.
        raise frappe.DoesNotExistError

    famille = domaines_frappe.par_cle().get(programme.get(depot.DOMAINE) or "")

    context.cle = cle
    context.titre = programme.title or ""
    context.introduction = programme.get(depot.INTRODUCTION) or ""
    context.couverture = programme.get(depot.IMAGE) or ""
    context.teinte = famille.teinte if famille else ""
    context.famille = famille.libelle if famille else ""
    context.cartes = cartes
    context.nombre = len(cartes)
    context.seances = sum(c.get("seances", 0) for c in cartes)
    # L'offre tranche, pas le libellé de la carte : `etat_de` rend « libre » pour un parcours
    # gratuit et ouvert, et « ouvert » pour un payant. Compter le seul « ouvert » faisait disparaître
    # la ligne entière d'une filière de sous-parcours gratuits — celle d'Agents IA, justement.
    # Le catalogue compte déjà ainsi (`www/parcours.py`) : une seule règle pour les deux pages.
    context.ouverts = sum(1 for c in cartes
                          if (c.get("offre") or {}).get("ouverte") or c.get("etat") == "ouvert")
    context.title = programme.title or _("Parcours")
