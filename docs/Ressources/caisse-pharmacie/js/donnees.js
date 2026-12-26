// Mémoire du navigateur et données inventées : prix, lots, clients et ventes n'ont aucune valeur réelle.
const REGLAGES_DE_DEPART = {
  nom: "Pharmacie de démonstration", commune: "Cocody, Abidjan", garde: false, couleur: "foret", fond: 50000, delai: 90,
  taux: { aucune: 0, cmu: 70, mutuelle: 80, assurance: 80 }, operateurs: ["wave", "orange", "mtn", "moov"],
  equipe: [{ nom: "Awa", role: "caissière" }, { nom: "Mariam", role: "caissière" }, { nom: "M. Koné", role: "gérant" }],
};
const RAYONS = {
  douleur: "Douleur et fièvre", infection: "Infections", paludisme: "Paludisme",
  digestion: "Digestion", chronique: "Traitements au long cours", soins: "Soins et hygiène",
};

// nom, dosage, forme, rayon, prix, seuil d'alerte, ordonnance exigée, [jours avant péremption, quantité] par lot
const CATALOGUE = [
  ["Paracétamol", "500 mg", "Boîte de 16", "douleur", 500, 40, false, [[45, 30], [400, 180]]],
  ["Paracétamol", "1 g", "Boîte de 8", "douleur", 1000, 30, false, [[320, 120]]],
  ["Ibuprofène", "400 mg", "Boîte de 20", "douleur", 1500, 25, false, [[210, 64]]],
  ["Diclofénac gel", "1 %", "Tube de 50 g", "douleur", 2250, 12, false, [[260, 31]]],
  ["Amoxicilline", "500 mg", "Boîte de 12", "infection", 2500, 30, true, [[150, 22]]],
  ["Amoxicilline sirop", "250 mg", "Flacon de 60 ml", "infection", 2250, 15, true, [[75, 18], [260, 24]]],
  ["Ciprofloxacine", "500 mg", "Boîte de 10", "infection", 3000, 15, true, [[290, 38]]],
  ["Métronidazole", "250 mg", "Boîte de 20", "infection", 1500, 20, true, [[230, 57]]],
  ["Artéméther-luméfantrine", "20/120 mg", "Boîte de 24", "paludisme", 3500, 40, true, [[180, 96]]],
  ["Test rapide", "1 test", "À l'unité", "paludisme", 1000, 50, false, [[120, 140]]],
  ["Moustiquaire", "2 places", "À l'unité", "paludisme", 5000, 8, false, [[1800, 19]]],
  ["Sels de réhydratation", "1 litre", "Sachet", "digestion", 250, 100, false, [[500, 420]]],
  ["Zinc", "20 mg", "Boîte de 10", "digestion", 750, 40, false, [[300, 88]]],
  ["Oméprazole", "20 mg", "Boîte de 14", "digestion", 2000, 25, false, [[190, 47]]],
  ["Metformine", "850 mg", "Boîte de 30", "chronique", 3000, 20, true, [[365, 52]]],
  ["Amlodipine", "5 mg", "Boîte de 30", "chronique", 3250, 20, true, [[410, 12]]],
  ["Salbutamol inhalé", "100 µg", "Flacon de 200 doses", "chronique", 4500, 10, true, [[240, 0]]],
  ["Loratadine", "10 mg", "Boîte de 10", "chronique", 1250, 20, false, [[280, 61]]],
  ["Vitamine C", "500 mg", "Tube de 20", "soins", 1750, 20, false, [[-5, 9], [330, 73]]],
  ["Sirop contre la toux", "125 ml", "Flacon", "soins", 2750, 15, false, [[88, 26]]],
  ["Compresses stériles", "10 × 10", "Boîte de 10", "soins", 1000, 20, false, [[900, 110]]],
  ["Gel hydroalcoolique", "100 ml", "Flacon", "soins", 1500, 20, false, [[600, 54]]],
];
const CLIENTS = [["Adjoua K.", "cmu"], ["Ibrahim T.", "mutuelle"], ["Prisca N.", "aucune"],
  ["Yao B.", "cmu"], ["Fatou D.", "assurance"], ["Serge A.", "aucune"]];
const VENTES_PAR_JOUR = 120;

function jourLocal(decalage = 0) {
  const d = new Date();
  d.setDate(d.getDate() + decalage);
  return d.toLocaleDateString("fr-CA");
}

