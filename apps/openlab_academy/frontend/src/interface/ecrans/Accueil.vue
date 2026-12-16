<script setup lang="ts">
// Accueil de l'espace : le parcours à reprendre, les chiffres du jour, puis chaque écran rangé par ce qu'on y fait.
// Les liens et les chiffres suivent les droits de la session ; l'API refuse elle-même tout rôle non habilité.
import { computed, onMounted, ref } from 'vue'
import type { Chiffre } from '../../application/espace'
import { aReprendre, lienInterne, salutation, type ParcoursSuivi } from '../../domaine/accueil'
import EnTete from '../composants/EnTete.vue'
import { utiliserCasUsages } from '../injection'

const cas = utiliserCasUsages()
const droits = cas.consulterDroits.executer()
const bonjour = salutation(new Date())

const parcours = ref<ParcoursSuivi[]>([])
const chiffres = ref<Chiffre[]>([])
const charge = ref(false)
const enCours = computed(() => aReprendre(parcours.value))

// Tracés 24 × 24, trait seul : une icône par sorte d'écran, jamais seule (le titre est toujours lu).
const ICONES = {
  paiement: 'M3 7h18v10H3zM3 10h18M7 14h3',
  relecture: 'M4 5h11l5 5v9H4zM15 5v5h5M8 14h8M8 17h5',
  correction: 'M5 19l4-1 10-10-3-3L6 15zM14 6l3 3',
  intendance: 'M4 20V9l8-5 8 5v11M9 20v-6h6v6',
  finances: 'M4 19h16M7 16V11M12 16V7M17 16v-3',
  pilotage: 'M12 4a8 8 0 1 0 8 8M12 12l5-5M12 8v4',
  videos: 'M4 6h12v12H4zM16 10l4-2v8l-4-2',
  administration:
    'M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M5 19l2-2M17 7l2-2',
}

interface Acces {
  route: string
  params?: Record<string, string>
  titre: string
  detail: string
  icone: keyof typeof ICONES
  classe?: string
}

const groupes = computed(() => {
  const apprendre: Acces[] = (droits.paiements ?? []).map((p) => ({
    route: 'paiement',
    params: { cours: p.cours },
    titre: 'Mes paiements',
    detail: `${p.titre} : échéancier, mode de paiement, virement.`,
    icone: 'paiement',
    classe: 'paiement',
  }))
  const corriger: Acces[] = [
    {
      route: 'relecture',
      titre: 'Mes relectures',
      detail: 'Relire les copies de vos pairs et leur laisser un conseil.',
      icone: 'relecture',
    },
    {
      route: 'correcteur',
      titre: 'Correction',
      detail: 'Corriger et publier les copies qui vous sont confiées.',
      icone: 'correction',
    },
  ]
  const gerer: Acces[] = []
  if (droits.intendance)
    gerer.push({
      route: 'intendance',
      titre: 'Intendance',
      detail: 'Suivre les paiements, constater un versement, accorder un délai.',
      icone: 'intendance',
    })
  if (droits.finances)
    gerer.push({
      route: 'finances',
      titre: 'Finances',
      detail: 'Encaissements, recouvrement et retards, en résumé.',
      icone: 'finances',
    })
  if (droits.pilotage)
    gerer.push({
      route: 'pilotage',
      titre: 'Pilotage',
      detail: 'Copies en souffrance et réglages appliqués à chaque exercice.',
      icone: 'pilotage',
    })
  if (droits.videos)
    gerer.push({
      route: 'videos',
      titre: 'Vidéos',
      detail: 'Ce qui manque, ce qui est en ligne, et le dépôt d’un film.',
      icone: 'videos',
    })
  const administrer: Acces[] = droits.administration
    ? [
        {
          route: 'administration',
          titre: 'Administration Générale',
          detail: 'Configuration, paramétrage et tâches planifiées de la plateforme.',
          icone: 'administration',
          classe: 'administration',
        },
      ]
    : []
  return [
    { cle: 'apprendre', titre: 'Apprendre', acces: apprendre },
    { cle: 'corriger', titre: 'Corriger', acces: corriger },
    { cle: 'gerer', titre: 'Gérer', acces: gerer },
    { cle: 'administrer', titre: 'Administrer', acces: administrer },
  ].filter((g) => g.acces.length)
})

// Ordre d'affichage fixe, quel que soit l'ordre d'arrivée des chiffres.
const ORDRE: Chiffre['cle'][] = ['relectures', 'copies', 'retards', 'souffrances', 'videos']

onMounted(() => {
  cas.consulterMesParcours
    .executer()
    .then((p) => (parcours.value = p))
    .catch(() => undefined) // sans parcours lisibles, l'accueil garde ses accès
    .finally(() => (charge.value = true))
  void cas.consulterChiffres.executer((c) => {
    chiffres.value = [...chiffres.value.filter((x) => x.cle !== c.cle), c].sort(
      (x, y) => ORDRE.indexOf(x.cle) - ORDRE.indexOf(y.cle),
    )
  })
})

