// Le compte de la personne connectee : en sortir.
import type { Compte, Navigateur } from './ports'

/** Ou l'on retombe apres une deconnexion. Le serveur y mene aussi de lui-meme au chargement suivant
 * (`entrypoints/http.py`) ; l'ecran n'attend pas ce chargement pour quitter l'espace. */
export const PAGE_DE_CONNEXION = '/login'

export class SeDeconnecter {
  constructor(
    private readonly compte: Compte,
    private readonly navigateur: Navigateur,
  ) {}

  /** La session est fermee par le serveur **avant** de quitter l'ecran : si l'appel echoue, on reste
   * ou l'on est et l'erreur est montree, plutot que d'afficher une page de connexion alors que la
   * session court toujours. */
  async executer(): Promise<void> {
    await this.compte.deconnecter()
    this.navigateur.aller(PAGE_DE_CONNEXION)
  }
}
