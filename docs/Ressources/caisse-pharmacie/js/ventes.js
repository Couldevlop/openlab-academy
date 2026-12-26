// Écran « Ventes » : retrouver une vente, revoir son reçu, l'annuler, exporter la journée.
function numeroDansLaJournee(vente) {
  return ventesDuJour(lireVentes(), vente.jour).findIndex((v) => v.id === vente.id) + 1;
}

function afficherVentes(zone) {
  const duJour = ventesDuJour(lireVentes(), jourLocal());
  const clients = new Map(lireClients().map((c) => [c.id, c.nom]));
  const lignes = duJour.map((v) => {
    const cellules = [String(numeroDansLaJournee(v)), v.heure, clients.get(v.client) ?? "De passage", nomDesPaiements(v.paiements), v.caissier, enFrancs(v.total), enFrancs(v.aPayer)];
    return { vente: v, texte: cellules.join(" ").replace(/\s/g, " "), rang: el("tr", { className: v.annulee ? "annulee" : "" },
      cellules.map((c, i) => el("td", { className: i > 4 ? "nombre" : "" }, c)),
      el("td", { className: "gestes" }, bouton("Reçu", () => montrerRecu(v), "discret", { "aria-label": `Reçu de la vente de ${v.heure}` }),
        bouton(v.annulee ? "Annulée" : "Annuler", () => demanderAnnulation(v), "discret",
          { disabled: v.annulee || !estGerant() || Boolean(clotureDuJour()), "aria-label": `Annuler la vente de ${v.heure}` }))) };
  }).reverse();
  let filtre = "toutes";
  const recherche = el("input", { type: "search", id: "recherche", placeholder: "Heure, client, caisse ou montant", "aria-label": "Chercher une vente" });
  const filtres = el("div", {});
  const bilan = el("p", { className: "bilan", role: "status" });
  const filtrer = () => {
    garderLaPlace(() => filtres.replaceChildren(segments("Afficher", { toutes: "Toutes", annulees: "Annulées" }, filtre,
      (f) => { filtre = f; filtrer(); })));
    const vues = lignes.filter((l) => {
      l.rang.hidden = !(contient(l.texte, recherche.value.trim())
        && (filtre === "toutes" || l.vente.annulee));
      return !l.rang.hidden;
    });
    const total = vues.filter((l) => !l.vente.annulee).reduce((somme, l) => somme + l.vente.total, 0);
    bilan.replaceChildren(`${vues.length} ventes affichées, total hors annulations : `, el("strong", { id: "total-jour" }, enFrancs(total)));
  };
  recherche.oninput = filtrer;
  zone.append(el("div", { className: "outils" }, recherche, filtres, bouton("Exporter vers un tableur", () => exporterVentes(duJour))), bilan,
    estGerant() ? "" : reserveAuGerant("Annuler une vente"),
    tableau(["N°", "Heure", "Client", "Paiement", "Caisse", "Total", "Payé", ""], lignes.map((l) => l.rang)));
  filtrer();
}

function demanderAnnulation(vente) {
  confirmer("Annuler cette vente ?", `Vente de ${vente.heure}, ${enFrancs(vente.total)}. Les boîtes reviennent en stock et l'annulation reste au journal.`,
    "Annuler la vente", () => annulerVente(vente.id));
}

function annulerVente(id) {
  const ventes = lireVentes();
  const annulee = ventes.find((v) => v.id === id);
  const sorties = new Map(annulee.sorties ?? []);
  ecrire("produits", lireProduits().map((p) => (sorties.has(p.id) ? deplacerLots(p, sorties.get(p.id), 1) : p)));
  ecrire("ventes", ventes.map((v) => (v.id === id ? { ...v, annulee: true } : v)));
  noter(moi().nom, `Annulation de la vente ${id}, ${enFrancs(annulee.total)}`);
  ouvrir("ventes");
  annoncer("Vente annulée");
}

// Un texte qui commence comme une formule serait exécuté par le tableur : l'apostrophe le garde en texte.
function celluleDeTableur(valeur) {
  const texte = typeof valeur === "string" && /^[=+\-@\t\r]/.test(valeur) ? `'${valeur}` : String(valeur);
  return `"${texte.replaceAll('"', '""')}"`;
}

function exporterVentes(ventes) {
  const lignes = [["Numéro", "Jour", "Heure", "Total", "Payé", "Paiement", "Caisse", "Annulée"],
    ...ventes.map((v) => [v.id, v.jour, v.heure, v.total, v.aPayer, nomDesPaiements(v.paiements), v.caissier, v.annulee ? "oui" : "non"])];
  const texte = lignes.map((l) => l.map(celluleDeTableur).join(";")).join("\r\n");
  telecharger(`ventes-${jourLocal()}.csv`, "text/csv", "\ufeff", texte);
  annoncer(`${ventes.length} ventes exportées`);
}
