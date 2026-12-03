output "issuer" {
  description = "Émetteur OIDC à configurer dans le portail"
  value       = "${var.keycloak_public_url}/realms/${keycloak_realm.demo.realm}"
}

output "portail_client_id" {
  description = "Identifiant du client OIDC du portail"
  value       = keycloak_openid_client.portail.client_id
}

# Le secret client n'est jamais affiché : il est copié dans Vault par scripts/renouveler-secret-oidc.sh.
