import { describe, expect, it } from 'vitest'
import { sessionSur } from './session'

const COMPLET = {
  intendance: true,
  finances: true,
  pilotage: true,
  videos: true,
  administration: true,
  paiements: [{ cours: 'C1', titre: 'Parcours' }],
}

describe('les droits posés sur la page', () => {
  it('sont lus en entier : un droit perdu ici masque un écran sans un mot', () => {
    expect(sessionSur(() => COMPLET).droits()).toEqual(COMPLET)
  })

  it('une page rendue avant l’écran des vidéos garde ses autres droits', () => {
    const { videos, ...ancienne } = COMPLET
    expect(videos).toBe(true) // la clé retirée est bien celle qu'on teste
    expect(sessionSur(() => ancienne).droits()).toEqual({ ...ancienne, videos: false })
  })

  it('une page rendue avant l’administration générale garde ses autres droits', () => {
    const { administration, ...ancienne } = COMPLET
    expect(administration).toBe(true)
    expect(sessionSur(() => ancienne).droits()).toEqual({ ...ancienne, administration: false })
  })

  it('malformés ou absents : aucun écran d’agent', () => {
    const aucun = {
      intendance: false,
      finances: false,
      pilotage: false,
      videos: false,
      administration: false,
      paiements: [],
    }
    expect(sessionSur(() => undefined).droits()).toEqual(aucun)
    expect(sessionSur(() => ({ intendance: 'oui' })).droits()).toEqual(aucun)
  })
})
