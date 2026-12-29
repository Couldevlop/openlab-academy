// Promotions publiées et règle de leurs dates, la même que celle du serveur, dite avant l'envoi.
export interface Promotion {
  nom: string
  titre: string
  /** Dates ISO (« 2027-02-04 »), telles que les attend un champ de date. */
  debut: string
  fin: string
  /** Ouverte à toute heure entre ses dates, sans séances à horaire. */
  acces_libre: boolean
  inscrits: number
}

/** Ce qui empêche d'enregistrer ces dates, ou un texte vide. Deux dates ISO se comparent comme deux textes. */
export function refusDates(debut: string, fin: string): string {
  if (!debut || !fin) return 'Indiquez une date de début et une date de fin.'
  return fin <= debut ? 'La date de fin doit suivre la date de début.' : ''
}

export function libelleInscrits(n: number): string {
  if (!n) return 'aucun inscrit'
  return n === 1 ? '1 inscrit' : `${n} inscrits`
}
