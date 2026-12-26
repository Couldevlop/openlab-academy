// Icônes, emballages et mouvements. Aucune image à charger : tout est tracé ici.
const TRACES = {
  comptoir: "M4 9h16l-1.5 11h-13zM8 9l3-5M16 9l-3-5",
  tableau: "M3 20h18M6 16v-5M12 16V5M18 16v-8",
  ventes: "M6 3h12v18l-3-2-3 2-3-2-3 2zM9 8h6M9 12h6",
  stock: "M3 8l9-5 9 5v8l-9 5-9-5zM3 8l9 5 9-5M12 13v8",
  commandes: "M2 6h12v10H2zM14 10h4l4 3v3h-8M7 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM18 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z",
  clients: "M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21c0-4 3-7 7-7s7 3 7 7M16 4a4 4 0 0 1 0 7M18 14c2 1 4 3 4 7",
  cloture: "M5 11h14v10H5zM8 11V7a4 4 0 0 1 8 0v4",
  journal: "M12 7v5l3 2M4 8a9 9 0 1 1-1 5M4 3v5h5",
  reglages: "M4 7h10M18 7h2M4 17h2M10 17h10M16 9a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM8 19a2 2 0 1 0 0-4 2 2 0 0 0 0 4z",
  credit: "M5 3h14v18H5zM9 8h6M9 12h6M9 16h3",
  chercher: "M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM16 16l5 5",
  theme: "M20 14A8 8 0 1 1 10 4a7 7 0 0 0 10 10z",
  clavier: "M3 6h18v12H3zM7 10h.01M12 10h.01M17 10h.01M8 14h8",
  recommencer: "M4 4v6h6M4.5 10a8 8 0 1 1-.5 5",
  especes: "M2 6h20v12H2zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM5 9v.01M19 15v.01",
  mobile: "M7 2h10v20H7zM11 18h2",
  effacer: "M9 5h12v14H9l-6-7zM12 9l6 6M18 9l-6 6",
};

// forme de l'emballage : des couples [tracé, teinte]
const EMBALLAGES = {
  boite: [["M16 24l13-9h48l-13 9z", "clair"], ["M64 24l13-9v36l-13 9z", "fonce"], ["M16 24h48v36H16z", "blanc"],
    ["M16 47h48v13H16z", "plein"], ["M37 28h6v5h5v6h-5v5h-6v-5h-5v-6h5z", "plein"]],
  flacon: [["M38 7h20v11H38z", "fonce"], ["M37 20h22c7 3 9 7 9 12v27a6 6 0 0 1-6 6H34a6 6 0 0 1-6-6V32c0-5 2-9 9-12z", "plein"],
    ["M28 35h40v18H28z", "blanc"], ["M33 41h22v3H33zM33 47h14v2H33z", "clair"]],
  tube: [["M9 22h6v30H9z", "fonce"], ["M15 23l49 4v20l-49 4z", "plein"], ["M66 28h15v18H66z", "fonce"],
    ["M25 31h29v12H25z", "blanc"], ["M29 35h18v3H29z", "clair"]],
  sachet: [["M27 8h42v57H27z", "plein"], ["M27 8h42v8H27z", "fonce"], ["M33 26h30v24H33z", "blanc"],
    ["M48 30c5 6 6 9 6 11a6 6 0 0 1-12 0c0-2 1-5 6-11z", "clair"]],
  test: [["M35 6h26a6 6 0 0 1 6 6v48a6 6 0 0 1-6 6H35a6 6 0 0 1-6-6V12a6 6 0 0 1 6-6z", "plein"], ["M41 15h14v24H41z", "blanc"],
    ["M41 21h14v2H41zM41 29h14v2H41z", "fonce"], ["M48 57a6 6 0 1 0 0-12 6 6 0 0 0 0 12z", "clair"]],
  filet: [["M48 6l34 54H14z", "clair"], ["M48 6l12 54H36z", "plein"], ["M10 60h76v5H10z", "fonce"]],
};

function tracer(viewBox, className, formes) {
  const espace = "http://www.w3.org/2000/svg";
  const dessin = document.createElementNS(espace, "svg");
  dessin.setAttribute("viewBox", viewBox);
  dessin.setAttribute("class", className);
  dessin.setAttribute("aria-hidden", "true");
  for (const [d, classe = ""] of formes) {
    const trace = document.createElementNS(espace, "path");
    trace.setAttribute("d", d);
    trace.setAttribute("class", classe);
    dessin.append(trace);
  }
  return dessin;
}

function icone(nom) {
  return tracer("0 0 24 24", "icone", [[TRACES[nom]]]);
}

function emballage(p) {
  const formes = { "Boîte": "boite", Flacon: "flacon", Tube: "tube", Sachet: "sachet" };
  const genre = p.nom === "Moustiquaire" ? "filet" : p.nom.startsWith("Compresses") ? "boite" : formes[p.forme.split(" ")[0]] ?? "test";
  return tracer("0 0 96 72", `emballage rayon-${p.rayon}`, EMBALLAGES[genre]);
}

function avatar(nom) {
  const teinte = [...nom].reduce((somme, lettre) => somme + lettre.codePointAt(0), 0) % 6;
  return el("span", { className: `avatar rayon-${Object.keys(RAYONS)[teinte]}`, "aria-hidden": "true" }, nom.split(" ").map((m) => m[0]).join("").slice(0, 2));
}

// --- mouvements ---------------------------------------------------------------
function calme() {
  return matchMedia("(prefers-reduced-motion: reduce)").matches;
}

// Le montant défile jusqu'à sa valeur ; le texte exact est posé d'abord, au cas où l'onglet dort.
function defiler(noeud, depart, arrivee) {
  noeud.textContent = enFrancs(arrivee);
  if (calme() || depart === arrivee) return;
  const debut = performance.now();
  const avancer = (instant) => {
    const part = Math.min(1, Math.max(0, (instant - debut) / 420));
    const douce = 1 - (1 - part) ** 3;
    noeud.textContent = enFrancs(Math.round(depart + (arrivee - depart) * douce));
    if (part < 1) requestAnimationFrame(avancer);
  };
  requestAnimationFrame(avancer);
}

// L'emballage vole de sa case jusqu'au ticket : on voit où part ce qu'on vient de toucher.
function envoyerAuTicket(dessin) {
  if (calme() || !dessin || !$("ticket")) return;
  const depart = dessin.getBoundingClientRect();
  const ticket = $("ticket").getBoundingClientRect();
  const copie = dessin.cloneNode(true);
  copie.classList.add("en-vol");
  copie.style.cssText = `left:${depart.left}px;top:${depart.top}px;width:${depart.width}px;height:${depart.height}px`;
  document.body.append(copie);
  const x = ticket.left + 40 - depart.left;
  const y = ticket.top + 90 - depart.top;
  const vol = copie.animate([{ transform: "none" }, { transform: `translate(${x * 0.55}px, ${y * 0.5 - 70}px) scale(.8) rotate(-8deg)`, offset: 0.55 },
    { transform: `translate(${x}px, ${y}px) scale(.35)`, opacity: 0.3 }], { duration: 420, easing: "cubic-bezier(.3,.1,.3,1)" });
  vol.onfinish = () => copie.remove();
}
