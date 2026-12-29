<script setup lang="ts">
// Dates des promotions publiées, modifiables sur place : une ligne par promotion, enregistrée seule. Le serveur
// vérifie le rôle et les dates à chaque appel.
import { onMounted, reactive, ref } from 'vue'
import { messageErreur } from '../../application/erreurs'
import { libelleInscrits, refusDates, type Promotion } from '../../domaine/promotions'
import { utiliserCasUsages } from '../injection'

interface Ligne {
  promotion: Promotion
  debut: string
  fin: string
  envoi: boolean
  issue: string
  ok: boolean
}

const cas = utiliserCasUsages()
const lignes = ref<Ligne[]>([])
const chargement = ref(true)
const erreur = ref('')

const versLigne = (promotion: Promotion): Ligne =>
  reactive({ promotion, debut: promotion.debut, fin: promotion.fin, envoi: false, issue: '', ok: true })

const changee = (l: Ligne) => l.debut !== l.promotion.debut || l.fin !== l.promotion.fin
const refus = (l: Ligne) => (changee(l) ? refusDates(l.debut, l.fin) : '')

async function charger() {
  chargement.value = true
  erreur.value = ''
  try {
    lignes.value = (await cas.consulterPromotions.executer()).map(versLigne)
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    chargement.value = false
  }
}

async function enregistrer(l: Ligne) {
  l.envoi = true
  l.issue = ''
  try {
    l.promotion = await cas.changerDates.executer(l.promotion.nom, l.debut, l.fin)
    l.debut = l.promotion.debut
    l.fin = l.promotion.fin
    l.ok = true
    l.issue = 'Dates enregistrées.'
  } catch (e) {
    l.ok = false
    l.issue = messageErreur(e)
  } finally {
    l.envoi = false
  }
}

function annuler(l: Ligne) {
  l.debut = l.promotion.debut
  l.fin = l.promotion.fin
  l.issue = ''
}

onMounted(charger)
</script>

<template>
  <section aria-labelledby="titre-promotions">
    <h2 id="titre-promotions">Dates des promotions</h2>
    <p class="discret aide">
      Les nouvelles dates s’affichent aussitôt sur le site. Les échéances de paiement déjà fixées ne changent pas.
    </p>
    <div v-if="erreur" class="bandeau bandeau-erreur" role="alert">
      <p>{{ erreur }}</p>
      <button type="button" class="bouton relire" @click="charger">Réessayer</button>
    </div>
    <p v-else-if="chargement" class="discret">Lecture des promotions…</p>
    <p v-else-if="!lignes.length" class="discret">Aucune promotion publiée.</p>
    <ul v-else class="promotions carte">
      <li v-for="l in lignes" :key="l.promotion.nom">
        <form class="promotion" :aria-label="l.promotion.titre" @submit.prevent="enregistrer(l)">
          <div class="titre">
            <strong>{{ l.promotion.titre }}</strong>
            <span class="discret"
              >{{ l.promotion.acces_libre ? 'Accès libre' : 'Avec rythme' }},
              {{ libelleInscrits(l.promotion.inscrits) }}</span
            >
          </div>
          <label>Début <input v-model="l.debut" type="date" name="debut" required /></label>
          <label>Fin <input v-model="l.fin" type="date" name="fin" required /></label>
          <div class="actions">
            <button type="submit" class="bouton enregistrer" :disabled="l.envoi || !changee(l) || !!refus(l)">
              {{ l.envoi ? 'Enregistrement…' : 'Enregistrer' }}
            </button>
            <button v-if="changee(l) && !l.envoi" type="button" class="bouton annuler" @click="annuler(l)">
              Annuler
            </button>
          </div>
          <p v-if="refus(l)" class="issue echec" role="alert">{{ refus(l) }}</p>
          <p v-else-if="l.issue" class="issue" :class="{ echec: !l.ok }" :role="l.ok ? 'status' : 'alert'">
            {{ l.issue }}
          </p>
        </form>
      </li>
    </ul>
  </section>
</template>

<style scoped>
h2 {
  margin: 0 0 6px;
  font-size: 20px;
}
.aide {
  margin: 0 0 12px;
}
.promotions {
  list-style: none;
  margin: 0;
  padding: 0 18px;
}
.promotions li + li {
  border-top: 1px solid var(--es-bord);
}
.promotion {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto 250px;
  gap: 8px 16px;
  align-items: end;
  padding: 14px 0;
}
.titre {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
  color: var(--es-gris);
}
input {
  min-height: 46px;
  padding: 0 10px;
  border: 1px solid var(--es-bord-fort);
  border-radius: 10px;
  background: var(--es-surface);
  color: var(--es-encre);
  font-size: 16px;
}
.actions {
  display: flex;
  gap: 8px;
}
.issue {
  grid-column: 1 / -1;
  margin: 0;
  font-size: 14px;
  color: var(--es-succes);
}
.issue.echec {
  color: var(--es-erreur);
}
@media (max-width: 860px) {
  .promotion {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .titre,
  .actions {
    grid-column: 1 / -1;
  }
  input {
    width: 100%;
    min-width: 0;
  }
}
@media (max-width: 480px) {
  .promotion {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
