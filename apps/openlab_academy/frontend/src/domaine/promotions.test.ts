import { describe, expect, it } from 'vitest'
import { libelleInscrits, refusDates } from './promotions'

describe('les dates d’une promotion', () => {
  it('se suivent', () => {
    expect(refusDates('2027-02-04', '2027-02-18')).toBe('')
    expect(refusDates('2027-02-04', '2027-02-04')).toContain('suivre')
    expect(refusDates('2027-02-18', '2027-02-04')).toContain('suivre')
  })

  it('sont toutes les deux nécessaires', () => {
    expect(refusDates('', '2027-02-04')).toContain('Indiquez')
    expect(refusDates('2027-02-04', '')).toContain('Indiquez')
  })
})

describe('le nombre d’inscrits', () => {
  it('s’accorde', () => {
    expect([0, 1, 4].map(libelleInscrits)).toEqual(['aucun inscrit', '1 inscrit', '4 inscrits'])
  })
})
