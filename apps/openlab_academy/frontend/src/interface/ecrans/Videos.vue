<script setup lang="ts">
// Vidéos (administrateur) : l'état de chaque vidéo de chaque parcours, et le dépôt d'un film à sa
// place. Avant cet écran, savoir quelle séance avait sa vidéo demandait d'ouvrir les leçons une à
// une, et déposer un film demandait un accès au disque du serveur.
//
// L'écran n'écrit jamais de chemin : il envoie un parcours et une séance, et le serveur en déduit
// la destination. C'est ce qui fait que le fichier de parcours, la leçon et le disque disent la
// même adresse, et qu'une republication ne défait pas un dépôt.
//
// Le catalogue compte près de deux cents vidéos attendues : une liste dépliée d'un bout à l'autre ne
// se lisait pas. D'où le décompte en tête, la recherche, le filtre par état, et un parcours par
// ligne repliable, avec son avancement.
import { computed, onMounted, ref } from 'vue'
import { messageErreur } from '../../application/erreurs'
import {
  TAILLE_MAX_O,
  adresseSure,
  compter,
  filtrer,
  libelleEtat,
  parOrdreDUrgence,
  tropLourd,
  type FiltreEtat,
  type ParcoursVideos,
} from '../../domaine/videos'
import EnTete from '../composants/EnTete.vue'
import Indicateur from '../composants/Indicateur.vue'
import NavAgents from '../composants/NavAgents.vue'
import { utiliserCasUsages } from '../injection'

const cas = utiliserCasUsages()
const droits = cas.consulterDroits.executer()

const inventaire = ref<ParcoursVideos[] | null>(null)
const erreur = ref('')
const occupe = ref('')
const succes = ref('')
const recherche = ref('')
const etat = ref<FiltreEtat>('toutes')

const FILTRES: Array<{ valeur: FiltreEtat; libelle: string }> = [
  { valeur: 'toutes', libelle: 'Toutes' },
  { valeur: 'a_faire', libelle: 'À faire' },
  { valeur: 'manquante', libelle: 'Manquantes' },
  { valeur: 'deposee', libelle: 'Déposées, non jouées' },
  { valeur: 'posee', libelle: 'En ligne' },
]
const MO = 1024 * 1024

const tout = computed(() => (inventaire.value ? parOrdreDUrgence(inventaire.value) : []))
const decompte = computed(() => compter(tout.value))
const parcours = computed(() => filtrer(tout.value, recherche.value, etat.value))
// Une recherche ou une liste courte se lit dépliée ; sinon chaque parcours tient sur une ligne.
const deplies = computed(() => recherche.value.trim() !== '' || parcours.value.length <= 3)

function avancement(dossier: string) {
  const entier = tout.value.find((p) => p.dossier === dossier)
  const c = compter(entier ? [entier] : [])
  return { enLigne: c.enLigne, total: c.total, part: c.total ? (100 * c.enLigne) / c.total : 0 }
}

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
  if (tropLourd(fichier.size)) {
    erreur.value =
      `Ce film pèse ${Math.ceil(fichier.size / MO)} Mo : au-delà de ${TAILLE_MAX_O / MO} Mo, ` +
      'déposez-le par le disque du serveur.'
    return
  }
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
        <p v-if="erreur" class="bandeau bandeau-erreur erreur" role="alert">{{ erreur }}</p>
        <p v-if="succes" class="bandeau succes" role="status">{{ succes }}</p>

        <p v-if="inventaire === null && !erreur" class="discret" role="status">Lecture de l'inventaire…</p>

        <template v-else-if="inventaire">
          <section class="indicateurs" aria-label="Indicateurs">
            <Indicateur
              libelle="En ligne"
              :valeur="`${decompte.enLigne} / ${decompte.total}`"
              detail="Jouées par leur leçon"
              ton="fort"
            />
            <Indicateur
              libelle="À vérifier"
              :valeur="String(decompte.aVerifier)"
              detail="Déposées, pas encore jouées : republiez le parcours"
              :ton="decompte.aVerifier ? 'alerte' : 'neutre'"
            />
            <Indicateur
              libelle="Manquantes"
              :valeur="String(decompte.manquantes)"
              :detail="`Au-delà de ${TAILLE_MAX_O / MO} Mo, déposez par le disque du serveur`"
              :ton="decompte.manquantes ? 'alerte' : 'neutre'"
            />
          </section>

          <form class="filtres carte" role="search" @submit.prevent>
            <div class="champ">
              <label for="v-recherche">Rechercher un parcours ou une séance</label>
              <input
                id="v-recherche"
                v-model="recherche"
                name="recherche"
                type="search"
                autocomplete="off"
                placeholder="Agents IA, 03, histoire…"
              />
            </div>
            <div class="champ">
              <label for="v-etat">État</label>
              <select id="v-etat" v-model="etat" name="etat">
                <option v-for="f in FILTRES" :key="f.valeur" :value="f.valeur">{{ f.libelle }}</option>
              </select>
            </div>
          </form>

          <p v-if="!parcours.length" class="aucun discret">Aucune vidéo ne correspond à ces critères.</p>

          <details v-for="p in parcours" :key="p.dossier" class="carte parcours" :open="deplies">
            <summary>
              <span class="entete-parcours">
                <span class="nom">{{ p.titre }}</span>
                <span class="discret dossier">
                  {{ p.dossier }}<template v-if="!p.publie"> · non publié sur ce site</template>
                </span>
              </span>
              <span class="progression">
                <span class="avancement"
                  >{{ avancement(p.dossier).enLigne }} / {{ avancement(p.dossier).total }} en ligne</span
                >
                <span class="jauge" aria-hidden="true">
                  <span :style="{ width: `${avancement(p.dossier).part}%` }" />
                </span>
              </span>
            </summary>
            <ul class="videos">
              <li v-for="v in p.videos" :key="v.seance" :class="['ligne', v.etat]">
                <span class="titre">
                  {{ v.titre }}
                  <code class="chemin">{{ v.chemin }}</code>
                </span>
                <span class="etat" :class="`pastille-${v.etat}`">{{ libelleEtat(v.etat) }}</span>
                <span class="actions">
                  <a
                    v-if="adresseSure(v.adresse)"
                    class="voir"
                    :href="adresseSure(v.adresse)"
                    target="_blank"
                    rel="noopener"
                    >Voir</a
                  >
                  <label class="depot" :class="{ inactif: occupe !== '' }">
                    <span>{{
                      occupe === cle(p.dossier, v.seance) ? 'Envoi…' : v.etat === 'manquante' ? 'Déposer' : 'Remplacer'
                    }}</span>
                    <input
                      type="file"
                      accept="video/mp4"
                      :disabled="occupe !== ''"
                      @change="deposer(p.dossier, v.seance, $event)"
                    />
                  </label>
                </span>
              </li>
            </ul>
          </details>
        </template>
      </template>
    </main>
  </div>
