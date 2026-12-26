// Les règles du métier, éprouvées une par une.
function verifications() {
  const jour = "2027-01-04";
  const vente = (total, aPayer, mode, autres = {}) =>
    ({ jour, heure: "10:15", lignes: [[1, 2]], total, aPayer, paiements: [[mode, aPayer]], annulee: false, ...autres });
  const ventes = [vente(1000, 1000, "especes"), vente(2500, 750, "wave", { heure: "11:40", lignes: [[2, 5]] }),
    vente(4000, 4000, "especes", { annulee: true }), vente(9000, 9000, "especes", { jour: "2027-01-03" })];
  const produit = { seuil: 5, lots: [{ numero: "B", peremption: "2027-12-01", quantite: 10 },
    { numero: "A", peremption: "2027-02-01", quantite: 3 }, { numero: "P", peremption: "2026-12-01", quantite: 8 }] };
  const compte = [vente(3000, 3000, "credit", { client: 1 }), vente(1500, 1500, "especes", { client: 1, avoir: 500 }), vente(800, 800, "credit", { client: 2 })];
  const reglages = { nom: "Essai", fond: 0, delai: 90, taux: { cmu: 70 }, equipe: [{ nom: "A", role: "gérant" }] };
  const quantites = (p) => p.lots.map((l) => l.quantite).join();
  const sorties = choisirLesLots(produit, 4, jour);
  const vendu = deplacerLots(produit, sorties, -1);
  const sirop = [{ prix: 2000, quantite: 1, ordonnance: true }];
  const refuse = (geste) => { try { geste(); return false; } catch { return true; } };
  const lot = (autres) => verifierLot(produit, { numero: "C", peremption: "2028-01-01", quantite: 5, ...autres }, jour);
  return [
    ["le total du jour ignore les ventes annulées et les autres jours", totalDuJour(ventes, jour) === 3500],
    ["les ventes se rangent par heure", totalParHeure(ventes, jour)[10] === 1000 && totalParHeure(ventes, jour)[11] === 2500],
    ["le produit le plus vendu vient en tête", meilleuresVentes(ventes, jour, 1).join() === "2,5"],
    ["le tiroir attendu compte le fond de caisse et les seules espèces", especesAttendues({ ventes, remboursements: [], jour, fond: 50000 }) === 51000],
    ["le comptage additionne billets et pièces", totalCompte({ 10000: 2, 500: 3, 25: 1 }) === 21525],
    ["une prise en charge à 70 % laisse 30 % au client", 2500 - partAssurance(2500, 70) === 750],
    ["des espèces insuffisantes se complètent par mobile money", repartirPaiement({ mode: "especes", recu: 2000, complement: "wave", aPayer: 3250 }).join() === "especes,2000,wave,1250"],
    ["la monnaie rendue ne compte pas comme un paiement", repartirPaiement({ mode: "especes", recu: 5000, complement: "", aPayer: 3250 }).join() === "especes,3250"],
    ["un crédit exige un client", verifierVente({ lignes: [{}], aPayer: 1000, mode: "credit" }) !== "" && verifierVente({ lignes: [{}], aPayer: 1000, mode: "credit", client: 1 }) === ""],
    ["le compte d'un client suit crédits, avoirs et remboursements", soldeDuClient(compte, [{ client: 1, montant: 1000, jour }], 1) === 1500],
    ["avoirs et remboursements restent dans le tiroir", especesAttendues({ ventes: compte, remboursements: [{ client: 1, montant: 1000, jour }], jour, fond: 0 }) === 3000],
    ["les montants proposés couvrent toujours la somme due", montantsProposes(3250).join() === "3250,4000,5000,10000"],
    ["un montant reçu insuffisant est refusé", verifierVente({ lignes: [{}], aPayer: 1000, recu: 500, mode: "especes" }) !== ""],
    ["un médicament sur ordonnance exige l'ordonnance", verifierVente({ lignes: sirop, aPayer: 2000, recu: 2000, mode: "especes" }) !== ""],
    ["un lot périmé n'est pas vendable", quantiteVendable(produit, jour) === 13],
    ["le lot qui périme le premier sort le premier", quantites(vendu) === "9,0,8"],
    ["une vente annulée rend chaque boîte à son lot", quantites(deplacerLots(vendu, sorties, 1)) === "10,3,8"],
    ["on ne vend pas plus que le stock", refuse(() => choisirLesLots(produit, 14, jour))],
    ["un lot reçu doit être nouveau et non périmé", lot({}) === "" && lot({ numero: "A" }) !== "" && lot({ peremption: jour }) !== ""],
    ["on commande quand le seuil est atteint, pas avant", quantiteACommander(produit, jour) === 0 && quantiteACommander({ ...produit, seuil: 13 }, jour) === 26],
    ["un produit sans prix entier est refusé", verifierProduit({ nom: "A", dosage: "1 g", forme: "Boîte", prix: 12.5, seuil: 1 }) !== ""],
    ["les réglages gardent au moins un gérant et des taux possibles", verifierReglages(reglages) === "" && verifierReglages({ ...reglages, equipe: [] }) !== "" && verifierReglages({ ...reglages, taux: { cmu: 120 } }) !== ""],
    ["un écart de caisse exige un motif", verifierCloture(900, 1000, " ") !== "" && verifierCloture(900, 1000, "Erreur de rendu") === ""],
  ];
}

if (typeof document !== "undefined") {
  document.getElementById("resultats").append(...verifications().map(([phrase, juste]) =>
    Object.assign(document.createElement("li"), { textContent: `${juste ? "OK" : "ÉCHEC"} : ${phrase}` })));
}
