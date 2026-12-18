"""Page publique / : l'accueil de l'académie.

C'est la page que l'on trouve avant de savoir ce qu'on cherche. Elle montre donc des parcours réels, avec
leur état d'inscription réel : une vitrine qui annonce des formations fermées envoie le visiteur ailleurs,
et une qui annonce un chiffre inventé le perd pour de bon.

Tout ce qu'elle affiche est compté, jamais écrit à la main.
"""
import json
from pathlib import Path

import frappe

from openlab_academy.domain.vitrine import questions_publiees, resoudre_portes
from openlab_academy.infrastructure import vitrine_frappe
from openlab_academy.www import catalogue_public, regroupement

no_cache = 1
PARCOURS_EN_VEDETTE = 6

# Le scénario de la fenêtre du héros : un fichier du dépôt, éprouvé par `test_scenario_heros`.
# Lu une fois par processus, il ne change qu'avec une livraison.
SCENARIO = json.loads((Path(__file__).resolve().parents[1] / "public" / "site" / "scenario.json")
                      .read_text(encoding="utf-8"))


def get_context(context) -> None:
    context.no_cache = 1
    cours = catalogue_public.parcours_visibles()
    enrichis = catalogue_public.pour_les_cartes(catalogue_public.avec_offre(cours))

    # Le regroupement précède la mise en vedette, et non l'inverse : une filière de neuf
    # sous-parcours occuperait sinon toute la page d'accueil à elle seule.
    filieres, cles_par_nom, familles = catalogue_public.filieres_et_cles()
    enrichis = catalogue_public.avec_couverture_de_filiere(
        regroupement.regrouper_par_filiere(enrichis, filieres, cles_par_nom, familles))

    # Les parcours ouverts d'abord : c'est ce sur quoi on peut agir aujourd'hui.
    ouverts = [p for p in enrichis if p["offre"]["ouverte"]]
    fermes = [p for p in enrichis if not p["offre"]["ouverte"]]
    context.vedette = (ouverts + fermes)[:PARCOURS_EN_VEDETTE]
    context.ouverts = len(ouverts)
    context.chiffres = catalogue_public.chiffres(cours, enrichis)
    # Les portes se résolvent sur tout le catalogue regroupé, pas sur la vedette coupée à six :
    # une filière hors vedette reste une cible valable.
    context.portes = resoudre_portes(enrichis)
    context.questions = questions_publiees(vitrine_frappe.questions())
    context.avis = []  # lot 6 : les avis publiés du LMS ; rien d'inventé en attendant
    context.scenario = SCENARIO
    context.lien_parcours = "/parcours"
    context.metatags = {
        "title": frappe._("Openlab Academy — de l’idée à une application qui tient en production"),
        # Un seul littéral, même s'il dépasse : deux littéraux accolés sont concaténés par Python
        # avant l'appel, si bien que la clé réelle est la phrase entière, alors que l'extracteur de
        # traductions n'en voit que le premier morceau. Traduire ce morceau ne traduirait rien.
        "description": frappe._("L’académie d’Openlab : parcours en data science, intelligence artificielle, développement et cybersécurité. Sessions encadrées, projets évalués, certificat à la clé."),  # noqa: E501
    }
