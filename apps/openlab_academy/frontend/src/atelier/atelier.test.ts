/* L'atelier de code, côté fonctions pures. Comme pour carnet.js, le fichier est servi tel quel au
 * navigateur : il est chargé ici dans une portée à nous, et ce qu'il expose pour les tests est
 * vérifié sans navigateur. */
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { runInNewContext } from 'node:vm'
import { describe, expect, it } from 'vitest'

type Fichier = { nom: string }
type Module = { aDesTests: (fichiers: Fichier[]) => boolean }

const SOURCE = resolve(process.cwd(), '../openlab_academy/public/atelier/atelier.js')

function charger(): Module {
  // le module s'accroche à `globalThis` ; on lui en donne un à lui, avec le strict minimum de DOM
  const portee: Record<string, unknown> = {
    document: { addEventListener: () => {}, readyState: 'loading' },
    window: {},
  }
  runInNewContext(readFileSync(SOURCE, 'utf8'), portee)
  const expose = portee.Atelier as Module | undefined
  if (!expose) throw new Error("atelier.js n'a rien exposé")
  return expose
}

const Atelier = charger()

describe("le bouton des tests ne s'allume que s'il y a des tests", () => {
  it('reconnaît un dossier tests à la racine du dépôt', () => {
    expect(Atelier.aDesTests([{ nom: 'recouvrement/outils.py' }, { nom: 'tests/test_outils.py' }])).toBe(true)
  })

  it("reconnaît un dossier tests sous le dossier de tête d'une archive", () => {
    expect(Atelier.aDesTests([{ nom: 'carnet-seance-08/tests/test_etat.py' }])).toBe(true)
  })

  it("dit non quand le dépôt n'a aucun test, comme les carnets des séances 2 et 3", () => {
    expect(
      Atelier.aDesTests([
        { nom: 'carnet-seance-03/LISEZMOI.md' },
        { nom: 'carnet-seance-03/data/factures_fictives.csv' },
        { nom: 'carnet-seance-03/seance-03.ipynb' },
      ]),
    ).toBe(false)
  })

  it('ne prend pas un fichier nommé tests.py pour un dossier de tests', () => {
    expect(Atelier.aDesTests([{ nom: 'depot/tests.py' }])).toBe(false)
  })

  it('ne prend pas un fichier de données rangé dans tests pour un test', () => {
    expect(Atelier.aDesTests([{ nom: 'depot/tests/cas.csv' }])).toBe(false)
  })

  it('accepte une liste vide sans rien casser', () => {
    expect(Atelier.aDesTests([])).toBe(false)
  })
})
