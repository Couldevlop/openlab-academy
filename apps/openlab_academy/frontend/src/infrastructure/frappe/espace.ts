// Adaptateur de l'accueil et de l'administration générale : API `espace_api`.
import * as z from 'zod/mini'
import type { DepotEspace } from '../../application/ports'
import type { EtatTaches, ParcoursSuivi } from '../../domaine/accueil'
import type { ClientFrappe } from './client'

export const RACINE_ESPACE = 'openlab_academy.entrypoints.espace_api.'

const schemaParcours: z.ZodMiniType<ParcoursSuivi[]> = z.array(
  z.object({ cours: z.string(), titre: z.string(), progression: z.number(), lien: z.string() }),
)

const schemaTaches: z.ZodMiniType<EtatTaches> = z.object({
  planificateur_actif: z.boolean(),
  taches: z.array(
    z.object({
      methode: z.string(),
      libelle: z.string(),
      role: z.string(),
      frequence: z.string(),
      active: z.boolean(),
      dernier_passage: z.string(),
      prochain_passage: z.string(),
      statut: z.string(),
    }),
  ),
})

const schemaLancement = z.object({ en_file: z.boolean() })

export class DepotEspaceFrappe implements DepotEspace {
  constructor(private readonly client: ClientFrappe) {}

  mesParcours() {
    return this.client.lire('mes_parcours', undefined, schemaParcours)
  }

  taches() {
    return this.client.lire('taches', undefined, schemaTaches)
  }

  lancerTache(methode: string) {
    return this.client.ecrire('lancer_tache', { methode }, schemaLancement)
  }
}