function heureLocale() {
  return new Date().toTimeString().slice(0, 5);
}

function lire(cle, defaut) {
  const brut = localStorage.getItem(`officine2-${cle}`);
  return brut ? JSON.parse(brut) : defaut;
}

function ecrire(cle, valeur) {
  localStorage.setItem(`officine2-${cle}`, JSON.stringify(valeur));
}

function lireOuCreer(cle, creer) {
  const valeur = lire(cle, null);
  if (valeur) return valeur;
  ecrire(cle, creer());
  return lire(cle);
}

function lireReglages() {
  return { ...REGLAGES_DE_DEPART, ...lire("reglages", {}) };
}

function lireProduits() {
  return lireOuCreer("produits", () => CATALOGUE.map(([nom, dosage, forme, rayon, prix, seuil, ordonnance, lots], i) => ({
    id: i + 1, nom, dosage, forme, rayon, prix, seuil, ordonnance,
    lots: lots.map(([jours, quantite], j) => ({
      numero: `L${String(i + 1).padStart(2, "0")}${"AB"[j]}`, peremption: jourLocal(jours), quantite,
    })),
  })));
}

function lireClients() {
  return lireOuCreer("clients", () => CLIENTS.map(([nom, couverture], i) => ({ id: i + 1, nom, couverture })));
}

function inventerVentes(jour, premierId) {
  let graine = 7 + premierId;
  // plus de monde le samedi et le lundi, à midi et en fin de journée
  const affluence = [2, 4, 3, 3, 3, 4, 5][new Date(`${jour}T12:00`).getDay()];
  const hasard = (n) => (graine = (graine * 16807) % 2147483647) % n;
  return Array.from({ length: VENTES_PAR_JOUR }, (_, i) => {
    const minutes = 480 + Math.floor((i * 600) / VENTES_PAR_JOUR);
    const heure = `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
    // une vente connue d'avance, pour les exercices : 5 000 F à 10 h 15
    const connue = heure === "10:15";
    const vendre = (id, quantite) => [id, quantite, CATALOGUE[id - 1][4]];
    const lignes = connue ? [vendre(2, 5)]
      : Array.from({ length: 1 + hasard(affluence + (/^(11|12|17)/.test(heure) ? 2 : 0)) }, () => vendre(1 + hasard(CATALOGUE.length), 1 + hasard(2)));
    const client = !connue && hasard(4) === 0 ? 1 + hasard(CLIENTS.length) : null;
    const couverture = client ? CLIENTS[client - 1][1] : "aucune";
    const total = lignes.reduce((somme, [, q, prix]) => somme + prix * q, 0);
    const aPayer = total - partAssurance(total, REGLAGES_DE_DEPART.taux[couverture]);
    const mode = connue ? "especes" : client && hasard(12) === 0 ? "credit" : ["especes", "especes", "especes", "wave", "wave", "orange", "mtn", "moov"][hasard(8)];
    return {
      id: premierId + i, jour, heure, lignes, total, client, couverture,
      aPayer, paiements: [[mode, aPayer]], caissier: REGLAGES_DE_DEPART.equipe[hasard(2)].nom, annulee: !connue && hasard(40) === 0,
    };
  });
}

// À la première ouverture, sept journées types ; ensuite, une journée type s'ajoute chaque jour.
function lireVentes() {
  const ventes = lire("ventes", []);
  if (ventes.some((v) => v.jour === jourLocal())) return ventes;
  for (const decalage of ventes.length ? [0] : [-6, -5, -4, -3, -2, -1, 0]) {
    ventes.push(...inventerVentes(jourLocal(decalage), ventes.length + 1));
  }
  ecrire("ventes", ventes);
  return ventes;
}

function modifierProduit(id, changer) {
  ecrire("produits", lireProduits().map((p) => (p.id === id ? changer(p) : p)));
}

function clotureDuJour() {
  return lire("clotures", []).find((c) => c.jour === jourLocal());
}

function noter(auteur, action) {
  ecrire("journal", [{ jour: jourLocal(), heure: heureLocale(), auteur, action }, ...lire("journal", [])].slice(0, 200));
}

function toutEffacer() {
  for (const cle of ["ventes", "produits", "clients", "remboursements", "clotures", "journal", "commandes", "attente", "reglages", "poste"]) {
    localStorage.removeItem(`officine2-${cle}`);
  }
}
