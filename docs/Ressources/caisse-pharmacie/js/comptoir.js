// Écran « Comptoir » : les produits à gauche, le ticket à droite, l'encaissement dans sa propre fenêtre.
const venteVide = () => ({ lignes: [], client: null, couverture: "aucune", mode: "", complement: "", recu: "", garderMonnaie: false, ordonnance: false });
let vente = venteVide();
let rayonChoisi = "tous";
let dernierMontant = 0;

function produitsTrouves() {
  const cherche = $("recherche").value.trim();
  return lireProduits().filter((p) =>
    (rayonChoisi === "tous" || p.rayon === rayonChoisi) && contient(`${libelle(p)} ${p.forme}`, cherche));
}

function afficherComptoir(zone) {
  const recherche = el("input", { type: "search", id: "recherche", placeholder: "Nom ou dosage, puis Entrée pour ajouter",
    "aria-label": "Chercher un produit", autocomplete: "off", oninput: dessinerProduits,
    onkeydown: (e) => {
      if (e.key !== "Enter") return;
      const premier = produitsTrouves().find((p) => quantiteVendable(p, jourLocal()) > 0);
      if (!premier) return annoncer("Aucun produit disponible sous ce nom", "erreur");
      ajouterAuPanier(premier.id);
      recherche.select();
    } });
  zone.append(el("div", { className: "comptoir" },
    el("section", { className: "etalage", "aria-label": "Produits" },
      el("div", { className: "chercher" }, icone("chercher"), recherche, el("kbd", {}, "F2")),
      el("div", { id: "rayons" }), el("div", { id: "produits" })),
    el("section", { id: "ticket", "aria-label": "Ticket en cours" })),
    el("a", { href: "#ticket", id: "vers-ticket", onclick: (e) => { e.preventDefault(); $("ticket").scrollIntoView({ behavior: calme() ? "auto" : "smooth" }); } }));
  dessinerProduits();
  dessinerTicket();
  if (matchMedia("(pointer: fine)").matches) recherche.focus();
}

function dessinerProduits() {
  garderLaPlace(() => $("rayons").replaceChildren(
    segments("Rayon", { tous: "Tout", ...RAYONS }, rayonChoisi, (rayon) => { rayonChoisi = rayon; dessinerProduits(); }, (r) => `puce rayon-${r}`)));
  const produits = produitsTrouves();
  $("produits").replaceChildren(...(produits.length ? produits.map(caseDeProduit)
    : [vide("Aucun produit ne correspond.", bouton("Voir tous les produits", () => {
      rayonChoisi = "tous";
      $("recherche").value = "";
      dessinerProduits();
    }))]));
  dessinerCompteurs();
}

function caseDeProduit(p) {
  const reste = quantiteVendable(p, jourLocal());
  return el("button", { type: "button", className: `case-produit rayon-${p.rayon}`, disabled: reste === 0, "data-id": p.id, onclick: () => ajouterAuPanier(p.id) },
    el("span", { className: "vitrine" }, emballage(p), p.ordonnance && el("span", { className: "ordonnance" }, "Ordonnance")),
    el("span", { className: "nom" }, p.nom), el("span", { className: "dosage" }, p.dosage), el("span", { className: "forme" }, p.forme),
    el("span", { className: "pied" }, el("strong", {}, enFrancs(p.prix)),
      el("span", { className: reste <= p.seuil ? "peu" : "" }, reste ? `${reste} en stock` : "Rupture")),
    el("span", { className: "compteur" }));
}

function dessinerCompteurs() {
  for (const boite of document.querySelectorAll(".case-produit")) {
    const ligne = vente.lignes.find((l) => l.id === Number(boite.dataset.id));
    boite.querySelector(".compteur").textContent = ligne ? String(ligne.quantite) : "";
  }
}

// --- panier ------------------------------------------------------------------
function ajouterAuPanier(id) {
  const ajoute = changerQuantite(id, (vente.lignes.find((l) => l.id === id)?.quantite ?? 0) + 1);
  if (ajoute) envoyerAuTicket(document.querySelector(`.case-produit[data-id="${id}"] .emballage`));
}

function changerQuantite(id, quantite) {
  const p = lireProduits().find((x) => x.id === id);
  const reste = quantiteVendable(p, jourLocal());
  if (quantite > reste) {
    annoncer(reste ? `Il ne reste que ${reste} ${libelle(p)}` : `${libelle(p)} est en rupture`, "erreur");
    return false;
  }
  const ligne = vente.lignes.find((l) => l.id === id);
  if (quantite === 0) vente.lignes = vente.lignes.filter((l) => l !== ligne);
  else if (ligne) ligne.quantite = quantite;
  else vente.lignes.push({ id, nom: libelle(p), prix: p.prix, ordonnance: p.ordonnance, quantite });
  if (ecranOuvert !== "comptoir") ouvrir("comptoir");
  else {
    dessinerTicket();
    dessinerCompteurs();
  }
  return true;
}

