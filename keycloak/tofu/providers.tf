# Jalon 1 : connexion avec le compte d'administration d'amorçage (royaume master).
# Jalon 2 : remplacer par le compte de service « opentofu » (identifiants client),
# puis supprimer le compte d'amorçage. Voir docs/adr/0002-configuration-en-code-opentofu.md.
provider "keycloak" {
  url       = var.keycloak_url
  realm     = "master"
  client_id = "admin-cli"
  username  = var.keycloak_admin_username
  password  = var.keycloak_admin_password

  # Jalon 2 :
  # client_id     = "opentofu"
  # client_secret = var.keycloak_client_secret
}
