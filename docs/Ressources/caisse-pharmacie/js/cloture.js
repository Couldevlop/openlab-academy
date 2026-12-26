// Écran « Clôture » : compter le tiroir billet par billet, justifier l'écart, figer la journée.
function afficherCloture(zone) {
  const jour = jourLocal();
  const ventes = lireVentes();
  const { fond } = lireReglages();
  const attendu = especesAttendues({ ventes, remboursements: lire("remboursements", []), jour, fond });
  const especes = encaisseParMode(ventes, jour, "especes");
  const faite = clotureDuJour();
  const ligne = (texte, montant) => el("p", { className: "ligne" }, texte, el("strong", {}, enFrancs(montant)));
  const bilan = el("section", {}, el("h2", {}, "Ce que la journée a donné"),
    ligne("Total des ventes", totalDuJour(ventes, jour)), Object.keys(MODES).filter((m) => m !== "especes").map((m) => ligne(MODES[m], encaisseParMode(ventes, jour, m))),
    el("h3", {}, "Dans le tiroir"), ligne("Fond de caisse du matin", fond), ligne("Ventes en espèces", especes),
    ligne("Crédits remboursés et monnaie gardée", attendu - fond - especes),
    el("p", { className: "ligne a-payer" }, "Attendu dans le tiroir", el("strong", {}, enFrancs(attendu))));
  zone.append(el("div", { className: "deux" }, faite ? clotureFaite(faite) : estGerant() ? comptage(attendu)
    : el("section", {}, el("h2", {}, "Compter le tiroir"), reserveAuGerant("Clôturer la journée")), bilan));
}

function clotureFaite(c) {
  return el("section", {}, el("h2", {}, "Journée clôturée"),
    el("p", {}, `Par ${c.auteur}, à ${c.heure}. Compté : ${enFrancs(c.compte)}. Écart : ${enFrancs(c.compte - c.attendu)}.`),
    c.motif && el("p", {}, `Motif : ${c.motif}`));
}

function comptage(attendu) {
  const nombres = {};
  const motif = el("input", { id: "motif", maxLength: 200, autocomplete: "off" });
  const zoneMotif = champ("D'où vient l'écart ?", motif);
  const resultat = el("p", { className: "ligne a-payer", role: "status" });
  const ecart = el("p", { className: "ligne" });
  const calculer = () => {
    const compte = totalCompte(nombres);
    resultat.replaceChildren("Compté", el("strong", {}, enFrancs(compte)));
    ecart.className = `ligne ${compte === attendu ? "hausse" : "baisse"}`;
    ecart.replaceChildren(compte === attendu ? "Le compte est juste" : compte < attendu ? "Il manque" : "Il y a en trop",
      el("strong", {}, enFrancs(Math.abs(compte - attendu))));
    zoneMotif.hidden = compte === attendu;
  };
  const coupures = COUPURES.map((valeur) => {
    const sousTotal = el("output", {}, enFrancs(0));
    const saisie = el("input", { type: "number", min: 0, step: 1, id: `coupure-${valeur}`, placeholder: "0" });
    saisie.oninput = () => {
      nombres[valeur] = Math.max(0, Math.trunc(Number(saisie.value)));
      sousTotal.textContent = enFrancs(valeur * nombres[valeur]);
      calculer();
    };
    return el("div", { className: "coupure" }, el("label", { htmlFor: saisie.id }, enFrancs(valeur)), saisie, sousTotal);
  });
  calculer();
  return el("section", {}, el("h2", {}, "Compter le tiroir"), el("p", {}, "Combien de billets et de pièces de chaque valeur ?"),
    coupures, resultat, ecart, zoneMotif,
    bouton("Clôturer la journée", () => cloturer(totalCompte(nombres), attendu, motif.value), "principal large"));
}

function cloturer(compte, attendu, motif) {
  const erreur = verifierCloture(compte, attendu, motif);
  if (erreur) return annoncer(erreur, "erreur");
  confirmer("Clôturer la journée ?", "Plus aucune vente ne pourra être enregistrée ni annulée aujourd'hui.", "Clôturer", () => {
    const cloture = { jour: jourLocal(), heure: heureLocale(), auteur: moi().nom, compte, attendu, motif: motif.trim() };
    ecrire("clotures", [...lire("clotures", []), cloture]);
    noter(cloture.auteur, `Clôture de caisse, écart ${enFrancs(compte - attendu)}`);
    ouvrir("cloture");
    annoncer("Journée clôturée");
  });
}
