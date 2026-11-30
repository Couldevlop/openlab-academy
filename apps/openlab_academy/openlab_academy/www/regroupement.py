"""Le regroupement des cartes du catalogue : une filière, une carte.

Fonction pure, sans base de données ni gabarit. C'est ce qui permet de mettre en défaut, sans
conteneur, la seule chose qu'un visiteur verra : combien de cartes, dans quel ordre, portant quel
compte. Le reste du catalogue interroge la base et ne s'éprouve que dans le bench ; cette décision
ci n'a pas à payer ce prix.

La carte de filière prend **la place du premier membre rencontré**, et non la tête de liste : le
catalogue trie ailleurs — par état, puis par famille — et un regroupement qui réordonne défait ce
tri sans le dire.
"""
from openlab_academy.domain.filiere import Filiere
from openlab_academy.domain.etats import LIBRE, OUVERTE, etat_commun

def _libelles() -> dict:
    """Les libellés d'état, pour le cas où aucun membre ne porte celui de la filière : un mélange
    « libre » + « ouvert » s'annonce « ouvert » sans qu'aucun membre ne le soit.

    L'import est différé parce qu'il tire Frappe, et que ce module doit rester importable sans lui.
    """
    try:
        from openlab_academy.www.catalogue_public import libelle_etat
    except ModuleNotFoundError:  # hors conteneur : les tests n'ont pas besoin des libellés
        return {}
    from openlab_academy.domain.etats import AVANCEMENT
    return {e: libelle_etat(e) for e in AVANCEMENT}


def regrouper_par_filiere(cartes: list, filieres: list[Filiere], cles_par_nom: dict,
                          familles: dict | None = None) -> list:
    """Remplace les cartes des membres d'une filière par une carte unique.

    `cles_par_nom` associe l'identifiant d'un parcours en base à sa clé de fichier, celle que la
    filière cite. L'appelant fait cette traduction parce qu'elle demande la base, et que la garder
    ici rendrait la fonction intestable hors conteneur.

    `familles` associe une clé de famille à son libellé et sa teinte. Absente, la carte hérite de
    la famille de son premier membre : une famille retirée de l'administration ne doit pas vider
    la carte de sa couleur.
    """
    if not filieres:
        return cartes

    global _LIBELLES
    _LIBELLES = _libelles()
    familles = familles or {}
    appartenance = {membre.cle: f for f in filieres for membre in f.membres}

    groupes: dict[str, list] = {f.cle: [] for f in filieres}
    sortie: list = []
    place: dict[str, int] = {}

    for carte in cartes:
        filiere = appartenance.get(cles_par_nom.get(carte["name"], ""))
        if filiere is None:
            sortie.append(carte)
            continue
        if filiere.cle not in place:
            place[filiere.cle] = len(sortie)
            sortie.append(None)  # réservé : la carte de filière prendra cette position
        groupes[filiere.cle].append(carte)

    for filiere in filieres:
        membres = groupes[filiere.cle]
        if not membres:
            continue
        libelle, teinte = familles.get(
            filiere.domaine,
            (membres[0].get("domaine_libelle", ""), membres[0].get("domaine_teinte", "")))
        etats = [m.get("etat", "") for m in membres]
        etat = etat_commun(etats)
        sortie[place[filiere.cle]] = {
            "name": f"filiere-{filiere.cle}",
            "title": filiere.titre,
            "short_introduction": filiere.introduction,
            "couverture": filiere.couverture,
            "card_gradient": filiere.teinte,
            "domaine_libelle": libelle,
            "domaine_teinte": teinte,
            "etat": etat,
            "etat_libelle": next((m.get("etat_libelle", "") for m in membres
                                  if m.get("etat") == etat), _LIBELLES.get(etat, "")),
            "seances": sum(m.get("seances", 0) for m in membres),
            "sous_parcours": len(membres),
            "prix": "",
            # Le gabarit de carte partagé lit `carte.offre.gratuit`, et Jinja lève sur un attribut
            # absent : une carte sans offre rend tout le catalogue inaccessible. La filière n'a pas
            # encore de prix d'ensemble, elle porte donc une offre neutre plutôt que rien.
            "offre": {"gratuit": etat == LIBRE, "ouverte": etat in (OUVERTE, LIBRE)},
            "est_filiere": True,
            "lien": f"/filiere/{filiere.cle}",
        }

    return [c for c in sortie if c is not None]
