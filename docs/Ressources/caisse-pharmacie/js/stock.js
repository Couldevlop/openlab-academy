// Écrans « Stock » et « Commandes » : lots, seuils, retraits et réapprovisionnement.
function afficherStock(zone) {
  const jour = jourLocal();
  const produits = lireProduits().map((p) => ({ p, reste: quantiteVendable(p, jour), alertes: alertesDuProduit(p, jour, lireReglages().delai) }));
  const recherche = el("input", { type: "search", id: "recherche", placeholder: "Nom, dosage ou rayon", "aria-label": "Chercher dans le stock" });
  const filtres = el("div", {});
  const liste = el("div", {});
  let filtre = "tous";
  const garder = {
    tous: () => true, commander: ({ p }) => quantiteACommander(p, jour) > 0,
    lots: ({ alertes }) => alertes.some((a) => ["perime", "bientot"].includes(a.genre)),
  };
  const nombre = (cle) => produits.filter(garder[cle]).length;
  const dessiner = () => {
    garderLaPlace(() => filtres.replaceChildren(segments("Afficher", { tous: `Tout (${nombre("tous")})`,
      commander: `À commander (${nombre("commander")})`, lots: `Lots à surveiller (${nombre("lots")})` }, filtre, (f) => { filtre = f; dessiner(); })));
    const vus = produits.filter((x) => garder[filtre](x) && contient(`${libelle(x.p)} ${RAYONS[x.p.rayon]}`, recherche.value.trim()));
    liste.replaceChildren(vus.length ? tableau(["Produit", "Rayon", "En stock", "", ""], vus.map(({ p, reste, alertes }) =>
      el("tr", {}, el("td", {}, el("div", { className: "identite" }, emballage(p), el("span", {}, el("strong", {}, libelle(p)), el("br"), p.forme))),
        el("td", { className: `puce rayon-${p.rayon}` }, RAYONS[p.rayon]),
        el("td", {}, el("div", { className: "jauge" }, el("span", { className: reste <= p.seuil ? "bas" : "", style: `width:${Math.min(100, (reste / (p.seuil * 3)) * 100)}%` })),
          `${reste}, seuil ${p.seuil}`),
        el("td", {}, etiquettes(alertes)),
        el("td", { className: "gestes" }, bouton("Voir les lots", () => montrerFiche(p.id), "discret", { "aria-label": `Voir les lots : ${libelle(p)}` })))))
      : vide("Aucun produit ne correspond à cette recherche."));
  };
  recherche.oninput = dessiner;
  zone.append(frise(produits.map(({ p }) => p), jour), el("div", { className: "outils" }, recherche, filtres,
    estGerant() ? bouton("Ajouter un produit", () => modifierFiche(null), "principal") : ""), liste);
  dessiner();
}

// Une colonne par mois : on voit d'un coup d'œil quels lots vendre ou retirer en premier.
function frise(produits, jour) {
  const mois = (rang) => {
    const d = new Date(`${jour.slice(0, 7)}-15T12:00`);
    d.setMonth(d.getMonth() + rang);
    return d.toLocaleDateString("fr-CA").slice(0, 7);
  };
  const lots = produits.flatMap((p) => p.lots.filter((l) => l.quantite > 0).map((l) => ({ p, l }))).sort((a, b) => a.l.peremption.localeCompare(b.l.peremption));
  const colonne = (titre, garder, classe) => el("div", { className: classe }, lots.filter(garder).map(({ p, l }) =>
    bouton(p.nom, () => montrerFiche(p.id), `rayon-${p.rayon}`, { title: `${libelle(p)}, lot ${l.numero}, ${enDate(l.peremption)}`,
      "aria-label": `${libelle(p)}, lot ${l.numero}, péremption le ${enDate(l.peremption)}` })), el("span", {}, titre));
  return el("section", { className: "panneau" }, el("h2", {}, "Ce qui périme dans l'année"), el("div", { className: "frise" },
    colonne("Périmé", ({ l }) => l.peremption <= jour, "passe"),
    Array.from({ length: 12 }, (_, i) => mois(i)).map((m) => colonne(jourEnLettres(`${m}-15`, { month: "short" }), ({ l }) => l.peremption > jour && l.peremption.startsWith(m), ""))));
}

