# Jalon 2 : flux de connexion avec second facteur adapté au profil.
#
#   navigateur-mfa
#   ├── Cookie (auth-cookie)                                           ALTERNATIVE
#   └── formulaires (sous-flux)                                        ALTERNATIVE
#       ├── Identifiant et mot de passe (auth-username-password-form)   REQUIRED
#       ├── administrateurs (sous-flux)                                CONDITIONAL
#       │   ├── Condition : rôle « administration »                    REQUIRED
#       │   └── WebAuthn (webauthn-authenticator)                      REQUIRED
#       └── autres (sous-flux)                                         CONDITIONAL
#           ├── Condition : PAS le rôle « administration »             REQUIRED
#           └── OTP (auth-otp-form)                                    REQUIRED
#
# Le flux est créé dès le jalon 1 mais n'est utilisé que si var.activer_flux_mfa = true.
# Avant d'activer : garder une session d'administration ouverte dans un autre navigateur,
# et tester en fenêtre privée. Le royaume master n'est jamais modifié.
# Ordre des étapes : attribut priority (Keycloak 25 ou plus).

resource "keycloak_authentication_flow" "navigateur_mfa" {
  realm_id    = keycloak_realm.demo.id
  alias       = "navigateur-mfa"
  description = "Connexion navigateur : OTP pour tous, WebAuthn pour les administrateurs"
}

resource "keycloak_authentication_execution" "cookie" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_flow.navigateur_mfa.alias
  authenticator     = "auth-cookie"
  requirement       = "ALTERNATIVE"
  priority          = 10
}

resource "keycloak_authentication_subflow" "formulaires" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_flow.navigateur_mfa.alias
  alias             = "navigateur-mfa formulaires"
  provider_id       = "basic-flow"
  requirement       = "ALTERNATIVE"
  priority          = 20
}

resource "keycloak_authentication_execution" "identifiant_mot_de_passe" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.formulaires.alias
  authenticator     = "auth-username-password-form"
  requirement       = "REQUIRED"
  priority          = 10
}

# --- Administrateurs : clé WebAuthn ---

resource "keycloak_authentication_subflow" "administrateurs" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.formulaires.alias
  alias             = "navigateur-mfa administrateurs"
  provider_id       = "basic-flow"
  requirement       = "CONDITIONAL"
  priority          = 20
}

resource "keycloak_authentication_execution" "condition_admin" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.administrateurs.alias
  authenticator     = "conditional-user-role"
  requirement       = "REQUIRED"
  priority          = 10
}

resource "keycloak_authentication_execution_config" "condition_admin" {
  realm_id     = keycloak_realm.demo.id
  execution_id = keycloak_authentication_execution.condition_admin.id
  alias        = "est-administrateur"
  config = {
    condUserRole = "administration"
    negate       = "false"
  }
}

resource "keycloak_authentication_execution" "webauthn" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.administrateurs.alias
  authenticator     = "webauthn-authenticator"
  requirement       = "REQUIRED"
  priority          = 20
}

# --- Tous les autres : OTP ---

resource "keycloak_authentication_subflow" "autres" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.formulaires.alias
  alias             = "navigateur-mfa autres"
  provider_id       = "basic-flow"
  requirement       = "CONDITIONAL"
  priority          = 30
}

resource "keycloak_authentication_execution" "condition_non_admin" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.autres.alias
  authenticator     = "conditional-user-role"
  requirement       = "REQUIRED"
  priority          = 10
}

resource "keycloak_authentication_execution_config" "condition_non_admin" {
  realm_id     = keycloak_realm.demo.id
  execution_id = keycloak_authentication_execution.condition_non_admin.id
  alias        = "n-est-pas-administrateur"
  config = {
    condUserRole = "administration"
    negate       = "true"
  }
}

resource "keycloak_authentication_execution" "otp" {
  realm_id          = keycloak_realm.demo.id
  parent_flow_alias = keycloak_authentication_subflow.autres.alias
  authenticator     = "auth-otp-form"
  requirement       = "REQUIRED"
  priority          = 20
}

# Le flux devient le flux navigateur du royaume seulement au jalon 2.
resource "keycloak_authentication_bindings" "demo" {
  count = var.activer_flux_mfa ? 1 : 0

  realm_id     = keycloak_realm.demo.id
  browser_flow = keycloak_authentication_flow.navigateur_mfa.alias

  depends_on = [
    keycloak_authentication_execution_config.condition_admin,
    keycloak_authentication_execution.webauthn,
    keycloak_authentication_execution_config.condition_non_admin,
    keycloak_authentication_execution.otp,
  ]
}
