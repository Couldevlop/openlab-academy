import { describe, expect, it } from 'vitest'
import {
  TAILLE_MAX_O,
  adresseSure,
  compter,
  filtrer,
  libelleEtat,
  manquantes,
  parOrdreDUrgence,
  tropLourd,
  type ParcoursVideos,
} from './videos'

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

describe('le décompte', () => {
  it('sépare ce qui est en ligne, à vérifier et manquant', () => {
    const liste = [parcours('19-a', ['posee', 'deposee', 'manquante']), parcours('20-b', ['manquante'])]
    expect(compter(liste)).toEqual({ total: 4, enLigne: 1, aVerifier: 1, manquantes: 2 })
  })
})

describe('le filtre', () => {
  const liste = [
    { ...parcours('19-agents', ['posee', 'manquante']), titre: 'Agents IA I' },
    { ...parcours('09-initiation', ['manquante']), titre: "Initiation à l'IA" },
  ]

  it('sans critère, rend tout', () => {
    expect(filtrer(liste, '', 'toutes')).toEqual(liste)
  })

  it('par état : ne garde que les lignes de cet état, et retire les parcours vides', () => {
    const vu = filtrer(liste, '', 'posee')
    expect(vu.map((p) => p.dossier)).toEqual(['19-agents'])
    expect(vu[0]!.videos.map((v) => v.etat)).toEqual(['posee'])
  })

  it('« à faire » réunit les manquantes et les déposées non jouées', () => {
    const avec = [parcours('19-a', ['posee', 'deposee', 'manquante'])]
    expect(filtrer(avec, '', 'a_faire')[0]!.videos.map((v) => v.etat)).toEqual(['deposee', 'manquante'])
  })

  it('la recherche ignore casse et accents, sur le parcours entier ou sur une séance', () => {
    expect(filtrer(liste, '  INITIATION a l’ia ', 'toutes').map((p) => p.dossier)).toEqual(['09-initiation'])
    expect(filtrer(liste, 'agents ia', 'toutes')[0]!.videos).toHaveLength(2)
    const parSeance = filtrer(liste, 'S1', 'toutes')
    expect(parSeance.map((p) => p.dossier)).toEqual(['19-agents'])
    expect(parSeance[0]!.videos.map((v) => v.titre)).toEqual(['s1'])
  })

  it('ne modifie pas la liste reçue', () => {
    filtrer(liste, '', 'posee')
    expect(liste[0]!.videos).toHaveLength(2)
  })
})

describe('la taille d’un film', () => {
  it('au-delà de la limite du serveur, le film est refusé avant l’envoi', () => {
    expect(TAILLE_MAX_O).toBe(50 * 1024 * 1024)
    expect(tropLourd(TAILLE_MAX_O)).toBe(false)
    expect(tropLourd(TAILLE_MAX_O + 1)).toBe(true)
  })
})

describe('le lien « Voir »', () => {
  it('ne garde qu’une vidéo du site ou une adresse https', () => {
    expect(adresseSure('/files/videos/19-a/intro.mp4')).toBe('/files/videos/19-a/intro.mp4')
    expect(adresseSure('https://exemple.org/v.mp4')).toBe('https://exemple.org/v.mp4')
    expect(adresseSure('javascript:alert(1)')).toBe('')
    expect(adresseSure('http://exemple.org/v.mp4')).toBe('')
    expect(adresseSure('//autre.site/v.mp4')).toBe('')
    expect(adresseSure('/files/videos/../../x')).toBe('')
  })
})
