import { describe, expect, it } from 'vitest'
import { RUBRIQUES, aReprendre, lienInterne, salutation, statutTache, type ParcoursSuivi } from './accueil'

const p = (cours: string, progression: number): ParcoursSuivi => ({
  cours,
  titre: cours,
  progression,
  lien: `/lms/courses/${cours}`,
})

describe('la salutation', () => {
  it('suit l’heure du poste', () => {
    expect(salutation(new Date(2026, 11, 16, 9))).toBe('Bonjour')
    expect(salutation(new Date(2026, 11, 16, 19))).toBe('Bonsoir')
    expect(salutation(new Date(2026, 11, 16, 3))).toBe('Bonsoir')
  })
})

describe('le parcours à reprendre', () => {
  it('est le plus récent qui n’est pas fini', () => {
    expect(aReprendre([p('fini', 100), p('a', 30), p('b', 10)])?.cours).toBe('a')
  })

  it('un parcours entamé passe devant une inscription plus récente jamais ouverte', () => {
    expect(aReprendre([p('neuf', 0), p('entame', 50)])?.cours).toBe('entame')
    expect(aReprendre([p('neuf', 0), p('vieux', 0)])?.cours).toBe('neuf')
  })

  it('aucun quand tout est fini ou qu’il n’y a rien', () => {
    expect(aReprendre([p('fini', 100)])).toBeNull()
    expect(aReprendre([])).toBeNull()
  })
})

describe('un lien venu du serveur', () => {
  it('reste sur le site', () => {
    expect(lienInterne('/lms/courses/x/learn/1-2')).toBe('/lms/courses/x/learn/1-2')
  })

  it('n’emmène jamais ailleurs ni n’exécute rien', () => {
    for (const intrus of ['//evil.example/x', 'https://evil.example', 'javascript:alert(1)', '/lms/\\evil', ''])
      expect(lienInterne(intrus)).toBe('/lms')
  })
})

describe('le statut d’une tâche', () => {
  it('se lit en toutes lettres, et un statut inconnu n’est pas une réussite', () => {
    expect(statutTache('reussie').ton).toBe('succes')
    expect(statutTache('echec').ton).toBe('erreur')
    expect(statutTache('inattendu').libelle).toBe('État inconnu')
  })
})

describe('les rubriques de l’administration', () => {
  it('ne mènent qu’au bureau du site, chacune une fois', () => {
    const liens = RUBRIQUES.flatMap((r) => r.entrees.map((e) => e.href))
    expect(liens.every((l) => /^\/app\/[a-z0-9-]+$/.test(l))).toBe(true)
    expect(new Set(liens).size).toBe(liens.length)
  })

  it('couvrent les trois réglages de l’académie', () => {
    const liens = RUBRIQUES.flatMap((r) => r.entrees.map((e) => e.href))
    for (const r of ['reglages-openlab-academy', 'reglages-evaluation-openlab', 'reglages-paiement-openlab'])
      expect(liens).toContain(`/app/${r}`)
  })
})
