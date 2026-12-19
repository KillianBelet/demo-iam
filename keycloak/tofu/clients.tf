# Portail interne : client confidentiel, flux « code d'autorisation » avec PKCE uniquement.
resource "keycloak_openid_client" "portail" {
  realm_id  = keycloak_realm.demo.id
  client_id = "portail-interne"
  name      = "Portail interne (démo)"
  enabled   = true

  access_type                  = "CONFIDENTIAL"
  standard_flow_enabled        = true
  implicit_flow_enabled        = false
  direct_access_grants_enabled = false
  service_accounts_enabled     = false
  pkce_code_challenge_method   = "S256"

  # URL exactes, sans joker (menace M8).
  valid_redirect_uris             = ["${var.portail_url}/auth/callback"]
  valid_post_logout_redirect_uris = ["${var.portail_url}/"]
  web_origins                     = [var.portail_url]
}

# Rôles du royaume exposés dans la revendication « roles » du jeton d'identité et de userinfo.
resource "keycloak_openid_user_realm_role_protocol_mapper" "portail_roles" {
  realm_id  = keycloak_realm.demo.id
  client_id = keycloak_openid_client.portail.id
  name      = "roles"

  claim_name          = "roles"
  multivalued         = true
  add_to_id_token     = true
  add_to_access_token = true
  add_to_userinfo     = true
}

# Compte de service de la CI : un seul droit, aucun flux interactif.
resource "keycloak_openid_client" "ci_deploiement" {
  realm_id  = keycloak_realm.demo.id
  client_id = "ci-deploiement"
  name      = "CI : lancement des déploiements"
  enabled   = true

  access_type                  = "CONFIDENTIAL"
  standard_flow_enabled        = false
  implicit_flow_enabled        = false
  direct_access_grants_enabled = false
  service_accounts_enabled     = true
}

resource "keycloak_openid_client_service_account_realm_role" "ci_deploiement" {
  realm_id                = keycloak_realm.demo.id
  service_account_user_id = keycloak_openid_client.ci_deploiement.service_account_user_id
  role                    = keycloak_role.role["deploiements-lancement"].name
}

# Groupes de l'utilisateur exposés dans la revendication « groups » (noms simples, sans chemin).
resource "keycloak_openid_group_membership_protocol_mapper" "portail_groups" {
  realm_id  = keycloak_realm.demo.id
  client_id = keycloak_openid_client.portail.id
  name      = "groups"

  claim_name = "groups"
  full_path  = false

  add_to_id_token     = true
  add_to_access_token = true
  add_to_userinfo     = true
}
