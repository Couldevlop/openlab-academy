#!/usr/bin/env bash
# Usage : bash docker/dev-test-paquets.sh [REPRENDRE=1]
#
# Lance la suite entière module par module, en cumulant la mesure de couverture.
#
# `dev-test.sh` dit le problème sans le résoudre : « la suite complète demande trois quarts
# d'heure et plusieurs gigaoctets », et sur un poste à 16 Gio partagés avec un navigateur et
# un éditeur, elle n'arrive jamais au bout — quatre arrêts d'affilée, jamais sur un échec de
# test. Le lancement ciblé, lui, tient, mais il renonce au seuil de couverture.
#
# Ce script prend la troisième voie : un module à la fois, donc l'empreinte d'un seul module,
# et `coverage run --append` qui additionne les mesures. Le rapport final porte bien sur toute
# la suite, et le seuil de 99 % reste vérifiable ici.
#
# Reprenable : chaque module fini est inscrit dans /tmp/paquets-resultats.txt du conteneur et
# sauté au lancement suivant. Un arrêt, quelle qu'en soit la cause, ne coûte que le module en
# cours. Le budget de temps par appel évite de dépasser le délai d'un appel d'outil.
#
# Deux pièges appris à ses dépens, et traités :
#
#   1. `bench run-tests` sort avec le code 0 même quand des tests échouent. Le code de sortie
#      ne dit rien : le verdict se lit dans la ligne de bilan, et nulle part ailleurs.
#   2. Un passage tué laisse ses fixtures en base, et les modules suivants échouent dessus
#      en affirmant des choses justes sur un état sale. Les `Lock wait timeout` sont marqués
#      VERROU et non ECHEC : ils se soignent en redémarrant MariaDB, pas en touchant au code.
set -uo pipefail
bash "$(dirname "$0")/dev-sync.sh"
docker cp "$(dirname "$0")/dev-test-paquets-conteneur.sh" \
  openlab-academy_frappe_1:/tmp/suite_par_paquets.sh > /dev/null
MSYS_NO_PATHCONV=1 docker exec -u frappe openlab-academy_frappe_1 \
  bash -lc "${1:-} BUDGET=${BUDGET:-430} bash /tmp/suite_par_paquets.sh"
