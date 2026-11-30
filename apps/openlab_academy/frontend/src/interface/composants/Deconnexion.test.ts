import { enableAutoUnmount, flushPromises } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { ErreurDepot } from '../../application/erreurs'
import { fauxPorts } from '../../test/faux-ports'
import { monterEcran } from '../../test/monter'

enableAutoUnmount(afterEach)

/** L'en-tête de l'espace n'offrait aucune sortie : un intendant en poste devait deviner une adresse
 * pour fermer sa session, et sur un poste partagé elle restait ouverte. */
describe('sortir de son compte depuis l’en-tête', () => {
  it.each(['/', '/intendance', '/correcteur'])('le bouton est là, sur %s', async (chemin) => {
    const { w } = await monterEcran(chemin)
    expect(w.find('header button.deconnexion').text()).toBe('Se déconnecter')
  })

  it('le bouton ferme la session puis mène à la page de connexion', async () => {
    const ports = fauxPorts()
    const { w } = await monterEcran('/intendance', ports)
    await w.find('header button.deconnexion').trigger('click')
    await flushPromises()
    expect(ports.compte.deconnecter).toHaveBeenCalledTimes(1)
    expect(ports.navigateur.aller).toHaveBeenCalledWith('/login')
  })

  it('serveur injoignable : l’échec est dit, et la session n’est pas donnée pour fermée', async () => {
    const ports = fauxPorts()
    ports.compte.deconnecter.mockRejectedValue(new ErreurDepot('hors_ligne'))
    const { w } = await monterEcran('/intendance', ports)
    await w.find('header button.deconnexion').trigger('click')
    await flushPromises()
    expect(w.find('header [role="alert"]').text()).toContain('Le serveur ne répond pas')
    expect(ports.navigateur.aller).not.toHaveBeenCalled()
  })
})
