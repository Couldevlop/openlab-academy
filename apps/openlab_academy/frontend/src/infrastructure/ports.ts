// Adaptateurs de chaque port : API de Frappe (évaluation, paiement), stockage et navigation du navigateur, horloge
// système.
import type { Ports } from '../application/cas-usages'
import { ClientFrappe, RACINE_FRAPPE, RACINE_PAIEMENT, type RequeteFrappe } from './frappe/client'
import {
  CompteFrappe,
  DepotCorrectionFrappe,
  DepotIntendanceFrappe,
  DepotPaiementFrappe,
  DepotPilotageFrappe,
  DepotRelectureFrappe,
  DepotRetourFrappe,
} from './frappe/depots'
import { DepotEspaceFrappe, RACINE_ESPACE } from './frappe/espace'
import { DepotPromotionsFrappe, RACINE_PROMOTIONS } from './frappe/promotions'
import { DepotVideosFrappe, RACINE_VIDEOS } from './frappe/videos'
import { DepotBrouillonsNavigateur } from './navigateur/brouillons'
import { horlogeSysteme } from './navigateur/horloge'
import { navigateurSur } from './navigateur/navigation'
import { sessionSur } from './navigateur/session'

export function creerPorts(
  requete: RequeteFrappe,
  stockage: () => Storage,
  lieu: () => Pick<Location, 'assign'>,
  droits: () => unknown,
): Ports {
  const client = new ClientFrappe(requete)
  const clientPaiement = new ClientFrappe(requete, RACINE_PAIEMENT)
  return {
    compte: new CompteFrappe(new ClientFrappe(requete, RACINE_FRAPPE)),
    correction: new DepotCorrectionFrappe(client),
    relecture: new DepotRelectureFrappe(client),
    retour: new DepotRetourFrappe(client),
    paiement: new DepotPaiementFrappe(clientPaiement),
    intendance: new DepotIntendanceFrappe(clientPaiement),
    pilotage: new DepotPilotageFrappe(client),
    videos: new DepotVideosFrappe(new ClientFrappe(requete, RACINE_VIDEOS)),
    espace: new DepotEspaceFrappe(new ClientFrappe(requete, RACINE_ESPACE)),
    promotions: new DepotPromotionsFrappe(new ClientFrappe(requete, RACINE_PROMOTIONS)),
    session: sessionSur(droits),
    navigateur: navigateurSur(lieu),
    brouillons: new DepotBrouillonsNavigateur(stockage),
    horloge: horlogeSysteme,
  }
}
