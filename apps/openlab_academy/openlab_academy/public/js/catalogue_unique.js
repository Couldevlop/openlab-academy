/*
  Catalogue unique, côté navigateur.

  La redirection posée dans Website Settings suffit tant que le serveur est sollicité : adresse tapée,
  signet, lien venant du site public. Elle ne peut rien quand on est déjà dans le LMS : le bouton
  « Cours » de son menu change l'adresse sans requête, et la liste à plat réapparaît.

  On surveille donc l'adresse, et non le bouton. Le bouton est un <button> sans href : le reconnaître
  obligerait à lire son libellé, donc à dépendre de la langue de l'interface. La route, elle, ne change
  pas de nom. Tous les chemins vers la liste sont couverts du même coup, y compris le « See all » des
  pages de cours et un retour en arrière dans l'historique.

  La destination n'est pas écrite ici : le serveur la pose sur la balise, et elle vient du réglage
  « Catalogue unique ». Si l'administrateur corrige la cible dans Website Settings, ce script la suit.
  Si la case est décochée, le script n'est pas injecté du tout.
*/
(function () {
  "use strict";

  var balise = document.currentScript;
  var cible = balise && balise.getAttribute("data-catalogue");
  if (!cible) {
    return;  // sans destination, on ne devine pas : la liste du LMS reste telle quelle
  }

  // La liste, et elle seule. Une adresse de leçon commence par le même préfixe et doit s'ouvrir :
  // c'est elle qui porte la vidéo de la séance.
  var LISTE = /^\/lms\/courses\/?$/;

  function verifier() {
    if (LISTE.test(window.location.pathname)) {
      // `replace` et non `assign` : la liste ne doit pas s'installer dans l'historique, sinon le
      // retour en arrière y ramène et rebondit sans fin.
      window.location.replace(cible);
    }
  }

  // Le SPA navigue par l'API History, qui n'émet aucun événement : on enveloppe les deux méthodes.
  ["pushState", "replaceState"].forEach(function (nom) {
    var origine = window.history[nom];
    if (typeof origine !== "function") {
      return;
    }
    window.history[nom] = function () {
      var sortie = origine.apply(this, arguments);
      verifier();
      return sortie;
    };
  });

  window.addEventListener("popstate", verifier);
  verifier();
})();
