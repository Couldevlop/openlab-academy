// Paiements vus par l'intendance et l'administration : lignes de dossiers (statut et blocage calculés par le serveur),
// fiche d'un dossier, résumé ; état affiché d'une ligne, tri, filtres et règles des saisies (versement, délai).
import {
  etatEcheance,
  formaterJour,
  formaterXof,
  libelleMode,
  libelleStatut,
  MODES,
  type EcheancePaiement,
  type EtatEcheance,
  type Mode,
  type Prochaine,
  type StatutPaiement,
  type Tarif,
} from './paiement'

export interface LigneIntendance {
  dossier: string
  apprenant: string
  nom: string
  email: string
  parcours: string
  titre: string
  cohorte: string
  /** Titre de la cohorte (à défaut, son identifiant). */
  cohorte_titre: string
  mode: Mode
  paye: number
  total: number
  reste: number
  prochaine: Prochaine | null
  statut: StatutPaiement
  bloque: boolean
  /** Un rappel est parti pour la prochaine échéance. */
  rappel_envoye: boolean
}

export interface IndicateursIntendance {
  encaisse_mois: number
  /** À échoir sur 30 jours. */
  encours_30j: number
  en_retard: { montant: number; apprenants: number }
  bloques: number
}

export interface VueIntendance {
  indicateurs: IndicateursIntendance
  lignes: LigneIntendance[]
  /** Plus de lignes que le serveur n'en rend : affiner les filtres. */
  tronque: boolean
}

export interface PaiementRecu {
  montant: number
  moyen: MoyenPaiement
  reference: string
  statut: 'en_attente' | 'confirme' | 'echoue'
  date_paiement: string | null
  auteur: string
  cree: string | null
}

export interface RappelEnvoye {
  date_limite: string | null
  jours_avant: number
  canal: 'email' | 'sms' | 'whatsapp'
  statut: 'envoye' | 'echec' | 'ignore'
  cree: string | null
}

export interface ActionJournal {
  dossier: string
  /** Apprenant et parcours du dossier, nommés. */
  apprenant: string
  nom: string
  parcours: string
  titre: string
  acteur: string
  action: string
  motif: string
  horodatage: string | null
  avant: unknown
  apres: unknown
}

export interface FicheIntendance extends Omit<LigneIntendance, 'rappel_envoye'> {
  telephone: string
  tarif: Tarif
  inscription: string
  echeances: EcheancePaiement[]
  arriere: number
  dispense: boolean
  delai_jusqu_au: string | null
  paiements: PaiementRecu[]
  rappels: RappelEnvoye[]
  journal: ActionJournal[]
}

export interface ParcoursResume {
  parcours: string
  titre: string
  inscrits: number
  encaisse: number
  reste: number
}

export interface ResumeFinances {
  encaisse_mois: number
  /** Évolution par rapport à la même période du mois précédent ; null sans base. */
  evolution_pct: number | null
  /** Part de l'exigible recouvrée, en % ; null si rien n'est exigible. */
  taux_recouvrement: number | null
  retards: number
  bloques: number
  par_parcours: ParcoursResume[]
  modes: Record<Mode, number>
  dernieres_actions: ActionJournal[]
}

export interface Filtres {
  parcours: string
  cohorte: string
  mode: Mode | ''
  /** Statut du domaine, ou « bloque » (arriéré sans délai), filtré par le serveur. */
  statut: StatutPaiement | 'bloque' | ''
  /** Période d'inscription, AAAA-MM-JJ. */
  du: string
  au: string
  /**
   * Référence de versement, telle que l'apprenant l'a envoyée. Recopiée depuis un message, elle
   * arrive avec la casse, les tirets et les confusions de caractères de la vraie vie : c'est le
   * serveur qui la normalise, pas cet écran. On transmet donc la saisie brute.
   */
  reference: string
}

export const FILTRES_VIDES: Filtres = {
  parcours: '',
  cohorte: '',
  mode: '',
  statut: '',
  du: '',
  au: '',
  reference: '',
}

