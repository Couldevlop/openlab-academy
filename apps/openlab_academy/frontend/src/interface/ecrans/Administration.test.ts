import { enableAutoUnmount, flushPromises } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { ErreurDepot } from '../../application/erreurs'
import type { TachePlanifiee } from '../../domaine/accueil'
import { fauxPorts } from '../../test/faux-ports'
import { monterEcran } from '../../test/monter'

enableAutoUnmount(afterEach)

const TACHE: TachePlanifiee = {
  methode: 'openlab_academy.entrypoints.evaluation.instantaner_rendus',
  libelle: 'Instantané des rendus',
  role: 'Fige les dépôts rendus.',
  frequence: 'Chaque minute',
  active: true,
  dernier_passage: '2026-12-16 10:00:00',
  prochain_passage: '2026-12-16 10:01:00',
  statut: 'reussie',
}

function ports(taches: TachePlanifiee[] = [TACHE]) {
  const p = fauxPorts()
  p.session.droits.mockReturnValue({ intendance: true, finances: true, pilotage: true, administration: true })
  p.espace.taches.mockResolvedValue({ planificateur_actif: true, taches })
  return p
}

describe('Administration Générale', () => {
  it('montre chaque tâche, son état et ses passages', async () => {
    const { w } = await monterEcran('/administration', ports())
    const t = w.get('.tache')
    expect(t.text()).toContain('Instantané des rendus')
    expect(t.text()).toContain('Réussie')
    expect(t.text()).toContain('Chaque minute')
    expect(t.text()).toContain('16 décembre')
  })

  it('un planificateur arrêté est dit, et aucun prochain passage n’est promis', async () => {
    const p = ports()
    p.espace.taches.mockResolvedValue({ planificateur_actif: false, taches: [TACHE] })
    const { w } = await monterEcran('/administration', p)
    expect(w.get('.arret').text()).toContain('Le planificateur est arrêté')
    expect(w.get('.tache').text()).toContain('Planificateur arrêté')
    expect(w.get('.tache').text()).not.toContain('10:01')
  })

  it('une tâche arrêtée le dit', async () => {
    const { w } = await monterEcran('/administration', ports([{ ...TACHE, active: false, statut: 'jamais' }]))
    expect(w.get('.tache').text()).toContain('Arrêtée')
    expect(w.get('.tache').text()).toContain('Jamais passée')
  })

  it('« Lancer maintenant » demande confirmation, et rien ne part sur « Annuler »', async () => {
    const p = ports()
    const { w } = await monterEcran('/administration', p)
    await w.get('button.lancer').trigger('click')
    expect(w.text()).toContain('Lancer « Instantané des rendus » maintenant ?')
    await w
      .findAll('.actions button')
      .find((b) => b.text() === 'Annuler')!
      .trigger('click')
    expect(p.espace.lancerTache).not.toHaveBeenCalled()
    expect(w.find('button.confirmer').exists()).toBe(false)
  })

  it('confirmé, la tâche part, et l’écran dit si elle était déjà en file', async () => {
    const p = ports()
    const { w } = await monterEcran('/administration', p)
    await w.get('button.lancer').trigger('click')
    await w.get('button.confirmer').trigger('click')
    await flushPromises()
    expect(p.espace.lancerTache).toHaveBeenCalledWith(TACHE.methode)
    expect(w.get('.issue').text()).toContain('Mise en file')
    p.espace.lancerTache.mockResolvedValue({ en_file: false })
    await w.get('button.lancer').trigger('click')
    await w.get('button.confirmer').trigger('click')
    await flushPromises()
    expect(w.get('.issue').text()).toContain('Déjà en file')
  })

  it('un refus du serveur s’affiche comme une erreur', async () => {
    const p = ports()
    p.espace.lancerTache.mockRejectedValue(new ErreurDepot('refus', ['lancez une migration']))
    const { w } = await monterEcran('/administration', p)
    await w.get('button.lancer').trigger('click')
    await w.get('button.confirmer').trigger('click')
    await flushPromises()
    expect(w.get('.issue.echec').attributes('role')).toBe('alert')
    expect(w.get('.issue').text()).toContain('lancez une migration')
  })

  it('un accès refusé est dit, et « Actualiser » relit le planificateur', async () => {
    const p = ports()
    p.espace.taches.mockRejectedValueOnce(new ErreurDepot('acces_refuse'))
    const { w } = await monterEcran('/administration', p)
    expect(w.find('.bandeau-erreur').exists()).toBe(true)
    await w
      .findAll('button')
      .find((b) => b.text() === 'Actualiser')!
      .trigger('click')
    await flushPromises()
    expect(w.find('.bandeau-erreur').exists()).toBe(false)
    expect(w.findAll('.tache')).toHaveLength(1)
  })

  it('chaque réglage s’ouvre dans le bureau du site', async () => {
    const { w } = await monterEcran('/administration', ports())
    const liens = w.findAll('a.entree').map((a) => a.attributes('href'))
    expect(liens).toContain('/app/reglages-openlab-academy')
    expect(liens).toContain('/app/scheduled-job-log')
  })

  it('la FAQ de l’accueil se modifie depuis la fiche Vitrine', async () => {
    const { w } = await monterEcran('/administration', ports())
    const liens = w.findAll('a.entree').map((a) => a.attributes('href'))
    expect(liens).toContain('/app/vitrine-openlab')
  })
})
