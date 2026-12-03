# Politique du script de renouvellement : écrire une nouvelle version du secret client,
# consulter l'historique des versions.
path "secret/data/demo-iam/portail/oidc" {
  capabilities = ["create", "update", "read"]
}

path "secret/metadata/demo-iam/portail/oidc" {
  capabilities = ["read"]
}

# Générer un secret_id à usage unique pour redémarrer le portail.
path "auth/approle/role/portail/secret-id" {
  capabilities = ["update"]
}
