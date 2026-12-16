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
    expect(w.find('.indicateurs').text()).toContain('1 / 2')
    expect(w.find('.indicateurs').text()).toContain('Manquantes1')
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

  it('filtre par état et par recherche, sans rappeler le serveur', async () => {
    const ports = portsAdmin()
    const { w } = await monterEcran('/videos', ports)
    await w.find('select[name="etat"]').setValue('manquante')
    expect(w.findAll('.ligne').map((l) => l.find('.etat').text())).toEqual(['Manquante'])
    await w.find('select[name="etat"]').setValue('toutes')
    await w.find('input[name="recherche"]').setValue('modeles')
    expect(w.findAll('.ligne')).toHaveLength(1)
    await w.find('input[name="recherche"]').setValue('rien de tel')
    expect(w.find('.aucun').text()).toContain('Aucune vidéo')
    expect(ports.videos.inventaire).toHaveBeenCalledTimes(1)
  })

  it('chaque parcours dit son avancement', async () => {
    const { w } = await monterEcran('/videos', portsAdmin())
    expect(w.find('.parcours .avancement').text()).toBe('1 / 2 en ligne')
  })

  it('un film trop lourd est refusé avant l’envoi', async () => {
    const ports = portsAdmin()
    const { w } = await monterEcran('/videos', ports)
    const champ = w.findAll('.ligne')[1]!.find('input[type="file"]')
    const lourd = new File([new Uint8Array(4)], 'lourd.mp4', { type: 'video/mp4' })
    Object.defineProperty(lourd, 'size', { value: 50 * 1024 * 1024 + 1 })
    Object.defineProperty(champ.element, 'files', { value: [lourd] })
    await champ.trigger('change')
    await flushPromises()
    expect(ports.videos.deposer).not.toHaveBeenCalled()
    expect(w.find('.erreur').text()).toContain('50 Mo')
  })

  it('pendant l’envoi, la ligne le dit et les autres dépôts attendent', async () => {
    const ports = portsAdmin()
    let finir: (v: { chemin: string; adresse: string }) => void = () => {}
    ports.videos.deposer.mockImplementation(() => new Promise((r) => (finir = r)))
    const { w } = await monterEcran('/videos', ports)
    const champ = w.findAll('.ligne')[1]!.find('input[type="file"]')
    Object.defineProperty(champ.element, 'files', { value: [new File([new Uint8Array(8)], 'a.mp4')] })
    await champ.trigger('change')
    expect(w.findAll('.ligne')[1]!.find('.depot').text()).toBe('Envoi…')
    expect((w.findAll('.ligne')[0]!.find('input[type="file"]').element as HTMLInputElement).disabled).toBe(true)
    finir({ chemin: '19-agents-ia-comprendre/s02-intro.mp4', adresse: '' })
    await flushPromises()
    expect(w.find('.succes').text()).toContain('s02-intro.mp4')
  })
})
