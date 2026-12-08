// Adaptateur de l'écran des vidéos. L'inventaire passe par le client commun ; le dépôt ne le peut
// pas, parce qu'un fichier ne se transporte pas en JSON : il part en multipart, par `fetch`, avec
// le jeton CSRF de la page.
//
// Ce que l'écran envoie tient en trois valeurs : le parcours, la séance, le fichier. Le nom du
// fichier n'est pas transmis comme une destination — le serveur déduit le chemin de la séance, et
// n'écrit que là. Une destination venue du navigateur serait une écriture arbitraire dans un
// dossier servi publiquement.
import * as z from 'zod/mini'
import type { DepotVideos } from '../../application/ports'
import type { ParcoursVideos } from '../../domaine/videos'
import { type ClientFrappe, erreurDepuis } from './client'

export const RACINE_VIDEOS = 'openlab_academy.entrypoints.videos_api.'

const schemaLigne = z.object({
  seance: z.string(),
  titre: z.string(),
  chemin: z.string(),
  etat: z.enum(['posee', 'deposee', 'manquante']),
  adresse: z.string(),
})

export const schemaInventaire: z.ZodMiniType<ParcoursVideos[]> = z.array(
  z.object({ dossier: z.string(), titre: z.string(), publie: z.boolean(), videos: z.array(schemaLigne) }),
)

const schemaDepot = z.object({ chemin: z.string(), adresse: z.string() })

/** Messages lisibles d'un refus de Frappe : `_server_messages` est une chaîne JSON de chaînes JSON.
 * Chacune est lue pour elle-même : une entrée malformée n'efface pas les autres, et un refus sans
 * message lisible redevient une erreur générique plutôt qu'une alerte vide. */
export function messagesDe(brut: Record<string, unknown>): string[] {
  let enveloppes: unknown
  try {
    enveloppes = typeof brut._server_messages === 'string' ? JSON.parse(brut._server_messages) : []
  } catch {
    return []
  }
  if (!Array.isArray(enveloppes)) return []
  const textes: string[] = []
  for (const enveloppe of enveloppes) {
    try {
      const objet = typeof enveloppe === 'string' ? JSON.parse(enveloppe) : enveloppe
      const message = (objet as { message?: unknown })?.message
      if (typeof message === 'string' && message) textes.push(message)
    } catch {
      if (typeof enveloppe === 'string' && enveloppe) textes.push(enveloppe)
    }
  }
  return textes
}

export class DepotVideosFrappe implements DepotVideos {
  constructor(
    private readonly client: ClientFrappe,
    private readonly envoyer: typeof fetch = (...a: Parameters<typeof fetch>) => fetch(...a),
    private readonly jeton: () => string = () => window.csrf_token ?? '',
  ) {}

  inventaire() {
    return this.client.lire('inventaire', undefined, schemaInventaire)
  }

  async deposer(dossier: string, seance: string, fichier: File) {
    const corps = new FormData()
    corps.append('dossier', dossier)
    corps.append('seance', seance)
    corps.append('fichier', fichier)
    let reponse: Response
    try {
      reponse = await this.envoyer(`/api/method/${RACINE_VIDEOS}deposer`, {
        method: 'POST',
        body: corps,
        headers: { 'X-Frappe-CSRF-Token': this.jeton() },
      })
    } catch {
      throw erreurDepuis({})
    }
    const lu: unknown = await reponse.json().catch(() => ({}))
    if (!reponse.ok) {
      const brut = (lu ?? {}) as Record<string, unknown>
      throw erreurDepuis({ status: reponse.status, exc_type: brut.exc_type, messages: messagesDe(brut) })
    }
    const message = (lu as { message?: unknown })?.message
    const valide = schemaDepot.safeParse(message)
    if (!valide.success) throw erreurDepuis({})
    return valide.data
  }
}
