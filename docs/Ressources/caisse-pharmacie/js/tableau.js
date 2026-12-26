// Écrans « Tableau de bord » et « Journal ».
const OUVERTURE = 8;
const FERMETURE = 18;
let jourChoisi = null;
let totalAffiche = 0;

function veilleDe(jour) {
  const veille = new Date(`${jour}T12:00`);
  veille.setDate(veille.getDate() - 1);
  return veille.toLocaleDateString("fr-CA");
}

function afficherTableau(zone) {
  jourChoisi = jourLocal();
  totalAffiche = 0;
  zone.append(el("div", { id: "journee", className: "mosaique" }));
  dessinerTableau();
}

function dessinerTableau() {
  const ventes = lireVentes();
  const montant = el("strong", { className: "grand" });
  const total = totalDuJour(ventes, jourChoisi);
  garderLaPlace(() => $("journee").replaceChildren(
    el("section", { className: "vedette" }, resume(ventes, total, montant), courbe(ventes), semaine(ventes)),
    aFaire(), meilleures(ventes), paiements(ventes)));
  defiler(montant, totalAffiche, total);
  totalAffiche = total;
}

function resume(ventes, total, montant) {
  const nombre = ventesValides(ventes, jourChoisi).length;
  const avant = totalDuJour(ventes, veilleDe(jourChoisi));
  const ecart = avant ? Math.round(((total - avant) / avant) * 100) : null;
  return el("div", { className: "resume" },
    el("div", {}, el("h2", {}, `Ventes du ${jourEnLettres(jourChoisi, { weekday: "long", day: "numeric", month: "long" })}`), montant),
    el("p", {}, ecart !== null && el("span", { className: "tendance" }, ecart === 0 ? "Autant que la veille" : `${ecart > 0 ? "+" : "−"} ${Math.abs(ecart)} % sur la veille`),
      el("br"), `${nombre} ventes, ${enFrancs(nombre ? Math.round(total / nombre) : 0)} en moyenne`));
}

function semaine(ventes) {
  const jours = [-6, -5, -4, -3, -2, -1, 0].map((d) => ({ jour: jourLocal(d), total: totalDuJour(ventes, jourLocal(d)) }));
  const maximum = Math.max(...jours.map((j) => j.total), 1);
  return el("div", { className: "semaine", role: "group", "aria-label": "Choisir une journée" }, jours.map(({ jour, total }) =>
    el("button", { type: "button", "aria-pressed": String(jour === jourChoisi), "aria-label": `${jourEnLettres(jour, { weekday: "long" })}, ${enFrancs(total)}`,
      onclick: () => { jourChoisi = jour; dessinerTableau(); } },
      el("span", { className: "niveau" }, el("span", { style: `height:${(total / maximum) * 100}%` })),
      el("span", {}, jourEnLettres(jour, { weekday: "short", day: "numeric" }), el("strong", {}, `${Math.round(total / 1000)} k`)))));
}

// La journée choisie en plein, la veille en pointillés ; le repère suit la souris, le doigt ou les flèches.
function courbe(ventes) {
  const heures = (jour) => totalParHeure(ventes, jour).slice(OUVERTURE, FERMETURE);
  const [jour, veille] = [heures(jourChoisi), heures(veilleDe(jourChoisi))];
  const maximum = Math.max(...jour, ...veille, 1) * 1.12;
  const x = (i) => (i / (jour.length - 1)) * 1000;
  const y = (montant) => 200 - (montant / maximum) * 200;
  const trait = (valeurs) => valeurs.map((v, i) => {
    const milieu = x(i - 0.5);
    return i ? `C${milieu} ${y(valeurs[i - 1])} ${milieu} ${y(v)} ${x(i)} ${y(v)}` : `M0 ${y(v)}`;
  }).join("");
  const dessin = tracer("0 0 1000 200", "trace", [[`${trait(jour)}L1000 200L0 200z`, "aire"], [trait(veille), "hier"], [trait(jour), "ce-jour"]]);
  dessin.setAttribute("preserveAspectRatio", "none");
  const repere = el("span", { className: "repere" }, el("i", {}));
  const bulle = el("p", { className: "bulle", role: "status" });
  let choisie = jour.indexOf(Math.max(...jour));
  const montrer = (i) => {
    choisie = Math.min(jour.length - 1, Math.max(0, i));
    repere.style.left = `${x(choisie) / 10}%`;
    repere.firstChild.style.top = `${y(jour[choisie]) / 2}%`;
    bulle.replaceChildren(el("strong", {}, enFrancs(jour[choisie])), ` de ${choisie + OUVERTURE} h à ${choisie + OUVERTURE + 1} h, `,
      el("span", {}, `${enFrancs(veille[choisie])} la veille`));
  };
  montrer(choisie);
  const suivre = (e) => {
    const cadre = e.currentTarget.getBoundingClientRect();
    montrer(Math.round(((e.clientX - cadre.left) / cadre.width) * (jour.length - 1)));
  };
  return el("div", { className: "courbe" }, bulle,
    el("div", { className: "plan", tabIndex: 0, role: "group", "aria-label": "Ventes heure par heure, flèches gauche et droite pour parcourir",
      onpointermove: suivre, onpointerdown: suivre,
      onkeydown: (e) => { const pas = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (pas) { e.preventDefault(); montrer(choisie + pas); } } }, dessin, repere),
    el("div", { className: "heures" }, jour.map((_, i) => el("span", {}, `${i + OUVERTURE} h`))));
}

