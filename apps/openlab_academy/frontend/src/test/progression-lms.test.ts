import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { beforeEach, describe, expect, it, vi } from 'vitest'

// Script injecté dans l'interface LMS (servi tel quel par Frappe) : exécuté ici sur une fenêtre simulée.
//
// Ce qu'il répare : le serveur refuse d'ouvrir une séance tant que la précédente n'est pas notée, et
// rien, dans l'interface du LMS, ne propose de la noter. Sans ce script, l'apprenant est devant une
// porte fermée dont personne ne lui donne la clé.
const SOURCE = readFileSync(resolve(__dirname, '../../../openlab_academy/public/js/progression.js'), 'utf-8')
const OUVERTURE = '/api/method/lms.lms.utils.get_lesson'
const NOTER = '/api/method/openlab_academy.entrypoints.avis.noter_lecon'
const PRECEDENTE = 'lecon-01-01'

interface Fenetre {
  fetch: ReturnType<typeof vi.fn>
  /** L'espion d'origine : après `charger`, `fetch` est l'enveloppe et n'a plus de `.mock`. */
  espion: ReturnType<typeof vi.fn>
  document: Document
  location: { origin: string }
}

function json(corps: unknown, statut = 417): Response {
  return new Response(JSON.stringify(corps), {
    status: statut,
    headers: { 'content-type': 'application/json' },
  })
}

// Le refus nomme la séance à noter — la précédente — et non celle qu'on demande à ouvrir.
const REFUS = { exc_type: 'SeanceInachevee', manques: ['avis'], lecon: PRECEDENTE, titre: '01 · Histoire' }

/** Une fenêtre dont les appels rendent `reponses` dans l'ordre, le dernier valant pour la suite. */
function fenetre(...reponses: Response[]): Fenetre {
  const file = [...reponses]
  const espion = vi.fn(async (url: string) => {
    if (String(url).indexOf(NOTER) !== -1) return json({ message: 'ok' }, 200)
    return file.length > 1 ? (file.shift() as Response) : (file[0] as Response)
  })
  return {
    fetch: espion,
    espion,
    document: globalThis.document,
    location: { origin: 'http://lms.localhost:8000' },
  }
}

function charger(w: Fenetre): void {
  // eslint-disable-next-line @typescript-eslint/no-implied-eval
  new Function('window', SOURCE)(w)
}

function ouvrir(w: Fenetre): Promise<Response> {
  return w.fetch(OUVERTURE, { method: 'POST', body: JSON.stringify({ course: 'c', chapter: 1, lesson: 2 }) })
}

function popup(): HTMLElement | null {
  return globalThis.document.querySelector('.ol-avis')
}

function etoile(n: number): HTMLElement | null {
  return globalThis.document.querySelector(`.ol-avis [data-etoiles="${n}"]`)
}

async function souffler(): Promise<void> {
  await new Promise((fin) => setTimeout(fin, 0))
}

describe('avis de la séance précédente, dans l’interface LMS', () => {
  beforeEach(() => {
    globalThis.document.body.innerHTML = ''
  })

  it('ouvre le choix des étoiles quand seul l’avis manque', async () => {
    const w = fenetre(json(REFUS))
    charger(w)
    ouvrir(w)
    await souffler()
    expect(popup()).not.toBeNull()
    for (let n = 1; n <= 5; n += 1) expect(etoile(n)).not.toBeNull()
  })

  it('dépose la note choisie, puis rejoue la demande et rend sa réponse à l’appelant', async () => {
    const w = fenetre(json(REFUS), json({ message: { progression: 'Complete' } }, 200))
    charger(w)
    const attendue = ouvrir(w)
    await souffler()
    etoile(4)?.click()
    await souffler()
    const depot = w.espion.mock.calls.find((appel) => String(appel[0]).indexOf(NOTER) !== -1)
    expect(depot).toBeDefined()
    expect(JSON.parse(String((depot?.[1] as RequestInit).body))).toEqual({
      lecon: PRECEDENTE,
      etoiles: 4,
    })
    expect((await attendue).status).toBe(200)
    expect(popup()).toBeNull()
  })

  it('ne note rien et rend le refus tel quel si l’apprenant referme', async () => {
    const w = fenetre(json(REFUS))
    charger(w)
    const attendue = ouvrir(w)
    await souffler()
    globalThis.document.querySelector<HTMLElement>('.ol-avis [data-fermer]')?.click()
    const reponse = await attendue
    expect(reponse.status).toBe(417)
    expect((await reponse.json()).exc_type).toBe('SeanceInachevee')
    expect(w.espion.mock.calls.some((a) => String(a[0]).indexOf(NOTER) !== -1)).toBe(false)
  })

  it('ne propose rien quand c’est le travail qui manque, pas l’avis', async () => {
    // La note n'est jamais ce qui débloque : un quiz non réussi reste un quiz à refaire.
    const w = fenetre(json({ ...REFUS, manques: ['quiz', 'avis'] }))
    charger(w)
    const reponse = await ouvrir(w)
    await souffler()
    expect(popup()).toBeNull()
    expect(reponse.status).toBe(417)
  })

  it('laisse passer une réponse réussie sans rien faire', async () => {
    const w = fenetre(json({ message: 'ok' }, 200))
    charger(w)
    const reponse = await ouvrir(w)
    await souffler()
    expect(popup()).toBeNull()
    expect(reponse.status).toBe(200)
  })

  it('ne touche pas aux autres erreurs du LMS', async () => {
    const w = fenetre(json({ exc_type: 'ValidationError' }))
    charger(w)
    const reponse = await ouvrir(w)
    await souffler()
    expect(popup()).toBeNull()
    expect(reponse.status).toBe(417)
  })

  it('n’enveloppe fetch qu’une fois', () => {
    const w = fenetre(json({ message: 'ok' }, 200))
    const nu = w.fetch
    charger(w)
    const enveloppe = w.fetch
    charger(w)
    expect(w.fetch).toBe(enveloppe)
    expect(w.fetch).not.toBe(nu)
  })

  it('laisse parler le refus quand il ne nomme pas la séance', async () => {
    // Sans nom de leçon, noter reviendrait à deviner.
    const w = fenetre(json({ exc_type: 'SeanceInachevee', manques: ['avis'] }))
    charger(w)
    const reponse = await ouvrir(w)
    await souffler()
    expect(popup()).toBeNull()
    expect(reponse.status).toBe(417)
  })
})
