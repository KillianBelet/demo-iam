#!/usr/bin/env bash
# Révoque toutes les sessions d'un utilisateur du royaume demo (départ, compte compromis).
# Usage : scripts/revoquer-sessions.sh <identifiant>
# Utilise kcadm.sh dans le conteneur Keycloak avec le compte d'amorçage (jalon 1) ;
# à remplacer par le compte de service d'administration au jalon 2.
set -euo pipefail

UTILISATEUR="${1:?Usage : $0 <identifiant>}"
ROYAUME="${ROYAUME:-demo}"

# shellcheck disable=SC1091
source .env

kcadm() {
  docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"
}

kcadm config credentials --server http://localhost:8080 --realm master \
  --user "$KC_BOOTSTRAP_ADMIN_USERNAME" --password "$KC_BOOTSTRAP_ADMIN_PASSWORD" >/dev/null

ID=$(kcadm get users -r "$ROYAUME" -q "username=$UTILISATEUR" -q exact=true --fields id --format csv --noquotes)
if [ -z "$ID" ]; then
  echo "Utilisateur introuvable : $UTILISATEUR" >&2
  exit 1
fi

kcadm create "users/$ID/logout" -r "$ROYAUME"
echo "Sessions révoquées pour $UTILISATEUR ($ID)."