function montrerFiche(id) {
  const p = lireProduits().find((x) => x.id === id);
  const jour = jourLocal();
  const lots = [...p.lots].sort((a, b) => a.peremption.localeCompare(b.peremption));
  const numero = el("input", { id: "lot-numero", autocomplete: "off" });
  const peremption = el("input", { id: "lot-peremption", type: "date" });
  const quantite = el("input", { id: "lot-quantite", inputMode: "numeric" });
  const erreur = el("p", { className: "erreur", role: "alert" });
  const ajouter = () => {
    const lot = { numero: numero.value.trim(), peremption: peremption.value, quantite: Number(quantite.value) };
    erreur.textContent = verifierLot(p, lot, jour);
    if (erreur.textContent) return;
    modifierProduit(id, (x) => ({ ...x, lots: [...x.lots, lot] }));
    noter(moi().nom, `Entrée de ${lot.quantite} ${libelle(p)}, lot ${lot.numero}`);
    rafraichirFiche(id, `Lot ${lot.numero} ajouté`);
  };
  ouvrirBoite(libelle(p),
    el("p", {}, `${p.forme}, ${enFrancs(p.prix)}. ${quantiteVendable(p, jour)} en stock. Le premier lot de la liste sort en premier.`),
    estGerant() ? bouton("Modifier le produit", () => modifierFiche(p)) : "",
    tableau(["Lot", "Péremption", "Quantité", ""], lots.map((l) => {
      const perime = l.peremption <= jour;
      return el("tr", {}, el("td", {}, l.numero), el("td", {}, enDate(l.peremption)), el("td", { className: "nombre" }, String(l.quantite)),
        el("td", {}, perime && l.quantite > 0 && (estGerant()
          ? bouton("Retirer du stock", () => retirerLot(p, l), "danger") : el("span", { className: "etiquette perime" }, "Périmé"))));
    })),
    estGerant() ? el("div", {}, el("h3", {}, "Recevoir un lot"),
      el("div", { className: "champs" }, champ("Numéro du lot", numero), champ("Péremption", peremption), champ("Quantité", quantite)), erreur,
      bouton("Ajouter le lot", ajouter, "principal")) : reserveAuGerant("Recevoir ou retirer un lot"));
}

function modifierFiche(p) {
  const depart = p ?? { nom: "", dosage: "", forme: "Boîte de 10", rayon: "douleur", prix: "", seuil: 20, ordonnance: false };
  const saisie = (cle, autres = {}) => el("input", { id: `produit-${cle}`, value: depart[cle], maxLength: 60, autocomplete: "off", ...autres });
  const [nom, dosage, forme] = ["nom", "dosage", "forme"].map((cle) => saisie(cle));
  const [prix, seuil] = ["prix", "seuil"].map((cle) => saisie(cle, { inputMode: "numeric" }));
  const rayon = choix("produit-rayon", RAYONS, depart.rayon);
  const ordonnance = el("input", { type: "checkbox", id: "produit-ordonnance", checked: depart.ordonnance });
  const erreur = el("p", { className: "erreur", role: "alert" });
  const enregistrer = () => {
    const produits = lireProduits();
    const neuf = { nom: nom.value.trim(), dosage: dosage.value.trim(), forme: forme.value.trim(), rayon: rayon.value,
      prix: Number(prix.value), seuil: Number(seuil.value), ordonnance: ordonnance.checked };
    erreur.textContent = verifierProduit(neuf);
    if (erreur.textContent) return;
    const id = p ? p.id : Math.max(...produits.map((x) => x.id)) + 1;
    if (p) modifierProduit(id, (x) => ({ ...x, ...neuf }));
    else ecrire("produits", [...produits, { id, ...neuf, lots: [] }]);
    noter(moi().nom, `${p ? "Fiche modifiée" : "Produit ajouté"} : ${libelle(neuf)}, ${enFrancs(neuf.prix)}`);
    rafraichirFiche(id, p ? "Fiche enregistrée" : "Produit ajouté : recevez maintenant son premier lot");
  };
  ouvrirBoite(p ? `Modifier ${libelle(p)}` : "Ajouter un produit",
    el("div", { className: "champs" }, champ("Nom", nom), champ("Dosage ou taille", dosage), champ("Forme, par exemple Flacon de 100 ml", forme),
      champ("Rayon", rayon), champ("Prix (F)", prix), champ("Alerter à partir de", seuil)),
    el("label", { className: "coche" }, ordonnance, "Vendu sur ordonnance"), erreur,
    bouton(p ? "Enregistrer la fiche" : "Ajouter le produit", enregistrer, "principal"));
}

function retirerLot(p, lot) {
  modifierProduit(p.id, (x) => ({ ...x, lots: x.lots.filter((l) => l.numero !== lot.numero) }));
  noter(moi().nom, `Retrait du lot périmé ${lot.numero}, ${lot.quantite} ${libelle(p)}`);
  rafraichirFiche(p.id, `Lot ${lot.numero} retiré`);
}

function rafraichirFiche(id, message) {
  ouvrir(ecranOuvert);
  montrerFiche(id);
  annoncer(message);
}

