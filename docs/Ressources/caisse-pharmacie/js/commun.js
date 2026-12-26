// Outils partagés par les écrans. Tout texte passe par `el`, qui n'interprète jamais de balise.
const MOBILES = { wave: "Wave", orange: "Orange Money", mtn: "MTN MoMo", moov: "Moov Money" };
const MODES = { especes: "Espèces", ...MOBILES, credit: "À crédit" };
const COUVERTURES = { aucune: "Aucune", cmu: "CMU", mutuelle: "Mutuelle", assurance: "Assurance" };
const $ = (id) => document.getElementById(id);

function el(balise, proprietes = {}, ...enfants) {
  const noeud = document.createElement(balise);
  for (const [nom, valeur] of Object.entries(proprietes)) {
    if (nom.includes("-") || nom === "style" || nom === "role") noeud.setAttribute(nom, valeur);
    else noeud[nom] = valeur;
  }
  noeud.append(...enfants.flat().filter((e) => e !== null && e !== undefined && e !== false));
  return noeud;
}

function bouton(texte, action, className = "", autres = {}) {
  return el("button", { type: "button", className, onclick: action, ...autres }, texte);
}

function choix(id, options, valeur) {
  const liste = el("select", { id }, Object.entries(options).map(([value, texte]) => el("option", { value }, texte)));
  if (valeur !== undefined) liste.value = valeur;
  return liste;
}

function champ(libelle, saisie) {
  return el("div", { className: "champ" }, el("label", { htmlFor: saisie.id }, libelle), saisie);
}

// Une rangée de boutons dont un seul est actif : filtres, modes de paiement, prises en charge.
function segments(libelle, options, actif, choisir, classe = () => "") {
  return el("div", { className: "segments", role: "group", "aria-label": libelle },
    Object.entries(options).map(([cle, texte]) =>
      bouton(texte, () => choisir(cle), classe(cle), { "aria-pressed": String(cle === actif), "aria-label": `${libelle} : ${texte}` })));
}

function tableau(entetes, lignes) {
  return el("div", { className: "defile" }, el("table", {},
    el("thead", {}, el("tr", {}, entetes.map((t) => el("th", {}, t)))), el("tbody", {}, lignes)));
}

function etiquettes(alertes) {
  return alertes.map((a) => el("span", { className: `etiquette ${a.genre}` }, a.texte));
}

function vide(texte, ...suite) {
  return el("div", { className: "vide" }, el("p", {}, texte), suite);
}

function libelle(produit) {
  return `${produit.nom} ${produit.dosage}`;
}

function famille(mode) {
  return mode in MOBILES ? "mobile" : mode;
}

function nomDesPaiements(paiements) {
  return paiements.map(([mode]) => MODES[mode]).join(" et ");
}

function nomDeCouverture(couverture) {
  return couverture === "aucune" ? "Sans prise en charge" : `${COUVERTURES[couverture]}, ${lireReglages().taux[couverture]} %`;
}

function sansAccent(texte) {
  return texte.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase();
}

function contient(texte, cherche) {
  return sansAccent(cherche).split(/\s+/).every((mot) => sansAccent(texte).includes(mot));
}

function enDate(jour) {
  return jour.split("-").reverse().join("/");
}

function jourEnLettres(jour, options) {
  return new Date(`${jour}T12:00`).toLocaleDateString("fr-FR", options);
}

// Un message en bas de l'écran, avec au besoin un bouton pour revenir en arrière.
function annoncer(texte, genre = "succes", revenir = null) {
  const message = el("div", { className: `message ${genre}`, role: genre === "erreur" ? "alert" : "status" }, el("span", {}, texte),
    revenir && bouton("Annuler", () => { message.remove(); revenir(); }));
  $("messages").replaceChildren(message);
  // refermer puis rouvrir place le message au-dessus de la fenêtre en cours
  $("messages").hidePopover();
  $("messages").showPopover();
  setTimeout(() => message.remove(), revenir ? 8000 : 5000);
}

function ouvrirBoite(titre, ...contenu) {
  $("boite").className = "";
  $("boite").onkeydown = null;
  $("boite").replaceChildren(
    el("div", { className: "tete" }, el("h2", {}, titre), bouton("Fermer", fermerBoite, "discret")), ...contenu.flat().filter(Boolean));
  if (!$("boite").open) $("boite").showModal();
}

function fermerBoite() {
  $("boite").close();
}

function confirmer(titre, explication, action, faire) {
  ouvrirBoite(titre, el("p", {}, explication), el("div", { className: "actions" },
    bouton(action, () => { fermerBoite(); faire(); }, "danger"), bouton("Ne rien changer", fermerBoite)));
}

// Redessine une zone sans faire perdre sa place à qui travaille au clavier.
function garderLaPlace(dessiner) {
  const avant = document.activeElement;
  const nom = avant?.getAttribute("aria-label");
  const id = avant?.id;
  dessiner();
  if (document.activeElement !== document.body) return;
  const retrouve = (id && $(id)) || (nom && document.querySelector(`[aria-label="${CSS.escape(nom)}"]`));
  if (retrouve) retrouve.focus();
}

function moi() {
  const { equipe } = lireReglages();
  return equipe[lire("poste", 0)] ?? equipe[0];
}

function estGerant() {
  return moi().role === "gérant";
}

function reserveAuGerant(action) {
  return el("p", { className: "reserve" }, `${action} : réservé au gérant. Changez de personne en haut à droite.`);
}
