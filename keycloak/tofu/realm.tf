# Royaume de la démo : réglages de connexion, sessions, mots de passe, second facteur, verrouillage.
# Valeurs de référence : docs/modele-acces.md, section « Authentification ».

resource "keycloak_realm" "demo" {
  realm        = var.realm_name
  enabled      = true
  display_name = "Démo IAM"

  registration_allowed     = false
  login_with_email_allowed = true
  duplicate_emails_allowed = false
  reset_password_allowed   = true
  remember_me              = false
  verify_email             = false

  access_token_lifespan    = "5m"
  sso_session_idle_timeout = "30m"
  sso_session_max_lifespan = "10h"

  password_policy = "length(12) and notUsername and notEmail and passwordHistory(5)"

  # TOTP compatible avec les applications d'authentification courantes.
  otp_policy {
    type      = "totp"
    algorithm = "HmacSHA1"
    digits    = 6
    period    = 30
  }

  web_authn_policy {
    relying_party_entity_name     = "Démo IAM"
    relying_party_id              = "keycloak.localhost"
    user_verification_requirement = "preferred"
  }

  security_defenses {
    brute_force_detection {
      permanent_lockout                = false
      max_login_failures               = 5
      max_secondary_auth_failures      = 3 # échecs d'OTP tolérés (Keycloak 26.6 ou plus)
      wait_increment_seconds           = 60
      quick_login_check_milli_seconds  = 1000
      minimum_quick_login_wait_seconds = 60
      max_failure_wait_seconds         = 900
      failure_reset_time_seconds       = 43200
    }
  }
}

# Événements utilisateur et d'administration, envoyés au journal (lu par Wazuh).
resource "keycloak_realm_events" "demo" {
  realm_id = keycloak_realm.demo.id

  events_enabled    = true
  events_expiration = 2592000 # 30 jours dans la base Keycloak

  admin_events_enabled         = true
  admin_events_details_enabled = true

  events_listeners = ["jboss-logging"]
}

# Configuration de l'OTP : déclenchée par le flux navigateur-mfa (authentification.tf) quand
# l'utilisateur n'a pas encore d'OTP. Pas d'action par défaut, sinon les administrateurs
# devraient aussi configurer un OTP en plus de leur clé.
resource "keycloak_required_action" "configurer_otp" {
  realm_id       = keycloak_realm.demo.id
  alias          = "CONFIGURE_TOTP"
  enabled        = true
  default_action = false
}

# Enregistrement d'une clé WebAuthn, déclenché par le flux des administrateurs (jalon 2).
resource "keycloak_required_action" "enregistrer_webauthn" {
  realm_id = keycloak_realm.demo.id
  alias    = "webauthn-register"
  enabled  = true
}