// --- commandes ---------------------------------------------------------------
function afficherCommandes(zone) {
  const produits = lireProduits();
  const commandes = lire("commandes", []);
  const attendus = new Set(commandes.filter((c) => !c.recue).flatMap((c) => c.lignes.map(([id]) => id)));
  const conseils = produits.map((p) => [p, quantiteACommander(p, jourLocal())]).filter(([p, q]) => q > 0 && !attendus.has(p.id));
  const saisies = conseils.map(([p, q]) => [p, el("input", { type: "number", min: 0, step: 1, value: q, "aria-label": `Quantité à commander : ${libelle(p)}` })]);
  const commander = () => {
    const lignes = saisies.map(([p, s]) => [p.id, Number(s.value)]).filter(([, q]) => q !== 0);
    if (!lignes.length || lignes.some(([, q]) => !Number.isInteger(q) || q < 0)) return annoncer("Indiquez au moins une quantité, en nombre entier", "erreur");
    const id = commandes.length + 1;
    ecrire("commandes", [{ id, jour: jourLocal(), lignes, recue: false }, ...commandes]);
    noter(moi().nom, `Commande ${id}, ${lignes.length} produits`);
    ouvrir("commandes");
    annoncer(`Commande ${id} enregistrée`);
  };
  zone.append(estGerant() ? "" : reserveAuGerant("Commander et recevoir"),
    el("h2", {}, "À commander"),
    conseils.length ? el("div", {}, tableau(["Produit", "En stock", "Seuil", "Quantité à commander"], saisies.map(([p, s]) =>
      el("tr", {}, el("td", {}, el("div", { className: "identite" }, emballage(p), el("strong", {}, libelle(p)))), el("td", {}, String(quantiteVendable(p, jourLocal()))), el("td", {}, String(p.seuil)), el("td", {}, s)))),
      el("div", { className: "actions" }, bouton("Enregistrer la commande", commander, "principal", { disabled: !estGerant() })))
      : vide(attendus.size ? "Tout ce qui manque est déjà commandé." : "Aucun produit n'a atteint son seuil."),
    commandes.length ? el("h2", {}, "Commandes passées") : "",
    ...commandes.map((c) => el("article", { className: "commande" },
      el("div", {}, el("h3", {}, `Commande ${c.id} du ${enDate(c.jour)}`),
        el("p", {}, c.lignes.map(([id, q]) => `${q} × ${libelle(produits.find((p) => p.id === id))}`).join(", "))),
      c.recue ? el("span", { className: "etiquette recue" }, "Reçue") : bouton("Recevoir", () => recevoir(c), "", { disabled: !estGerant() }))));
}

function recevoir(commande) {
  const produits = lireProduits();
  const erreur = el("p", { className: "erreur", role: "alert" });
  const saisies = commande.lignes.map(([id, q]) => ({ p: produits.find((p) => p.id === id),
    numero: el("input", { id: `numero-${id}`, autocomplete: "off" }), peremption: el("input", { id: `peremption-${id}`, type: "date" }),
    quantite: el("input", { id: `quantite-${id}`, inputMode: "numeric", value: q }) }));
  const valider = () => {
    const lots = new Map(saisies.map((s) => [s.p.id, { numero: s.numero.value.trim(), peremption: s.peremption.value, quantite: Number(s.quantite.value) }]));
    const fautif = saisies.find((s) => verifierLot(s.p, lots.get(s.p.id), jourLocal()));
    if (fautif) {
      erreur.textContent = `${libelle(fautif.p)} : ${verifierLot(fautif.p, lots.get(fautif.p.id), jourLocal())}`;
      return fautif.numero.focus();
    }
    ecrire("produits", produits.map((p) => (lots.has(p.id) ? { ...p, lots: [...p.lots, lots.get(p.id)] } : p)));
    ecrire("commandes", lire("commandes", []).map((c) => (c.id === commande.id ? { ...c, recue: true } : c)));
    noter(moi().nom, `Réception de la commande ${commande.id}`);
    fermerBoite();
    ouvrir("commandes");
    annoncer("Commande reçue, le stock est à jour");
  };
  ouvrirBoite(`Recevoir la commande ${commande.id}`, el("p", {}, "Recopiez le numéro et la date inscrits sur chaque carton."),
    saisies.map((s) => el("fieldset", {}, el("legend", {}, libelle(s.p)), el("div", { className: "champs" },
      champ("Numéro du lot", s.numero), champ("Péremption", s.peremption), champ("Quantité reçue", s.quantite)))), erreur,
    bouton("Ajouter au stock", valider, "principal"));
}