/** Paramètres de l'API : seules les valeurs saisies, sans blancs. */
export function parametresFiltres(f: Filtres): Record<string, string> {
  const parametres: Record<string, string> = {}
  for (const [cle, valeur] of Object.entries(f) as [keyof Filtres, string][]) {
    if (valeur.trim()) parametres[cle] = valeur.trim()
  }
  return parametres
}

export type EtatLigne = 'bloque' | 'en_retard' | 'rappel_envoye' | 'a_jour' | 'solde' | 'dispense'

/** Du plus urgent au moins urgent. */
export const ETATS: readonly EtatLigne[] = ['bloque', 'en_retard', 'rappel_envoye', 'a_jour', 'solde', 'dispense']

const LIBELLES_ETAT: Record<EtatLigne, string> = {
  a_jour: 'À jour',
  rappel_envoye: 'Rappel envoyé',
  en_retard: 'En retard',
  bloque: 'Bloqué',
  solde: 'Soldé',
  dispense: 'Dispensé',
}

export function libelleEtat(etat: EtatLigne): string {
  return LIBELLES_ETAT[etat]
}

/** Bloqué l'emporte ; un retard sous délai reste « En retard » ; une ligne à jour signale le rappel envoyé. */
export function etatLigne(l: { statut: StatutPaiement; bloque: boolean; rappel_envoye?: boolean }): EtatLigne {
  if (l.bloque) return 'bloque'
  if (l.statut === 'a_jour' && l.rappel_envoye) return 'rappel_envoye'
  return l.statut
}

export type CleTri = 'nom' | 'parcours' | 'paye' | 'reste' | 'prochaine' | 'etat'
export type Sens = 'asc' | 'desc'

const comparateur = new Intl.Collator('fr', { sensitivity: 'base' })

function comparer(a: LigneIntendance, b: LigneIntendance, cle: CleTri): number {
  switch (cle) {
    case 'nom':
      return comparateur.compare(a.nom, b.nom)
    case 'parcours':
      return comparateur.compare(a.titre, b.titre)
    case 'paye':
    case 'reste':
      return a[cle] - b[cle]
    case 'etat':
      return ETATS.indexOf(etatLigne(a)) - ETATS.indexOf(etatLigne(b))
    case 'prochaine':
      return (a.prochaine?.date_limite ?? '').localeCompare(b.prochaine?.date_limite ?? '')
  }
}

/** Copie triée ; sans prochaine échéance, une ligne va toujours en dernier ; à égalité, l'ordre reçu est gardé. */
export function trier(lignes: readonly LigneIntendance[], cle: CleTri, sens: Sens): LigneIntendance[] {
  const signe = sens === 'asc' ? 1 : -1
  return [...lignes].sort((a, b) => {
    if (cle === 'prochaine') {
      const sansA = !a.prochaine?.date_limite
      const sansB = !b.prochaine?.date_limite
      if (sansA !== sansB) return sansA ? 1 : -1
    }
    return signe * comparer(a, b, cle)
  })
}

/** Moyens qu'un agent constate a la main : le virement bancaire et les operateurs mobile money que la
 * page de l'apprenant annonce. `cinetpay` n'en est pas : la passerelle l'ecrit elle-meme. */
export const MOYENS_CONSTATES = ['virement', 'orange', 'mtn', 'wave'] as const
export type MoyenConstate = (typeof MOYENS_CONSTATES)[number]
export type MoyenPaiement = 'cinetpay' | MoyenConstate

const MOYENS: Record<MoyenPaiement, string> = {
  cinetpay: 'CinetPay',
  virement: 'Virement bancaire',
  orange: 'Orange Money',
  mtn: 'MTN MoMo',
  wave: 'Wave',
}

export function libelleMoyen(moyen: string): string {
  return MOYENS[moyen as MoyenPaiement] ?? moyen
}

