// Ports des cas d'usage : ce que l'application attend du monde extérieur (API d'évaluation, appareil, horloge).
// Les adaptateurs (infrastructure) les implémentent ; un échec d'appel est une ErreurDepot.
import type { Promotion } from '../domaine/promotions'
import type { ChargeCorrection, FileCorrection, ResultatLot, VersionTexte, VueCopie } from '../domaine/correction'
import type { Brouillon, ResumeRelecture, SaisieRelecture, VueRelecture } from '../domaine/relecture'
import type { FicheIntendance, MoyenConstate, ResumeFinances, VueIntendance } from '../domaine/intendance'
import type { DossierPaiement, Mode, MonPaiement } from '../domaine/paiement'
import type { CopieEnSouffrance, ReglagesEffectifs } from '../domaine/pilotage'
import type { AccuseDepot, Retour } from '../domaine/retour'
import type { EtatTaches, ParcoursSuivi } from '../domaine/accueil'
import type { ParcoursVideos } from '../domaine/videos'

export interface DepotCorrection {
  file(exercice?: string): Promise<FileCorrection>
  copie(copie: string): Promise<VueCopie>
  corriger(charge: ChargeCorrection): Promise<void>
  /** Publie la note enregistrée ; rend la note publiée. */
  publier(copie: string): Promise<number>
  validerLot(copies: string[], etPublier: boolean): Promise<ResultatLot>
  /** Texte d'une version antérieure de la copie (mêmes droits que la copie). */
  versionPrecedente(copie: string, precedente: string): Promise<VersionTexte>
}

export interface DepotRelecture {
  mesRelectures(): Promise<ResumeRelecture[]>
  relecture(relecture: string): Promise<VueRelecture>
  enregistrer(relecture: string, saisie: SaisieRelecture): Promise<void>
}

export interface DepotRetour {
  monRetour(copie: string): Promise<Retour>
  /** Accusé de dépôt : l'apprenant auteur et ses correcteurs seulement. */
  accuse(copie: string): Promise<AccuseDepot>
}

/** Dossier de paiement de l'apprenant connecté : le serveur le retrouve par la session, jamais par un identifiant. */
export interface DepotPaiement {
  /** Le dossier du parcours, ou l'état gratuit d'un parcours gratuit (MOOC). */
  monDossier(cours: string): Promise<MonPaiement>
  /** Rend le dossier replanifié dans le nouveau mode. */
  choisirMode(cours: string, mode: Mode, telephone: string): Promise<DossierPaiement>
  /** Adresse de la page de paiement CinetPay. */
  payer(cours: string): Promise<string>
}

/** Versement constate par un agent, relu par le cas d'usage. */
export interface Versement {
  /** Virement bancaire, ou l'operateur mobile money par lequel l'argent est arrive. */
  moyen: MoyenConstate
  montant: number
  reference: string
  /** AAAA-MM-JJ */
  date_paiement: string
  motif: string
}

/** API de l'intendance et de l'administration ; le serveur vérifie le rôle à chaque appel et journalise l'acteur. */
export interface DepotIntendance {
  intendance(filtres: Record<string, string>): Promise<VueIntendance>
  fiche(dossier: string): Promise<FicheIntendance>
  enregistrerVersement(dossier: string, versement: Versement): Promise<void>
  accorderDelai(dossier: string, jusquau: string, motif: string): Promise<void>
  /** Adresse du classeur Excel des lignes filtrées. */
  lienExport(filtres: Record<string, string>): string
  resume(): Promise<ResumeFinances>
}

/** API de pilotage de l'évaluation : le serveur la réserve au super administrateur et au responsable pédagogique. */
export interface DepotPilotage {
  souffrances(): Promise<CopieEnSouffrance[]>
  reglagesEffectifs(exercice: string, cohorte?: string): Promise<ReglagesEffectifs>
}

/** Parcours payant de l'apprenant, dont la page « Mes paiements » est proposée sur l'accueil. */
export interface ParcoursPayant {
  cours: string
  titre: string
}

/** Écrans ouverts à l'utilisateur ; ne sert qu'à afficher les liens, l'API refuse elle-même. */
export interface Droits {
  intendance: boolean
  finances: boolean
  pilotage: boolean
  /** Écran des vidéos : administrateur. Absent d'une page rendue avant cet écran. */
  videos?: boolean
  /** Administration générale (réglages, paramétrage, tâches planifiées) : administrateur. */
  administration?: boolean
  paiements?: ParcoursPayant[]
}

export interface Session {
  droits(): Droits
}

/** Le compte de la session : pour l'instant, en sortir. */
export interface Compte {
  /** Ferme la session cote serveur. Le serveur vide ensuite le stockage du navigateur. */
  deconnecter(): Promise<void>
}

/** Quitte l'application pour une page externe (paiement). */
export interface Navigateur {
  aller(url: string): void
}

/** Brouillons de relecture gardés sur l'appareil ; un stockage indisponible ne fait jamais échouer l'écran. */
export interface DepotBrouillons {
  lire(relecture: string): Brouillon | null
  garder(relecture: string, brouillon: Brouillon): void
  oublier(relecture: string): void
}

export interface Horloge {
  maintenant(): Date
}

/** Vidéos des parcours : le serveur décide du chemin, l'écran ne nomme qu'un parcours et une séance. */
export interface DepotVideos {
  inventaire(): Promise<ParcoursVideos[]>
  deposer(dossier: string, seance: string, fichier: File): Promise<{ chemin: string; adresse: string }>
}

/** Dates des promotions publiées, changées par l'administrateur ; le serveur vérifie le rôle et les dates. */
export interface DepotPromotions {
  promotions(): Promise<Promotion[]>
  changerDates(promotion: string, debut: string, fin: string): Promise<Promotion>
}

/** Accueil de l'espace et administration générale. L'apprenant est toujours la session ; le serveur
 * ne lance qu'une tâche de son propre catalogue. */
export interface DepotEspace {
  mesParcours(): Promise<ParcoursSuivi[]>
  taches(): Promise<EtatTaches>
  lancerTache(methode: string): Promise<{ en_file: boolean }>
}
