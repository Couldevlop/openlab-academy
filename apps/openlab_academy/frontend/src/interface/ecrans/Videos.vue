<script setup lang="ts">
// Vidéos (administrateur) : l'état de chaque vidéo de chaque parcours, et le dépôt d'un film à sa
// place. Avant cet écran, savoir quelle séance avait sa vidéo demandait d'ouvrir les leçons une à
// une, et déposer un film demandait un accès au disque du serveur.
//
// L'écran n'écrit jamais de chemin : il envoie un parcours et une séance, et le serveur en déduit
// la destination. C'est ce qui fait que le fichier de parcours, la leçon et le disque disent la
// même adresse, et qu'une republication ne défait pas un dépôt.
import { computed, onMounted, ref } from 'vue'
import { messageErreur } from '../../application/erreurs'
import { libelleEtat, manquantes, parOrdreDUrgence, type ParcoursVideos } from '../../domaine/videos'
import EnTete from '../composants/EnTete.vue'
import NavAgents from '../composants/NavAgents.vue'
import { utiliserCasUsages } from '../injection'

const cas = utiliserCasUsages()
const droits = cas.consulterDroits.executer()

const inventaire = ref<ParcoursVideos[] | null>(null)
const erreur = ref('')
const occupe = ref('')
const succes = ref('')

const parcours = computed(() => (inventaire.value ? parOrdreDUrgence(inventaire.value) : []))
const resteAFaire = computed(() => parcours.value.reduce((somme, p) => somme + manquantes(p), 0))

async function charger() {
  erreur.value = ''
  try {
    inventaire.value = await cas.consulterVideos.executer()
  } catch (e) {
    erreur.value = messageErreur(e)
  }
}

onMounted(() => {
  if (droits.videos) void charger()
})

function cle(dossier: string, seance: string) {
  return `${dossier}#${seance}`
}

async function deposer(dossier: string, seance: string, evenement: Event) {
  const champ = evenement.target as HTMLInputElement
  const fichier = champ.files?.[0]
  champ.value = '' // le même fichier doit pouvoir être redéposé après une correction
  if (!fichier) return
  erreur.value = ''
  succes.value = ''
  occupe.value = cle(dossier, seance)
  try {
    const pose = await cas.deposerVideo.executer(dossier, seance, fichier)
    succes.value = `Déposée : ${pose.chemin}`
    await charger()
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    occupe.value = ''
  }
}
</script>

<template>
  <div class="ecran">
    <EnTete compact>
      <NavAgents :droits="droits" />
    </EnTete>
    <main class="contenu">
      <div>
        <p class="surtitre">Contenus</p>
        <h1>Vidéos</h1>
      </div>

      <p v-if="!droits.videos" class="bandeau bandeau-info reserve">Cet écran est réservé à l'administrateur.</p>

      <template v-else>
        <p v-if="erreur" class="erreur" role="alert">{{ erreur }}</p>
        <p v-if="succes" class="succes" role="status">{{ succes }}</p>

        <p v-if="inventaire === null && !erreur" class="discret">Lecture de l'inventaire…</p>

        <template v-else-if="inventaire">
          <p class="discret intro">
            Le nom du fichier est choisi par le serveur, d'après le parcours et la séance : déposez le film, il ira à sa
            place et la leçon le jouera. Au-delà de 50 Mo, passez par le disque du serveur.
            <strong v-if="resteAFaire">{{ resteAFaire }} vidéo(s) manquante(s).</strong>
            <strong v-else>Toutes les vidéos attendues sont en ligne.</strong>
          </p>

          <section v-for="p in parcours" :key="p.dossier" class="carte bloc" :aria-label="p.titre">
            <h2>{{ p.titre }}</h2>
            <p class="discret">
              {{ p.dossier }}<template v-if="!p.publie"> · parcours non publié sur ce site</template>
            </p>
            <ul class="videos">
              <li v-for="v in p.videos" :key="v.seance" :class="['ligne', v.etat]">
                <span class="titre">{{ v.titre }}</span>
                <code class="chemin">{{ v.chemin }}</code>
                <span class="etat">{{ libelleEtat(v.etat) }}</span>
                <label class="depot">
                  <span>{{ v.etat === 'manquante' ? 'Déposer' : 'Remplacer' }}</span>
                  <input
                    type="file"
                    accept="video/mp4"
                    :disabled="occupe !== ''"
                    @change="deposer(p.dossier, v.seance, $event)"
                  />
                </label>
                <span v-if="occupe === cle(p.dossier, v.seance)" class="discret">envoi…</span>
              </li>
            </ul>
          </section>
        </template>
      </template>
    </main>
  </div>
</template>

<style scoped>
.intro {
  max-width: 70ch;
}
.videos {
  list-style: none;
  margin: 8px 0 0;
  padding: 0;
}
.ligne {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 10px 0;
  border-top: 1px solid var(--es-bordure, #e5e7eb);
}
.titre {
  flex: 1 1 260px;
  font-weight: 600;
}
.chemin {
  flex: 1 1 280px;
  font-size: 13px;
  color: var(--es-discret, #6b7280);
}
.etat {
  min-width: 150px;
  font-size: 13px;
}
.ligne.manquante .etat {
  font-weight: 600;
}
.depot span {
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0 12px;
  border-radius: 999px;
  background: var(--ol-navy, #0b2545);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}
.depot input {
  display: none;
}
</style>
