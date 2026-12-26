// Écran « Réglages » : adapter l'application à sa pharmacie, la sauvegarder, la restaurer.
const COULEURS = { foret: "Forêt", lagune: "Lagune", savane: "Savane", bissap: "Bissap" };
const LISTES_SAUVEES = ["produits", "ventes", "clients", "remboursements", "clotures", "commandes", "journal", "attente"];
const TAILLE_MAXIMALE = 5000000;

function afficherReglages(zone) {
  if (!estGerant()) {
    zone.append(reserveAuGerant("Modifier les réglages"));
    return;
  }
  const r = lireReglages();
  const texte = (id, valeur) => el("input", { id, value: valeur, maxLength: 80, autocomplete: "off" });
  const nombre = (id, valeur) => el("input", { id, type: "number", min: 0, step: 1, value: valeur });
  const nom = texte("r-nom", r.nom);
  const commune = texte("r-commune", r.commune);
  const garde = el("input", { type: "checkbox", id: "r-garde", checked: r.garde });
  const fond = nombre("r-fond", r.fond);
  const delai = nombre("r-delai", r.delai);
  const taux = Object.keys(COUVERTURES).filter((c) => c !== "aucune").map((c) => [c, nombre(`r-taux-${c}`, r.taux[c])]);
  const operateurs = Object.keys(MOBILES).map((m) => [m, el("input", { type: "checkbox", id: `r-${m}`, checked: r.operateurs.includes(m) })]);
  const equipe = el("textarea", { id: "r-equipe", rows: 5, value: r.equipe.map((p) => `${p.nom}, ${p.role}`).join("\n") });
  // la couleur s'essaie tout de suite, sans toucher aux autres champs en cours de saisie
  const couleurs = el("div", {});
  const choisirCouleur = (couleur) => {
    ecrire("reglages", { ...lireReglages(), couleur });
    appliquerApparence();
    garderLaPlace(() => couleurs.replaceChildren(segments("Couleur", COULEURS, couleur, choisirCouleur, (c) => `couleur-${c}`)));
  };
  choisirCouleur(r.couleur);
  const enregistrer = () => {
    const nouveaux = {
      ...lireReglages(), nom: nom.value.trim(), commune: commune.value.trim(), garde: garde.checked, fond: Number(fond.value), delai: Number(delai.value),
      taux: { aucune: 0, ...Object.fromEntries(taux.map(([c, saisie]) => [c, Number(saisie.value)])) },
      operateurs: operateurs.filter(([, saisie]) => saisie.checked).map(([m]) => m), equipe: lireEquipe(equipe.value),
    };
    const erreur = verifierReglages(nouveaux);
    if (erreur) return annoncer(erreur, "erreur");
    const personne = moi().nom;
    ecrire("reglages", nouveaux);
    ecrire("poste", Math.max(0, nouveaux.equipe.findIndex((p) => p.nom === personne)));
    noter(personne, "Réglages modifiés");
    dessinerEquipe();
    ouvrir("reglages");
    annoncer("Réglages enregistrés");
  };
  zone.append(el("div", { className: "deux" },
    el("section", {}, el("h2", {}, "La pharmacie"), champ("Nom, imprimé sur les reçus", nom), champ("Commune et ville", commune),
      el("label", { className: "coche" }, garde, "De garde cette semaine"),
      el("h3", {}, "Couleur"), couleurs,
      el("h3", {}, "Équipe"), champ("Une personne par ligne : nom, puis caissière, caissier ou gérant", equipe)),
    el("section", {}, el("h2", {}, "La caisse"),
      el("div", { className: "champs" }, champ("Fond de caisse du matin (F)", fond), champ("Prévenir avant péremption (jours)", delai)),
      el("h3", {}, "Mobile money accepté"), operateurs.map(([m, saisie]) => el("label", { className: `coche puce ${m}` }, saisie, MOBILES[m])),
      el("h3", {}, "Part prise en charge (%)"), el("p", { className: "aide" }, "Taux d'exercice : recopiez ceux de vos conventions."),
      el("div", { className: "champs" }, taux.map(([c, saisie]) => champ(COUVERTURES[c], saisie)))),
    el("section", {}, el("h2", {}, "Sauvegarde"),
      el("p", {}, "Tout est gardé dans ce navigateur, même sans Internet ni courant. Copiez une sauvegarde sur une clé USB chaque soir."),
      el("div", { className: "actions" }, bouton("Télécharger une sauvegarde", sauvegarder), bouton("Restaurer un fichier", choisirSauvegarde)))),
    el("div", { className: "actions" }, bouton("Enregistrer les réglages", enregistrer, "principal")));
}

function lireEquipe(texte) {
  return texte.split("\n").map((ligne) => ligne.trim()).filter(Boolean).map((ligne) => {
    const virgule = ligne.lastIndexOf(",");
    return virgule < 0 ? { nom: ligne, role: "caissier" } : { nom: ligne.slice(0, virgule).trim(), role: ligne.slice(virgule + 1).trim().toLowerCase() };
  });
}

function telecharger(nom, type, ...morceaux) {
  const lien = el("a", { download: nom, href: URL.createObjectURL(new Blob(morceaux, { type })) });
  lien.click();
  URL.revokeObjectURL(lien.href);
}

function sauvegarder() {
  const contenu = Object.fromEntries(LISTES_SAUVEES.map((cle) => [cle, lire(cle, [])]));
  telecharger(`pharmacie-${jourLocal()}.json`, "application/json", JSON.stringify({ ...contenu, reglages: lireReglages() }));
  noter(moi().nom, "Sauvegarde téléchargée");
  annoncer("Sauvegarde téléchargée");
}

function choisirSauvegarde() {
  const fichier = el("input", { type: "file", accept: ".json,application/json" });
  fichier.onchange = async () => {
    const [choisi] = fichier.files;
    let contenu = null;
    try {
      if (choisi.size <= TAILLE_MAXIMALE) contenu = JSON.parse(await choisi.text());
    } catch {
      contenu = null;
    }
    if (!sauvegardeValable(contenu)) return annoncer("Ce fichier n'est pas une sauvegarde de cette application", "erreur");
    confirmer("Remplacer toutes les données ?", `Le fichier « ${choisi.name} » remplacera les ventes, le stock et les réglages actuels.`, "Restaurer", () => {
      for (const cle of LISTES_SAUVEES) ecrire(cle, contenu[cle]);
      ecrire("reglages", contenu.reglages);
      ecrire("poste", 0);
      location.reload();
    });
  };
  fichier.click();
}

function sauvegardeValable(contenu) {
  return Boolean(contenu) && LISTES_SAUVEES.every((cle) => Array.isArray(contenu[cle])) && contenu.produits.length > 0
    && contenu.produits.every((p) => p && Number.isInteger(p.prix) && Array.isArray(p.lots) && p.rayon in RAYONS)
    && contenu.ventes.every((v) => v && Number.isInteger(v.total) && Array.isArray(v.lignes) && Array.isArray(v.paiements))
    && Boolean(contenu.reglages) && Array.isArray(contenu.reglages.equipe) && Array.isArray(contenu.reglages.operateurs)
    && Boolean(contenu.reglages.taux) && verifierReglages(contenu.reglages) === "";
}
