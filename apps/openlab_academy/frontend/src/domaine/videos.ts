// Les vidéos d'un parcours, vues de l'écran d'administration : réponse de videos_api.inventaire.
// Rien n'est décidé ici que le serveur ne décide déjà ; ce module nomme les états pour l'affichage,
// et range les lignes pour que celles qui demandent une action se voient en premier.

/** Les trois états d'une vidéo, tels que le serveur les rend. */
export type EtatVideo = 'posee' | 'deposee' | 'manquante'

export interface LigneVideo {
  /** « 03 », « jalon », ou vide pour l'introduction du parcours. */
  seance: string
  titre: string
  /** Le chemin que le serveur écrira : 19-agents-ia-comprendre/s03-intro.mp4 */
  chemin: string
  etat: EtatVideo
  /** Ce que la leçon joue aujourd'hui, vide si elle ne joue rien. */
  adresse: string
}

export interface ParcoursVideos {
  /** Le dossier des vidéos, qui est le nom du fichier de parcours. */
  dossier: string
  titre: string
  publie: boolean
  videos: LigneVideo[]
}

const LIBELLES: Record<EtatVideo, string> = {
  posee: 'En ligne',
  deposee: 'Déposée, non jouée',
  manquante: 'Manquante',
}

export function libelleEtat(etat: EtatVideo): string {
  return LIBELLES[etat]
}

/** Le nombre de vidéos qui manquent : c'est le seul chiffre qui demande une action. */
export function manquantes(parcours: ParcoursVideos): number {
  return parcours.videos.filter((v) => v.etat === 'manquante').length
}

/** Les parcours qui ont le plus à faire d'abord ; à égalité, l'ordre du catalogue. */
export function parOrdreDUrgence(liste: ParcoursVideos[]): ParcoursVideos[] {
  return [...liste].sort((a, b) => manquantes(b) - manquantes(a))
}

/** Ce que l'écran compte en tête : la part en ligne, ce qui attend une vérification, ce qui manque. */
export interface Decompte {
  total: number
  enLigne: number
  aVerifier: number
  manquantes: number
}

export function compter(liste: ParcoursVideos[]): Decompte {
  const videos = liste.flatMap((p) => p.videos)
  return {
    total: videos.length,
    enLigne: videos.filter((v) => v.etat === 'posee').length,
    aVerifier: videos.filter((v) => v.etat === 'deposee').length,
    manquantes: videos.filter((v) => v.etat === 'manquante').length,
  }
}

/** « à faire » : tout ce qui n'est pas encore joué par une leçon. */
export type FiltreEtat = 'toutes' | 'a_faire' | EtatVideo

/** Casse, accents, apostrophes et espaces en trop n'ont pas d'importance dans une recherche. */
function normaliser(texte: string): string {
  return texte
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .replace(/[’‘`]/g, "'")
    .replace(/\s+/g, ' ')
    .trim()
    .toLowerCase()
}

function retenue(etat: EtatVideo, filtre: FiltreEtat): boolean {
  if (filtre === 'toutes') return true
  if (filtre === 'a_faire') return etat !== 'posee'
  return etat === filtre
}

/**
 * Les parcours et les lignes à montrer. Une recherche qui nomme le parcours garde toutes ses séances ;
 * sinon elle cherche dans le titre des séances. Un parcours sans ligne retenue disparaît.
 */
export function filtrer(liste: ParcoursVideos[], recherche: string, etat: FiltreEtat): ParcoursVideos[] {
  const cherche = normaliser(recherche)
  return liste.flatMap((p) => {
    const parcoursTrouve = !cherche || normaliser(p.titre).includes(cherche) || p.dossier.includes(cherche)
    const videos = p.videos.filter(
      (v) => retenue(v.etat, etat) && (parcoursTrouve || normaliser(v.titre).includes(cherche)),
    )
    return videos.length ? [{ ...p, videos }] : []
  })
}

/** La limite du serveur (domain/videos.py) : au-delà, le film se dépose par le disque. */
export const TAILLE_MAX_O = 50 * 1024 * 1024

export function tropLourd(octets: number): boolean {
  return octets > TAILLE_MAX_O
}

/**
 * L'adresse du lien « Voir », ou rien : une vidéo servie par le site, ou une adresse https. Le serveur
 * ne rend que cela, mais la valeur finit dans un `href`, où `javascript:` s'exécuterait (OWASP A03).
 */
export function adresseSure(adresse: string): string {
  if (/^\/files\/videos\/[A-Za-z0-9._/-]+$/.test(adresse) && !adresse.includes('..')) return adresse
  return /^https:\/\/[^\s]+$/i.test(adresse) ? adresse : ''
}