function aFaire() {
  const produits = lireProduits();
  const alertes = produits.map((p) => [p, alertesDuProduit(p, jourLocal(), lireReglages().delai)]).filter(([, a]) => a.length);
  const urgence = ([, a]) => (a.some((x) => ["rupture", "perime"].includes(x.genre)) ? 0 : a.some((x) => x.genre === "bas") ? 1 : 2);
  return el("section", { className: "a-faire" }, el("h2", {}, alertes.length ? `${alertes.length} choses à faire` : "À faire"),
    alertes.length ? el("ul", {}, alertes.sort((a, b) => urgence(a) - urgence(b)).map(([p, a]) => {
      const commander = quantiteACommander(p, jourLocal()) > 0;
      return el("li", {}, emballage(p), el("span", {}, el("strong", {}, libelle(p)), el("br"), etiquettes(a)),
        bouton(commander ? "Commander" : "Voir", () => (commander ? ouvrir("commandes") : montrerFiche(p.id)), "",
          { "aria-label": `${commander ? "Commander" : "Voir les lots"} : ${libelle(p)}` }));
    })) : vide("Rien à commander, aucun lot à surveiller."));
}

function meilleures(ventes) {
  const produits = lireProduits();
  const classement = meilleuresVentes(ventes, jourChoisi, 5);
  return el("section", { className: "meilleures" }, el("h2", {}, "Les plus vendus"), classement.map(([id, quantite]) => {
    const p = produits.find((x) => x.id === id);
    return el("div", { className: `rang rayon-${p.rayon}` }, emballage(p), el("span", {}, libelle(p),
      el("span", { className: "piste" }, el("span", { style: `width:${(quantite / classement[0][1]) * 100}%` }))), el("strong", {}, String(quantite)));
  }));
}

function paiements(ventes) {
  const total = totalDuJour(ventes, jourChoisi);
  const recus = Object.entries(MODES).map(([mode, texte]) => [mode, texte, encaisseParMode(ventes, jourChoisi, mode)]);
  const parts = [...recus, ["tiers", "CMU, mutuelles et assurances", total - recus.reduce((somme, [, , m]) => somme + m, 0)]].filter(([, , m]) => m > 0);
  return el("section", { className: "paiements" }, el("h2", {}, "D'où vient l'argent"),
    el("div", { className: "partage", "aria-hidden": "true" }, parts.map(([mode, , m]) => el("span", { className: mode, style: `flex-grow:${m}` }))),
    parts.map(([mode, texte, m]) => el("p", { className: `ligne puce ${mode}` }, `${texte}, ${Math.round((m / total) * 100)} %`, el("strong", {}, enFrancs(m)))));
}

function afficherJournal(zone) {
  const journal = lire("journal", []);
  zone.append(journal.length
    ? el("ol", { className: "fil" }, journal.map((j) => el("li", {}, avatar(j.auteur),
      el("span", {}, el("strong", {}, j.action), el("br"), `${j.auteur}, le ${enDate(j.jour)} à ${j.heure}`))))
    : vide("Le journal est vide. Les annulations, les commandes, les mouvements de stock et les clôtures s'y inscrivent tout seuls."));
}
