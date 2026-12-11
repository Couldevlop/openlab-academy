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
const ETAT_SEANCE = '/api/method/openlab_academy.entrypoints.avis.etat_de_la_seance'
const ACHEVER = '/api/method/openlab_academy.entrypoints.lms.mark_lesson_progress'

/** L'état que le serveur rendra pour la séance affichée. Les tests du bouton le fixent ; partout
    ailleurs il ne propose aucune suite, pour qu'aucun bouton ne vienne encombrer la page. */
let etatRendu: { travail_acheve: boolean; manques: string[]; suivante: string; titre_suivante: string } = {
  travail_acheve: true,
  manques: [],
  suivante: '',
  titre_suivante: '',
}

/** Ce que rend le depot d'une note. Les tests qui eprouvent l'echec le remplacent ; partout
    ailleurs il reussit, comme le serveur le fait. */
let depotRendu: () => Response = () => new Response(JSON.stringify({ message: 'ok' }), { status: 200 })

function etatParDefaut(): Response {
  return new Response(JSON.stringify({ message: etatRendu }), {
    status: 200,
    headers: { 'content-type': 'application/json' },
  })
}

type Appel = (url: string, init?: RequestInit) => Promise<Response>

interface Fenetre {
  csrf_token?: string
  /** Déclaré comme une fonction, et non comme le type du mock : un `Mock` générique n'est pas
      appelable pour TypeScript, et c'est bien un `fetch` que le script remplace. */
  fetch: Appel
  /** L'espion d'origine : après `charger`, `fetch` est l'enveloppe et n'a plus de `.mock`. */
  espion: ReturnType<typeof vi.fn>
  document: Document
  location: { origin: string; pathname: string; href: string }
}

function json(corps: unknown, statut = 417): Response {
  return new Response(JSON.stringify(corps), {
    status: statut,
    headers: { 'content-type': 'application/json' },
  })
}

// Le refus nomme la séance à noter — la précédente — et non celle qu'on demande à ouvrir.
const PROPOSITIONS = [
  { code: 'sujet', libelle: 'Le sujet m’intéresse et me servira.' },
  { code: 'explications', libelle: 'Les explications sont claires.' },
  { code: 'exemples', libelle: 'Les exemples m’ont aidé.' },
  { code: 'attentes', libelle: 'La leçon correspond à mon attente.' },
  { code: 'rythme', libelle: 'La durée me convient.' },
]
const REFUS = {
  exc_type: 'SeanceInachevee',
  manques: ['avis'],
  lecon: PRECEDENTE,
  titre: '01 · Histoire',
  points: PROPOSITIONS,
}

