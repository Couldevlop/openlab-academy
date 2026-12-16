import { enableAutoUnmount } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { fauxPorts } from '../../test/faux-ports'
import { monterEcran } from '../../test/monter'

enableAutoUnmount(afterEach)

describe('Accueil', () => {
  it('« Mes paiements » de chaque parcours payant de l’apprenant', async () => {
    const ports = fauxPorts()
    ports.session.droits.mockReturnValue({
      intendance: false,
      finances: false,
      pilotage: false,
      paiements: [{ cours: 'data-science', titre: 'Fondamentaux de la Data Science' }],
    })
    const { w } = await monterEcran('/', ports)
    const liens = w.findAll('a.paiement')
    expect(liens).toHaveLength(1)
    expect(liens[0]!.attributes('href')).toBe('/paiement/data-science')
    expect(liens[0]!.text()).toContain('Mes paiements')
    expect(liens[0]!.text()).toContain('Fondamentaux de la Data Science')
  })

  it('sans parcours payant : aucun lien de paiement', async () => {
    const { w } = await monterEcran('/')
    expect(w.find('a.paiement').exists()).toBe(false)
  })
})

describe('Accueil : reprendre et chiffres du jour', () => {
  it('le parcours en cours se reprend à sa leçon ; les autres ne s’étalent pas sur l’accueil', async () => {
    const ports = fauxPorts()
    ports.espace.mesParcours.mockResolvedValue([
      { cours: 'fini', titre: 'Parcours fini', progression: 100, lien: '/lms/courses/fini' },
      { cours: 'ia', titre: 'Agents IA', progression: 50, lien: '/lms/courses/ia/learn/2-3' },
    ])
    const { w } = await monterEcran('/', ports)
    const reprendre = w.get('a.reprendre')
    expect(reprendre.attributes('href')).toBe('/lms/courses/ia/learn/2-3')
    expect(reprendre.text()).toContain('Agents IA')
    expect(reprendre.text()).toContain('50 %')
    expect(w.text()).not.toContain('Parcours fini')
    expect(w.get('a.tous-parcours').text()).toContain('Tous mes parcours (2)')
  })

  it('un lien de reprise hors du site est neutralisé', async () => {
    const ports = fauxPorts()
    ports.espace.mesParcours.mockResolvedValue([
      { cours: 'x', titre: 'X', progression: 10, lien: 'javascript:alert(1)' },
    ])
    const { w } = await monterEcran('/', ports)
    expect(w.get('a.reprendre').attributes('href')).toBe('/lms')
  })

  it('les chiffres mènent à leur écran ; leur échec ne casse pas l’accueil', async () => {
    const ports = fauxPorts()
    ports.relecture.mesRelectures.mockResolvedValue([
      { relecture: 'r1', exercice: 'e', statut: 'à_faire', echeance: null, rang: 1, total: 1 },
    ])
    ports.correction.file.mockRejectedValue(new Error('hors ligne'))
    ports.espace.mesParcours.mockRejectedValue(new Error('hors ligne'))
    const { w } = await monterEcran('/', ports)
    const chiffre = w.get('a.chiffre-relectures')
    expect(chiffre.attributes('href')).toBe('/relecture')
    expect(chiffre.text()).toContain('1')
    expect(w.find('a.chiffre-copies').exists()).toBe(false)
    expect(w.find('a.reprendre').exists()).toBe(false)
  })

  it('l’Administration Générale n’apparaît qu’à l’administrateur', async () => {
    const { w } = await monterEcran('/')
    expect(w.find('a.administration').exists()).toBe(false)
    const ports = fauxPorts()
    ports.session.droits.mockReturnValue({
      intendance: true,
      finances: true,
      pilotage: true,
      videos: true,
      administration: true,
    })
    const admin = await monterEcran('/', ports)
    expect(admin.w.get('a.administration').attributes('href')).toBe('/administration')
    expect(admin.w.findAll('h2').map((h) => h.text())).toEqual(['Corriger', 'Gérer', 'Administrer'])
  })
})
