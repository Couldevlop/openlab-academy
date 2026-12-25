#!/usr/bin/env bash
# Sauvegarde du site : base, fichiers publics et privés, configuration (dont la clé de chiffrement), en une
# archive datée hors des volumes Docker. À lancer depuis le serveur, par cron. Sort en erreur si une pièce manque,
# et ne purge les anciennes archives qu'après une sauvegarde complète.
#
# L'archive contient des données personnelles et des secrets : dossier et fichiers lisibles du seul propriétaire.
set -euo pipefail
umask 077
cd "$(dirname "$0")"

COMPOSE="${COMPOSE:-docker compose -f docker-compose.yml -f docker-compose.https.yml}"
SITE_NAME="${SITE_NAME:-$(sed -n 's/^SITE_NAME=//p' .env | tr -d '\r')}"
: "${SITE_NAME:?SITE_NAME requis (docker/.env)}"
DOSSIER="${DOSSIER_SAUVEGARDES:-/var/backups/openlab-academy}"
JOURS="${JOURS_GARDES:-14}"

mkdir -p "$DOSSIER"
nom="${SITE_NAME}-$(date +%Y%m%d-%H%M%S)"
partiel="$DOSSIER/.$nom.partiel"
travail="/tmp/sauvegarde-$nom"

nettoyer() {
  rm -f "$partiel"
  $COMPOSE exec -T web rm -rf "$travail" < /dev/null > /dev/null 2>&1 || true
}
trap nettoyer EXIT

$COMPOSE exec -T web bench --site "$SITE_NAME" backup --with-files --compress --backup-path "$travail" < /dev/null
$COMPOSE exec -T web tar -C "$travail" -cf - . < /dev/null > "$partiel"

pieces="$(tar -tf - < "$partiel")"
for piece in '-database\.sql\.gz$' '-private-files\.tgz$' '-site_config_backup\.json$'; do
  grep -qE -- "$piece" <<< "$pieces" || { echo "Sauvegarde incomplète : $piece absent" >&2; exit 1; }
done
# les fichiers publics portent le même suffixe que les privés : on les cherche une fois ceux-ci écartés
grep -v -- '-private-files' <<< "$pieces" | grep -E -- '-files\.tgz$' > /dev/null \
  || { echo "Sauvegarde incomplète : fichiers publics absents" >&2; exit 1; }

mv "$partiel" "$DOSSIER/$nom.tar"
find "$DOSSIER" -maxdepth 1 -type f -name "${SITE_NAME}-????????-??????.tar" -mtime +"$JOURS" -delete
echo "Sauvegarde : $DOSSIER/$nom.tar"
