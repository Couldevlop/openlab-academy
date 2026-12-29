import { enableAutoUnmount, flushPromises } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { ErreurDepot } from '../../application/erreurs'
import type { Promotion } from '../../domaine/promotions'
import { fauxPorts } from '../../test/faux-ports'
import { monterEcran } from '../../test/monter'

enableAutoUnmount(afterEach)

const P: Promotion = {
  nom: 'promo',
  titre: 'Promo 1 — Vibecoding III',
  debut: '2026-12-28',
  fin: '2027-01-11',
  acces_libre: false,
  inscrits: 2,
}

function ports(liste: Promotion[] = [P]) {
  const p = fauxPorts()
  p.session.droits.mockReturnValue({ intendance: true, finances: true, pilotage: true, administration: true })
  p.promotions.promotions.mockResolvedValue(liste)
  return p
}

describe('les dates des promotions, dans l’administration', () => {
  it('se lisent avec leurs inscrits, et rien n’est à enregistrer au départ', async () => {
    const { w } = await monterEcran('/administration', ports([P, { ...P, nom: 'libre', acces_libre: true }]))
    const [avec, libre] = w.findAll('.promotion')
    expect(avec!.text()).toContain('Vibecoding III')
    expect(avec!.text()).toContain('2 inscrits')
    expect(libre!.text()).toContain('Accès libre')
    expect(avec!.get<HTMLInputElement>('[name=debut]').element.value).toBe('2026-12-28')
    expect(avec!.get('.enregistrer').attributes('disabled')).toBeDefined()
  })

  it('s’enregistrent, et l’écran le confirme', async () => {
    const p = ports()
    p.promotions.changerDates.mockResolvedValue({ ...P, debut: '2027-02-04', fin: '2027-02-18' })
    const { w } = await monterEcran('/administration', p)
    await w.get('[name=debut]').setValue('2027-02-04')
    await w.get('[name=fin]').setValue('2027-02-18')
    await w.get('.promotion').trigger('submit')
    await flushPromises()
    expect(p.promotions.changerDates).toHaveBeenCalledWith('promo', '2027-02-04', '2027-02-18')
    expect(w.get('.promotion .issue').text()).toBe('Dates enregistrées.')
    expect(w.get('.enregistrer').attributes('disabled')).toBeDefined()
  })

  it('incohérentes, ne partent pas ; « Annuler » rend les dates d’origine', async () => {
    const { w } = await monterEcran('/administration', ports())
    await w.get('[name=debut]').setValue('2027-02-04')
    expect(w.get('.promotion .echec').text()).toContain('suivre')
    expect(w.get('.enregistrer').attributes('disabled')).toBeDefined()
    await w.get('.annuler').trigger('click')
    expect(w.get<HTMLInputElement>('[name=debut]').element.value).toBe('2026-12-28')
    expect(w.find('.promotion .echec').exists()).toBe(false)
  })

  it('refusées par le serveur, l’écran dit pourquoi et garde la saisie', async () => {
    const p = ports()
    p.promotions.changerDates.mockRejectedValue(new ErreurDepot('refus', ['Promotion dépubliée.']))
    const { w } = await monterEcran('/administration', p)
    await w.get('[name=fin]').setValue('2027-03-01')
    await w.get('.promotion').trigger('submit')
    await flushPromises()
    expect(w.get('.promotion .echec').text()).toContain('Promotion dépubliée.')
    expect(w.get<HTMLInputElement>('[name=fin]').element.value).toBe('2027-03-01')
  })

  it('une lecture en panne se dit et se relance ; une liste vide aussi', async () => {
    const p = ports([])
    p.promotions.promotions.mockRejectedValueOnce(new ErreurDepot('acces_refuse'))
    const { w } = await monterEcran('/administration', p)
    await w.get('.relire').trigger('click')
    await flushPromises()
    expect(w.text()).toContain('Aucune promotion publiée.')
  })
})
