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

describe('l’inventaire des vidéos', () => {
  it('passe par le client commun, et rend ce que le contrat décrit', async () => {
    const parcours = [
      {
        dossier: '19-a',
        titre: 'Vibecoding I',
        publie: true,
        videos: [{ seance: '03', titre: 'Intro', chemin: '19-a/s03.mp4', etat: 'posee', adresse: '/files/s03.mp4' }],
      },
    ]
    const requete = vi.fn(async () => parcours as unknown)
    const d = new DepotVideosFrappe(new ClientFrappe(requete), vi.fn(), () => 'jeton')
    await expect(d.inventaire()).resolves.toEqual(parcours)
    const appels = requete.mock.calls as unknown as [{ url: string; method: string }][]
    expect(appels[0]?.[0].url).toContain('inventaire')
    expect(appels[0]?.[0].method).toBe('GET')
  })

  it('une réponse hors contrat est une erreur, et non un inventaire vide', async () => {
    const requete = vi.fn(async () => [{ dossier: 7 }] as unknown)
    const d = new DepotVideosFrappe(new ClientFrappe(requete), vi.fn(), () => 'jeton')
    await expect(d.inventaire()).rejects.toBeInstanceOf(ErreurDepot)
  })
})

describe('les valeurs que le dépôt prend par défaut', () => {
  it('envoie par le fetch de la page et signe avec son jeton CSRF', async () => {
    const global = globalThis as unknown as { fetch: typeof fetch }
    const avant = global.fetch
    const envoi = vi.fn(async () => REPONSE({ message: { chemin: '19-a/s03.mp4', adresse: '/files/s03.mp4' } }))
    global.fetch = envoi
    window.csrf_token = 'jeton-de-la-page'
    try {
      const d = new DepotVideosFrappe(new ClientFrappe(vi.fn(async () => [] as unknown)))
      await d.deposer('19-a', '03', FICHIER)
      const [, options] = envoi.mock.calls[0] as unknown as [string, RequestInit]
      expect((options.headers as Record<string, string>)['X-Frappe-CSRF-Token']).toBe('jeton-de-la-page')
    } finally {
      global.fetch = avant
      delete window.csrf_token
    }
  })

  it('sans jeton sur la page, en-tête vide plutôt que « undefined » envoyé au serveur', async () => {
    const global = globalThis as unknown as { fetch: typeof fetch }
    const avant = global.fetch
    const envoi = vi.fn(async () => REPONSE({ message: { chemin: '19-a/s03.mp4', adresse: '/files/s03.mp4' } }))
    global.fetch = envoi
    delete window.csrf_token
    try {
      const d = new DepotVideosFrappe(new ClientFrappe(vi.fn(async () => [] as unknown)))
      await d.deposer('19-a', '03', FICHIER)
      const [, options] = envoi.mock.calls[0] as unknown as [string, RequestInit]
      expect((options.headers as Record<string, string>)['X-Frappe-CSRF-Token']).toBe('')
    } finally {
      global.fetch = avant
    }
  })
})

describe('les réponses que rien ne décrit', () => {
  it('un corps qui n’est pas du JSON ne devient pas un succès silencieux', async () => {
    const envoi = vi.fn(
      async () =>
        ({
          ok: true,
          status: 200,
          json: async () => {
            throw new Error('ce n’est pas du JSON')
          },
        }) as unknown as Response,
    )
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toBeInstanceOf(ErreurDepot)
  })

  it('un refus dont les messages ne sont pas une liste ne casse rien', () => {
    expect(messagesDe({ _server_messages: JSON.stringify({ message: 'un objet, pas une liste' }) })).toEqual([])
  })

  it('une enveloppe vide n’ajoute pas une ligne blanche à l’alerte', () => {
    expect(messagesDe({ _server_messages: JSON.stringify(['', JSON.stringify({ message: 'le seul vrai' })]) })).toEqual(
      ['le seul vrai'],
    )
  })

  it('un refus sans corps du tout reste un refus, et non un plantage', async () => {
    const envoi = vi.fn(async () => ({ ok: false, status: 403, json: async () => null }) as unknown as Response)
    const { d } = depot(envoi)
    await expect(d.deposer('19-a', '03', FICHIER)).rejects.toMatchObject({ sorte: 'acces_refuse' })
  })

  it('une enveloppe déjà décodée est lue telle quelle', () => {
    expect(
      messagesDe({ _server_messages: JSON.stringify([{ message: 'deja un objet' }, { message: '' }, 42]) }),
    ).toEqual(['deja un objet'])
  })
})
