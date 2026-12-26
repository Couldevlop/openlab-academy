// Écran « Clients » : prise en charge, achats récents, et retour au comptoir en un geste.
function afficherClients(zone) {
  const ventes = lireVentes().filter((v) => v.client && !v.annulee);
  const toutes = lireVentes();
  const remboursements = lire("remboursements", []);
  const clients = lireClients().map((c) => {
    const achats = ventes.filter((v) => v.client === c.id);
    return { ...c, achats, solde: soldeDuClient(toutes, remboursements, c.id), total: achats.reduce((somme, v) => somme + v.total, 0) };
  });
  const liste = el("div", {});
  const recherche = el("input", { type: "search", id: "recherche", placeholder: "Nom du client", "aria-label": "Chercher un client" });
  recherche.oninput = () => {
    const vus = clients.filter((c) => contient(c.nom, recherche.value.trim()));
    liste.replaceChildren(vus.length ? tableau(["Client", "Prise en charge", "Achats", "Total", "Compte", ""], vus.map((c) => el("tr", {},
      el("td", {}, el("div", { className: "identite" }, avatar(c.nom), el("strong", {}, c.nom))), el("td", {}, nomDeCouverture(c.couverture)), el("td", {}, String(c.achats.length)),
      el("td", {}, enFrancs(c.total)), el("td", {}, compteDe(c.solde)),
      el("td", { className: "gestes" }, bouton("Voir le compte", () => montrerAchats(c), "discret", { "aria-label": `Compte de ${c.nom}` }),
        bouton("Servir", () => servir(c.id), "", { "aria-label": `Servir ${c.nom}` })))))
      : vide("Aucun client à ce nom.", bouton("Ajouter ce client", () => nouveauClient(recherche.value.trim()))));
  };
  recherche.oninput();
  zone.append(el("div", { className: "outils" }, recherche, bouton("Ajouter un client", () => nouveauClient(""), "principal")), liste);
}

function servir(id) {
  choisirClient(id);
  fermerBoite();
  ouvrir("comptoir");
}

function compteDe(solde) {
  if (solde === 0) return "À jour";
  return el("strong", { className: solde > 0 ? "baisse" : "hausse" }, solde > 0 ? `Doit ${enFrancs(solde)}` : `Avoir de ${enFrancs(-solde)}`);
}

function remboursement(client) {
  const montant = el("input", { id: "rembourse", inputMode: "numeric", value: client.solde });
  const encaisserLe = () => {
    const valeur = Number(montant.value);
    if (clotureDuJour()) return annoncer("La journée est clôturée : encaissez demain", "erreur");
    if (!Number.isInteger(valeur) || valeur <= 0 || valeur > client.solde) return annoncer(`Indiquez un montant entre 1 et ${client.solde} F`, "erreur");
    ecrire("remboursements", [...lire("remboursements", []), { client: client.id, montant: valeur, jour: jourLocal(), heure: heureLocale() }]);
    noter(moi().nom, `${client.nom} rembourse ${enFrancs(valeur)}`);
    fermerBoite();
    ouvrir("clients");
    annoncer(`Remboursement de ${enFrancs(valeur)} enregistré`);
  };
  return el("div", { className: "reserve" }, el("p", {}, compteDe(client.solde)),
    el("div", { className: "outils" }, champ("Remboursé en espèces (F)", montant), bouton("Encaisser le remboursement", encaisserLe, "principal")));
}

function montrerAchats(client) {
  const produits = lireProduits();
  ouvrirBoite(client.nom, el("p", {}, `${nomDeCouverture(client.couverture)}. ${client.achats.length} achats, ${enFrancs(client.total)}.`),
    client.solde > 0 ? remboursement(client) : el("p", {}, compteDe(client.solde)),
    client.achats.length ? tableau(["Quand", "Produits", "Total"], client.achats.slice(-12).reverse().map((v) => el("tr", {},
      el("td", {}, `${enDate(v.jour)} à ${v.heure}`),
      el("td", {}, v.lignes.map(([id, q]) => `${q} × ${libelle(produits.find((p) => p.id === id))}`).join(", ")),
      el("td", { className: "nombre" }, enFrancs(v.total))))) : vide("Pas encore d'achat."),
    el("div", { className: "actions" }, bouton(`Servir ${client.nom}`, () => servir(client.id), "principal")));
}

function nouveauClient(nomPropose) {
  const nom = el("input", { id: "client-nom", value: nomPropose, maxLength: 60, autocomplete: "off" });
  const couverture = choix("client-couverture", Object.fromEntries(Object.keys(COUVERTURES).map((x) => [x, nomDeCouverture(x)])));
  const erreur = el("p", { className: "erreur", role: "alert" });
  const ajouter = () => {
    const clients = lireClients();
    const propre = nom.value.trim();
    if (!propre) erreur.textContent = "Indiquez le nom du client";
    else if (clients.some((c) => sansAccent(c.nom) === sansAccent(propre))) erreur.textContent = "Ce client existe déjà";
    else {
      ecrire("clients", [...clients, { id: clients.length + 1, nom: propre, couverture: couverture.value }]);
      fermerBoite();
      ouvrir("clients");
      annoncer(`${propre} ajouté aux clients`);
    }
  };
  ouvrirBoite("Ajouter un client", el("p", {}, "Exercice : utilisez un nom inventé."), champ("Nom", nom), champ("Prise en charge", couverture), erreur,
    bouton("Ajouter le client", ajouter, "principal"));
  nom.focus();
}