export interface SaisieVersement {
  moyen: MoyenConstate
  montant: string
  reference: string
  /** AAAA-MM-JJ */
  date: string
  motif: string
}

export interface SaisieDelai {
  /** AAAA-MM-JJ */
  jusquau: string
  motif: string
}

export type Erreurs<T> = Partial<Record<keyof T, string>>

export const REFERENCE_MAX = 140
const MOTIF_OBLIGATOIRE = 'Le motif est obligatoire.'

/** Montant tapé (espaces de groupes admis) en francs CFA ; NaN s'il n'est pas un entier. */
export function montantSaisi(brut: string): number {
  const compact = brut.replace(/[\s  ]/g, '')
  return /^\d{1,12}$/.test(compact) ? Number(compact) : Number.NaN
}

export function validerVersement(s: SaisieVersement, aujourdhui: string): Erreurs<SaisieVersement> {
  const erreurs: Erreurs<SaisieVersement> = {}
  if (!MOYENS_CONSTATES.includes(s.moyen)) erreurs.moyen = 'Indiquez par quel moyen le versement est arrivé.'
  const montant = montantSaisi(s.montant)
  if (!s.montant.trim()) erreurs.montant = 'Indiquez le montant reçu.'
  else if (!(montant > 0)) erreurs.montant = 'Montant en francs CFA : un nombre entier positif.'
  const reference = s.reference.trim()
  if (!reference) erreurs.reference = 'Indiquez la référence du versement.'
  else if (reference.length > REFERENCE_MAX) erreurs.reference = 'Référence trop longue : 140 caractères au plus.'
  if (!s.date) erreurs.date = 'Indiquez la date du versement.'
  else if (s.date > aujourdhui) erreurs.date = 'La date du versement ne peut pas être dans le futur.'
  if (!s.motif.trim()) erreurs.motif = MOTIF_OBLIGATOIRE
  return erreurs
}

export function validerDelai(s: SaisieDelai, aujourdhui: string): Erreurs<SaisieDelai> {
  const erreurs: Erreurs<SaisieDelai> = {}
  if (!s.jusquau) erreurs.jusquau = 'Indiquez la nouvelle date limite.'
  else if (s.jusquau <= aujourdhui) erreurs.jusquau = 'La nouvelle date limite doit être après aujourd’hui.'
  if (!s.motif.trim()) erreurs.motif = MOTIF_OBLIGATOIRE
  return erreurs
}

/** Échéance que le délai repousse : la première non couverte. */
export function echeanceADecaler(f: Pick<FicheIntendance, 'echeances'>): EcheancePaiement | null {
  return f.echeances.find((e) => !e.couverte) ?? null
}

const ACTIONS: Record<string, string> = {
  versement_enregistre: 'Versement constaté',
  // les lignes d'avant le mobile money portent encore ce nom : leur libelle doit rester lisible
  virement_enregistre: 'Virement enregistré',
  delai_accorde: 'Délai accordé',
  paiement_confirme: 'Paiement en ligne confirmé',
  mode: 'Mode de paiement changé',
  dispense_parcours_gratuit: 'Dispensé : parcours devenu gratuit',
}

export function libelleAction(action: string): string {
  return ACTIONS[action] ?? action
}

type Valeurs = Record<string, unknown>
const STATUTS_PAIEMENT: readonly string[] = ['a_jour', 'en_retard', 'solde', 'dispense']
const valeurs = (v: unknown): Valeurs => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Valeurs) : {})
const nombre = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null)
const chaine = (v: unknown): string => (typeof v === 'string' ? v.trim() : '')
const statutLu = (v: unknown): string =>
  STATUTS_PAIEMENT.includes(v as string) ? libelleStatut(v as StatutPaiement) : ''

function changementStatut(avant: Valeurs, apres: Valeurs): string[] {
  const [a, b] = [statutLu(avant.statut), statutLu(apres.statut)]
  return a && b && a !== b ? [`Statut : ${a} → ${b}`] : []
}