// Anneau de progression : circonférence d'un cercle de rayon 52.
const TOUR = 2 * Math.PI * 52
const reste = (progression: number) => TOUR * (1 - Math.min(100, Math.max(0, progression)) / 100)
</script>

<template>
  <div class="ecran accueil">
    <EnTete compact />
    <section class="scene" aria-labelledby="accueil-titre">
      <div class="scene-interieur">
        <div class="mot">
          <h1 id="accueil-titre">{{ bonjour }}</h1>
          <p class="sous-titre">
            <template v-if="enCours">Votre parcours vous attend là où vous l’avez laissé.</template>
            <template v-else-if="charge && parcours.length">Tous vos parcours sont terminés. Bravo.</template>
            <template v-else>Vos parcours, vos relectures, et les écrans de votre rôle.</template>
          </p>
          <ul v-if="chiffres.length" class="chiffres" aria-label="Aujourd’hui">
            <li v-for="c in chiffres" :key="c.cle">
              <RouterLink
                :to="{ name: c.route }"
                class="chiffre"
                :class="[`chiffre-${c.cle}`, { nul: c.valeur === 0 }]"
              >
                <span class="nombre">{{ c.valeur }}</span>
                <span class="libelle">{{ c.libelle }}</span>
              </RouterLink>
            </li>
          </ul>
        </div>

        <a v-if="enCours" class="reprendre" :href="lienInterne(enCours.lien)">
          <span class="jauge">
            <svg class="anneau" viewBox="0 0 120 120" aria-hidden="true">
              <circle cx="60" cy="60" r="52" class="anneau-fond" />
              <circle
                cx="60"
                cy="60"
                r="52"
                class="anneau-plein"
                :style="{ '--tour': TOUR, '--reste': reste(enCours.progression) }"
              />
            </svg>
            <span class="pourcent">{{ enCours.progression }} %</span>
          </span>
          <span class="reprendre-texte">
            <span class="reprendre-titre">{{ enCours.titre }}</span>
            <span class="bouton-reprendre">Reprendre</span>
          </span>
        </a>
        <a v-if="parcours.length > 1" class="tous-parcours" href="/lms/courses">
          Tous mes parcours ({{ parcours.length }})
        </a>
      </div>
    </section>

    <main class="contenu">
      <div class="services">
        <section v-for="g in groupes" :key="g.cle" class="bloc" :class="`groupe-${g.cle}`" :aria-label="g.titre">
          <h2>{{ g.titre }}</h2>
          <div class="tuiles">
            <RouterLink
              v-for="a in g.acces"
              :key="a.route + (a.params?.cours ?? '')"
              class="tuile lien"
              :class="a.classe"
              :to="{ name: a.route, params: a.params }"
            >
              <svg class="icone" viewBox="0 0 24 24" aria-hidden="true"><path :d="ICONES[a.icone]" /></svg>
              <strong>{{ a.titre }}</strong>
              <span class="discret">{{ a.detail }}</span>
            </RouterLink>
          </div>
        </section>
      </div>
      <p class="discret note">Vos retours de correction s’ouvrent depuis le lien laissé sur chaque exercice.</p>
    </main>
  </div>
</template>

