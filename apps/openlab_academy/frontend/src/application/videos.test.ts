import { describe, expect, it, vi } from 'vitest'
import { ErreurDepot } from './erreurs'
import { ConsulterVideos, DeposerVideo } from './videos'
import type { DepotVideos } from './ports'

function depot(): DepotVideos {
  return {
    inventaire: vi.fn().mockResolvedValue([]),
    deposer: vi.fn().mockResolvedValue({ chemin: 'x', adresse: 'y' }),
  }
}

const FICHIER = new File([new Uint8Array(8)], 'film.mp4', { type: 'video/mp4' })

describe('consulter les vidéos', () => {
  it('rend ce que le serveur rend', async () => {
    const d = depot()
    await new ConsulterVideos(d).executer()
    expect(d.inventaire).toHaveBeenCalled()
  })
})

describe('déposer une vidéo', () => {
  it("n'envoie que le parcours, la séance et le fichier", async () => {
    const d = depot()
    await new DeposerVideo(d).executer(' 19-a ', ' 03 ', FICHIER)
    expect(d.deposer).toHaveBeenCalledWith('19-a', '03', FICHIER)
  })

  it('accepte une séance vide : c’est l’introduction du parcours', async () => {
    const d = depot()
    await new DeposerVideo(d).executer('19-a', '', FICHIER)
    expect(d.deposer).toHaveBeenCalledWith('19-a', '', FICHIER)
  })

  it('refuse sans parcours, sans appeler le serveur', async () => {
    const d = depot()
    await expect(new DeposerVideo(d).executer('  ', '03', FICHIER)).rejects.toBeInstanceOf(ErreurDepot)
    expect(d.deposer).not.toHaveBeenCalled()
  })

  it('refuse un fichier vide, sans appeler le serveur', async () => {
    const d = depot()
    const vide = new File([], 'rien.mp4')
    await expect(new DeposerVideo(d).executer('19-a', '03', vide)).rejects.toBeInstanceOf(ErreurDepot)
    expect(d.deposer).not.toHaveBeenCalled()
  })
})
