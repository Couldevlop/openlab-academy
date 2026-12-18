"""Domaine : l'offre groupée, plusieurs parcours vendus d'un bloc à un prix unique, payé en une seule fois.

Le premier parcours de l'offre porte le dossier ; les autres s'y rattachent. Le prix est saisi dans la console,
jamais écrit dans le code. Aucune dépendance Frappe."""
from dataclasses import dataclass
from datetime import date

from openlab_academy.domain.echeancier import PAS, Echeance, Tarif

LIBELLE = "Offre groupée"


class OffreInvalide(ValueError):
    pass


@dataclass(frozen=True)
class OffreGroupee:
    nom: str
    prix: int
    parcours: tuple[str, ...]

    @property
    def porteur(self) -> str:
        """Le parcours qui porte le dossier : le premier de l'offre, quel que soit l'ordre de la cohorte."""
        return self.parcours[0]

    def valider(self) -> None:
        if self.prix <= 0 or self.prix % PAS:
            raise OffreInvalide(f"Le prix doit être strictement positif et multiple de {PAS} XOF.")
        if len(self.parcours) < 2:
            raise OffreInvalide("Une offre groupée réunit au moins deux parcours.")
        if len(set(self.parcours)) != len(self.parcours):
            raise OffreInvalide("Un parcours ne figure qu'une fois dans l'offre.")

    def tarif(self) -> Tarif:
        """Le prix figé sur le dossier : le même dans tous les modes, frais compris. Il n'existe qu'un mode permis
        (une fois) ; les autres valeurs ne servent qu'à ne laisser aucun champ vide."""
        return Tarif(self.prix, self.prix, self.prix, self.prix)

    def echeances(self, inscription: date) -> tuple[Echeance, ...]:
        """Le prix entier, dû le jour de l'inscription : impayé le lendemain, les parcours de l'offre se bloquent."""
        return (Echeance(inscription, self.prix, LIBELLE),)