<style scoped>
.scene {
  position: relative;
  overflow: hidden;
  background: var(--ol-navy, #001e48);
  color: #fff;
}
/* les quatre couleurs du logo en arc, derrière le texte : la marque sans image */
.scene::before {
  content: '';
  position: absolute;
  right: -180px;
  top: -220px;
  width: 560px;
  height: 560px;
  border-radius: 50%;
  border: 22px solid transparent;
  border-left-color: var(--ol-orange, #ec7623);
  border-bottom-color: var(--ol-sky, #2890c8);
  border-top-color: var(--ol-navy-soft, #244498);
  opacity: 0.9;
  transform: rotate(-20deg);
}
.scene-interieur {
  position: relative;
  max-width: 1100px;
  margin: 0 auto;
  padding: 40px 20px 44px;
  display: grid;
  gap: 28px;
  align-items: center;
}
h1 {
  margin: 0;
  font-family: var(--ol-font-display);
  font-size: clamp(34px, 6vw, 56px);
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.05;
  color: #fff;
}
.sous-titre {
  margin: 10px 0 0;
  max-width: 34em;
  font-size: 17px;
  color: rgba(255, 255, 255, 0.85);
}
.chiffres li {
  animation: arriver 0.35s ease-out both;
}
@keyframes arriver {
  from {
    opacity: 0;
    transform: translateY(6px);
  }
}
.chiffres {
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 24px 0 0;
  padding: 0;
}
.chiffre {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  padding: 5px 16px 5px 5px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #fff;
  text-decoration: none;
  transition:
    background 0.15s,
    border-color 0.15s;
}
.chiffre:hover {
  background: rgba(255, 255, 255, 0.16);
  border-color: rgba(255, 255, 255, 0.45);
  color: #fff;
}
.nombre {
  display: inline-grid;
  place-items: center;
  min-width: 34px;
  height: 34px;
  padding: 0 8px;
  border-radius: 999px;
  background: var(--ol-orange, #ec7623);
  color: var(--ol-navy, #001e48);
  font-family: var(--ol-font-display);
  font-weight: 800;
}
.chiffre.nul .nombre {
  background: rgba(255, 255, 255, 0.16);
  color: #fff;
}
.libelle {
  font-size: 15px;
}

.reprendre {
  display: grid;
  grid-template-columns: auto 1fr;
  align-items: center;
  gap: 20px;
  padding: 18px 22px 18px 18px;
  border-radius: 20px;
  background: #fff;
  color: var(--es-encre);
  text-decoration: none;
  box-shadow: 0 18px 40px -18px rgba(0, 0, 0, 0.6);
  transition: transform 0.2s;
}
.reprendre:hover {
  transform: translateY(-2px);
  color: var(--es-encre);
}
.jauge {
  position: relative;
  display: grid;
  place-items: center;
  width: 120px;
  height: 120px;
}
.anneau {
  position: absolute;
  inset: 0;
  transform: rotate(-90deg);
}
.anneau circle {
  fill: none;
  stroke-width: 10;
}
.anneau-fond {
  stroke: var(--ol-mist, #eef1f6);
}
.anneau-plein {
  stroke: var(--ol-orange, #ec7623);
  stroke-linecap: round;
  stroke-dasharray: var(--tour);
  stroke-dashoffset: var(--reste);
  animation: remplir 1.4s cubic-bezier(0.2, 0.8, 0.2, 1) both;
}
@keyframes remplir {
  from {
    stroke-dashoffset: var(--tour);
  }
}
.pourcent {
  position: relative;
  font-family: var(--ol-font-display);
  font-size: 24px;
  font-weight: 800;
  color: var(--ol-navy, #001e48);
}
.reprendre-texte {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.reprendre-titre {
  font-family: var(--ol-font-display);
  font-size: 19px;
  font-weight: 700;
  line-height: 1.25;
}
.bouton-reprendre {
  align-self: flex-start;
  padding: 10px 22px;
  border-radius: 999px;
  background: var(--ol-orange, #ec7623);
  color: var(--ol-navy, #001e48);
  font-weight: 800;
}
.reprendre:hover .bouton-reprendre {
  background: var(--ol-orange-light, #f39a5b);
}

.contenu {
  max-width: 1100px;
  margin: 0 auto;
  padding: 32px 20px 48px;
  display: flex;
  flex-direction: column;
  gap: 32px;
}
h2 {
  margin: 0 0 12px;
  font-family: var(--ol-font-display);
  font-size: 20px;
  color: var(--ol-navy, #001e48);
}
/* la carte et son lien forment une colonne, à droite du bandeau */
.scene-interieur > .reprendre + .tous-parcours {
  justify-self: end;
}
.tous-parcours {
  grid-column: -2;
  margin-top: -14px;
  color: rgba(255, 255, 255, 0.85);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 3px;
}
.tous-parcours:hover {
  color: #fff;
}
.services {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 460px), 1fr));
  gap: 28px 32px;
}
.tuiles {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 12px;
}
.tuile {
  --teinte: var(--ol-navy-soft, #244498);
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 18px;
  border-radius: 14px;
  background: var(--es-surface);
  border: 1px solid var(--es-bord);
  color: var(--es-encre);
  text-decoration: none;
  transition:
    border-color 0.15s,
    box-shadow 0.15s;
}
.groupe-corriger .tuile {
  --teinte: var(--ol-sky, #2890c8);
}
.groupe-gerer .tuile {
  --teinte: var(--ol-orange-deep, #b35210);
}
.tuile:hover {
  border-color: var(--teinte);
  box-shadow: 0 10px 24px -16px rgba(0, 30, 72, 0.45);
  color: var(--es-encre);
}
.tuile.administration {
  background: var(--ol-navy, #001e48);
  border-color: var(--ol-navy, #001e48);
  color: #fff;
}
.tuile.administration .discret {
  color: rgba(255, 255, 255, 0.8);
}
.tuile.administration:hover {
  color: #fff;
  border-color: var(--ol-orange, #ec7623);
}
.icone {
  width: 28px;
  height: 28px;
  margin-bottom: 6px;
  fill: none;
  stroke: var(--teinte);
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
  transition: transform 0.2s;
}
.tuile.administration .icone {
  stroke: var(--ol-orange, #ec7623);
}
.tuile:hover .icone {
  transform: translateX(3px);
}
.tuile strong {
  font-size: 16px;
}
.note {
  margin: 0;
}

@media (min-width: 860px) {
  .scene-interieur {
    grid-template-columns: minmax(0, 1fr) 420px;
    padding: 56px 32px 60px;
  }
  .contenu {
    padding: 40px 32px 56px;
  }
}
@media (max-width: 560px) {
  .jauge {
    width: 88px;
    height: 88px;
  }
  .pourcent {
    font-size: 18px;
  }
}
@media (prefers-reduced-motion: reduce) {
  .anneau-plein,
  .chiffres li {
    animation: none;
  }
  .reprendre,
  .icone {
    transition: none;
  }
  .reprendre:hover,
  .tuile:hover .icone {
    transform: none;
  }
}
</style>
