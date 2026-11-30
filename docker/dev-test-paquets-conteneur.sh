#!/usr/bin/env bash
# Lance la suite module par module en cumulant la mesure de couverture.
#
# La suite entiere ne tient pas dans la memoire de ce poste : elle a ete arretee quatre fois par le
# garde-fou, jamais sur un echec de test. Un module seul tient. `coverage run --append` additionne
# les mesures d'un lancement a l'autre, de sorte que le rapport final porte bien sur toute la suite
# et que le seuil de 99 % reste verifiable ici, sans jamais charger plus d'un module a la fois.
#
# Reprenable : chaque module fini est inscrit dans RESULTATS et saute au lancement suivant.
# S'arrete d'elle-meme avant BUDGET secondes pour ne pas depasser le delai de l'appel.
set -uo pipefail

BENCH=/home/frappe/frappe-bench
RESULTATS=/tmp/paquets-resultats.txt
BUDGET=${BUDGET:-440}
DEBUT=$(date +%s)

cd "$BENCH/sites" || exit 1
touch "$RESULTATS"

# `docker exec` tue son client, pas le processus qu'il a lance dans le conteneur. Une reprise
# lancee apres un arret se retrouvait donc a tourner EN PARALLELE de la boucle precedente, restee
# vivante : meme base, deux suites a la fois, d'ou des attentes de verrou, un module execute deux
# fois et une ligne de resultat ecrite par-dessus l'autre. Le verrou ci-dessous rend ce cas
# impossible, et il se nettoie tout seul si le processus qui le detenait n'existe plus.
VERROU=/tmp/paquets.verrou
if [ -f "$VERROU" ]; then
  ancien_pid=$(cat "$VERROU" 2>/dev/null)
  if [ -n "$ancien_pid" ] && kill -0 "$ancien_pid" 2>/dev/null; then
    echo "REFUS : une boucle tourne deja dans le conteneur (pid $ancien_pid)."
    echo "        l'arreter avec : kill $ancien_pid    puis relancer avec REPRENDRE=1"
    exit 2
  fi
  echo "verrou perime (pid $ancien_pid disparu), repris"
fi
echo $$ > "$VERROU"
trap 'rm -f "$VERROU"' EXIT

MODULES=$(ls "$BENCH/apps/openlab_academy/openlab_academy/tests/"test_*.py \
  | sed 's#.*/##; s#\.py$##' | sort)

if [ "${REPRENDRE:-0}" != "1" ]; then
  : > "$RESULTATS"
  ../env/bin/coverage erase 2>/dev/null
  echo "mesure de couverture remise a zero"
fi

for m in $MODULES; do
  if grep -q "^$m " "$RESULTATS" 2>/dev/null; then continue; fi
  ecoule=$(( $(date +%s) - DEBUT ))
  if [ "$ecoule" -ge "$BUDGET" ]; then
    echo "--- budget de $BUDGET s atteint, arret propre ; relancer avec REPRENDRE=1"
    break
  fi
  t0=$(date +%s)
  ../env/bin/coverage run --append --branch \
    --source=../apps/openlab_academy/openlab_academy \
    --omit='*/tests/*,*/hooks.py,*/entrypoints/jeu_essai.py' \
    -m frappe.utils.bench_helper frappe --site lms.localhost \
    run-tests --skip-before-tests --module "openlab_academy.tests.$m" \
    > "/tmp/paquet-$m.log" 2>&1
  code=$?
  duree=$(( $(date +%s) - t0 ))
  bilan=$(grep -aE '^(Ran|OK|FAILED)' "/tmp/paquet-$m.log" | tr '\n' ' ' | sed 's/  */ /g')
  if [ -z "$bilan" ]; then bilan="AUCUN BILAN"; fi
  # `run-tests` sort avec le code 0 meme quand des tests echouent : le code de sortie ne dit rien
  # et prendre un module en echec pour un module vert etait exactement l'erreur a eviter.
  # Le verdict se lit dans le bilan.
  verdict=OK
  case "$bilan" in *FAILED*|*"AUCUN BILAN"*) verdict=ECHEC ;; esac
  if [ "$code" -ne 0 ]; then verdict=ECHEC; fi
  # Un verrou tenu par une transaction d'un lancement tue n'est pas un defaut du module : il est
  # signale a part, parce qu'il se soigne en redemarrant MariaDB et non en touchant au code.
  if grep -qa 'Lock wait timeout\|Deadlock found' "/tmp/paquet-$m.log"; then
    verdict=VERROU
  fi
  printf '%s [%s] %s | %ss\n' "$m" "$verdict" "$bilan" "$duree" >> "$RESULTATS"
  printf '%-40s %-7s %-32s %4ss\n' "$m" "$verdict" "$bilan" "$duree"
  if [ "$verdict" != OK ]; then
    grep -aE '^(FAIL|ERROR): |AssertionError' "/tmp/paquet-$m.log" | head -4 | sed 's/^/        /'
  fi
done

fini=$(grep -c . "$RESULTATS" 2>/dev/null || echo 0)
total=$(echo "$MODULES" | grep -c .)
echo
echo "=== $fini module(s) sur $total faits ==="
echo "en echec : $(grep -c '\[ECHEC\]' "$RESULTATS" 2>/dev/null || echo 0) | verrou : $(grep -c '\[VERROU\]' "$RESULTATS" 2>/dev/null || echo 0)"
grep -E '\[ECHEC\]|\[VERROU\]' "$RESULTATS" 2>/dev/null | sed 's/^/   /'
if [ "$fini" -eq "$total" ]; then
  echo
  echo "=== COUVERTURE CUMULEE SUR TOUTE LA SUITE ==="
  ../env/bin/coverage report -m --skip-covered --fail-under=99 2>&1 | tail -14
fi
