<script setup lang="ts">
// En-tête des écrans : logo OpenLab Academy sur blanc, actions de l'écran (contenu glissé) et la sortie de session,
// souligné du filet aux quatre couleurs du logo, comme l'e-mail de rappel.
//
// La sortie est ici parce qu'elle doit être partout : l'espace n'en offrait aucune, et une session d'agent laissée
// ouverte sur un poste partagé est le défaut le plus coûteux de tous.
import { ref } from 'vue'
import { messageErreur } from '../../application/erreurs'
import { utiliserCasUsages } from '../injection'

withDefaults(defineProps<{ compact?: boolean }>(), { compact: false })

const LOGO = '/assets/openlab_academy/images/logo-horizontal.svg'
const cas = utiliserCasUsages()
const sortie = ref(false)
const erreur = ref('')

async function deconnecter() {
  erreur.value = ''
  sortie.value = true
  try {
    await cas.seDeconnecter.executer()
  } catch (e) {
    erreur.value = messageErreur(e)
  } finally {
    sortie.value = false
  }
}
</script>

<template>
  <header class="entete" :class="{ compact }">
    <div class="ligne-marque">
      <a class="marque" href="/lms"><img :src="LOGO" alt="OpenLab Academy" width="440" height="100" /></a>
      <slot />
      <button type="button" class="deconnexion" :disabled="sortie" @click="deconnecter">
        {{ sortie ? 'Déconnexion…' : 'Se déconnecter' }}
      </button>
    </div>
    <p v-if="erreur" class="erreur-sortie" role="alert">{{ erreur }}</p>
    <div class="filet" aria-hidden="true" />
  </header>
</template>

<style scoped>
.ligne-marque {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 16px;
  padding: 10px 16px;
  background: var(--es-surface);
  color: var(--es-entete-texte);
}
.marque {
  display: inline-flex;
  margin-right: 8px;
  border-radius: 6px;
}
.marque img {
  display: block;
  width: auto;
  height: 40px;
}
.deconnexion {
  margin-left: auto;
  padding: 6px 12px;
  border: 1px solid var(--ol-mist, #eef1f6);
  border-radius: 6px;
  background: transparent;
  color: var(--es-entete-texte);
  font: inherit;
  font-size: 0.9rem;
  cursor: pointer;
}
.deconnexion:hover:not(:disabled) {
  border-color: var(--ol-orange-deep, #b35210);
  color: var(--ol-orange-deep, #b35210);
}
.deconnexion:disabled {
  cursor: progress;
  opacity: 0.6;
}
.erreur-sortie {
  margin: 0;
  padding: 6px 16px;
  background: var(--ol-mist, #eef1f6);
  color: var(--ol-graphite, #1a1d24);
  font-size: 0.9rem;
}
.filet {
  height: 4px;
  background: var(--ol-filet, var(--ol-orange));
  box-shadow: 0 2px 8px rgba(0, 30, 72, 0.08);
}
@media (min-width: 768px) {
  .entete:not(.compact) .ligne-marque {
    padding: 12px 32px;
  }
  .entete:not(.compact) .marque img {
    height: 46px;
  }
}
</style>
