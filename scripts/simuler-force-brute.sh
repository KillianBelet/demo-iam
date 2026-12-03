#!/usr/bin/env bash
# Scénario 4 : envoie 6 mots de passe faux pour un compte de la démo, depuis le poste local.
# À n'utiliser QUE sur la démo locale.
# Passe par le point d'accès des jetons avec le client « admin-cli » du royaume demo
# (client public présent par défaut, qui accepte l'authentification par mot de passe).
set -euo pipefail

UTILISATEUR="${1:-ines.dev}"
KEYCLOAK_URL="${KEYCLOAK_URL:-http://localhost:8080}"
ROYAUME="${ROYAUME:-demo}"

case "$KEYCLOAK_URL" in
  http://localhost:*|http://127.0.0.1:*) ;;
  *) echo "Refusé : ce script ne vise que la démo locale." >&2; exit 1 ;;
esac

for i in 1 2 3 4 5 6; do
  code=$(curl -s -o /dev/null -w '%{http_code}' \
    -d "client_id=admin-cli" -d "grant_type=password" \
    -d "username=$UTILISATEUR" -d "password=mauvais-mot-de-passe-$i" \
    "$KEYCLOAK_URL/realms/$ROYAUME/protocol/openid-connect/token")
  echo "Essai $i : HTTP $code"
  sleep 2
done

echo "Vérifier : compte temporairement verrouillé, alerte Wazuh 100202."
