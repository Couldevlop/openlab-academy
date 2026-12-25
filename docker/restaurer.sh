#!/usr/bin/env bash
# Restaure une archive produite par sauvegarder.sh. ÉCRASE la base du site : le nom du site est redemandé.
# Usage : bash docker/restaurer.sh /var/backups/openlab-academy/<site>-<date>.tar
set -euo pipefail
umask 077
archive="$(realpath "${1:?archive à restaurer requise}")"
cd "$(dirname "$0")"

COMPOSE="${COMPOSE:-docker compose -f docker-compose.yml -f docker-compose.https.yml}"
SITE_NAME="${SITE_NAME:-$(sed -n 's/^SITE_NAME=//p' .env | tr -d '\r')}"
: "${SITE_NAME:?SITE_NAME requis (docker/.env)}"

pieces="$(tar -tf - < "$archive")"
piece() {
  local trouvee
  trouvee="$(grep -E -- "$1" <<< "$2" | head -1)" || true
  [ -n "$trouvee" ] || { echo "Archive incomplète : $1 absent" >&2; exit 1; }
  basename "$trouvee"
}
base="$(piece '-database\.sql\.gz$' "$pieces")"
prives="$(piece '-private-files\.tgz$' "$pieces")"
publics="$(piece '-files\.tgz$' "$(grep -v -- '-private-files' <<< "$pieces")")"
config="$(piece '-site_config_backup\.json$' "$pieces")"

echo "La base et les fichiers de $SITE_NAME vont être remplacés par $(basename "$archive")."
read -r -p "Retapez le nom du site pour confirmer : " reponse
[ "${reponse%$'\r'}" = "$SITE_NAME" ] || { echo "Abandon : rien n'a été touché." >&2; exit 1; }

travail="/tmp/restauration-$$"
terminer() {
  $COMPOSE exec -T web rm -rf "$travail" < /dev/null > /dev/null 2>&1 || true
  $COMPOSE start worker schedule < /dev/null || true
}
trap terminer EXIT

# plus aucune tâche de fond pendant l'opération : elle écrirait dans la base qu'on remplace
$COMPOSE stop worker schedule < /dev/null
$COMPOSE exec -T web mkdir -p "$travail" < /dev/null
$COMPOSE exec -T web tar -C "$travail" -xf - < "$archive"

# le mot de passe reste dans le conteneur : lu dans le secret, jamais passé depuis l'hôte
$COMPOSE exec -T web bash -c '
  set -euo pipefail
  bench --site "$1" restore "$2/$3" --force \
    --db-root-password "$(tr -d "\r\n" < /run/secrets/db_root_password)" \
    --with-public-files "$2/$4" --with-private-files "$2/$5"
' _ "$SITE_NAME" "$travail" "$base" "$publics" "$prives" < /dev/null

# sans la clé de chiffrement d'origine, les mots de passe enregistrés (CinetPay, SMTP, 2FA) seraient illisibles
$COMPOSE exec -T web ./env/bin/python -c '
import json, pathlib, sys
source, cible = (pathlib.Path(p) for p in sys.argv[1:])
cle = json.loads(source.read_text()).get("encryption_key")
if cle:
    config = json.loads(cible.read_text())
    config["encryption_key"] = cle
    cible.write_text(json.dumps(config, indent=1))
' "$travail/$config" "sites/$SITE_NAME/site_config.json" < /dev/null

$COMPOSE exec -T web bench --site "$SITE_NAME" migrate < /dev/null
$COMPOSE restart web < /dev/null
echo "Site $SITE_NAME restauré."
