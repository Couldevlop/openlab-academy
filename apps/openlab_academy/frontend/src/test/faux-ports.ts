// Faux ports en mémoire pour tester cas d'usage et écrans sans réseau ni stockage réel.
import { vi } from 'vitest'
import { creerCasUsages, type Ports } from '../application/cas-usages'
import type {
  DepotBrouillons,
  DepotCorrection,
  DepotEspace,
  DepotIntendance,
  DepotPaiement,
  DepotPilotage,
  DepotPromotions,
  DepotVideos,
  DepotRelecture,
  DepotRetour,
  Horloge,
  Compte,
  Navigateur,
  Session,
} from '../application/ports'
import type { Brouillon } from '../domaine/relecture'

export const MAINTENANT = new Date('2026-11-03T10:00:00Z')

export function fauxDepotCorrection() {
  return {
    file: vi.fn<DepotCorrection['file']>(),
    copie: vi.fn<DepotCorrection['copie']>(),
    corriger: vi.fn<DepotCorrection['corriger']>(async () => undefined),
    publier: vi.fn<DepotCorrection['publier']>(),
    validerLot: vi.fn<DepotCorrection['validerLot']>(),
    versionPrecedente: vi.fn<DepotCorrection['versionPrecedente']>(),
  } satisfies DepotCorrection
}

export function fauxDepotRelecture() {
  return {
    mesRelectures: vi.fn<DepotRelecture['mesRelectures']>(async () => []),
    relecture: vi.fn<DepotRelecture['relecture']>(),
    enregistrer: vi.fn<DepotRelecture['enregistrer']>(async () => undefined),
  } satisfies DepotRelecture
}

export function fauxDepotRetour() {
  return {
    monRetour: vi.fn<DepotRetour['monRetour']>(),
    accuse: vi.fn<DepotRetour['accuse']>(),
  } satisfies DepotRetour
}

export function fauxDepotPaiement() {
  return {
    monDossier: vi.fn<DepotPaiement['monDossier']>(),
    choisirMode: vi.fn<DepotPaiement['choisirMode']>(),
    payer: vi.fn<DepotPaiement['payer']>(),
  } satisfies DepotPaiement
}

export function fauxDepotIntendance() {
  return {
    intendance: vi.fn<DepotIntendance['intendance']>(),
    fiche: vi.fn<DepotIntendance['fiche']>(),
    enregistrerVersement: vi.fn<DepotIntendance['enregistrerVersement']>(async () => undefined),
    accorderDelai: vi.fn<DepotIntendance['accorderDelai']>(async () => undefined),
    lienExport: vi.fn<DepotIntendance['lienExport']>(() => '/export'),
    resume: vi.fn<DepotIntendance['resume']>(),
  } satisfies DepotIntendance
}

export function fauxDepotPilotage() {
  return {
    souffrances: vi.fn<DepotPilotage['souffrances']>(async () => []),
    reglagesEffectifs: vi.fn<DepotPilotage['reglagesEffectifs']>(),
  } satisfies DepotPilotage
}

/** Vidéos : inventaire vide et dépôt retenu, pour que l'écran s'éprouve sans réseau. */
export function fauxDepotVideos() {
  return {
    inventaire: vi.fn<DepotVideos['inventaire']>(async () => []),
    deposer: vi.fn<DepotVideos['deposer']>(async () => ({ chemin: '19-a/s03-intro.mp4', adresse: '/files/x.mp4' })),
  } satisfies DepotVideos
}

/** Espace : aucun parcours suivi, aucune tâche, lancement accepté. */
export function fauxDepotEspace() {
  return {
    mesParcours: vi.fn<DepotEspace['mesParcours']>(async () => []),
    taches: vi.fn<DepotEspace['taches']>(async () => ({ planificateur_actif: true, taches: [] })),
    lancerTache: vi.fn<DepotEspace['lancerTache']>(async () => ({ en_file: true })),
  } satisfies DepotEspace
}

/** Promotions : aucune publiée ; un changement de dates est accepté tel quel. */
export function fauxDepotPromotions() {
  return {
    promotions: vi.fn<DepotPromotions['promotions']>(async () => []),
    changerDates: vi.fn<DepotPromotions['changerDates']>(async (nom, debut, fin) => ({
      nom,
      titre: nom,
      debut,
      fin,
      acces_libre: false,
      inscrits: 0,
    })),
  } satisfies DepotPromotions
}

/** Session sans droit d'agent, sauf mention contraire. */
export function fausseSession() {
  return {
    droits: vi.fn<Session['droits']>(() => ({ intendance: false, finances: false, pilotage: false })),
  } satisfies Session
}

/** Compte de la session : la sortie, retenue au lieu d'être faite. */
export function fauxCompte() {
  return { deconnecter: vi.fn<Compte['deconnecter']>(async () => undefined) } satisfies Compte
}

/** Navigation retenue au lieu d'être suivie. */
export function fauxNavigateur() {
  return { aller: vi.fn<Navigateur['aller']>() } satisfies Navigateur
}

/** Brouillons gardés dans une table en mémoire, comme sur l'appareil. */
export class FauxBrouillons implements DepotBrouillons {
  readonly table = new Map<string, Brouillon>()

  lire(relecture: string): Brouillon | null {
    return this.table.get(relecture) ?? null
  }

  garder(relecture: string, brouillon: Brouillon): void {
    this.table.set(relecture, brouillon)
  }

  oublier(relecture: string): void {
    this.table.delete(relecture)
  }
}

export const horlogeFixe = (date = MAINTENANT): Horloge => ({ maintenant: () => date })

export function fauxPorts() {
  return {
    correction: fauxDepotCorrection(),
    relecture: fauxDepotRelecture(),
    retour: fauxDepotRetour(),
    paiement: fauxDepotPaiement(),
    intendance: fauxDepotIntendance(),
    pilotage: fauxDepotPilotage(),
    videos: fauxDepotVideos(),
    espace: fauxDepotEspace(),
    promotions: fauxDepotPromotions(),
    compte: fauxCompte(),
    session: fausseSession(),
    navigateur: fauxNavigateur(),
    brouillons: new FauxBrouillons(),
    horloge: horlogeFixe(),
  } satisfies Ports
}

export type FauxPorts = ReturnType<typeof fauxPorts>

/** Faux ports et cas d'usage réels branchés dessus. */
export function fauxCasUsages(ports: FauxPorts = fauxPorts()) {
  return { ports, cas: creerCasUsages(ports) }
}
