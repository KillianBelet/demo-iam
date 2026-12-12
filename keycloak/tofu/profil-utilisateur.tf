# Profil utilisateur du royaume : liste des attributs que Keycloak accepte de stocker.
#
# Depuis Keycloak 24, le profil utilisateur déclaratif est toujours actif et les attributs
# non déclarés sont ignorés en silence (unmanaged_attribute_policy = DISABLED). Sans cette
# ressource, l'attribut « fin_acces » des prestataires n'est jamais enregistré et chaque
# « tofu plan » propose de l'ajouter de nouveau.
#
# La ressource remplace tout le profil : les quatre attributs standard sont donc redéclarés
# (valeurs par défaut de Keycloak 26), sinon ils disparaîtraient du royaume.

resource "keycloak_realm_user_profile" "demo" {
  realm_id = keycloak_realm.demo.id

  # Les attributs non déclarés restent refusés : tout attribut utile doit apparaître ici.
  unmanaged_attribute_policy = "DISABLED"

  attribute {
    name         = "username"
    display_name = "$${username}"

    validator {
      name   = "length"
      config = { min = "3", max = "255" }
    }
    validator {
      name = "username-prohibited-characters"
    }
    validator {
      name = "up-username-not-idn-homograph"
    }

    permissions {
      view = ["admin", "user"]
      edit = ["admin", "user"]
    }
  }

  attribute {
    name               = "email"
    display_name       = "$${email}"
    required_for_roles = ["user"]

    validator {
      name = "email"
    }
    validator {
      name   = "length"
      config = { max = "255" }
    }

    permissions {
      view = ["admin", "user"]
      edit = ["admin", "user"]
    }
  }

  attribute {
    name               = "firstName"
    display_name       = "$${firstName}"
    required_for_roles = ["user"]

    validator {
      name   = "length"
      config = { max = "255" }
    }
    validator {
      name = "person-name-prohibited-characters"
    }

    permissions {
      view = ["admin", "user"]
      edit = ["admin", "user"]
    }
  }

  attribute {
    name               = "lastName"
    display_name       = "$${lastName}"
    required_for_roles = ["user"]

    validator {
      name   = "length"
      config = { max = "255" }
    }
    validator {
      name = "person-name-prohibited-characters"
    }

    permissions {
      view = ["admin", "user"]
      edit = ["admin", "user"]
    }
  }

  # Date de fin d'accès des prestataires (modèle d'accès, principe 6) : lisible et modifiable
  # par les administrateurs seulement, jamais par l'utilisateur lui-même.
  attribute {
    name         = "fin_acces"
    display_name = "Fin d'accès"

    validator {
      name   = "pattern"
      config = { pattern = "^\\d{4}-\\d{2}-\\d{2}$", "error-message" = "Format attendu : AAAA-MM-JJ" }
    }

    permissions {
      view = ["admin"]
      edit = ["admin"]
    }
  }
}
