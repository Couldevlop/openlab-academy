import { describe, expect, it, vi } from 'vitest'
import { ClientFrappe } from './client'
import { DepotPromotionsFrappe, RACINE_PROMOTIONS } from './promotions'

const P = { nom: 'p', titre: 'P', debut: '2027-02-04', fin: '2027-02-18', acces_libre: false, inscrits: 2 }

function depot(reponse: unknown) {
  const requete = vi.fn(async () => reponse)
  return { d: new DepotPromotionsFrappe(new ClientFrappe(requete, RACINE_PROMOTIONS)), requete }
}

describe('l’API des promotions', () => {
  it('lit les promotions publiées', async () => {
    const { d, requete } = depot([P])
    expect(await d.promotions()).toEqual([P])
    expect(requete).toHaveBeenCalledWith(
      expect.objectContaining({ url: `${RACINE_PROMOTIONS}promotions`, method: 'GET' }),
    )
  })

  it('change les dates en écriture', async () => {
    const { d, requete } = depot(P)
    expect(await d.changerDates('p', P.debut, P.fin)).toEqual(P)
    expect(requete).toHaveBeenCalledWith(
      expect.objectContaining({
        url: `${RACINE_PROMOTIONS}changer_dates`,
        method: 'POST',
        params: { promotion: 'p', debut: P.debut, fin: P.fin },
      }),
    )
  })
})
