# Compte de service « opentofu » du royaume master (identifiants client), dont les droits sont
# limités à la gestion du royaume demo. Création et droits : docs/exploitation.md, section
# « Compte de service OpenTofu ». Le compte d'administration d'amorçage n'est plus utilisé ici.
# Jalon 3 : le secret viendra de Vault plutôt que de terraform.tfvars.
provider "keycloak" {
  url           = var.keycloak_url
  realm         = "master"
  client_id     = "opentofu"
  client_secret = var.keycloak_client_secret
}
