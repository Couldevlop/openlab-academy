<script setup lang="ts">
// Administration générale (administrateur) : les tâches planifiées, avec leur dernier passage et le lancement à la
// main, puis chaque réglage et chaque table de paramétrage, rangés par sujet, ouverts dans le bureau du site.
// Le serveur vérifie le rôle à chaque appel et ne lance qu'une tâche de son catalogue.
import { onMounted, ref } from 'vue'
import { messageErreur } from '../../application/erreurs'
import { RUBRIQUES, statutTache, type TachePlanifiee } from '../../domaine/accueil'
import { formaterDate } from '../../domaine/dates'
import DatesPromotions from '../composants/DatesPromotions.vue'
import EnTete from '../composants/EnTete.vue'
import NavAgents from '../composants/NavAgents.vue'
import { utiliserCasUsages } from '../injection'

const cas = utiliserCasUsages()
const droits = cas.consulterDroits.executer()

const taches = ref<TachePlanifiee[]>([])
const planificateurActif = ref(true)
const chargement = ref(true)
const erreur = ref('')
const aConfirmer = ref('')
const lancee = ref('')
const issues = ref<Record<string, { texte: string; ok: boolean }>>({})

async function charger() {
  chargement.value = true
  erreur.value = ''
  try {
    const etat = await cas.consulterTaches.executer()
    taches.value = etat.taches
    planificateurActif.value = etat.planificateur_actif
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    chargement.value = false
  }
}

async function lancer(t: TachePlanifiee) {
  aConfirmer.value = ''
  lancee.value = t.methode
  try {
    const { en_file } = await cas.lancerTache.executer(t.methode)
    issues.value = {
      ...issues.value,
      [t.methode]: {
        texte: en_file ? 'Mise en file : elle passe dans la minute.' : 'Déjà en file : elle passera sous peu.',
        ok: true,
      },
    }
  } catch (e) {
    issues.value = { ...issues.value, [t.methode]: { texte: messageErreur(e), ok: false } }
  } finally {
    lancee.value = ''
  }
}

function prochain(t: TachePlanifiee): string {
  if (!t.active) return 'Arrêtée'
  if (!planificateurActif.value) return 'Planificateur arrêté'
  return formaterDate(t.prochain_passage) || 'Inconnu'
}

onMounted(charger)
</script>

<template>
  <div class="ecran">
    <EnTete compact>
      <NavAgents :droits="droits" />
    </EnTete>
    <main class="contenu">
      <header class="tete">
        <h1>Administration Générale</h1>
        <p class="discret">
          Les tâches que la plateforme exécute seule, puis chaque réglage et chaque table de paramétrage, rangés par
          sujet. Les réglages s’ouvrent dans le bureau du site, avec leur historique.
        </p>
      </header>

      <section aria-labelledby="titre-taches">
        <div class="titre-section">
          <h2 id="titre-taches">Tâches planifiées</h2>
          <button type="button" class="bouton" :disabled="chargement" @click="charger">Actualiser</button>
        </div>
        <div v-if="!chargement && !erreur && !planificateurActif" class="bandeau bandeau-alerte arret" role="alert">
          <p>
            <strong>Le planificateur est arrêté sur ce site :</strong> aucune de ces tâches ne passe seule. Seul «
            Lancer maintenant » les exécute. Il se rallume sur le serveur par
            <code>bench --site &lt;site&gt; scheduler enable</code>.
          </p>
        </div>
        <div v-if="erreur" class="bandeau bandeau-erreur erreur" role="alert">
          <p>{{ erreur }}</p>
        </div>
        <p v-else-if="chargement && !taches.length" class="discret">Lecture du planificateur…</p>
        <ul v-else class="taches">
          <li v-for="t in taches" :key="t.methode" class="tache" :class="{ arretee: !t.active }">
            <div class="tache-tete">
              <h3>{{ t.libelle }}</h3>
              <span class="pastille" :class="`ton-${statutTache(t.statut).ton}`">{{
                statutTache(t.statut).libelle
              }}</span>
            </div>
            <p class="role">{{ t.role }}</p>
            <dl class="horaires">
              <div>
                <dt>Fréquence</dt>
                <dd>{{ t.frequence }}</dd>
              </div>
              <div>
                <dt>Dernier passage</dt>
                <dd>{{ formaterDate(t.dernier_passage) || 'Aucun' }}</dd>
              </div>
              <div>
                <dt>Prochain passage</dt>
                <dd>{{ prochain(t) }}</dd>
              </div>
            </dl>
            <div class="actions">
              <template v-if="aConfirmer === t.methode">
                <span class="question">Lancer « {{ t.libelle }} » maintenant ?</span>
                <button type="button" class="bouton bouton-principal confirmer" @click="lancer(t)">Lancer</button>
                <button type="button" class="bouton" @click="aConfirmer = ''">Annuler</button>
              </template>
              <button
                v-else
                type="button"
                class="bouton lancer"
                :disabled="lancee === t.methode"
                @click="aConfirmer = t.methode"
              >
                {{ lancee === t.methode ? 'Lancement…' : 'Lancer maintenant' }}
              </button>
              <span
                v-if="issues[t.methode]"
                class="issue"
                :class="{ echec: !issues[t.methode]!.ok }"
                :role="issues[t.methode]!.ok ? 'status' : 'alert'"
                >{{ issues[t.methode]!.texte }}</span
              >
            </div>
          </li>
        </ul>
      </section>

      <DatesPromotions />

      <section v-for="r in RUBRIQUES" :key="r.titre" :aria-label="r.titre">
        <h2>{{ r.titre }}</h2>
        <div class="entrees">
          <a v-for="e in r.entrees" :key="e.href" :href="e.href" class="entree">
            <strong>{{ e.titre }}</strong>
            <span class="discret">{{ e.detail }}</span>
          </a>
        </div>
      </section>
    </main>
  </div>
