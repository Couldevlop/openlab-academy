// Les règles du métier. Aucune ne touche à l'écran ni à la mémoire du navigateur.
const COUPURES = [10000, 5000, 2000, 1000, 500, 250, 200, 100, 50, 25];

function enFrancs(montant) {
  return `${montant.toLocaleString("fr-FR")} F`;
}

// --- vente -------------------------------------------------------------------
function totalPanier(lignes) {
  return lignes.reduce((somme, l) => somme + l.prix * l.quantite, 0);
}

function partAssurance(total, taux) {
  return Math.round((total * taux) / 100);
}

// Le compte juste, puis les billets qu'un client tend le plus souvent.
function montantsProposes(aPayer) {
  const arrondis = [1000, 2000, 5000, 10000].map((b) => Math.ceil(aPayer / b) * b);
  return [...new Set([aPayer, ...arrondis])].slice(0, 4);
}

// Des espèces insuffisantes peuvent être complétées par un second moyen de paiement.
function repartirPaiement({ mode, recu, complement, aPayer }) {
  if (mode === "especes" && complement && recu > 0 && recu < aPayer) return [["especes", recu], [complement, aPayer - recu]];
  return [[mode, aPayer]];
}

function verifierVente({ lignes, aPayer, recu, mode, complement, client, ordonnance }) {
  if (!lignes.length) return "Panier vide";
  if (lignes.some((l) => l.ordonnance) && !ordonnance) return "Ordonnance manquante";
  if (!mode) return "Champ obligatoire";
  if ([mode, complement].includes("credit") && !client) return "Choisissez le client sur le ticket : un crédit se met à son nom";
  if (mode === "especes" && (!Number.isInteger(recu) || recu < 0 || (recu < aPayer && !(complement && recu > 0)))) return "Erreur : montant invalide";
  return "";
}

// --- journée -----------------------------------------------------------------
function ventesDuJour(ventes, jour) {
  return ventes.filter((v) => v.jour === jour);
}

function ventesValides(ventes, jour) {
  return ventesDuJour(ventes, jour).filter((v) => !v.annulee);
}

function totalDuJour(ventes, jour) {
  return ventesValides(ventes, jour).reduce((somme, v) => somme + v.total, 0);
}

function encaisseParMode(ventes, jour, mode) {
  return ventesValides(ventes, jour).flatMap((v) => v.paiements).filter(([m]) => m === mode).reduce((somme, [, montant]) => somme + montant, 0);
}

function totalParHeure(ventes, jour) {
  const heures = Array(24).fill(0);
  for (const v of ventesValides(ventes, jour)) heures[Number(v.heure.slice(0, 2))] += v.total;
  return heures;
}

function meilleuresVentes(ventes, jour, combien) {
  const quantites = new Map();
  for (const v of ventesValides(ventes, jour)) {
    for (const [id, quantite] of v.lignes) quantites.set(id, (quantites.get(id) ?? 0) + quantite);
  }
  return [...quantites].sort((a, b) => b[1] - a[1]).slice(0, combien);
}

// Le tiroir garde aussi la monnaie laissée en avoir et les crédits remboursés en espèces.
function especesAttendues({ ventes, remboursements, jour, fond }) {
  const avoirs = ventesValides(ventes, jour).reduce((somme, v) => somme + (v.avoir ?? 0), 0);
  const rembourse = remboursements.filter((x) => x.jour === jour).reduce((somme, x) => somme + x.montant, 0);
  return fond + encaisseParMode(ventes, jour, "especes") + avoirs + rembourse;
}

// Positif : le client doit de l'argent. Négatif : la pharmacie lui en doit.
function soldeDuClient(ventes, remboursements, id) {
  const siennes = ventes.filter((v) => v.client === id && !v.annulee);
  const credits = siennes.flatMap((v) => v.paiements).filter(([m]) => m === "credit").reduce((somme, [, montant]) => somme + montant, 0);
  const avoirs = siennes.reduce((somme, v) => somme + (v.avoir ?? 0), 0);
  return credits - avoirs - remboursements.filter((x) => x.client === id).reduce((somme, x) => somme + x.montant, 0);
}

