import { describe, expect, it, vi } from 'vitest'
import { ClientFrappe } from './client'
import { DepotEspaceFrappe, RACINE_ESPACE } from './espace'

function depot(reponse: unknown) {
  const requete = vi.fn(async () => reponse)
  return { d: new DepotEspaceFrappe(new ClientFrappe(requete, RACINE_ESPACE)), requete }
}

describe('l’API de l’espace', () => {
  it('lit les parcours suivis', async () => {
    const vu = [{ cours: 'c', titre: 'C', progression: 40, lien: '/lms/courses/c' }]
    const { d, requete } = depot(vu)
    expect(await d.mesParcours()).toEqual(vu)
    expect(requete).toHaveBeenCalledWith(
      expect.objectContaining({ url: `${RACINE_ESPACE}mes_parcours`, method: 'GET' }),
    )
  })

  it('lit les tâches planifiées', async () => {
    const t = {
      methode: 'm',
      libelle: 'L',
      role: 'R',
      frequence: 'F',
      active: true,
      dernier_passage: '',
      prochain_passage: '',
      statut: 'jamais',
    }
    const { d } = depot({ planificateur_actif: false, taches: [t] })
    expect(await d.taches()).toEqual({ planificateur_actif: false, taches: [t] })
  })

  it('lance une tâche en écriture, par son seul nom', async () => {
    const { d, requete } = depot({ en_file: true })
    expect(await d.lancerTache('m')).toEqual({ en_file: true })
    expect(requete).toHaveBeenCalledWith(
      expect.objectContaining({ url: `${RACINE_ESPACE}lancer_tache`, method: 'POST', params: { methode: 'm' } }),
    )
  })
})
