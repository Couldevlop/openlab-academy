import { describe, expect, it } from 'vitest'
import { libelleEtat, manquantes, parOrdreDUrgence, type ParcoursVideos } from './videos'

function parcours(dossier: string, etats: Array<'posee' | 'deposee' | 'manquante'>): ParcoursVideos {
  return {
    dossier,
    titre: dossier,
    publie: true,
    videos: etats.map((etat, rang) => ({
      seance: String(rang).padStart(2, '0'),
      titre: `s${rang}`,
      chemin: `${dossier}/s0${rang}-intro.mp4`,
      etat,
      adresse: etat === 'posee' ? '/files/x.mp4' : '',
    })),
  }
}

describe('les états d’une vidéo', () => {
  it('se lisent en toutes lettres', () => {
    expect(libelleEtat('posee')).toBe('En ligne')
    expect(libelleEtat('deposee')).toBe('Déposée, non jouée')
    expect(libelleEtat('manquante')).toBe('Manquante')
  })
})

describe('ce qui reste à faire', () => {
  it('ne compte que les vidéos manquantes', () => {
    expect(manquantes(parcours('19-a', ['posee', 'deposee', 'manquante']))).toBe(1)
  })

  it('met devant le parcours qui en manque le plus', () => {
    const peu = parcours('19-a', ['posee', 'manquante'])
    const beaucoup = parcours('20-b', ['manquante', 'manquante', 'manquante'])
    expect(parOrdreDUrgence([peu, beaucoup]).map((p) => p.dossier)).toEqual(['20-b', '19-a'])
  })

  it('ne modifie pas la liste reçue', () => {
    const liste = [parcours('19-a', ['posee']), parcours('20-b', ['manquante'])]
    parOrdreDUrgence(liste)
    expect(liste.map((p) => p.dossier)).toEqual(['19-a', '20-b'])
  })
})
