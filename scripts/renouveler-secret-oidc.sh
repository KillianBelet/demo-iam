#!/usr/bin/env bash
# Jalon 3 : renouvelle le secret client du portail sans interruption (scénario 5).
#
# Étapes à implémenter :
#   1. Régénérer le secret du client « portail-interne » dans Keycloak
#      (kcadm.sh create clients/<id>/client-secret -r demo).
#   2. Lire le nouveau secret et l'écrire dans Vault :
#      vault kv put secret/demo-iam/portail/oidc client_id=portail-interne client_secret=<nouveau>
#      avec un jeton limité à la politique « rotation-oidc ».
#   3. Générer un secret_id AppRole à usage unique et l'écrire dans secrets/portail-secret-id.
#   4. Redémarrer le portail : docker compose restart portail.
#   5. Vérifier : connexion au portail OK ; version du secret incrémentée
#      (vault kv metadata get secret/demo-iam/portail/oidc).
#
# Ne jamais afficher le secret dans la sortie du script.
set -euo pipefail
echo "À implémenter au jalon 3 (voir l'en-tête de ce script)." >&2
exit 1
