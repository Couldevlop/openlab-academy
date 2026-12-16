// Droits de la session, posés sur la page par le serveur (www/espace.py) : ils décident seulement des liens affichés,
// l'API refuse elle-même tout rôle non habilité. Absents ou malformés : aucun écran d'agent.
import * as z from 'zod/mini'
import type { Droits, Session } from '../../application/ports'

const AUCUN: Droits = {
  intendance: false,
  finances: false,
  pilotage: false,
  videos: false,
  administration: false,
  paiements: [],
}
const schema = z.object({
  intendance: z.boolean(),
  finances: z.boolean(),
  pilotage: z.boolean(),
  // Optionnel, et c'est voulu : une page rendue avant l'ecran des videos ne le porte pas, et le
  // reste des droits doit continuer a etre lu. L'objet est reconstruit champ par champ plus bas,
  // si bien qu'un droit oublie ici disparait sans un mot — c'est ce qui est arrive a celui-ci.
  videos: z.optional(z.boolean()),
  administration: z.optional(z.boolean()),
  paiements: z.optional(z.array(z.object({ cours: z.string(), titre: z.string() }))),
})

export function sessionSur(lire: () => unknown): Session {
  return {
    droits() {
      const lu = schema.safeParse(lire())
      return lu.success
        ? {
            intendance: lu.data.intendance,
            finances: lu.data.finances,
            pilotage: lu.data.pilotage,
            videos: lu.data.videos ?? false,
            administration: lu.data.administration ?? false,
            paiements: (lu.data.paiements ?? []).map((p) => ({ cours: p.cours, titre: p.titre })),
          }
        : AUCUN
    },
  }
}