/** Une fenêtre dont les appels rendent `reponses` dans l'ordre, le dernier valant pour la suite. */
function fenetre(...reponses: Response[]): Fenetre {
  const file = [...reponses]
  const espion = vi.fn(async (url: string) => {
    if (String(url).indexOf(NOTER) !== -1) return depotRendu()
    // Le script demande aussi l'état de la séance au chargement, pour dessiner le bouton. Cet
    // appel répond à part : sans cela il consommerait la file et décalerait tous les autres.
    if (String(url).indexOf(ETAT_SEANCE) !== -1) return etatParDefaut()
    if (String(url).indexOf(ACHEVER) !== -1) return json({ message: null }, 200)
    return file.length > 1 ? (file.shift() as Response) : (file[0] as Response)
  })
  return {
    fetch: espion,
    espion,
    csrf_token: 'jeton-de-session',
    document: globalThis.document,
    location: {
      origin: 'http://lms.localhost:8000',
      pathname: '/lms/courses/agents-ia-i/learn/1-2',
      href: 'http://lms.localhost:8000/lms/courses/agents-ia-i/learn/1-2',
    },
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

function detail(): HTMLElement | null {
  return globalThis.document.querySelector('.ol-avis [data-detail]')
}

function point(code: string): HTMLInputElement | null {
  return globalThis.document.querySelector(`.ol-avis input[data-point="${code}"]`)
}

function valider(): HTMLElement | null {
  return globalThis.document.querySelector('.ol-avis [data-valider]')
}

function depot(w: Fenetre): { headers?: Record<string, string>; body: string } | undefined {
  const appel = w.espion.mock.calls.find((a) => String(a[0]).indexOf(NOTER) !== -1)
  // Le corps envoyé par le script est toujours du JSON sérialisé : le typer ainsi évite d'en
  // demander la stringification par défaut, qui rendrait « [object Object] » sans prévenir.
  return appel?.[1] as { headers?: Record<string, string>; body: string } | undefined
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
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    expect(popup()).not.toBeNull()
    for (let n = 1; n <= 5; n += 1) expect(etoile(n)).not.toBeNull()
  })

  it('ne dépose rien au clic sur une étoile : il déroule les propositions', async () => {
    const w = fenetre(json(REFUS))
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    expect(detail()).toBeNull()
    etoile(4)?.click()
    await souffler()
    expect(detail()).not.toBeNull()
    expect(popup()).not.toBeNull()
    expect(depot(w)).toBeUndefined()
    for (const p of PROPOSITIONS) expect(point(p.code)).not.toBeNull()
  })

  it('se déroule quel que soit le nombre d’étoiles', async () => {
    for (const n of [1, 2, 3, 4, 5]) {
      globalThis.document.body.innerHTML = ''
      const w = fenetre(json(REFUS))
      charger(w)
      void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
      await souffler()
      etoile(n)?.click()
      await souffler()
      expect(detail(), `étoile ${n}`).not.toBeNull()
    }
  })

  it('dépose la note et les cases cochées, rejoue, et rend la réponse à l’appelant', async () => {
    const w = fenetre(json(REFUS), json({ message: { progression: 'Complete' } }, 200))
    charger(w)
    const attendue = ouvrir(w)
    await souffler()
    etoile(4)?.click()
    await souffler()
    point('sujet')?.click()
    point('rythme')?.click()
    valider()?.click()
    await souffler()
    expect(JSON.parse(depot(w)?.body ?? 'null')).toEqual({
      lecon: PRECEDENTE,
      etoiles: 4,
      points: ['sujet', 'rythme'],
    })
    expect((await attendue).status).toBe(200)
    expect(popup()).toBeNull()
  })

  it('annonce chaque case par sa proposition, pas par « on »', async () => {
    // Sans libellé porté sur la case elle-même, un lecteur d’écran annonce la valeur du champ.
    const w = fenetre(json(REFUS))
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    etoile(3)?.click()
    await souffler()
    for (const p of PROPOSITIONS) {
      expect(point(p.code)?.getAttribute('aria-label'), p.code).toBe(p.libelle)
    }
  })

  it('accepte un avis sans aucune case cochée', async () => {
    // Un apprenant qui n'a rien apprécié doit pouvoir le dire : c'est le signal le plus utile.
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    etoile(2)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    expect(JSON.parse(depot(w)?.body ?? 'null')).toEqual({ lecon: PRECEDENTE, etoiles: 2, points: [] })
  })

  it('laisse changer d’étoile avant de valider', async () => {
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    etoile(1)?.click()
    await souffler()
    etoile(5)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    expect(JSON.parse(depot(w)?.body ?? 'null').etoiles).toBe(5)
  })

  it('porte le jeton CSRF de la session sur le dépôt', async () => {
    // Sans lui, Frappe refuse tout POST : le dépôt échouait en silence et l’avis n’arrivait jamais.
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    etoile(5)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    const entetes = depot(w)?.headers as Record<string, string>
    expect(entetes['X-Frappe-CSRF-Token']).toBe('jeton-de-session')
  })

  it('dépose sans jeton quand la page n’en porte pas', async () => {
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    delete w.csrf_token
    charger(w)
    void ouvrir(w) // rejouée par le script : on n'attend pas cette promesse ici
    await souffler()
    etoile(5)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    const entetes = depot(w)?.headers as Record<string, string>
    expect('X-Frappe-CSRF-Token' in entetes).toBe(false)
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

// --- Le bouton « leçon suivante » -------------------------------------------------------------
//
// Le LMS *cache* ce bouton tant que la leçon suivante est verrouillee, et l'apprenant se retrouve
// en bas d'une page sans rien pour avancer : il ne sait pas s'il a fini, ni ce qu'il lui reste.
// Un bouton grisé qui nomme ce qui manque dit les deux.

function bouton(): HTMLButtonElement | null {
  return globalThis.document.querySelector('[data-ol-suivante]')
}

describe('le bouton vers la séance suivante', () => {
  beforeEach(() => {
    globalThis.document.body.innerHTML = ''
    etatRendu = { travail_acheve: true, manques: [], suivante: '', titre_suivante: '' }
  })

  it('est grisé et nomme ce qui manque tant que le travail n’est pas fait', async () => {
    etatRendu = { travail_acheve: false, manques: ['quiz'], suivante: '1-3', titre_suivante: '03 · Le prompting' }
    const w = fenetre(json(REFUS))
    charger(w)
    await souffler()
    await souffler()
    expect(bouton()).not.toBeNull()
    expect(bouton()?.disabled).toBe(true)
    expect(bouton()?.title).toContain('quiz')
  })

  it('est actif quand le travail est fait, et mène à la séance suivante', async () => {
    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '03 · Le prompting' }
    const w = fenetre(json(REFUS))
    charger(w)
    await souffler()
    await souffler()
    expect(bouton()?.disabled).toBe(false)
    bouton()?.click()
    // La navigation attend la validation de la séance en cours : elle n'est plus synchrone.
    await souffler()
    expect(w.location.href).toContain('/learn/1-3')
  })

  it('valide la séance en cours avant d’ouvrir la suivante', async () => {
    // Sans cet appel, rien dans la page ne marque la séance achevée : le LMS n'offre aucun
    // contrôle pour cela, et notre barre est la seule affordance de fin de leçon. L'apprenant
    // restait alors coincé entre deux portes — la séance ne se refermait jamais, donc la
    // suivante ne demandait jamais l'avis, donc le popup ne s'ouvrait pas. Relevé le
    // 9 décembre 2026 sur Agents IA I, séance 02, quiz réussi à 100 %.
    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '03 · Le prompting' }
    const w = fenetre(json(REFUS))
    charger(w)
    await souffler()
    await souffler()
    bouton()?.click()
    await souffler()
    const appel = w.espion.mock.calls.find((a) => String(a[0]).indexOf(ACHEVER) !== -1)
    expect(appel, 'le clic doit valider la séance en cours').toBeDefined()
    const envoye = JSON.parse((appel?.[1] as { body: string }).body) as Record<string, unknown>
    expect(envoye.chapter_number).toBe('1')
    expect(envoye.lesson_number).toBe('2')
    expect(w.location.href).toContain('/learn/1-3')
  })

  it('ouvre la suivante même si la validation échoue, plutôt que de retenir l’apprenant', async () => {
    // Le serveur reste juge : il refusera l'ouverture s'il le faut, et c'est ce refus là qui
    // ouvre le popup. Une erreur de réseau ici ne doit pas immobiliser quelqu'un dont le
    // travail est fait.
    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '' }
    const w = fenetre(json(REFUS))
    const casse = vi.fn(async (url: string) => {
      if (String(url).indexOf(ACHEVER) !== -1) throw new Error('réseau coupé')
      if (String(url).indexOf(ETAT_SEANCE) !== -1) return etatParDefaut()
      return json(REFUS)
    })
    w.fetch = casse
    w.espion = casse
    charger(w)
    await souffler()
    await souffler()
    bouton()?.click()
    await souffler()
    await souffler()
    expect(w.location.href).toContain('/learn/1-3')
  })

  it('ne pose aucun bouton sur la dernière séance', async () => {
    etatRendu = { travail_acheve: true, manques: [], suivante: '', titre_suivante: '' }
    const w = fenetre(json(REFUS))
    charger(w)
    await souffler()
    await souffler()
    expect(bouton()).toBeNull()
  })

  it('nomme le livrable sous le code que le domaine rend vraiment', async () => {
    // `livrable`, et non « devoir » : un libellé qui ne correspond à aucun code laisserait
    // l'apprenant devant le code brut, au moment précis où il cherche ce qui lui manque.
    etatRendu = { travail_acheve: false, manques: ['quiz', 'livrable'], suivante: '1-3', titre_suivante: '' }
    const w = fenetre(json(REFUS))
    charger(w)
    await souffler()
    await souffler()
    expect(bouton()?.title).toContain('le quiz')
    expect(bouton()?.title).toContain('le livrable')
  })

  it('redemande l’état après un envoi, sans attendre un rechargement', async () => {
    // Le gris ne se lève jamais tout seul si l'état n'est demandé qu'au chargement : l'apprenant
    // rend son devoir, voit son bouton rester gris, et croit la séance cassée.
    etatRendu = { travail_acheve: false, manques: ['quiz'], suivante: '1-3', titre_suivante: '' }
    // Une réponse acceptée, et non le refus d'avis : c'est l'envoi lui-même qu'on éprouve ici,
    // pas le popup.
    const w = fenetre(json({ message: 'ok' }, 200))
    charger(w)
    await souffler()
    await souffler()
    expect(bouton()?.disabled).toBe(true)

    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '' }
    await w.fetch('/api/method/lms.lms.doctype.lms_quiz.lms_quiz.quiz_summary', { method: 'POST' })
    await souffler()
    await souffler()
    expect(bouton()?.disabled).toBe(false)
  })

  it('ne demande rien hors d’une page de séance', async () => {
    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '' }
    const w = fenetre(json(REFUS))
    w.location.pathname = '/lms/courses/agents-ia-i'
    charger(w)
    await souffler()
    expect(w.espion.mock.calls.filter((a) => String(a[0]).indexOf(ETAT_SEANCE) !== -1)).toEqual([])
    expect(bouton()).toBeNull()
  })
})

