// Adaptateur des dates de promotions : API `promotions_api`.
import * as z from 'zod/mini'
import type { DepotPromotions } from '../../application/ports'
import type { Promotion } from '../../domaine/promotions'
import type { ClientFrappe } from './client'

export const RACINE_PROMOTIONS = 'openlab_academy.entrypoints.promotions_api.'

const schemaPromotion: z.ZodMiniType<Promotion> = z.object({
  nom: z.string(),
  titre: z.string(),
  debut: z.string(),
  fin: z.string(),
  acces_libre: z.boolean(),
  inscrits: z.number(),
})

export class DepotPromotionsFrappe implements DepotPromotions {
  constructor(private readonly client: ClientFrappe) {}

  promotions() {
    return this.client.lire('promotions', undefined, z.array(schemaPromotion))
  }

  changerDates(promotion: string, debut: string, fin: string) {
    return this.client.ecrire('changer_dates', { promotion, debut, fin }, schemaPromotion)
  }
}
