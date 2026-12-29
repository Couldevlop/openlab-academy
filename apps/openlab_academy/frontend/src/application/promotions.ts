// Cas d'usage de la section « Dates des promotions » de l'administration.
import { refusDates } from '../domaine/promotions'
import { ErreurDepot } from './erreurs'
import type { DepotPromotions } from './ports'

export class ConsulterPromotions {
  constructor(private readonly depot: DepotPromotions) {}

  executer() {
    return this.depot.promotions()
  }
}

export class ChangerDates {
  constructor(private readonly depot: DepotPromotions) {}

  executer(promotion: string, debut: string, fin: string) {
    const refus = refusDates(debut, fin)
    if (refus) return Promise.reject(new ErreurDepot('refus', [refus]))
    return this.depot.changerDates(promotion, debut, fin)
  }
}
