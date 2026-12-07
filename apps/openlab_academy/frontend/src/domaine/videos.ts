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
