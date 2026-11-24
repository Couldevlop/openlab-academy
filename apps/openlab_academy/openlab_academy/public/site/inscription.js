/**
 * L'inscription depuis la fiche d'un parcours.
 *
 * La page porte déjà son offre, rendue par le serveur : ce script ne fait que l'actualiser et poster
 * l'inscription. Sans lui, la fiche reste juste et le bouton « Me connecter » fonctionne — c'est voulu,
 * une façade doit se lire sans JavaScript.
 *
 * Il n'envoie qu'un nom de parcours. Ni la cohorte, ni le prix, ni l'identité : le serveur les décide, et
 * l'API refuserait de toute façon ce qu'il n'a pas choisi lui-même.
 *
 * Le visiteur sans compte, lui, poste une **demande**. La réponse du serveur est la même dans tous les
 * cas, et ce script n'en dit pas davantage : annoncer « cette adresse a déjà un compte » referait ici
 * la fuite que la route refuse de faire. Le formulaire fonctionne aussi sans ce script, par l'envoi
 * ordinaire du navigateur — mais c'est lui qui évite de quitter la page.
 */
(function () {
  'use strict'

  const offre = document.getElementById('ol-offre')
  if (!offre) return

  const parcours = offre.dataset.parcours
  const bouton = offre.querySelector('[data-role="inscrire"]')
  const refus = offre.querySelector('[data-role="refus"]')

  /** Le jeton CSRF de la session, posé par Frappe. Toute écriture le porte. */
  const jeton = () => (window.frappe && window.frappe.csrf_token) || ''

  function dire(message) {
    if (!refus) return
    refus.textContent = message
    refus.hidden = !message
  }

  /** Le message d'erreur de Frappe, sans la trace : le visiteur n'a pas à lire une pile d'appels. */
  async function messageDe(reponse) {
    try {
      const corps = await reponse.json()
      const messages = JSON.parse(corps._server_messages || '[]')
      if (messages.length) return JSON.parse(messages[0]).message
      if (corps.exc_type === 'ValidationError' && corps.exception) {
        return String(corps.exception).split(': ').slice(1).join(': ')
      }
    } catch (_) { /* une réponse illisible ne doit pas masquer l'échec lui-même */ }
    return "L’inscription n’a pas abouti. Réessayez dans un instant."
  }

  async function inscrire() {
    bouton.disabled = true
    dire('')
    try {
      const reponse = await fetch('/api/method/openlab_academy.entrypoints.site_api.inscrire', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Frappe-CSRF-Token': jeton(),
        },
        body: JSON.stringify({ parcours }),
      })
      if (!reponse.ok) {
        dire(await messageDe(reponse))
        bouton.disabled = false
        return
      }
      const { message } = await reponse.json()
      // La destination vient du serveur et n'est jamais une adresse complète : elle ne peut pas
      // emmener le visiteur hors du site.
      window.location.assign(message && message.destination ? message.destination : '/parcours')
    } catch (_) {
      dire("Connexion interrompue. Vérifiez votre réseau, puis réessayez.")
      bouton.disabled = false
    }
  }

  if (bouton) bouton.addEventListener('click', inscrire)

  // ---- La demande d'inscription d'un visiteur sans compte ----

  const formulaire = offre.querySelector('[data-role="demande"]')
  const etat = offre.querySelector('[data-role="demande-etat"]')

  // Le second argument porte l'etat dans le DOM : la feuille de style met en valeur la
  // confirmation sans que le script connaisse une seule couleur.
  function annoncer(message, nature) {
    if (!etat) return
    etat.textContent = message
    if (nature) etat.setAttribute('data-etat', nature)
    else etat.removeAttribute('data-etat')
  }

  async function demander(evenement) {
    evenement.preventDefault()
    const envoi = formulaire.querySelector('[data-role="demander"]')
    const champs = new FormData(formulaire)
    envoi.disabled = true
    annoncer('Envoi\u2026')
    try {
      const reponse = await fetch('/api/method/openlab_academy.entrypoints.site_api.demander_inscription', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-Frappe-CSRF-Token': jeton(),
        },
        body: JSON.stringify({
          parcours,
          nom: champs.get('nom') || '',
          courriel: champs.get('courriel') || '',
          telephone: champs.get('telephone') || '',
        }),
      })
      if (!reponse.ok) {
        annoncer(await messageDe(reponse))
        envoi.disabled = false
        return
      }
      // Le même mot, qu'un compte existe ou non : le serveur ne le dit pas, et la page non plus.
      formulaire.hidden = true
      annoncer('C\u2019est enregistr\u00e9. Ouvrez le courriel que nous venons de vous envoyer pour confirmer votre inscription.', 'recu')
    } catch (_) {
      annoncer('Connexion interrompue. V\u00e9rifiez votre r\u00e9seau, puis r\u00e9essayez.')
      envoi.disabled = false
    }
  }

  if (formulaire) formulaire.addEventListener('submit', demander)
})()