function totalCompte(nombres) {
  return COUPURES.reduce((somme, valeur) => somme + valeur * (nombres[valeur] ?? 0), 0);
}

function verifierCloture(compte, attendu, motif) {
  if (!Number.isInteger(compte) || compte < 0) return "Erreur : montant invalide";
  if (compte !== attendu && !motif.trim()) return "Champ obligatoire";
  return "";
}

// --- stock -------------------------------------------------------------------
function lotsVendables(produit, jour) {
  return produit.lots
    .filter((l) => l.quantite > 0 && l.peremption > jour)
    .sort((a, b) => a.peremption.localeCompare(b.peremption));
}

function quantiteVendable(produit, jour) {
  return lotsVendables(produit, jour).reduce((somme, l) => somme + l.quantite, 0);
}

// Le lot qui périme le premier sort le premier. Rend des couples [numéro de lot, quantité].
function choisirLesLots(produit, quantite, jour) {
  const sorties = [];
  let reste = quantite;
  for (const lot of lotsVendables(produit, jour)) {
    const pris = Math.min(lot.quantite, reste);
    if (pris > 0) sorties.push([lot.numero, pris]);
    reste -= pris;
  }
  if (reste > 0) throw new Error("stock insuffisant");
  return sorties;
}

// sens vaut -1 pour une vente, 1 pour une vente annulée
function deplacerLots(produit, sorties, sens) {
  const quantites = new Map(sorties);
  const lots = produit.lots.map((l) => ({ ...l, quantite: l.quantite + sens * (quantites.get(l.numero) ?? 0) }));
  return { ...produit, lots };
}

function verifierLot(produit, lot, jour) {
  if (!lot.numero || !Number.isInteger(lot.quantite) || lot.quantite <= 0) return "Champ obligatoire";
  if (!lot.peremption || lot.peremption <= jour) return "La date de péremption doit être dans le futur";
  if (produit.lots.some((l) => l.numero === lot.numero)) return `Le lot ${lot.numero} existe déjà`;
  return "";
}

function quantiteACommander(produit, jour) {
  const reste = quantiteVendable(produit, jour);
  return reste <= produit.seuil ? produit.seuil * 3 - reste : 0;
}

function verifierProduit(p) {
  if (!p.nom || !p.dosage || !p.forme) return "Indiquez le nom, le dosage et la forme";
  if (!Number.isInteger(p.prix) || p.prix <= 0) return "Le prix doit être un nombre entier de francs";
  if (!Number.isInteger(p.seuil) || p.seuil < 0) return "Le seuil doit être un nombre entier";
  return "";
}

function verifierReglages({ nom, fond, delai, taux, equipe }) {
  if (!nom) return "Indiquez le nom de la pharmacie";
  if (!Number.isInteger(fond) || fond < 0 || !Number.isInteger(delai) || delai < 0) return "Le fond de caisse et le délai sont des nombres entiers";
  if (Object.values(taux).some((t) => !Number.isInteger(t) || t < 0 || t > 100)) return "Un taux va de 0 à 100";
  if (!equipe.some((p) => p.nom && p.role === "gérant")) return "Il faut au moins un gérant dans l'équipe";
  return "";
}

function joursEntre(debut, fin) {
  return Math.round((Date.parse(fin) - Date.parse(debut)) / 86400000);
}

function alertesDuProduit(produit, jour, delai) {
  const alertes = [];
  const quantite = quantiteVendable(produit, jour);
  if (quantite === 0) alertes.push({ genre: "rupture", texte: "Rupture" });
  else if (quantite <= produit.seuil) alertes.push({ genre: "bas", texte: `Plus que ${quantite}` });
  for (const lot of produit.lots.filter((l) => l.quantite > 0)) {
    const jours = joursEntre(jour, lot.peremption);
    if (jours <= 0) alertes.push({ genre: "perime", texte: `Lot ${lot.numero} périmé` });
    else if (jours <= delai) alertes.push({ genre: "bientot", texte: `Lot ${lot.numero} périme dans ${jours} jours` });
  }
  return alertes;
}
