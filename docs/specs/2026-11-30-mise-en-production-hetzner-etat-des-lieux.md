# Mise en production sur Hetzner — état des lieux du cluster

Date : 2026-11-30 (mesures prises à 14h43, en lecture seule, par SSH)

## La question posée

Le dépôt livre une pile de production (`docker/docker-compose.yml`) mais **aucun manifeste
Kubernetes** : ni dossier `k8s/`, ni chart Helm. Avant d'en écrire un, une question simple :
le cluster Hetzner existant a-t-il la place d'accueillir `openlab_academy` ?

La réponse est **non en l'état**, et il vaut mieux l'avoir su avant d'écrire le chart que
pendant le premier déploiement.

## Ce que la pile réclame

Six conteneurs, pas un : MariaDB, Redis, le web (gunicorn), socketio, un worker, le
planificateur, plus nginx devant. Traduit en `requests` Kubernetes, un plancher réaliste :

| Poste | Mémoire | CPU |
| --- | --- | --- |
| MariaDB | 1,5 à 2 Gi | 500m |
| web (gunicorn) | 1 à 1,5 Gi | 500m |
| worker | 1 Gi | 250m |
| socketio, planificateur, Redis, nginx | ~700 Mi cumulés | ~250m |
| **Total** | **~4,5 Gi** | **~1,5 vCPU** |

Plus deux volumes : ~20 Gi pour la base, ~10 Gi pour `sites/` (fichiers déposés et assets).

MariaDB est le poste à ne pas serrer : c'est lui qui tombe en premier, le banc de
développement le montre à chaque fois qu'une seconde pile Docker démarre à côté.

## Ce que le cluster offre

Un **seul nœud** k3s v1.35.4 (`nexusrh-preprod`, Ubuntu 24.04), 16 vCPU, 30,6 Gi allouables,
qui porte déjà une douzaine de projets : aegis, agrosense, argocd, kulibali, maturia,
nexusrh-ci, opencacao, qualitos-preprod, qualitos-site, et le namespace `openlab` du site
vitrine.

### Mur 1 — la mémoire réservée est à 97 %

30 686 Mi de `requests` sur 30 611 Mi allouables. Il reste **~940 Mi** dans le budget de
l'ordonnanceur, contre ~4,5 Gi demandés : tout pod réclamant davantage reste `Pending`,
sans autre explication qu'un `Insufficient memory`.

**La nuance compte** : la mémoire réellement consommée n'est qu'à 79 % (24,9 Gi), soit ~6 Gi
physiquement libres. Ce qui bloque est le budget des réservations, pas la RAM. Plusieurs pods
réservent donc bien plus qu'ils n'utilisent.

Le CPU, lui, est large : 12 850m réservés sur 16 000m, soit 3,1 cœurs libres.

### Mur 2 — le disque, et c'est le plus dur

75 G en tout, **11 G libres** (85 % occupés). Le seul StorageClass est `local-path`
(`rancher.io/local-path`) : chaque volume écrit sur ce même disque. La pile en veut ~30 G.

Répartition des 61 G occupés :

- **23 G d'images containerd** — le poste le plus gros, et le moins cher à récupérer ;
- 20 G de volumes, dont 9,3 G pour `aegis-store`, 5,1 G pour `kulibali-fdroid`, 3,8 G pour
  les modèles de `lucie` ;
- le reste en système et journaux.

Noter que les PVC *déclarent* près de 300 Gi au total, dont un de 100 Gi : avec `local-path`
ces chiffres ne réservent rien, seule l'occupation réelle compte. Un `kubectl get pvc` donne
donc une image fausse de la place disponible.

## Où trouver la place

Du plus facile au plus engageant :

1. **Purger les images** : `sudo k3s crictl rmi --prune`. Premier geste, 23 G en jeu.
2. **`nexusrh-ci/lucie-7b` réserve 5 Gi à lui seul**, plus que toute la pile Academy. S'il
   ne sert qu'en CI, le ramener à zéro réplica hors usage libère à lui seul le budget.
3. **`openlab-website` tourne en 5 réplicas** × 384 Mi sur un nœud unique. Cinq copies sur
   une seule machine n'apportent aucune disponibilité ; deux rendent 1,1 Gi.
4. Sinon, un second nœud, ou une machine plus grande.

## Deux réserves pour une vraie production

Elles ne bloquent pas un déploiement d'essai, mais elles ne doivent pas se découvrir plus tard.

- **`local-path` colle les volumes au nœud**, sans instantané ni réplication. Une base
  d'apprenants et leurs dépôts méritent mieux : le CSI Hetzner, ou un volume attaché avec une
  sauvegarde planifiée. À retenir : un volume Hetzner fait 10 Gi au minimum, et un serveur
  n'en attache que seize.
- **Un nœud unique à 97 % de réservations n'a aucune marge.** Le jour où MariaDB a besoin de
  respirer, il n'y a rien derrière, et aucun autre nœud où se reposer.

## Ce qui reste à décider

- Quelle place est libérée, et par qui (les namespaces `nexusrh-ci` et `openlab` ne sont pas
  les mêmes propriétaires).
- Volumes locaux ou CSI Hetzner, et où vont les sauvegardes de la base.
- Alors seulement : le chart Helm, avec des `requests` calées sur ce qui restera réellement.

## Les commandes qui refont ce constat

```
kubectl get nodes -o wide
kubectl describe node <nom> | sed -n '/Allocated resources/,/^Events/p'
kubectl top nodes
kubectl get storageclass && kubectl get pvc -A
sudo du -sh /var/lib/rancher/k3s/storage/* | sort -rh | head
```

La deuxième est celle qui répond vraiment : un nœud peut paraître vide en charge et être
plein en réservations, et c'est la réservation qui décide si un pod démarre.
