/* Avis de séance, côté navigateur.

   Le serveur refuse d'ouvrir une séance tant que celle qui la précède n'est pas notée, et l'interface
   du LMS, qui ne connaît pas cette règle, n'offre nulle part de la noter. Sans ce script l'apprenant
   est devant une porte fermée dont personne ne lui donne la clé.

   La séance, elle, se termine et s'envoie normalement : l'avis ne la ferme pas. Il se demande au
   passage à la suivante, qui est aussi le seul moment où il a du sens — on note une leçon qu'on vient
   de faire, pas une qu'on n'a pas encore ouverte.

   On guette le refus lui-même, et non un bouton : le bouton change de forme et de libellé selon la
   leçon, la langue et la version du LMS ; le refus, lui, porte un nom que nous avons choisi —
   « SeanceInachevee » — avec la liste de ce qui manque et la séance à noter. Couture de `paiement.js`.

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
  // Le verrou natif ne refuse pas : il rend 200 avec `locked`, le titre de la leçon demandée et
  // l'adresse de repli. Seule cette demande-là est relue ; cloner chaque réponse réussie du LMS
  // coûterait cher pour rien.
  var OUVERTURE = 'lms.lms.utils.get_lesson'
  var ETOILES = 5
  // Le LMS lance plusieurs demandes pour une même page : sans ce garde-fou, deux refus ouvriraient
  // deux popups l'un sur l'autre, et la seconde note écraserait la première.
  var ouvert = false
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
    '.ol-avis-detail{text-align:left;border-top:1px solid #e2e8f0;padding-top:16px;margin-bottom:16px}',
    '.ol-avis-consigne{font-size:13px;color:#475569;margin:0 0 12px}',
    '.ol-avis-point{display:flex;gap:10px;align-items:flex-start;font-size:14px;color:#1e293b;',
    'margin-bottom:10px;cursor:pointer;line-height:1.35}',
    '.ol-avis-point input{margin-top:2px;width:16px;height:16px;flex:none;cursor:pointer}',
    '.ol-avis-valider{background:#1e293b;color:#fff;border:0;border-radius:8px;padding:9px 22px;',
    'font-size:14px;cursor:pointer;margin-bottom:12px;width:100%}',
    '.ol-avis-valider:hover{background:#0f172a}',
    '.ol-mot{position:fixed;left:50%;top:24px;transform:translateX(-50%);z-index:2147482500;',
    'background:#1e293b;color:#fff;border-radius:10px;padding:14px 18px;max-width:560px;',
    'box-shadow:0 10px 30px rgba(15,23,42,.35);font-family:inherit;font-size:14px;line-height:1.4}',
    '.ol-mot-texte{margin:0 0 10px}',
    '.ol-mot-actions{display:flex;gap:14px;align-items:center}',
    '.ol-mot-noter{background:#fff;color:#1e293b;border:0;border-radius:8px;padding:7px 16px;',
    'font-size:13px;font-family:inherit;cursor:pointer}',
    '.ol-mot-fermer{background:none;border:0;color:#cbd5e1;font-size:13px;font-family:inherit;',
    'cursor:pointer;text-decoration:underline}',
    '.ol-suite{position:fixed;right:24px;bottom:24px;z-index:2147482000}',
    '.ol-suite-bouton{background:#1e293b;color:#fff;border:0;border-radius:10px;padding:12px 20px;',
    'font-size:14px;font-family:inherit;cursor:pointer;box-shadow:0 8px 24px rgba(15,23,42,.25);',
    'max-width:320px;text-align:left;line-height:1.3}',
    '.ol-suite-bouton:hover:not(:disabled){background:#0f172a}',
    '.ol-suite-bouton:disabled{background:#e2e8f0;color:#64748b;cursor:not-allowed;box-shadow:none}',
  ].join('')

  function feuille() {
    if (!d || d.getElementById('ol-avis-style')) return
    var balise = d.createElement('style')
    balise.id = 'ol-avis-style'
    balise.textContent = STYLE // constante littérale : aucune valeur du serveur n'entre ici
    ;(d.head || d.documentElement).appendChild(balise)
  }

  /** Retire le mot courant, s'il y en a un. La leçon vient de s'ouvrir : le laisser dire
   * « cette page reste vide » par-dessus serait un mensonge de plus. */
  function oter_le_mot() {
    var ancien = d && d.querySelector('[data-ol-mot]')
    if (ancien && ancien.parentNode) ancien.parentNode.removeChild(ancien)
  }

  /** Un mot à l'apprenant, en haut de la page. Un seul à la fois, et jamais de balisage.
   *
   * Le refus du verrou n'est pas une erreur : le serveur rend 200 avec `locked`, et l'interface du
   * LMS suit l'adresse de repli sans rien dire. L'apprenant tape une adresse, atterrit ailleurs, et
   * ne sait ni qu'il a été refusé ni pourquoi. Le mot ne remplace pas le renvoi, il le nomme.
   *
   * Il vit hors de la barre du bouton : `poser()` efface `[data-ol-barre]` chaque seconde, et le
   * mot partirait avec elle.
   */
  function dire(texte, action) {
    if (!d) return null
    feuille()
    var ancien = d.querySelector('[data-ol-mot]')
    if (ancien && ancien.parentNode) ancien.parentNode.removeChild(ancien)
    var boite = d.createElement('div')
    boite.className = 'ol-mot'
    boite.setAttribute('data-ol-mot', '1')
    boite.setAttribute('role', 'status')
    var ligne = d.createElement('p')
    ligne.className = 'ol-mot-texte'
    // textContent, jamais innerHTML : le titre de la leçon vient du serveur.
    ligne.textContent = texte
    boite.appendChild(ligne)
    var actions = d.createElement('div')
    actions.className = 'ol-mot-actions'
    if (action) {
      var faire = d.createElement('button')
      faire.type = 'button'
      faire.className = 'ol-mot-noter'
      faire.setAttribute('data-ol-mot-noter', '1')
      faire.textContent = action.libelle
      faire.addEventListener('click', function () {
        if (boite.parentNode) boite.parentNode.removeChild(boite)
        action.faire()
      })
      actions.appendChild(faire)
    }
    var fermer = d.createElement('button')
    fermer.type = 'button'
    fermer.className = 'ol-mot-fermer'
    fermer.setAttribute('data-ol-mot-fermer', '1')
    fermer.textContent = 'Fermer'
    fermer.addEventListener('click', function () {
      if (boite.parentNode) boite.parentNode.removeChild(boite)
    })
    actions.appendChild(fermer)
    boite.appendChild(actions)
    ;(d.body || d.documentElement).appendChild(boite)
    return boite
  }

  /** Vrai si le refus ne tient qu'à l'avis : le travail de la séance, lui, ne se rachète pas. */
  function seul_l_avis_manque(corps) {
    if (!corps || corps.exc_type !== REFUS || !Array.isArray(corps.manques)) return false
    return corps.manques.length === 1 && corps.manques[0] === AVIS
  }

  /** Ouvre les étoiles, puis les propositions. Rend {etoiles, points}, ou null si l'apprenant referme.
   *
   * Deux temps, et c'est voulu : la note se donne d'un geste, et c'est une fois donnée qu'on
   * demande pourquoi. Déplier les cinq propositions d'emblée ferait un formulaire, et un
   * formulaire se saute. Le détail s'ouvre quel que soit le nombre d'étoiles : une bonne note a
   * autant à apprendre à l'équipe qu'une mauvaise.
   */
  function demander(titre, propositions) {
    if (ouvert) return Promise.resolve(0)
    return new Promise(function (choisi) {
      ouvert = true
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

      function fermer(avis) {
        ouvert = false
        if (fond.parentNode) fond.parentNode.removeChild(fond)
        d.removeEventListener('keydown', touche)
        choisi(avis)
      }
      function touche(e) {
        if (e.key === 'Escape') fermer(null)
      }

      var boutons = []
      var choix = 0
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
            choix = note
            peindre(note)
            deplier()
          })
          bouton.addEventListener('mouseenter', function () {
            peindre(note)
          })
        })(n, etoile)
        boutons.push(etoile)
        rangee.appendChild(etoile)
      }
      rangee.addEventListener('mouseleave', function () {
        peindre(choix)
      })

      // Le dépliant : construit tout de suite, posé seulement au premier clic sur une étoile.
      var detail = d.createElement('div')
      detail.className = 'ol-avis-detail'
      detail.setAttribute('data-detail', '1')
      var consigne = d.createElement('p')
      consigne.className = 'ol-avis-consigne'
      consigne.textContent =
        'Cochez ce que vous avez apprécié. Ce que vous laissez vide nous dit où progresser.'
      detail.appendChild(consigne)
      var cases = []
      ;(propositions || []).forEach(function (p) {
        if (!p || typeof p.code !== 'string') return
        var ligne = d.createElement('label')
        ligne.className = 'ol-avis-point'
        var coche = d.createElement('input')
        coche.type = 'checkbox'
        coche.setAttribute('data-point', p.code)
        var texte = d.createElement('span')
        // textContent : le libellé vient du serveur, il ne doit pas pouvoir être du balisage.
        var libelle = typeof p.libelle === 'string' ? p.libelle : p.code
        texte.textContent = libelle
        // Porté sur la case elle-même : sans lui, un lecteur d'écran annonce « on », la valeur du
        // champ, et l'apprenant coche sans savoir quoi.
        coche.setAttribute('aria-label', libelle)
        ligne.appendChild(coche)
        ligne.appendChild(texte)
        detail.appendChild(ligne)
        cases.push({ code: p.code, boite: coche })
      })

      var confirmer = d.createElement('button')
      confirmer.type = 'button'
      confirmer.className = 'ol-avis-valider'
      confirmer.setAttribute('data-valider', '1')
      confirmer.textContent = 'Valider mon avis'
      confirmer.addEventListener('click', function () {
        fermer({
          etoiles: choix,
          points: cases
            .filter(function (c) {
              return c.boite.checked
            })
            .map(function (c) {
              return c.code
            }),
        })
      })

      var renoncer = d.createElement('button')
      renoncer.type = 'button'
      renoncer.className = 'ol-avis-fermer'
      renoncer.setAttribute('data-fermer', '1')
      renoncer.textContent = 'Plus tard'
      renoncer.addEventListener('click', function () {
        fermer(null)
      })

      function deplier() {
        if (detail.parentNode) return
        boite.insertBefore(detail, renoncer)
        boite.insertBefore(confirmer, renoncer)
      }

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

  function noter(lecon, avis) {
    // Frappe refuse tout POST sans son jeton de session. Le LMS le pose sur `window.csrf_token` et
    // l'envoie sous ce nom d'en-tête ; on fait exactement comme lui. Sans cela le dépôt échoue en
    // silence, le rejeu n'a pas lieu, et l'apprenant retrouve le même refus sans comprendre pourquoi.
    var entetes = { 'Content-Type': 'application/json', Accept: 'application/json' }
    if (w.csrf_token) entetes['X-Frappe-CSRF-Token'] = w.csrf_token
    return origine
      .call(w, NOTER, {
        method: 'POST',
        headers: entetes,
        credentials: 'same-origin',
        body: JSON.stringify({ lecon: lecon, etoiles: avis.etoiles, points: avis.points }),
      })
      .then(function (r) {
        return !!(r && r.ok)
      })
      .catch(function () {
        return false
      })
  }

  /** Nomme le refus du verrou, et rend la réponse intacte pour que le LMS fasse son renvoi.
   *
   * `not_found` voyage avec `locked` exactement pour qu'on ne mente pas ici : envoyer travailler
   * les leçons précédentes pour ouvrir une leçon qui n'existe pas serait un mensonge, et le
   * LMS distingue les deux cas précisément pour qu'on puisse le dire.
   */
  function dire_le_verrou(adresse, reponse) {
    if (adresse.indexOf(OUVERTURE) === -1) return reponse
    return reponse
      .clone()
      .json()
      .then(function (corps) {
        var etat = corps && corps.message
        if (!etat || etat.locked !== 1) return reponse
        if (etat.not_found === 1) {
          dire('Cette leçon n’existe pas. Vous êtes ramené à votre leçon en cours.')
          return reponse
        }
        var nom = typeof etat.title === 'string' ? etat.title : ''
        dire(
          (nom ? '« ' + nom + ' » est encore verrouillée' : 'Cette leçon est encore verrouillée') +
            ' : terminez la leçon précédente pour l’ouvrir. Vous êtes ramené à votre leçon en cours.',
        )
        return reponse
      })
      .catch(function () {
        return reponse
      })
  }

  /** Le mot qui remplace la page vide après « Plus tard », et rouvre les étoiles. */
  function reprendre(lecon, titre, propositions, soi, args) {
    dire(
      'Pour ouvrir cette leçon, il reste à noter ' +
        (titre ? '« ' + titre + ' »' : 'la leçon précédente') +
        '. Tant qu’elle n’est pas notée, cette page reste vide.',
      {
        libelle: 'Noter maintenant',
        faire: function () {
          demander(titre, propositions).then(function (avis) {
            if (avis === 0) return null
            if (!avis || !avis.etoiles) return reprendre(lecon, titre, propositions, soi, args)
            return noter(lecon, avis).then(function (depose) {
              if (!depose) return reprendre(lecon, titre, propositions, soi, args)
              oter_le_mot()
              // Déposée : la leçon s'ouvre maintenant. On recharge l'adresse courante, que le
              // LMS n'a jamais quittée, plutôt que de deviner où renvoyer.
              if (w.location && w.location.reload) w.location.reload()
            })
          })
        },
      },
    )
  }

  // Posé plus bas, quand le bouton existe : l'enveloppe le prévient qu'un envoi vient de passer.
  var apres_envoi = null

  function enveloppe() {
    var soi = this
    var args = arguments
    var init = args[1]
    var envoi = !!(init && init.method && String(init.method).toUpperCase() !== 'GET')
    return origine.apply(soi, args).then(function (reponse) {
      // Après un envoi, la progression a pu bouger : le bouton redemande son état.
      if (envoi && apres_envoi) apres_envoi()
      var type = (reponse.headers && reponse.headers.get('content-type')) || ''
      if (type.indexOf('application/json') === -1) return reponse
      if (reponse.ok) return dire_le_verrou(String(args[0] || ''), reponse)
      return reponse
        .clone()
        .json()
        .then(function (corps) {
          // Sans nom de séance, noter reviendrait à deviner : on laisse le refus parler.
          if (!seul_l_avis_manque(corps) || typeof corps.lecon !== 'string' || !corps.lecon) {
            return reponse
          }
          var propositions = Array.isArray(corps.points) ? corps.points : []
          var titre = typeof corps.titre === 'string' ? corps.titre : ''
          return demander(titre, propositions).then(function (avis) {
            // `demander` rend 0 quand un popup est déjà ouvert : le LMS lance plusieurs
            // demandes par page, et la seconde n'est pas un refus de l'apprenant. L'annoncer
            // comme tel écrirait « cette page reste vide » sous un popup qu'il remplit.
            if (avis === 0) return reponse
            if (!avis || !avis.etoiles) {
              // « Plus tard » laissait l'apprenant sur la leçon refusée, dont le LMS n'a jamais
              // reçu le contenu : une page entièrement vide, sans la moindre issue. Le refus reste
              // un refus, mais il se voit, et la note se reprend d'un clic.
              reprendre(corps.lecon, titre, propositions, soi, args)
              return reponse
            }
            return noter(corps.lecon, avis).then(function (depose) {
              if (!depose) {
                // Rien n'est parti, et la page restera vide : le dire, et laisser de quoi reprendre.
                reprendre(corps.lecon, titre, propositions, soi, args)
                return reponse
              }
              oter_le_mot()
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

  // --- Le bouton vers la séance suivante -------------------------------------------------------
  //
  // Le LMS *cache* ce bouton tant que la séance suivante est verrouillée. L'apprenant arrive donc
  // au bas d'une page sans rien pour avancer, et sans savoir s'il a fini : le silence ne distingue
  // pas « c'est la dernière » de « il vous reste le quiz ». Un bouton grisé qui nomme ce qui manque
  // dit les deux, et devient cliquable au moment exact où la séance est en règle.
  //
  // L'état vient du serveur, jamais de la page : le navigateur ne connaît ni l'ordre des chapitres,
  // ni le score exigé par le quiz.
  var ETAT = '/api/method/openlab_academy.entrypoints.avis.etat_de_la_seance'
  var ACHEVER = '/api/method/openlab_academy.entrypoints.lms.mark_lesson_progress'
  var ADRESSE = /^\/lms\/courses\/([^/]+)\/learn\/(\d+)-(\d+)\/?$/
  // Les codes sont ceux du domaine, pas des synonymes : un libellé qui ne correspond à rien
  // laisserait l'apprenant devant le code brut, au moment où il cherche ce qui lui manque.
  var LIBELLES = { quiz: 'le quiz', livrable: 'le livrable à déposer', lecture: 'la lecture',
                   avis: "l'avis" }
  var posee = ''
  var acheve = false

  /** Le parcours et les numéros de la séance affichée, ou null si la page n'en montre aucune. */
  function seance_affichee() {
    var trouve = ADRESSE.exec((w.location && w.location.pathname) || '')
    return trouve ? { cours: trouve[1], chapitre: trouve[2], numero: trouve[3] } : null
  }

  function manque_dit(codes) {
    var noms = (codes || []).map(function (c) {
      return LIBELLES[c] || c
    })
    if (!noms.length) return ''
    return 'Terminez d’abord cette séance : il reste ' + noms.join(' et ') + '.'
  }

  function dessiner(ou, etat) {
    var ancien = d.querySelector('[data-ol-barre]')
    if (ancien && ancien.parentNode) ancien.parentNode.removeChild(ancien)
    if (!etat || !etat.suivante) return // dernière séance : rien à proposer, et pas de bouton mort

    feuille()
    var barre = d.createElement('div')
    barre.className = 'ol-suite'
    barre.setAttribute('data-ol-barre', '1')
    var bouton = d.createElement('button')
    bouton.type = 'button'
    bouton.className = 'ol-suite-bouton'
    bouton.setAttribute('data-ol-suivante', etat.suivante)
    // textContent : le titre vient du serveur, il ne doit pas pouvoir être du balisage.
    bouton.textContent = etat.titre_suivante ? 'Leçon suivante · ' + etat.titre_suivante : 'Leçon suivante'
    bouton.disabled = !etat.travail_acheve
    bouton.title = etat.travail_acheve
      ? 'Ouvrir la leçon suivante'
      : manque_dit(etat.manques)
    bouton.addEventListener('click', function () {
      if (bouton.disabled) return
      bouton.disabled = true
      // Valider avant de naviguer. Sans cela la séance ne passait jamais « achevée » : le LMS
      // n'offre aucun contrôle pour la terminer, et cette barre est la seule affordance de fin
      // de leçon. L'avis de la séance n'étant réclamé qu'à l'ouverture de la suivante, et
      // seulement si celle-ci est achevée, l'apprenant restait coincé entre deux portes dont la
      // première ne s'était jamais refermée.
      //
      // L'appel passe par `origine`, le fetch d'avant notre enveloppe : ce n'est pas ici qu'on
      // veut ouvrir le popup, mais à l'ouverture de la séance suivante, où le serveur nommera
      // l'avis manquant.
      //
      // Une erreur ne retient personne : le serveur reste juge de ce qui s'ouvre, et il refusera
      // la suivante s'il le faut. Immobiliser quelqu'un dont le travail est fait parce que le
      // réseau a hoqueté serait le punir d'une panne.
      achever(ou).then(function () {
        w.location.href = '/lms/courses/' + ou.cours + '/learn/' + etat.suivante
      })
    })
    barre.appendChild(bouton)
    ;(d.body || d.documentElement).appendChild(barre)
  }

  /** Marque la séance affichée comme achevée. Ne lève jamais : voir le clic du bouton. */
  function achever(ou) {
    var entetes = { 'Content-Type': 'application/json', Accept: 'application/json' }
    if (w.csrf_token) entetes['X-Frappe-CSRF-Token'] = w.csrf_token
    return origine
      .call(w, ACHEVER, {
        method: 'POST',
        headers: entetes,
        credentials: 'same-origin',
        body: JSON.stringify({ course: ou.cours, chapter_number: ou.chapitre, lesson_number: ou.numero }),
      })
      .then(
        function () {},
        function () {},
      )
  }

  function interroger(ou) {
    var entetes = { 'Content-Type': 'application/json', Accept: 'application/json' }
    if (w.csrf_token) entetes['X-Frappe-CSRF-Token'] = w.csrf_token
    return origine
      .call(w, ETAT, {
        method: 'POST',
        headers: entetes,
        credentials: 'same-origin',
        body: JSON.stringify({ cours: ou.cours, chapitre: ou.chapitre, numero: ou.numero }),
      })
      .then(function (r) {
        return r && r.ok ? r.json() : null
      })
      .then(function (corps) {
        var etat = corps && corps.message
        acheve = !!(etat && etat.travail_acheve)
        dessiner(ou, etat)
      })
      .catch(function () {
        // Un bouton absent vaut mieux qu'une page en échec : on ne casse jamais la leçon.
      })
  }

  function poser(force) {
    var ou = seance_affichee()
    var cle = ou ? ou.cours + '/' + ou.chapitre + '-' + ou.numero : ''
    // Tant que la séance n'est pas en règle, son état peut changer sous les pieds de la page :
    // l'apprenant passe son quiz, dépose son livrable. Ne demander qu'une fois par adresse
    // laisserait le bouton gris jusqu'au prochain rechargement, et il croirait la séance cassée.
    if (cle === posee && acheve && !force) return
    posee = cle
    var ancien = d.querySelector('[data-ol-barre]')
    if (ancien && ancien.parentNode) ancien.parentNode.removeChild(ancien)
    if (ou) interroger(ou)
  }

  // Un envoi est le seul moment où la progression bouge. On redemande l'état juste après,
  // plutôt que d'attendre le prochain battement : le bouton se lève dans la seconde du dépôt.
  apres_envoi = function () {
    poser(true)
  }

  poser()
  // Le LMS est une application d'une seule page : passer d'une séance à l'autre ne recharge rien,
  // et aucun événement standard ne le signale de façon fiable. On relit donc l'adresse, et on ne
  // redemande au serveur que lorsqu'elle a changé.
  if (typeof w.setInterval === 'function') w.setInterval(poser, 1000)
})()
