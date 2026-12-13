#!/usr/bin/env bash
# Révoque toutes les sessions d'un utilisateur du royaume demo (départ, compte compromis).
# Usage : scripts/revoquer-sessions.sh <identifiant>
# Utilise kcadm.sh dans le conteneur Keycloak avec le compte de service « opentofu » (jalon 2).
# Le secret est lu dans KC_CLIENT_SECRET, sinon dans keycloak/tofu/terraform.tfvars ;
# au jalon 3, il viendra de Vault.
set -euo pipefail

UTILISATEUR="${1:?Usage : $0 <identifiant>}"
ROYAUME="${ROYAUME:-demo}"
FICHIER_VARIABLES="keycloak/tofu/terraform.tfvars"

SECRET="${KC_CLIENT_SECRET:-}"
if [ -z "$SECRET" ] && [ -f "$FICHIER_VARIABLES" ]; then
  SECRET=$(grep -E '^keycloak_client_secret' "$FICHIER_VARIABLES" | cut -d'"' -f2 || true)
fi
if [ -z "$SECRET" ]; then
  echo "Secret du client opentofu introuvable (KC_CLIENT_SECRET ou $FICHIER_VARIABLES)." >&2
  exit 1
fi

kcadm() {
  docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"
}

kcadm config credentials --server http://localhost:8080 --realm master \
  --client opentofu --secret "$SECRET" >/dev/null

ID=$(kcadm get users -r "$ROYAUME" -q "username=$UTILISATEUR" -q exact=true --fields id --format csv --noquotes)
if [ -z "$ID" ]; then
  echo "Utilisateur introuvable : $UTILISATEUR" >&2
  exit 1
fi

kcadm create "users/$ID/logout" -r "$ROYAUME"
echo "Sessions révoquées pour $UTILISATEUR ($ID)."
