/* Deux liens sur la page d'une formation, dans l'espace de cours : son déroulement, et l'aide.

   Le LMS est une application d'une seule page : l'adresse change sans rechargement. On la relit donc à
   intervalle régulier, et le bloc ne paraît que sur la page d'une formation, jamais sur une leçon, où il
   recouvrirait le texte. */
(function () {
  'use strict'
  var d = document
  if (window.openlabAideCours) return
  window.openlabAideCours = true
  var FORMATION = /^\/lms\/courses\/([^/]+)\/?$/
  var vue = null

  function lien(texte, adresse) {
    var a = d.createElement('a')
    a.textContent = texte
    a.href = adresse
    a.style.cssText = 'color:#1e293b;font-size:14px;font-weight:600;text-decoration:underline;padding:4px 0'
    return a
  }

  function actualiser() {
    var trouve = FORMATION.exec(window.location.pathname)
    var nom = trouve && trouve[1] !== 'new' ? trouve[1] : null
    if (nom === vue) return
    vue = nom
    var ancien = d.getElementById('ol-aide-cours')
    if (ancien) ancien.remove()
    if (!nom) return
    var bloc = d.createElement('nav')
    bloc.id = 'ol-aide-cours'
    bloc.setAttribute('aria-label', 'Aide de la formation')
    // sur téléphone, le LMS a sa barre de navigation en bas : on se pose au-dessus
    var bas = window.innerWidth < 640 ? 76 : 16
    bloc.style.cssText = 'position:fixed;right:16px;bottom:' + bas + 'px;z-index:40;display:flex;gap:18px;background:#fff;' +
      'border:1px solid #cbd5e1;border-radius:8px;padding:8px 16px'
    // le nom vient de l'adresse, déjà encodé : il y retourne tel quel, jamais dans du HTML
    bloc.appendChild(lien('Déroulement', '/parcours/' + nom + '/deroulement'))
    bloc.appendChild(lien("Besoin d'aide", '/parcours/' + nom + '/aide'))
    d.body.appendChild(bloc)
  }

  function demarrer() {
    actualiser()
    window.setInterval(actualiser, 700)
  }
  if (d.body) demarrer()
  else d.addEventListener('DOMContentLoaded', demarrer)
})()
