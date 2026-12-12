# Keycloak

Configuration du royaume `demo` en OpenTofu. Le royaume `master` n'est pas géré ici, sauf le compte de service d'OpenTofu (jalon 2).

| Fichier | Contenu |
| --- | --- |
| `tofu/versions.tf` | Versions d'OpenTofu et du fournisseur `keycloak/keycloak` |
| `tofu/providers.tf` | Connexion à l'API d'administration |
| `tofu/variables.tf` | Paramètres (URL, compte d'amorçage, mot de passe initial) |
| `tofu/realm.tf` | Royaume, sessions, mots de passe, OTP, WebAuthn, verrouillage, événements |
| `tofu/roles-groupes.tf` | Rôles et groupes, attribution des rôles aux groupes |
| `tofu/clients.tf` | Client OIDC du portail, compte de service de la CI |
| `tofu/profil-utilisateur.tf` | Attributs acceptés sur les comptes (dont `fin_acces`, réservé aux administrateurs) |
| `tofu/utilisateurs-demo.tf` | Comptes fictifs |
| `tofu/authentification.tf` | Flux de connexion avec second facteur : créé dès le jalon 1, activé au jalon 2 avec `activer_flux_mfa = true` dans `terraform.tfvars` |
| `tofu/outputs.tf` | Émetteur et identifiant du client |

## Utilisation

```bash
make tofu-init
make tofu-plan
make tofu-apply
```

Toujours relire le plan avant d'appliquer. Une suppression inattendue (`destroy`) sur un utilisateur ou un groupe doit être expliquée dans la demande de fusion.

## Règles

- Toute modification passe par une demande de fusion.
- Rôles attribués aux groupes uniquement (`exhaustive = true` : un rôle ajouté à la main à un groupe dans la console est retiré au prochain `apply`, ce qui est voulu). Un rôle attribué directement à un utilisateur n'est pas géré ici : c'est la revue des accès qui le détecte (scénario 6).
- Aucun secret en clair dans les fichiers `.tf` : variables marquées `sensitive`, valeurs dans `terraform.tfvars` (ignoré par Git).
