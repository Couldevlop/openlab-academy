"""Les quatre états qu'un parcours peut annoncer, et leur ordre d'engagement.

Ils vivent dans le domaine, et non dans la page qui les affiche, pour une raison pratique : le
regroupement du catalogue en a besoin, et il doit rester éprouvable sans base de données. Les
importer depuis `www/catalogue_public.py` y aurait tiré Frappe, donc le conteneur.

L'ordre est celui de l'engagement, du plus ouvert au moins ouvert. Il porte une règle : « accès
libre » ne se dit que d'un ensemble entièrement gratuit, jamais d'un mélange.
"""
PREPARATION = "preparation"
BIENTOT = "bientot"
OUVERTE = "ouverte"
LIBRE = "libre"

# Du plus engageant au moins engageant.
AVANCEMENT = (OUVERTE, LIBRE, BIENTOT, PREPARATION)


def etat_commun(etats) -> str:
    """L'état qu'un ensemble de parcours annonce, sans sur-promettre.

    Un ensemble dont un seul membre accueille des inscriptions est un ensemble où l'on peut entrer
    aujourd'hui. Mais un ensemble dont un seul membre est gratuit n'est pas « libre » : le dire
    promettrait une gratuité que le visiteur ne trouverait pas au clic suivant.
    """
    etats = list(etats)
    if not etats:
        return ""
    if all(e == LIBRE for e in etats):
        return LIBRE
    for etat in AVANCEMENT:
        if etat in etats:
            return OUVERTE if etat == LIBRE else etat
    return etats[0]