// --- Le refus du verrou, dit à l'apprenant -----------------------------------------------------
//
// Demander une leçon verrouillée ne renvoie aucune erreur : le serveur rend 200 avec `locked: 1` et
// l'adresse où retourner, et l'interface du LMS suit cette adresse sans un mot. L'apprenant tape
// « 1-2 », se retrouve sur « 1-1 », et rien ne lui dit qu'il a été refusé ni pourquoi — il croit
// avoir mal cliqué, ou la plateforme cassée.
//
// Et quand le refus est l'avis, « Plus tard » le laisse sur la leçon refusée, dont le LMS n'a jamais
// reçu le contenu : une page entièrement vide, sans la moindre issue.

const VERROUILLEE = {
  message: { locked: 1, title: '02 · Les modèles de langage', course_title: 'Agents IA I', redirect_to: '1-1' },
}
const INEXISTANTE = {
  message: { locked: 1, not_found: 1, title: 'Lesson not found', course_title: 'Agents IA I', redirect_to: '1-1' },
}

function mot(): HTMLElement | null {
  return globalThis.document.querySelector('[data-ol-mot]')
}

function texte_du_mot(): string {
  return mot()?.textContent ?? ''
}

describe('le refus du verrou, dit à l’apprenant', () => {
  beforeEach(() => {
    globalThis.document.body.innerHTML = ''
    etatRendu = { travail_acheve: true, manques: [], suivante: '', titre_suivante: '' }
  })

  it('dit que la leçon est verrouillée, et la nomme', async () => {
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    expect(mot()).not.toBeNull()
    expect(texte_du_mot()).toContain('02 · Les modèles de langage')
    expect(texte_du_mot()).toContain('verrouillée')
  })

  it('ne prétend pas qu’une leçon inexistante s’ouvrira en travaillant', async () => {
    // Le LMS renvoie `not_found` avec `locked` précisément pour qu'on ne mente pas ici : dire
    // « terminez les leçons précédentes » d'une leçon qui n'existe pas enverrait l'apprenant
    // travailler pour rien.
    const w = fenetre(json(INEXISTANTE, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    expect(mot()).not.toBeNull()
    expect(texte_du_mot()).toContain('n’existe pas')
    expect(texte_du_mot()).not.toContain('verrouillée')
    expect(texte_du_mot()).not.toContain('Lesson not found')
  })

  it('rend la réponse intacte, pour que le LMS fasse son renvoi', async () => {
    // On dit le refus, on ne le remplace pas : le renvoi vers la leçon en cours reste au LMS.
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    const reponse = await ouvrir(w)
    expect(reponse.status).toBe(200)
    expect(await reponse.json()).toEqual(VERROUILLEE)
  })

  it('n’affiche qu’un seul mot quand le LMS redemande la même leçon', async () => {
    // Le LMS lance plusieurs demandes par page : deux mots empilés se recouvriraient.
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    await ouvrir(w)
    await ouvrir(w)
    await souffler()
    expect(globalThis.document.querySelectorAll('[data-ol-mot]').length).toBe(1)
  })

  it('survit au battement qui redessine le bouton', async () => {
    // `poser()` efface la barre du bouton chaque seconde : le mot ne doit pas partir avec elle.
    etatRendu = { travail_acheve: true, manques: [], suivante: '1-3', titre_suivante: '03 · Le prompting' }
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    await souffler()
    expect(mot()).not.toBeNull()
  })

  it('se referme quand l’apprenant le renvoie', async () => {
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    globalThis.document.querySelector<HTMLElement>('[data-ol-mot-fermer]')?.click()
    expect(mot()).toBeNull()
  })

  it('garde le titre en texte, jamais en balisage', async () => {
    const piege = { message: { ...VERROUILLEE.message, title: '<img src=x onerror=alert(1)>' } }
    const w = fenetre(json(piege, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    expect(mot()?.querySelector('img')).toBeNull()
    expect(texte_du_mot()).toContain('<img src=x onerror=alert(1)>')
  })

  it('ne dit rien d’une leçon qui s’ouvre normalement', async () => {
    const w = fenetre(json({ message: { name: 'lecon-01-02', content: '{}' } }, 200))
    charger(w)
    await ouvrir(w)
    await souffler()
    expect(mot()).toBeNull()
  })

  it('n’inspecte pas les réponses des autres appels', async () => {
    // Cloner et lire chaque réponse réussie du LMS coûterait cher pour rien.
    const w = fenetre(json(VERROUILLEE, 200))
    charger(w)
    await w.fetch('/api/method/lms.lms.utils.get_course_outline', { method: 'POST' })
    await souffler()
    expect(mot()).toBeNull()
  })

  it('rend la réponse telle quelle quand le corps n’est pas lisible', async () => {
    const w = fenetre(new Response('pas du json', { status: 200, headers: { 'content-type': 'application/json' } }))
    charger(w)
    const reponse = await ouvrir(w)
    await souffler()
    expect(reponse.status).toBe(200)
    expect(mot()).toBeNull()
  })

  it('après « Plus tard », laisse de quoi noter au lieu d’une page vide', async () => {
    // Le LMS n'a jamais reçu le contenu de la leçon refusée : sans ce mot, l'apprenant reste
    // devant une page blanche, sur une adresse qui ne s'ouvrira jamais.
    const w = fenetre(json(REFUS))
    charger(w)
    void ouvrir(w)
    await souffler()
    globalThis.document.querySelector<HTMLElement>('.ol-avis [data-fermer]')?.click()
    await souffler()
    expect(mot()).not.toBeNull()
    expect(texte_du_mot()).toContain('01 · Histoire')
    expect(globalThis.document.querySelector('[data-ol-mot-noter]')).not.toBeNull()
  })

  it('rouvre les étoiles de la même leçon depuis ce mot', async () => {
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    charger(w)
    void ouvrir(w)
    await souffler()
    globalThis.document.querySelector<HTMLElement>('.ol-avis [data-fermer]')?.click()
    await souffler()
    globalThis.document.querySelector<HTMLElement>('[data-ol-mot-noter]')?.click()
    await souffler()
    expect(popup()).not.toBeNull()
    etoile(5)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    expect(JSON.parse(depot(w)?.body ?? 'null').lecon).toBe(PRECEDENTE)
  })
})

describe('le mot ne doit pas mentir', () => {
  beforeEach(() => {
    globalThis.document.body.innerHTML = ''
    etatRendu = { travail_acheve: true, manques: [], suivante: '', titre_suivante: '' }
    depotRendu = () => new Response(JSON.stringify({ message: 'ok' }), { status: 200 })
  })

  it('ne pose rien quand un second refus arrive sous un popup déjà ouvert', async () => {
    // Le LMS lance plusieurs demandes par page. La seconde trouve le popup ouvert et n'en
    // rouvre pas : ce n'est pas un refus de l'apprenant, et l'annoncer comme tel écrirait
    // « cette page reste vide » sous un popup qu'il est en train de remplir.
    const w = fenetre(json(REFUS))
    charger(w)
    void ouvrir(w)
    await souffler()
    expect(popup()).not.toBeNull()
    void ouvrir(w)
    await souffler()
    expect(mot()).toBeNull()
  })

  it('efface le mot dès que la note est déposée', async () => {
    // Sinon « cette page reste vide » reste affiché au-dessus de la leçon qui vient de s'ouvrir.
    const w = fenetre(json(REFUS), json({ message: 'ok' }, 200))
    charger(w)
    void ouvrir(w)
    await souffler()
    globalThis.document.querySelector<HTMLElement>('.ol-avis [data-fermer]')?.click()
    await souffler()
    expect(mot()).not.toBeNull()
    globalThis.document.querySelector<HTMLElement>('[data-ol-mot-noter]')?.click()
    await souffler()
    etoile(5)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    expect(mot()).toBeNull()
  })

  it('laisse de quoi reprendre quand le dépôt de la note échoue', async () => {
    // Sans cela, l'apprenant retrouve la page blanche sans savoir que rien n'est parti.
    depotRendu = () => json({ exc_type: 'ValidationError' }, 500)
    const w = fenetre(json(REFUS))
    charger(w)
    void ouvrir(w)
    await souffler()
    etoile(3)?.click()
    await souffler()
    valider()?.click()
    await souffler()
    expect(mot()).not.toBeNull()
    expect(globalThis.document.querySelector('[data-ol-mot-noter]')).not.toBeNull()
  })
})
