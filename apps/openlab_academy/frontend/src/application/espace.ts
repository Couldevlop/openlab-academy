// Cas d'usage de l'accueil (chiffres du jour, parcours suivis) et de l'administration générale (tâches planifiées).
//
// Chaque chiffre n'est demandé que si la session ouvre l'écran qui le porte : un appel refusé ferait une erreur 403
// pour rien, et un chiffre qui ne vient pas ne doit jamais empêcher les autres de s'afficher.
import { aFaire } from '../domaine/relecture'
import { compter } from '../domaine/videos'
import { ErreurDepot } from './erreurs'
import type {
  DepotCorrection,
  DepotEspace,
  DepotIntendance,
  DepotPilotage,
  DepotRelecture,
  DepotVideos,
  Session,
} from './ports'

export interface Chiffre {
  cle: 'relectures' | 'copies' | 'retards' | 'souffrances' | 'videos'
  valeur: number
  libelle: string
  /** Nom de la route qui montre le détail. */
  route: string
}

export class ConsulterMesParcours {
  constructor(private readonly depot: DepotEspace) {}

  executer() {
    return this.depot.mesParcours()
  }
}

export class ConsulterChiffres {
  constructor(
    private readonly session: Session,
    private readonly relecture: DepotRelecture,
    private readonly correction: DepotCorrection,
    private readonly intendance: DepotIntendance,
    private readonly pilotage: DepotPilotage,
    private readonly videos: DepotVideos,
  ) {}

  /** Tous les chiffres obtenus, dans un ordre fixe. `auFil` reçoit chacun dès qu'il arrive : l'inventaire des
   * vidéos prend des secondes, et les autres n'ont pas à l'attendre. */
  async executer(auFil?: (chiffre: Chiffre) => void): Promise<Chiffre[]> {
    const droits = this.session.droits()
    const demandes: Array<Promise<Chiffre>> = [
      sur(() => this.relecture.mesRelectures()).then((l) => ({
        cle: 'relectures' as const,
        valeur: l.filter((r) => aFaire(r.statut)).length,
        libelle: 'relectures à faire',
        route: 'relecture',
      })),
      sur(() => this.correction.file()).then((f) => ({
        cle: 'copies' as const,
        valeur: f.copies.length,
        libelle: 'copies à corriger',
        route: 'correcteur',
      })),
    ]
    if (droits.finances)
      demandes.push(
        sur(() => this.intendance.resume()).then((r) => ({
          cle: 'retards' as const,
          valeur: r.retards,
          libelle: 'apprenants en retard de paiement',
          route: 'intendance',
        })),
      )
    if (droits.pilotage)
      demandes.push(
        sur(() => this.pilotage.souffrances()).then((l) => ({
          cle: 'souffrances' as const,
          valeur: l.length,
          libelle: 'copies en souffrance',
          route: 'pilotage',
        })),
      )
    if (droits.videos)
      demandes.push(
        sur(() => this.videos.inventaire()).then((l) => ({
          cle: 'videos' as const,
          valeur: compter(l).manquantes,
          libelle: 'vidéos manquantes',
          route: 'videos',
        })),
      )
    const issues = await Promise.allSettled(demandes.map((d) => d.then((c) => (auFil?.(c), c))))
    return issues.flatMap((i) => (i.status === 'fulfilled' ? [i.value] : []))
  }
}

/** Appel de dépôt dont l'échec, même synchrone, devient une promesse rejetée : un chiffre en panne ne fait jamais
 * tomber les autres. */
function sur<T>(appel: () => Promise<T>): Promise<T> {
  return Promise.resolve().then(appel)
}

export class ConsulterTaches {
  constructor(private readonly depot: DepotEspace) {}

  executer() {
    return this.depot.taches()
  }
}

export class LancerTache {
  constructor(private readonly depot: DepotEspace) {}

  executer(methode: string) {
    if (!methode.trim()) return Promise.reject(new ErreurDepot('refus', ['Choisissez la tâche à lancer.']))
    return this.depot.lancerTache(methode)
  }
}
