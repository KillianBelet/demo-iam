# Politique du portail interne : lecture de son secret client, et rien d'autre.
path "secret/data/demo-iam/portail/oidc" {
  capabilities = ["read"]
}
