// Cas d'usage de l'écran des vidéos (administrateur) : l'inventaire, et le dépôt d'un film.
// Le serveur contrôle le rôle à chaque appel, et c'est lui qui décide du chemin du fichier :
// l'écran n'envoie qu'un parcours et une séance. Ce qui se décide ici est ce qui ne vaut pas un
// aller-retour — un envoi vide, une séance absente.
import { ErreurDepot } from './erreurs'
import type { DepotVideos } from './ports'

export class ConsulterVideos {
  constructor(private readonly depot: DepotVideos) {}

  executer() {
    return this.depot.inventaire()
  }
}

export class DeposerVideo {
  constructor(private readonly depot: DepotVideos) {}

  /** `seance` vide désigne l'introduction du parcours, qui se pose sur la carte et non sur une leçon. */
  executer(dossier: string, seance: string, fichier: File) {
    if (!dossier.trim()) {
      return Promise.reject(new ErreurDepot('refus', ['Indiquez le parcours.']))
    }
    if (!fichier || fichier.size === 0) {
      return Promise.reject(new ErreurDepot('refus', ['Choisissez un fichier vidéo.']))
    }
    return this.depot.deposer(dossier.trim(), seance.trim(), fichier)
  }
}
