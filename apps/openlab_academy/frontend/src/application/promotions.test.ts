import { describe, expect, it } from 'vitest'
import { fauxCasUsages } from '../test/faux-ports'

describe('changer les dates d’une promotion', () => {
  it('transmet des dates cohérentes', async () => {
    const { cas, ports } = fauxCasUsages()
    await cas.changerDates.executer('promo', '2027-02-04', '2027-02-18')
    expect(ports.promotions.changerDates).toHaveBeenCalledWith('promo', '2027-02-04', '2027-02-18')
  })

  it('refuse des dates incohérentes sans appeler le serveur', async () => {
    const { cas, ports } = fauxCasUsages()
    await expect(cas.changerDates.executer('promo', '2027-02-18', '2027-02-04')).rejects.toMatchObject({
      sorte: 'refus',
    })
    expect(ports.promotions.changerDates).not.toHaveBeenCalled()
  })
})