</template>

<style scoped>
.contenu {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px 16px 48px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.surtitre {
  margin: 0;
  font-size: 12.5px;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--es-gris);
}
h1 {
  margin: 2px 0 0;
}
.indicateurs {
  display: grid;
  grid-template-columns: 1fr;
  gap: 10px;
}
@media (min-width: 700px) {
  .indicateurs {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
.filtres {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  padding: 16px;
  margin: 0;
}
@media (min-width: 600px) {
  .filtres {
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr);
  }
}
.champ {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.champ label {
  font-size: 13.5px;
  font-weight: 600;
}
.champ input,
.champ select {
  min-height: 40px;
  padding: 6px 10px;
  border: 1px solid var(--es-bord-fort);
  border-radius: 10px;
  background: var(--es-surface);
}
.succes {
  background: var(--es-succes-fond);
  color: var(--es-succes);
}
.aucun {
  margin: 0;
}
.parcours {
  padding: 0;
  overflow: hidden;
}
summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px 24px;
  padding: 14px 18px;
  cursor: pointer;
  list-style: none;
}
summary::-webkit-details-marker {
  display: none;
}
summary::before {
  content: '▸';
  color: var(--es-gris);
  transition: transform 0.15s;
}
details[open] > summary::before {
  transform: rotate(90deg);
}
summary:hover {
  background: var(--es-info);
}
.entete-parcours {
  flex: 1 1 320px;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.nom {
  font-family: var(--ol-font-display);
  font-weight: 700;
  color: var(--ol-navy);
}
.dossier {
  font-size: 13px;
}
.progression {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13.5px;
  white-space: nowrap;
}
.jauge {
  width: 120px;
  height: 8px;
  border-radius: 999px;
  background: var(--es-bord);
  overflow: hidden;
}
.jauge span {
  display: block;
  height: 100%;
  background: var(--es-succes);
}
.videos {
  list-style: none;
  margin: 0;
  padding: 0;
}
.ligne {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto auto;
  align-items: center;
  gap: 8px 16px;
  padding: 10px 18px;
  border-top: 1px solid var(--es-bord);
}
.titre {
  display: flex;
  flex-direction: column;
  min-width: 0;
  font-weight: 600;
}
.chemin {
  font-size: 12.5px;
  font-weight: 400;
  color: var(--es-gris);
  overflow-wrap: anywhere;
}
.etat {
  justify-self: start;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
}
.pastille-posee {
  background: var(--es-succes-fond);
  color: var(--es-succes);
}
.pastille-deposee {
  background: var(--es-alerte-fond);
  color: var(--es-alerte-texte);
}
.pastille-manquante {
  background: var(--es-info);
  color: var(--es-gris);
}
.actions {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
  min-width: 170px;
}
.voir {
  font-size: 13.5px;
}
.depot {
  position: relative;
}
.depot span {
  display: inline-flex;
  align-items: center;
  min-height: 36px;
  padding: 0 14px;
  border-radius: 999px;
  background: var(--ol-navy, #0b2545);
  color: #fff;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
}
.depot:focus-within span {
  outline: 3px solid var(--ol-navy-soft);
  outline-offset: 2px;
}
.depot.inactif span {
  opacity: 0.55;
  cursor: progress;
}
/* masqué à l'œil mais pas au clavier : l'étiquette ouvre le sélecteur, Tab l'atteint toujours */
.depot input {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}
@media (max-width: 640px) {
  .ligne {
    grid-template-columns: 1fr;
  }
  .actions {
    justify-content: flex-start;
  }
}
</style>
