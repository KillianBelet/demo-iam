# Rôles et groupes : reflet exact du tableau « Groupes et rôles attribués » de docs/modele-acces.md.
# Règle : un rôle est attribué à un groupe, jamais directement à un utilisateur.

locals {
  roles = {
    "factures-lecture"       = "Consulter les factures"
    "factures-validation"    = "Valider une facture pour paiement"
    "deploiements-lecture"   = "Consulter les déploiements"
    "deploiements-lancement" = "Lancer un déploiement"
    "administration"         = "Administrer le portail interne"
  }

  groupes = {
    comptabilite    = ["factures-lecture", "factures-validation"]
    direction       = ["factures-lecture", "deploiements-lecture"]
    developpement   = ["deploiements-lecture", "deploiements-lancement"]
    prestataires    = ["deploiements-lecture"]
    administrateurs = ["administration"]
  }
}

resource "keycloak_role" "role" {
  for_each = local.roles

  realm_id    = keycloak_realm.demo.id
  name        = each.key
  description = each.value
}

resource "keycloak_group" "groupe" {
  for_each = local.groupes

  realm_id = keycloak_realm.demo.id
  name     = each.key
}

resource "keycloak_group_roles" "groupe" {
  for_each = local.groupes

  realm_id = keycloak_realm.demo.id
  group_id = keycloak_group.groupe[each.key].id
  role_ids = [for r in each.value : keycloak_role.role[r].id]

  exhaustive = true
}