function choisirClient(id) {
  const client = lireClients().find((c) => c.id === id);
  vente.client = client ? client.id : null;
  vente.couverture = client ? client.couverture : "aucune";
}

function remplacerVente(nouvelle) {
  vente = nouvelle;
  ouvrir("comptoir");
}

function viderLePanier() {
  const ancienne = vente;
  remplacerVente(venteVide());
  annoncer("Panier vidé", "succes", () => remplacerVente(ancienne));
}

function mettreEnAttente() {
  if (!vente.lignes.length) return annoncer("Le panier est vide : rien à mettre en attente", "erreur");
  ecrire("attente", [...lire("attente", []), { ...vente, heure: heureLocale() }]);
  remplacerVente(venteVide());
  annoncer("Vente mise en attente, vous pouvez servir la personne suivante");
}

function reprendre(rang) {
  const attente = lire("attente", []);
  const [reprise] = attente.splice(rang, 1);
  if (vente.lignes.length) attente.push({ ...vente, heure: heureLocale() });
  ecrire("attente", attente);
  remplacerVente(reprise);
}

// --- ticket ------------------------------------------------------------------
function comptes() {
  const total = totalPanier(vente.lignes);
  const aPayer = total - partAssurance(total, lireReglages().taux[vente.couverture]);
  return { total, aPayer, recu: vente.recu === "" ? NaN : Number(vente.recu) };
}

function dessinerTicket() {
  const { total, aPayer } = comptes();
  const produits = lireProduits();
  const nombre = vente.lignes.reduce((somme, l) => somme + l.quantite, 0);
  const client = choix("client", { "": "Client de passage", ...Object.fromEntries(lireClients().map((c) => [c.id, c.nom])) }, vente.client ?? "");
  client.setAttribute("aria-label", "Client");
  client.onchange = () => { choisirClient(Number(client.value)); dessinerTicket(); };
  const montant = el("strong", {});
  const defilement = $("ticket").querySelector(".lignes")?.scrollTop ?? 0;
  garderLaPlace(() => $("ticket").replaceChildren(
    el("div", { className: "tete" }, el("h2", {}, nombre ? `Ticket, ${nombre} article${nombre > 1 ? "s" : ""}` : "Ticket"),
      nombre ? el("div", {}, bouton("Mettre en attente", mettreEnAttente, "discret", { title: "F4" }), bouton("Vider", viderLePanier, "discret")) : ""),
    el("div", { className: "attentes" }, lire("attente", []).map((a, i) =>
      bouton(`Reprendre ${a.heure}, ${enFrancs(totalPanier(a.lignes))}`, () => reprendre(i)))),
    el("div", { className: "client" }, icone("clients"), client),
    nombre ? el("ul", { className: "lignes" }, vente.lignes.map((l) => ligneDeTicket(l, produits)))
      : el("div", { className: "lignes" }, vide("Touchez un produit, ou tapez son nom puis Entrée. Il arrive ici.")),
    el("div", { className: "addition" },
      segments("Prise en charge", COUVERTURES, vente.couverture,
        (c) => { vente.couverture = c; dessinerTicket(); }),
      total !== aPayer ? el("p", { className: "ligne" }, `Total ${enFrancs(total)}`, el("span", {}, `pris en charge ${enFrancs(total - aPayer)}`)) : "",
      el("p", { className: "ligne a-payer" }, "À payer", montant),
      bouton(["Encaisser", el("kbd", {}, "F9")], ouvrirPaiement, "principal large", { disabled: nombre === 0 }))));
  $("ticket").querySelector(".lignes").scrollTop = defilement;
  defiler(montant, dernierMontant, aPayer);
  dernierMontant = aPayer;
  $("vers-ticket").hidden = nombre === 0;
  $("vers-ticket").textContent = `Voir le ticket, ${enFrancs(aPayer)}`;
}

function ligneDeTicket(l, produits) {
  return el("li", {}, emballage(produits.find((p) => p.id === l.id)),
    el("span", { className: "nom" }, l.nom, el("small", {}, `${enFrancs(l.prix)} l'unité`)),
    el("span", { className: "quantite" },
      bouton("−", () => changerQuantite(l.id, l.quantite - 1), "", { "aria-label": `Une boîte de moins : ${l.nom}` }),
      el("output", {}, String(l.quantite)),
      bouton("+", () => changerQuantite(l.id, l.quantite + 1), "", { "aria-label": `Une boîte de plus : ${l.nom}` })),
    el("strong", {}, enFrancs(l.prix * l.quantite)));
}

