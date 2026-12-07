import { describe, expect, it, vi } from 'vitest'
import { ErreurDepot } from '../../application/erreurs'
import { ClientFrappe } from './client'
import { DepotVideosFrappe, messagesDe } from './videos'

const REPONSE = (corps: unknown, ok = true, status = 200) =>
  ({ ok, status, json: async () => corps }) as unknown as Response

const FICHIER = new File([new Uint8Array(8)], 'ma-video-a-moi.mp4', { type: 'video/mp4' })

function depot(envoi: typeof fetch) {
  const requete = vi.fn(async () => [] as unknown)
  return { d: new DepotVideosFrappe(new ClientFrappe(requete), envoi, () => 'jeton'), requete }
}

describe('le dépôt d’une vidéo', () => {
  it('envoie le parcours, la séance et le fichier, et le jeton CSRF de la page', async () => {
    const envoi = vi.fn(async () => REPONSE({ message: { chemin: '19-a/s03-intro.mp4', adresse: '/files/x.mp4' } }))
    const { d } = depot(envoi)
    const pose = await d.deposer('19-a', '03', FICHIER)
    expect(pose.chemin).toBe('19-a/s03-intro.mp4')
    const [url, options] = envoi.mock.calls[0] as unknown as [string, RequestInit]
    expect(url).toContain('videos_api.deposer')
    expect((options.headers as Record<string, string>)['X-Frappe-CSRF-Token']).toBe('jeton')
    const corps = options.body as FormData
    expect(corps.get('dossier')).toBe('19-a')
    expect(corps.get('seance')).toBe('03')
    expect(corps.get('fichier')).toBe(FICHIER)
  })

  it('rend le refus du serveur avec son message', async () => {
    const corps = {
      exc_type: 'ValidationError',
      _server_messages: JSON.stringify([JSON.stringify({ message: "ce fichier n'est pas un MP4" })]),
    }
    const envoi = vi.fn(async () => REPONSE(corps, false, 417))
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toMatchObject({
      sorte: 'refus',
      details: ["ce fichier n'est pas un MP4"],
    })
  })

  it('un accès refusé reste un accès refusé', async () => {
    const envoi = vi.fn(async () => REPONSE({ exc_type: 'PermissionError' }, false, 403))
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toMatchObject({ sorte: 'acces_refuse' })
  })

  it('une réponse qui ne respecte pas le contrat est une erreur, jamais une réussite', async () => {
    const envoi = vi.fn(async () => REPONSE({ message: { chemin: 42 } }))
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toBeInstanceOf(ErreurDepot)
  })

  it('un réseau coupé ne passe pas pour un succès', async () => {
    const envoi = vi.fn(async () => {
      throw new Error('coupé')
    })
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toMatchObject({ sorte: 'hors_ligne' })
  })
})

describe('les messages d’un refus de Frappe', () => {
  it('lisent la double enveloppe JSON', () => {
    const brut = {
      _server_messages: JSON.stringify([JSON.stringify({ message: 'un' }), JSON.stringify({ message: 'deux' })]),
    }
    expect(messagesDe(brut)).toEqual(['un', 'deux'])
  })

  it('une enveloppe malformée n’efface pas les autres', () => {
    const brut = { _server_messages: JSON.stringify(['pas du json', JSON.stringify({ message: 'deux' })]) }
    expect(messagesDe(brut)).toEqual(['pas du json', 'deux'])
  })

  it('sans messages, rien plutôt qu’une alerte vide', () => {
    expect(messagesDe({})).toEqual([])
    expect(messagesDe({ _server_messages: '{' })).toEqual([])
  })
})
