/* Avis de séance, côté navigateur.

   Le serveur refuse de terminer une séance tant que son avis n'est pas déposé, et l'interface du LMS,
   qui ne connaît pas cette règle, n'offre nulle part de le déposer. Sans ce script l'apprenant est
   devant une porte fermée dont personne ne lui donne la clé : il clique « terminé », reçoit un refus,
   et rien de ce qu'il peut faire à l'écran ne le lève.

   On guette donc le refus lui-même, et non un bouton. Le bouton de fin de séance change de forme et de
   libellé selon la leçon, la langue et la version du LMS ; le refus, lui, porte un nom que nous avons
   choisi — « SeanceInachevee » — et la liste de ce qui manque. C'est la couture de `paiement.js`.

   La demande refusée est rejouée après le dépôt, et c'est sa réponse qui est rendue à l'appelant : pour
   le LMS, l'enregistrement a réussi, et il enchaîne de lui-même. L'attente dure le temps que l'apprenant
   choisit ses étoiles — c'est voulu, le popup intervient juste avant de passer à la leçon suivante.

   La note ne débloque jamais rien d'autre qu'elle-même : si un quiz ou un devoir manque aussi, aucun
   popup ne s'ouvre et le refus passe tel quel. On ne propose pas de noter une séance qu'il reste à faire.
*/
(function () {
  'use strict'
  var w = window
  if (typeof w.fetch !== 'function' || w.fetch.openlabProgression) return
  var origine = w.fetch
  var d = w.document
  var REFUS = 'SeanceInachevee'
  var AVIS = 'avis'
  var NOTER = '/api/method/openlab_academy.entrypoints.avis.noter_lecon'
  var ETOILES = 5
  var STYLE = [
    '.ol-avis{position:fixed;inset:0;z-index:2147483000;display:flex;align-items:center;',
    'justify-content:center;background:rgba(15,23,42,.6)}',
    '.ol-avis-boite{background:#fff;border-radius:12px;padding:28px 32px;max-width:420px;',
    'box-shadow:0 20px 50px rgba(0,0,0,.25);font-family:inherit;text-align:center}',
    '.ol-avis-titre{font-size:18px;font-weight:600;margin:0 0 6px}',
    '.ol-avis-sous{font-size:14px;color:#475569;margin:0 0 20px}',
    '.ol-avis-etoiles{display:flex;gap:6px;justify-content:center;margin-bottom:20px}',
    '.ol-avis-etoile{font-size:30px;line-height:1;background:none;border:0;cursor:pointer;',
    'color:#cbd5e1;padding:2px 4px}',
    '.ol-avis-etoile:hover,.ol-avis-etoile.ol-pleine{color:#f59e0b}',
    '.ol-avis-fermer{background:none;border:0;color:#64748b;font-size:13px;cursor:pointer;',
    'text-decoration:underline}',
  ].join('')

  function feuille() {
    if (!d || d.getElementById('ol-avis-style')) return
    var balise = d.createElement('style')
    balise.id = 'ol-avis-style'
    balise.textContent = STYLE // constante littérale : aucune valeur du serveur n'entre ici
    ;(d.head || d.documentElement).appendChild(balise)
  }

  /** Vrai si le refus ne tient qu'à l'avis : le travail de la séance, lui, ne se rachète pas. */
  function seul_l_avis_manque(corps) {
    if (!corps || corps.exc_type !== REFUS || !Array.isArray(corps.manques)) return false
    return corps.manques.length === 1 && corps.manques[0] === AVIS
  }

  /** Ouvre le choix des étoiles. Rend la note choisie, ou 0 si l'apprenant referme. */
  function demander(titre) {
    return new Promise(function (choisi) {
      feuille()
      var fond = d.createElement('div')
      fond.className = 'ol-avis'
      fond.setAttribute('role', 'dialog')
      fond.setAttribute('aria-modal', 'true')
      var boite = d.createElement('div')
      boite.className = 'ol-avis-boite'
      var entete = d.createElement('p')
      entete.className = 'ol-avis-titre'
      entete.textContent = 'Votre avis sur cette leçon'
      var sous = d.createElement('p')
      sous.className = 'ol-avis-sous'
      // textContent, jamais innerHTML : le titre vient du serveur, il ne doit pas pouvoir être du balisage.
      sous.textContent = titre
        ? 'Comment avez-vous trouvé « ' + titre + ' » ?'
        : 'Donnez une note de 1 à 5 étoiles pour passer à la suite.'
      var rangee = d.createElement('div')
      rangee.className = 'ol-avis-etoiles'

      function fermer(note) {
        if (fond.parentNode) fond.parentNode.removeChild(fond)
        d.removeEventListener('keydown', touche)
        choisi(note)
      }
      function touche(e) {
        if (e.key === 'Escape') fermer(0)
      }

      var boutons = []
      function peindre(jusqu_a) {
        boutons.forEach(function (b, i) {
          b.className = 'ol-avis-etoile' + (i < jusqu_a ? ' ol-pleine' : '')
        })
      }
      for (var n = 1; n <= ETOILES; n += 1) {
        var etoile = d.createElement('button')
        etoile.type = 'button'
        etoile.className = 'ol-avis-etoile'
        etoile.textContent = '★'
        etoile.setAttribute('data-etoiles', String(n))
        etoile.setAttribute('aria-label', n + ' étoile' + (n > 1 ? 's' : ''))
        ;(function (note, bouton) {
          bouton.addEventListener('click', function () {
            fermer(note)
          })
          bouton.addEventListener('mouseenter', function () {
            peindre(note)
          })
        })(n, etoile)
        boutons.push(etoile)
        rangee.appendChild(etoile)
      }
      rangee.addEventListener('mouseleave', function () {
        peindre(0)
      })

      var renoncer = d.createElement('button')
      renoncer.type = 'button'
      renoncer.className = 'ol-avis-fermer'
      renoncer.setAttribute('data-fermer', '1')
      renoncer.textContent = 'Plus tard'
      renoncer.addEventListener('click', function () {
        fermer(0)
      })

      boite.appendChild(entete)
      boite.appendChild(sous)
      boite.appendChild(rangee)
      boite.appendChild(renoncer)
      fond.appendChild(boite)
      ;(d.body || d.documentElement).appendChild(fond)
      d.addEventListener('keydown', touche)
      if (boutons.length) boutons[0].focus()
    })
  }

  function noter(lecon, etoiles) {
    return origine
      .call(w, NOTER, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        credentials: 'same-origin',
        body: JSON.stringify({ lecon: lecon, etoiles: etoiles }),
      })
      .then(function (r) {
        return !!(r && r.ok)
      })
      .catch(function () {
        return false
      })
  }

  function enveloppe() {
    var soi = this
    var args = arguments
    return origine.apply(soi, args).then(function (reponse) {
      var type = (reponse.headers && reponse.headers.get('content-type')) || ''
      if (reponse.ok || type.indexOf('application/json') === -1) return reponse
      return reponse
        .clone()
        .json()
        .then(function (corps) {
          // Sans nom de séance, noter reviendrait à deviner : on laisse le refus parler.
          if (!seul_l_avis_manque(corps) || typeof corps.lecon !== 'string' || !corps.lecon) {
            return reponse
          }
          return demander(typeof corps.titre === 'string' ? corps.titre : '').then(function (note) {
            if (!note) return reponse // « Plus tard » : le refus reste le refus
            return noter(corps.lecon, note).then(function (depose) {
              if (!depose) return reponse
              // Rejeu : c'est la réponse de la seconde demande que reçoit le LMS, qui enchaîne.
              return origine.apply(soi, args)
            })
          })
        })
        .catch(function () {
          return reponse
        })
    })
  }
  enveloppe.openlabProgression = true
  w.fetch = enveloppe
})()