// --- encaissement ------------------------------------------------------------
function ouvrirPaiement() {
  if (!vente.lignes.length) return annoncer("Panier vide", "erreur");
  ouvrirBoite("Encaissement", el("div", { id: "paiement" }));
  $("boite").className = "paiement";
  $("boite").onkeydown = (e) => {
    if (e.key !== "F9" && (e.key !== "Enter" || e.target.tagName === "BUTTON")) return;
    e.preventDefault();
    encaisser();
  };
  dessinerPaiement();
}

function dessinerPaiement() {
  const { aPayer } = comptes();
  const especes = vente.mode === "especes";
  const saisir = (texte) => { vente.recu = texte; $("recu").value = texte; dessinerMonnaie(); };
  const taper = (touche) => saisir(touche === "effacer" ? vente.recu.slice(0, -1) : `${vente.recu}${touche}`.replace(/^0+/, "").slice(0, 7));
  const recu = el("input", { id: "recu", inputMode: "numeric", value: vente.recu, autocomplete: "off", placeholder: "0",
    oninput: (e) => { vente.recu = e.target.value.replace(/\s/g, ""); dessinerMonnaie(); } });
  garderLaPlace(() => $("paiement").replaceChildren(
    el("p", { className: "du" }, "À payer", el("strong", {}, enFrancs(aPayer))),
    vente.lignes.some((l) => l.ordonnance) ? el("label", { className: "case" },
      el("input", { type: "checkbox", id: "ordonnance", checked: vente.ordonnance, onchange: (e) => { vente.ordonnance = e.target.checked; } }),
      "J'ai vu l'ordonnance") : "",
    el("div", { className: "modes", role: "group", "aria-label": "Mode de paiement" }, modesAcceptes().map((mode) =>
      bouton([icone(famille(mode)), MODES[mode]], () => { vente.mode = mode; vente.complement = ""; dessinerPaiement(); $("recu")?.focus(); }, mode, { "aria-pressed": String(vente.mode === mode), "aria-label": MODES[mode] }))),
    especes ? el("div", { className: "especes-recues" },
      el("div", {}, champ("Montant reçu", recu), el("div", { className: "billets" }, montantsProposes(aPayer).map((m, i) =>
        bouton(i ? enFrancs(m) : "Compte juste", () => saisir(String(m))))),
        el("p", { className: "monnaie", id: "monnaie", role: "status" })),
      el("div", { className: "pave", role: "group", "aria-label": "Pavé numérique" }, ["7", "8", "9", "4", "5", "6", "1", "2", "3", "00", "0", "effacer"].map((t) =>
        bouton(t === "effacer" ? icone(t) : t, () => taper(t), "", { "aria-label": t === "effacer" ? "Effacer un chiffre" : t })))) : "",
    el("div", { id: "suite-paiement" }),
    bouton(["Valider le paiement", el("kbd", {}, "F9")], encaisser, "principal large")));
  dessinerMonnaie();
}

// Le crédit n'est proposé que pour un client connu.
function modesAcceptes() {
  return ["especes", ...lireReglages().operateurs, ...(vente.client ? ["credit"] : [])];
}

function dessinerMonnaie() {
  const { aPayer, recu } = comptes();
  const ecart = recu - aPayer;
  if ($("monnaie")) {
    $("monnaie").className = `monnaie ${ecart < 0 ? "baisse" : "hausse"}`;
    $("monnaie").replaceChildren(...(Number.isNaN(ecart) ? [] : [ecart < 0 ? "Il manque" : "À rendre", el("strong", {}, enFrancs(Math.abs(ecart)))]));
  }
  if (ecart >= 0 || !recu) vente.complement = "";
  garderLaPlace(() => $("suite-paiement").replaceChildren(suiteDuPaiement(aPayer, ecart)));
}

function suiteDuPaiement(aPayer, ecart) {
  const attendre = (montant, mode) => el("p", { className: "reserve" }, `Demandez ${enFrancs(montant)} par ${MODES[mode]}, et attendez la confirmation sur votre téléphone avant de valider.`);
  if (vente.mode in MOBILES) return attendre(aPayer, vente.mode);
  if (vente.mode === "credit") return el("p", { className: "reserve" }, `${enFrancs(aPayer)} seront inscrits au compte du client.`);
  if (ecart < 0 && Number(vente.recu) > 0) {
    const autres = Object.fromEntries(modesAcceptes().filter((m) => m !== "especes").map((m) => [m, MODES[m]]));
    return el("div", { className: "reserve" }, el("p", {}, `Compléter les ${enFrancs(-ecart)} avec`),
      segments("Compléter avec", autres, vente.complement, (m) => { vente.complement = m; dessinerMonnaie(); }, (m) => `puce ${m}`));
  }
  if (ecart > 0 && vente.client) {
    return el("label", { className: "coche" }, el("input", { type: "checkbox", id: "garder-monnaie", checked: vente.garderMonnaie,
      onchange: (e) => { vente.garderMonnaie = e.target.checked; } }), `Pas de monnaie ? Garder ${enFrancs(ecart)} sur son compte`);
  }
  return el("span", {});
}

