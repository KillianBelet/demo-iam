# Comptes FICTIFS de la démo (docs/modele-acces.md, section « Personas »).
# Arrivée, changement de poste, départ : modifier ce bloc par demande de fusion.

locals {
  utilisateurs = {
    "claire.compta" = {
      prenom = "Claire", nom = "Compta", groupes = ["comptabilite"], actif = true, fin_acces = null
    }
    "ines.dev" = {
      prenom = "Inès", nom = "Dev", groupes = ["developpement"], actif = true, fin_acces = null
    }
    "marc.direction" = {
      prenom = "Marc", nom = "Direction", groupes = ["direction"], actif = true, fin_acces = null
    }
    # Anomalie volontaire pour la revue (scénario 6) : date de fin dépassée.
    "sam.presta" = {
      prenom = "Sam", nom = "Presta", groupes = ["prestataires"], actif = true, fin_acces = "2026-12-31"
    }
    # Départ (scénario 3) : passer actif à false et retirer les groupes.
    "hugo.stagiaire" = {
      prenom = "Hugo", nom = "Stagiaire", groupes = ["developpement"], actif = true, fin_acces = null
    }
    "admin.portail" = {
      prenom = "Nadia", nom = "Admin", groupes = ["administrateurs"], actif = true, fin_acces = null
    }
  }
}

resource "keycloak_user" "utilisateur" {
  for_each = local.utilisateurs

  realm_id   = keycloak_realm.demo.id
  username   = each.key
  enabled    = each.value.actif
  first_name = each.value.prenom
  last_name  = each.value.nom
  email      = "${each.key}@demo-iam.invalid"

  # Attribut « fin_acces » seulement quand une date de fin est prévue (prestataires).
  attributes = { for k, v in { fin_acces = each.value.fin_acces } : k => v if v != null }

  initial_password {
    value     = var.mot_de_passe_initial
    temporary = true
  }

  # Le profil doit exister avant les comptes, sinon « fin_acces » est ignoré à la création.
  depends_on = [keycloak_realm_user_profile.demo]

  lifecycle {
    # initial_password : le mot de passe est changé par l'utilisateur à la première connexion.
    # required_actions : avec « temporary = true », Keycloak ajoute lui-même UPDATE_PASSWORD,
    # puis le retire quand l'utilisateur change son mot de passe. Ce n'est pas une dérive.
    ignore_changes = [initial_password, required_actions]
  }
}

resource "keycloak_user_groups" "utilisateur" {
  for_each = local.utilisateurs

  realm_id  = keycloak_realm.demo.id
  user_id   = keycloak_user.utilisateur[each.key].id
  group_ids = [for g in each.value.groupes : keycloak_group.groupe[g].id]

  exhaustive = true
}
