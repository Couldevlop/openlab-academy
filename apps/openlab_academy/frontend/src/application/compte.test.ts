import { describe, expect, it } from 'vitest'
import { ErreurDepot } from './erreurs'
import { fauxCasUsages } from '../test/faux-ports'

describe('sortir de son compte', () => {
  it('ferme la session côté serveur, puis quitte l’espace pour la page de connexion', async () => {
    const { ports, cas } = fauxCasUsages()
    await cas.seDeconnecter.executer()
    expect(ports.compte.deconnecter).toHaveBeenCalledTimes(1)
    expect(ports.navigateur.aller).toHaveBeenCalledWith('/login')
  })

  it('serveur injoignable : on reste où l’on est, l’erreur remonte', async () => {
    const { ports, cas } = fauxCasUsages()
    ports.compte.deconnecter.mockRejectedValue(new ErreurDepot('hors_ligne'))
    const erreur = await cas.seDeconnecter.executer().catch((e: unknown) => e)
    expect(erreur).toBeInstanceOf(ErreurDepot)
    // le pire serait d'afficher une page de connexion alors que la session court toujours
    expect(ports.navigateur.aller).not.toHaveBeenCalled()
  })
})
