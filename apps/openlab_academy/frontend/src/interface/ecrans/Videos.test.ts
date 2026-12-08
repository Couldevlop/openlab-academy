import { enableAutoUnmount, flushPromises } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import { ErreurDepot } from '../../application/erreurs'
import { fauxPorts, type FauxPorts } from '../../test/faux-ports'
import { monterEcran } from '../../test/monter'
import type { ParcoursVideos } from '../../domaine/videos'

const ADMIN = { intendance: true, finances: true, pilotage: true, videos: true }

const INVENTAIRE: ParcoursVideos[] = [
  {
    dossier: '19-agents-ia-comprendre',
    titre: 'Agents IA I',
    publie: true,
    videos: [
      {
        seance: '',
        titre: 'Introduction du parcours',
        chemin: '19-agents-ia-comprendre/intro.mp4',
        etat: 'posee',
        adresse: '/files/videos/19-agents-ia-comprendre/intro.mp4',
      },
      {
        seance: '02',
        titre: '02 · Les modèles',
        chemin: '19-agents-ia-comprendre/s02-intro.mp4',
        etat: 'manquante',
        adresse: '',
      },
    ],
  },
]

function portsAdmin(): FauxPorts {
  const ports = fauxPorts()
  ports.session.droits.mockReturnValue(ADMIN)
  ports.videos.inventaire.mockResolvedValue(INVENTAIRE)
  return ports
}

enableAutoUnmount(afterEach)

describe('Vidéos', () => {
  it("réservé à l'administrateur : aucun appel sans le droit", async () => {
    const { w, ports } = await monterEcran('/videos')
    expect(document.title).toBe('Vidéos · OpenLab Academy')
    expect(w.find('.reserve').text()).toContain("réservé à l'administrateur")
    expect(ports.videos.inventaire).not.toHaveBeenCalled()
  })

  it('montre le chemin attendu de chaque vidéo et ce qui manque', async () => {
    const { w } = await monterEcran('/videos', portsAdmin())
    const lignes = w.findAll('.ligne')
    expect(lignes).toHaveLength(2)
    expect(lignes[1]!.find('.chemin').text()).toBe('19-agents-ia-comprendre/s02-intro.mp4')
    expect(lignes[1]!.find('.etat').text()).toBe('Manquante')
    expect(w.text()).toContain('1 vidéo(s) manquante(s)')
  })

  it("n'envoie que le parcours et la séance : le chemin reste au serveur", async () => {
    const ports = portsAdmin()
    const { w } = await monterEcran('/videos', ports)
    const champ = w.findAll('.ligne')[1]!.find('input[type="file"]')
    const fichier = new File([new Uint8Array(8)], 'ma-video-a-moi.mp4', { type: 'video/mp4' })
    Object.defineProperty(champ.element, 'files', { value: [fichier] })
    await champ.trigger('change')
    await flushPromises()
    expect(ports.videos.deposer).toHaveBeenCalledWith('19-agents-ia-comprendre', '02', fichier)
    expect(ports.videos.inventaire).toHaveBeenCalledTimes(2) // l'inventaire est relu après le dépôt
  })

  it('dit le refus du serveur en toutes lettres', async () => {
    const ports = portsAdmin()
    ports.videos.deposer.mockRejectedValue(new ErreurDepot('refus', ["ce fichier n'est pas un MP4"]))
    const { w } = await monterEcran('/videos', ports)
    const champ = w.findAll('.ligne')[1]!.find('input[type="file"]')
    Object.defineProperty(champ.element, 'files', { value: [new File([new Uint8Array(4)], 'x.mp4')] })
    await champ.trigger('change')
    await flushPromises()
    expect(w.find('.erreur').text()).toContain("ce fichier n'est pas un MP4")
  })
})
