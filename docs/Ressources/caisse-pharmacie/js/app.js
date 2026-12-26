// Démarrage, navigation, raccourcis et recherche générale.
const ECRANS = {
  comptoir: ["Comptoir", afficherComptoir], tableau: ["Tableau de bord", afficherTableau], ventes: ["Ventes", afficherVentes],
  stock: ["Stock", afficherStock], commandes: ["Commandes", afficherCommandes], clients: ["Clients", afficherClients],
  cloture: ["Clôture", afficherCloture], journal: ["Journal", afficherJournal], reglages: ["Réglages", afficherReglages],
};
let ecranOuvert = "comptoir";

function ouvrir(nom) {
  const nouveau = ecranOuvert !== nom;
  ecranOuvert = nom;
  const [titre, afficher] = ECRANS[nom];
  const manquants = lireProduits().filter((p) => quantiteACommander(p, jourLocal()) > 0).length;
  garderLaPlace(() => $("menu").replaceChildren(...Object.entries(ECRANS).map(([cle, [texte]]) =>
    el("button", { type: "button", onclick: () => ouvrir(cle), "aria-label": texte, ...(cle === nom ? { "aria-current": "page" } : {}) },
      icone(cle), texte, cle === "stock" && manquants > 0 && el("span", { className: "pastille", title: "Produits à commander" }, String(manquants))))));
  document.title = `${titre} | ${lireReglages().nom}`;
  $("titre").textContent = titre;
  $("garde").hidden = !lireReglages().garde;
  document.querySelectorAll(".en-vol").forEach((n) => n.remove());
  $("ecran").replaceChildren();
  afficher($("ecran"));
  if (!nouveau) return;
  scrollTo(0, 0);
  if (!calme()) $("ecran").animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: "ease-out" });
}

// --- recherche générale (Ctrl K) ---------------------------------------------
function chercherPartout() {
  const saisie = el("input", { type: "search", id: "partout", placeholder: "Un écran, un produit, un client", "aria-label": "Chercher partout", autocomplete: "off" });
  const resultats = el("div", { className: "resultats" });
  const possibles = [
    ...Object.entries(ECRANS).map(([cle, [titre]]) => [titre, "Ouvrir l'écran", () => ouvrir(cle)]),
    ...lireProduits().map((p) => [libelle(p), "Ajouter au ticket", () => ajouterAuPanier(p.id)]),
    ...lireClients().map((c) => [c.nom, "Servir ce client", () => servir(c.id)]),
  ];
  saisie.oninput = () => {
    const trouves = possibles.filter(([titre]) => contient(titre, saisie.value.trim())).slice(0, 8);
    resultats.replaceChildren(...(trouves.length ? trouves.map(([titre, action, faire]) =>
      el("button", { type: "button", onclick: () => { fermerBoite(); faire(); } }, el("strong", {}, titre), el("span", {}, action)))
      : [vide("Rien à ce nom.")]));
  };
  ouvrirBoite("Chercher partout", saisie, resultats);
  $("boite").onkeydown = (e) => {
    const boutons = [...resultats.querySelectorAll("button")];
    const rang = boutons.indexOf(document.activeElement);
    if (e.key === "Enter" && document.activeElement === saisie) { e.preventDefault(); boutons[0]?.click(); }
    if (e.key === "ArrowDown" && boutons.length) { e.preventDefault(); boutons[Math.min(rang + 1, boutons.length - 1)].focus(); }
    if (e.key === "ArrowUp") { e.preventDefault(); (boutons[rang - 1] ?? saisie).focus(); }
  };
  saisie.oninput();
  saisie.focus();
}

function montrerRaccourcis() {
  const raccourcis = [["Ctrl K", "Chercher partout"], ["F2", "Chercher un produit au comptoir"], ["Entrée", "Ajouter le premier produit trouvé"],
    ["F4", "Mettre la vente en attente"], ["F9", "Encaisser, puis valider le paiement"], ["Échap", "Fermer une fenêtre"]];
  ouvrirBoite("Raccourcis du clavier", ...raccourcis.map(([touche, effet]) => el("p", { className: "ligne" }, effet, el("kbd", {}, touche))));
}

document.addEventListener("keydown", (e) => {
  const ouverte = $("boite").open;
  if (e.ctrlKey && e.key.toLowerCase() === "k") {
    e.preventDefault();
    if (!ouverte) chercherPartout();
  } else if (ouverte) return;
  else if (e.key === "F2") {
    e.preventDefault();
    if (ecranOuvert !== "comptoir") ouvrir("comptoir");
    $("recherche").select();
  } else if (ecranOuvert === "comptoir" && !e.altKey && ["F4", "F9"].includes(e.key)) {
    e.preventDefault();
    if (e.key === "F4") mettreEnAttente();
    else ouvrirPaiement();
  }
});
$("boite").addEventListener("close", () => { $("boite").onkeydown = null; });
$("boite").addEventListener("mousedown", (e) => {
  const cadre = $("boite").getBoundingClientRect();
  if (e.target === $("boite") && (e.clientX < cadre.left || e.clientX > cadre.right || e.clientY < cadre.top || e.clientY > cadre.bottom)) fermerBoite();
});

// --- démarrage ---------------------------------------------------------------
function appliquerApparence() {
  const theme = lire("theme", "clair");
  document.documentElement.dataset.theme = theme;
  document.documentElement.dataset.couleur = lireReglages().couleur;
}

function reglage(id, nom, dessin, action) {
  $("reglages").append(bouton(icone(dessin), action, "", { id, title: nom, "aria-label": nom }));
}

function dessinerEquipe() {
  const { equipe } = lireReglages();
  const poste = choix("poste", Object.fromEntries(equipe.map((p, i) => [i, `${p.nom}, ${p.role}`])), equipe.indexOf(equipe.find((p) => p.nom === moi().nom)));
  poste.setAttribute("aria-label", "Qui tient la caisse");
  poste.onchange = () => {
    ecrire("poste", Number(poste.value));
    dessinerEquipe();
    ouvrir(ecranOuvert);
  };
  $("utilisateur").replaceChildren(avatar(moi().nom), poste);
}

dessinerEquipe();
appliquerApparence();
reglage("theme", "Changer de mode, clair ou sombre", "theme", () => {
  ecrire("theme", lire("theme", "clair") === "clair" ? "sombre" : "clair");
  appliquerApparence();
});
$("partout-ouvrir").prepend(icone("chercher"));
$("partout-ouvrir").onclick = chercherPartout;
reglage("raccourcis", "Raccourcis du clavier", "clavier", montrerRaccourcis);
reglage("reinitialiser", "Recommencer l'exercice", "recommencer", () => confirmer("Recommencer l'exercice ?",
  "Vos ventes, commandes et clôtures d'essai seront effacées, et les données de départ reviendront.", "Tout recommencer", () => {
    toutEffacer();
    dessinerEquipe();
    appliquerApparence();
    remplacerVente(venteVide());
    annoncer("L'exercice est revenu à son point de départ");
  }));
ouvrir("comptoir");