function versement(avant: Valeurs, apres: Valeurs): string[] {
  const montant = nombre(apres.montant)
  const reference = chaine(apres.reference)
  const jour = formaterJour(chaine(apres.date_paiement) || null)
  const tete = [
    montant !== null ? formaterXof(montant) : '',
    reference ? `réf. ${reference}` : '',
    jour ? `versé le ${jour}` : '',
  ].filter(Boolean)
  const [pa, pb] = [nombre(avant.paye), nombre(apres.paye)]
  const moyen = chaine(apres.moyen)
  return [
    ...(tete.length ? [[moyen ? libelleMoyen(moyen) : '', tete.join(' · ')].filter(Boolean).join(' · ')] : []),
    ...(pa !== null && pb !== null ? [`Payé : ${formaterXof(pa)} → ${formaterXof(pb)}`] : []),
  ]
}

/** Avant/après d'une action du journal, en clair (montant, référence, modes, délai, statut). Le contenu vient de la
 * base : tout champ absent ou inattendu est simplement omis. */
export function detailAction(j: Pick<ActionJournal, 'action' | 'avant' | 'apres'>): string[] {
  const [avant, apres] = [valeurs(j.avant), valeurs(j.apres)]
  switch (j.action) {
    case 'versement_enregistre':
    case 'virement_enregistre':
      return [...versement(avant, apres), ...changementStatut(avant, apres)]
    case 'paiement_confirme':
      return versement(avant, apres)
    case 'mode': {
      const [a, b] = [avant.mode, apres.mode]
      return MODES.includes(a as Mode) && MODES.includes(b as Mode)
        ? [`${libelleMode(a as Mode)} → ${libelleMode(b as Mode)}`]
        : []
    }
    case 'delai_accorde': {
      const fin = formaterJour(chaine(apres.delai_jusqu_au) || null)
      const debut = formaterJour(chaine(avant.delai_jusqu_au) || null) || 'aucun'
      return [...(fin ? [`Délai : ${debut} → ${fin}`] : []), ...changementStatut(avant, apres)]
    }
    case 'dispense_parcours_gratuit':
      return changementStatut(avant, { statut: 'dispense' })
    default:
      return []
  }
}

// heures naïves du serveur, au fuseau du site (Abidjan = UTC) : lues en UTC et affichées à Abidjan, quel que soit le
// fuseau du navigateur
const FUSEAU = 'Africa/Abidjan'
const horodatage = new Intl.DateTimeFormat('fr-FR', {
  timeZone: FUSEAU,
  day: 'numeric',
  month: 'short',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
})

function lireHorodatage(valeur: string | null): Date | null {
  if (!valeur) return null
  const d = new Date(`${valeur.slice(0, 19).replace(' ', 'T')}Z`)
  return Number.isNaN(d.getTime()) ? null : d
}

/** « 3 nov. 2026, 21:12 » pour un horodatage de Frappe ; vide s'il est absent ou illisible. */
export function formaterHorodatage(valeur: string | null): string {
  const d = lireHorodatage(valeur)
  return d ? horodatage.format(d) : ''
}

/** Valeur d'un attribut `datetime` : « 2026-11-03T21:12:00Z » ; absente si l'horodatage est illisible. */
export function isoHorodatage(valeur: string | null): string | undefined {
  const d = lireHorodatage(valeur)
  return d ? `${d.toISOString().slice(0, 19)}Z` : undefined
}

export type EtatEcheanceFiche = EtatEcheance | 'dispensee'

/** État d'une échéance dans la fiche : un dossier dispensé n'a plus rien de dû, ni en retard, ni aujourd'hui. */
export function etatEcheanceFiche(e: EcheancePaiement, aujourdhui: string, dispense: boolean): EtatEcheanceFiche {
  const etat = etatEcheance(e, aujourdhui)
  return dispense && etat !== 'reglee' ? 'dispensee' : etat
}
