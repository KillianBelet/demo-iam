variable "keycloak_url" {
  description = "URL utilisée par OpenTofu pour joindre l'API d'administration"
  type        = string
  default     = "http://localhost:8080"
}

variable "keycloak_public_url" {
  description = "URL publique de Keycloak (KC_HOSTNAME) : celle que voient le navigateur et le portail"
  type        = string
  default     = "http://keycloak.localhost:8080"
}

variable "activer_flux_mfa" {
  description = "Jalon 2 : utiliser le flux navigateur-mfa (OTP pour tous, WebAuthn pour les administrateurs)"
  type        = bool
  default     = false
}

variable "keycloak_admin_username" {
  description = "Compte d'administration d'amorçage (jalon 1 uniquement)"
  type        = string
}

variable "keycloak_admin_password" {
  description = "Mot de passe du compte d'administration d'amorçage"
  type        = string
  sensitive   = true
}

variable "realm_name" {
  description = "Nom du royaume de la démo"
  type        = string
  default     = "demo"
}

variable "portail_url" {
  description = "URL du portail interne"
  type        = string
  default     = "http://localhost:5000"
}

variable "mot_de_passe_initial" {
  description = "Mot de passe temporaire des comptes fictifs, à changer à la première connexion"
  type        = string
  sensitive   = true

  validation {
    condition     = length(var.mot_de_passe_initial) >= 12
    error_message = "Le mot de passe initial doit faire au moins 12 caractères (politique du royaume)."
  }
}
