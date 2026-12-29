// Assemblage des cas d'usage sur leurs ports : c'est tout ce que les écrans connaissent de l'application.
import {
  ComparerVersions,
  ConsulterFile,
  EnregistrerCorrection,
  OuvrirCopie,
  PublierNote,
  ValiderLot,
} from './correction'
import {
  AccorderDelai,
  ConsulterDroits,
  ConsulterIntendance,
  ConsulterResume,
  EnregistrerVersement,
  LienExport,
  OuvrirFiche,
} from './intendance'
import { SeDeconnecter } from './compte'
import { ConsulterChiffres, ConsulterMesParcours, ConsulterTaches, LancerTache } from './espace'
import { ChargerDossier, ChoisirMode, Payer } from './paiement'
import { ConsulterReglagesEffectifs, ConsulterSouffrances } from './pilotage'
import type {
  Compte,
  DepotBrouillons,
  DepotCorrection,
  DepotEspace,
  DepotIntendance,
  DepotPaiement,
  DepotPilotage,
  DepotPromotions,
  DepotRelecture,
  DepotRetour,
  DepotVideos,
  Horloge,
  Navigateur,
  Session,
} from './ports'
import { ChangerDates, ConsulterPromotions } from './promotions'
import { ConsulterRelectures, EnvoyerRelecture, GarderBrouillon, OuvrirRelecture } from './relecture'
import { ConsulterAccuse, ConsulterRetour } from './retour'
import { ConsulterVideos, DeposerVideo } from './videos'

export interface Ports {
  compte: Compte
  correction: DepotCorrection
  relecture: DepotRelecture
  retour: DepotRetour
  paiement: DepotPaiement
  intendance: DepotIntendance
  pilotage: DepotPilotage
  videos: DepotVideos
  espace: DepotEspace
  promotions: DepotPromotions
  session: Session
  navigateur: Navigateur
  brouillons: DepotBrouillons
  horloge: Horloge
}

export function creerCasUsages(p: Ports) {
  return {
    consulterVideos: new ConsulterVideos(p.videos),
    consulterMesParcours: new ConsulterMesParcours(p.espace),
    consulterChiffres: new ConsulterChiffres(p.session, p.relecture, p.correction, p.intendance, p.pilotage, p.videos),
    consulterTaches: new ConsulterTaches(p.espace),
    lancerTache: new LancerTache(p.espace),
    consulterPromotions: new ConsulterPromotions(p.promotions),
    changerDates: new ChangerDates(p.promotions),
    deposerVideo: new DeposerVideo(p.videos),
    consulterFile: new ConsulterFile(p.correction),
    ouvrirCopie: new OuvrirCopie(p.correction),
    enregistrerCorrection: new EnregistrerCorrection(p.correction),
    publierNote: new PublierNote(p.correction),
    validerLot: new ValiderLot(p.correction),
    comparerVersions: new ComparerVersions(p.correction),
    consulterRelectures: new ConsulterRelectures(p.relecture),
    ouvrirRelecture: new OuvrirRelecture(p.relecture, p.brouillons, p.horloge),
    garderBrouillon: new GarderBrouillon(p.brouillons, p.horloge),
    envoyerRelecture: new EnvoyerRelecture(p.relecture, p.brouillons),
    consulterRetour: new ConsulterRetour(p.retour),
    consulterAccuse: new ConsulterAccuse(p.retour),
    chargerDossier: new ChargerDossier(p.paiement, p.horloge),
    choisirMode: new ChoisirMode(p.paiement),
    payer: new Payer(p.paiement, p.navigateur),
    consulterIntendance: new ConsulterIntendance(p.intendance),
    lienExport: new LienExport(p.intendance),
    ouvrirFiche: new OuvrirFiche(p.intendance, p.horloge),
    enregistrerVersement: new EnregistrerVersement(p.intendance, p.horloge),
    accorderDelai: new AccorderDelai(p.intendance, p.horloge),
    seDeconnecter: new SeDeconnecter(p.compte, p.navigateur),
    consulterResume: new ConsulterResume(p.intendance),
    consulterDroits: new ConsulterDroits(p.session),
    consulterSouffrances: new ConsulterSouffrances(p.pilotage),
    consulterReglagesEffectifs: new ConsulterReglagesEffectifs(p.pilotage),
  }
}

export type CasUsages = ReturnType<typeof creerCasUsages>
