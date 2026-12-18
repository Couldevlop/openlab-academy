// Accueil de l'espace et administration générale : ce qui se décide sans réseau.
//
// Les liens des rubriques mènent au bureau de Frappe (/app/…), où chaque réglage a déjà son
// formulaire, ses droits et son historique : les refaire ici les dupliquerait sans rien protéger de
// plus. Une table enfant (rythmes, parcours de lancement, paramètres de chaîne) n'a pas de page à
// elle : on mène au réglage qui la porte.

export interface ParcoursSuivi {
  cours: string
  titre: string
  /** De 0 à 100. */
  progression: number
  /** Leçon en cours, ou page du parcours. */
  lien: string
}

export type StatutTache = 'reussie' | 'echec' | 'en_cours' | 'jamais' | 'inconnu'

export interface TachePlanifiee {
  methode: string
  libelle: string
  role: string
  frequence: string
  active: boolean
  dernier_passage: string
  prochain_passage: string
  statut: string
}

/** Les tâches, et l'état du planificateur du site : arrêté, aucune ne passe seule. */
export interface EtatTaches {
  planificateur_actif: boolean
  taches: TachePlanifiee[]
}

export function salutation(maintenant: Date): string {
  const h = maintenant.getHours()
  return h >= 5 && h < 18 ? 'Bonjour' : 'Bonsoir'
}

/** Le parcours à reprendre : le plus récent des parcours entamés et non terminés ; à défaut, le plus récent des
 * parcours non commencés (la liste arrive du plus récent au plus ancien). Une inscription toute neuve ne doit pas
 * passer devant le parcours qu'on a à moitié fait. */
export function aReprendre(parcours: ParcoursSuivi[]): ParcoursSuivi | null {
  const ouverts = parcours.filter((p) => p.progression < 100)
  return ouverts.find((p) => p.progression > 0) ?? ouverts[0] ?? null
}

/** Un lien rendu par le serveur ne sort jamais du LMS du site : ni autre domaine, ni `javascript:`. */
export function lienInterne(lien: string): string {
  return /^\/lms(\/[A-Za-z0-9._~%-]+)*\/?$/.test(lien) ? lien : '/lms'
}

const STATUTS: Record<StatutTache, { libelle: string; ton: 'succes' | 'erreur' | 'info' | 'neutre' }> = {
  reussie: { libelle: 'Réussie', ton: 'succes' },
  echec: { libelle: 'En échec', ton: 'erreur' },
  en_cours: { libelle: 'En cours', ton: 'info' },
  jamais: { libelle: 'Jamais passée', ton: 'neutre' },
  inconnu: { libelle: 'État inconnu', ton: 'neutre' },
}

export function statutTache(statut: string) {
  return STATUTS[statut as StatutTache] ?? STATUTS.inconnu
}

export interface EntreeAdministration {
  titre: string
  detail: string
  href: string
}

export interface Rubrique {
  titre: string
  entrees: EntreeAdministration[]
}

export const RUBRIQUES: Rubrique[] = [
  {
    titre: 'Configuration de l’académie',
    entrees: [
      {
        titre: 'Réglages généraux',
        detail: 'Pédagogie, rythmes et séances des cohortes, phase de lancement, second facteur, atelier de code.',
        href: '/app/reglages-openlab-academy',
      },
      {
        titre: 'Réglages de l’évaluation',
        detail: 'Chaîne de correction par type d’exercice, pré-correction IA, dépôts, copies en souffrance.',
        href: '/app/reglages-evaluation-openlab',
      },
      {
        titre: 'Réglages des paiements',
        detail: 'CinetPay, SMS et WhatsApp, échéances et rappels, mobile money, virement.',
        href: '/app/reglages-paiement-openlab',
      },
      {
        titre: 'Vitrine du site',
        detail: 'Questions fréquentes de la page d’accueil : texte, ordre, publication.',
        href: '/app/vitrine-openlab',
      },
    ],
  },
  {
    titre: 'Catalogue et cohortes',
    entrees: [
      { titre: 'Parcours', detail: 'Les parcours publiés et leurs leçons.', href: '/app/lms-course' },
      { titre: 'Cohortes', detail: 'Dates, formateurs et inscrits de chaque cohorte.', href: '/app/lms-batch' },
      {
        titre: 'Prix des parcours',
        detail: 'Tarif et échéancier de chaque parcours.',
        href: '/app/tarif-parcours-openlab',
      },
      { titre: 'Domaines', detail: 'Les filières du catalogue.', href: '/app/domaine-openlab' },
      { titre: 'Gratuités', detail: 'Apprenants dispensés de paiement.', href: '/app/gratuite-apprenant-openlab' },
    ],
  },
  {
    titre: 'Paramétrage de l’évaluation',
    entrees: [
      {
        titre: 'Grilles d’exercice',
        detail: 'Critères et barème de chaque exercice.',
        href: '/app/grille-exercice-openlab',
      },
      {
        titre: 'Équipes de correction',
        detail: 'Qui corrige quoi, du global à l’exercice.',
        href: '/app/equipe-correction-openlab',
      },
      {
        titre: 'Surcharges',
        detail: 'Réglage propre à une cohorte ou à un exercice.',
        href: '/app/surcharge-evaluation-openlab',
      },
      { titre: 'Délégations', detail: 'Correcteurs suppléants, pour une période.', href: '/app/delegation-openlab' },
    ],
  },
  {
    titre: 'Inscriptions et paiements',
    entrees: [
      {
        titre: 'Demandes d’inscription',
        detail: 'Les demandes reçues et leur suite.',
        href: '/app/demande-inscription-openlab',
      },
      {
        titre: 'Dossiers de paiement',
        detail: 'Un dossier par apprenant et par parcours.',
        href: '/app/dossier-paiement-openlab',
      },
      {
        titre: 'Journal des paiements',
        detail: 'Chaque versement, délai et décision, horodaté.',
        href: '/app/journal-paiement-openlab',
      },
    ],
  },
  {
    titre: 'Comptes et accès',
    entrees: [
      { titre: 'Utilisateurs', detail: 'Comptes, rôles et activation.', href: '/app/user' },
      { titre: 'Permissions', detail: 'Ce que chaque rôle peut lire et modifier.', href: '/app/permission-manager' },
    ],
  },
  {
    titre: 'Système',
    entrees: [
      { titre: 'Journal des tâches', detail: 'Chaque passage du planificateur.', href: '/app/scheduled-job-log' },
      { titre: 'Journal des erreurs', detail: 'Les exceptions du serveur.', href: '/app/error-log' },
      { titre: 'File des courriels', detail: 'Courriels envoyés, en attente ou en échec.', href: '/app/email-queue' },
      { titre: 'Paramètres système', detail: 'Langue, fuseau, sessions, mots de passe.', href: '/app/system-settings' },
    ],
  },
]