</template>

<style scoped>
.contenu {
  max-width: 1100px;
  margin: 0 auto;
  padding: 28px 20px 56px;
  display: flex;
  flex-direction: column;
  gap: 36px;
}
.tete h1 {
  margin: 0 0 6px;
  font-family: var(--ol-font-display);
  font-size: clamp(28px, 4vw, 40px);
  color: var(--ol-navy, #001e48);
}
.tete p {
  margin: 0;
  max-width: 46em;
}
h2 {
  margin: 0 0 12px;
  font-family: var(--ol-font-display);
  font-size: 20px;
  color: var(--ol-navy, #001e48);
}
.titre-section {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
}
.taches {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
}
.tache {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 18px;
  border-radius: 14px;
  background: var(--es-surface);
  border: 1px solid var(--es-bord);
  border-top: 4px solid var(--ol-navy-soft, #244498);
}
.tache.arretee {
  border-top-color: var(--es-bord-fort);
}
.tache-tete {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
}
h3 {
  margin: 0;
  font-size: 17px;
}
.role {
  margin: 0;
  color: var(--es-gris);
}
.pastille {
  flex: none;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  background: var(--es-info);
  color: var(--es-encre);
}
.pastille.ton-succes {
  background: var(--es-succes-fond);
  color: var(--es-succes);
}
.pastille.ton-erreur {
  background: var(--es-alerte-fond);
  color: var(--es-erreur);
}
.horaires {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
  margin: 0;
}
.horaires dt {
  font-size: 12px;
  color: var(--es-gris);
}
.horaires dd {
  margin: 0;
  font-weight: 600;
  font-size: 14px;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: auto;
}
.question {
  font-weight: 600;
}
.issue {
  flex-basis: 100%;
  font-size: 14px;
  color: var(--es-succes);
}
.issue.echec {
  color: var(--es-erreur);
}
.entrees {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 10px;
}
.entree {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--es-surface);
  border: 1px solid var(--es-bord);
  border-left: 4px solid var(--ol-sky, #2890c8);
  color: var(--es-encre);
  text-decoration: none;
  transition: border-color 0.15s;
}
.entree:hover {
  border-color: var(--ol-navy-soft, #244498);
  color: var(--es-encre);
}
@media (max-width: 480px) {
  .horaires {
    grid-template-columns: 1fr;
  }
}
@media (prefers-reduced-motion: reduce) {
  .entree {
    transition: none;
  }
}
</style>
