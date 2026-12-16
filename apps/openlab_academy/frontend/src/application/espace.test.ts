import { describe, expect, it } from 'vitest'
import { fauxCasUsages, fauxPorts } from '../test/faux-ports'
import { ErreurDepot } from './erreurs'

const TOUS = { intendance: true, finances: true, pilotage: true, videos: true, administration: true, paiements: [] }

describe('les chiffres de l’accueil', () => {
  it('un apprenant ne déclenche que ses propres appels', async () => {
    const ports = fauxPorts()
    ports.relecture.mesRelectures.mockResolvedValue([
      { relecture: 'r1', exercice: 'e', statut: 'à_faire', echeance: null, rang: 1, total: 2 },
      { relecture: 'r2', exercice: 'e', statut: 'faite', echeance: null, rang: 2, total: 2 },
    ])
    ports.correction.file.mockResolvedValue({ copies: [], lots: [] })
    const { cas } = fauxCasUsages(ports)
    const chiffres = await cas.consulterChiffres.executer()
    expect(chiffres.map((c) => [c.cle, c.valeur])).toEqual([
      ['relectures', 1],
      ['copies', 0],
    ])
    expect(ports.intendance.resume).not.toHaveBeenCalled()
    expect(ports.pilotage.souffrances).not.toHaveBeenCalled()
    expect(ports.videos.inventaire).not.toHaveBeenCalled()
  })

  it('l’administrateur voit chaque chiffre, et un appel en échec n’efface pas les autres', async () => {
    const ports = fauxPorts()
    ports.session.droits.mockReturnValue(TOUS)
    ports.correction.file.mockRejectedValue(new ErreurDepot('hors_ligne'))
    ports.intendance.resume.mockResolvedValue({ retards: 3 } as never)
    ports.pilotage.souffrances.mockResolvedValue([{} as never, {} as never])
    ports.videos.inventaire.mockResolvedValue([
      {
        dossier: 'd',
        titre: 'D',
        publie: true,
        videos: [{ seance: '01', titre: 'S', chemin: 'd/s01-intro.mp4', etat: 'manquante', adresse: '' }],
      },
    ])
    const { cas } = fauxCasUsages(ports)
    const vu = Object.fromEntries((await cas.consulterChiffres.executer()).map((c) => [c.cle, c.valeur]))
    expect(vu).toEqual({ relectures: 0, retards: 3, souffrances: 2, videos: 1 })
  })

  it('chaque chiffre est livré dès qu’il arrive, sans attendre le plus lent', async () => {
    const ports = fauxPorts()
    ports.session.droits.mockReturnValue(TOUS)
    ports.correction.file.mockResolvedValue({ copies: [], lots: [] })
    ports.intendance.resume.mockResolvedValue({ retards: 0 } as never)
    ports.videos.inventaire.mockReturnValue(new Promise(() => {}))
    const { cas } = fauxCasUsages(ports)
    const recus: string[] = []
    void cas.consulterChiffres.executer((c) => recus.push(c.cle))
    await new Promise((r) => setTimeout(r, 0))
    expect(recus).toEqual(expect.arrayContaining(['relectures', 'copies', 'retards', 'souffrances']))
    expect(recus).not.toContain('videos')
  })
})

describe('les tâches planifiées', () => {
  it('se lancent par leur nom', async () => {
    const { ports, cas } = fauxCasUsages()
    expect(await cas.lancerTache.executer('m')).toEqual({ en_file: true })
    expect(ports.espace.lancerTache).toHaveBeenCalledWith('m')
  })

  it('un nom vide est refusé sans appel', async () => {
    const { ports, cas } = fauxCasUsages()
    await expect(cas.lancerTache.executer(' ')).rejects.toMatchObject({ sorte: 'refus' })
    expect(ports.espace.lancerTache).not.toHaveBeenCalled()
  })

  it('se lisent, ainsi que les parcours suivis', async () => {
    const { ports, cas } = fauxCasUsages()
    await cas.consulterTaches.executer()
    await cas.consulterMesParcours.executer()
    expect(ports.espace.taches).toHaveBeenCalled()
    expect(ports.espace.mesParcours).toHaveBeenCalled()
  })
})