function monnaieDe(recu, aPayer) {
  const reste = vente.mode === "especes" ? Math.max(0, recu - aPayer) : 0;
  return vente.garderMonnaie && vente.client ? { rendu: 0, avoir: reste } : { rendu: reste, avoir: 0 };
}

function encaisser() {
  const { total, aPayer, recu } = comptes();
  const erreur = clotureDuJour() ? "Échec" : verifierVente({ ...vente, aPayer, recu });
  if (erreur) return annoncer(erreur, "erreur");
  const ventes = lireVentes();
  const jour = jourLocal();
  const produits = lireProduits();
  let sorties;
  try {
    sorties = vente.lignes.map((l) => [l.id, choisirLesLots(produits.find((p) => p.id === l.id), l.quantite, jour)]);
  } catch {
    return annoncer("Le stock a changé : vérifiez les quantités du ticket", "erreur");
  }
  const faite = {
    id: ventes.length + 1, jour, heure: heureLocale(), lignes: vente.lignes.map((l) => [l.id, l.quantite, l.prix]), sorties, total,
    client: vente.client, couverture: vente.couverture, aPayer, paiements: repartirPaiement({ ...vente, aPayer, recu }), caissier: moi().nom, annulee: false,
    ...monnaieDe(recu, aPayer),
  };
  const parProduit = new Map(sorties);
  ecrire("produits", produits.map((p) => (parProduit.has(p.id) ? deplacerLots(p, parProduit.get(p.id), -1) : p)));
  ecrire("ventes", [...ventes, faite]);
  remplacerVente(venteVide());
  montrerRecu(faite, true);
}

function lignesDuRecu(faite) {
  const produits = lireProduits();
  return [...faite.lignes.map(([id, quantite, prix]) => [`${quantite} × ${libelle(produits.find((p) => p.id === id))}`, prix * quantite]),
    ["Total", faite.total], ...(faite.total === faite.aPayer ? [] : [[`Prise en charge ${COUVERTURES[faite.couverture]}`, faite.aPayer - faite.total]]),
    ...faite.paiements.map(([mode, montant]) => [MODES[mode], montant]),
    ...(faite.rendu ? [["Rendu", faite.rendu]] : []), ...(faite.avoir ? [["Monnaie gardée sur le compte", faite.avoir]] : [])];
}

async function copierLeRecu(faite) {
  const { nom, commune } = lireReglages();
  const texte = [`*${nom}*`, commune, `Vente ${faite.id}, le ${enDate(faite.jour)} à ${faite.heure}`, "",
    ...lignesDuRecu(faite).map(([quoi, montant]) => `${quoi} : ${enFrancs(montant)}`)].join("\n");
  try {
    await navigator.clipboard.writeText(texte);
    annoncer("Reçu copié : collez-le dans WhatsApp");
  } catch {
    annoncer("Votre navigateur refuse la copie. Imprimez le reçu.", "erreur");
  }
}

function montrerRecu(faite, nouvelle = false) {
  const { nom, commune, garde } = lireReglages();
  const client = lireClients().find((c) => c.id === faite.client);
  const suite = bouton(nouvelle ? "Client suivant" : "Fermer", fermerBoite, "principal large");
  ouvrirBoite(nouvelle ? "Paiement enregistré" : `Vente ${faite.id}`,
    nouvelle && faite.rendu ? el("p", { className: "du" }, "À rendre", el("strong", {}, enFrancs(faite.rendu))) : "",
    el("div", { className: "papier" },
      el("p", {}, el("strong", {}, nom), el("br"), commune, garde ? ", pharmacie de garde" : "", el("br"),
        `Vente ${faite.id}, le ${enDate(faite.jour)} à ${faite.heure}`, el("br"), `Servi par ${faite.caissier}${client ? `, pour ${client.nom}` : ""}`),
      el("div", { className: "articles" }, lignesDuRecu(faite).map(([quoi, montant]) =>
        el("p", { className: quoi === "Total" ? "ligne somme" : "ligne" }, quoi, el("span", {}, enFrancs(montant))))),
      faite.annulee && el("p", { className: "baisse" }, "Cette vente a été annulée.")),
    el("div", { className: "actions" }, bouton("Imprimer", () => window.print()), bouton("Copier pour WhatsApp", () => copierLeRecu(faite))),
    el("div", { className: "actions" }, suite));
  $("boite").className = "recu";
  suite.focus();
}
