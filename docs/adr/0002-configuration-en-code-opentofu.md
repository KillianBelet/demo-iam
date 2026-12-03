# 0002. Configuration de Keycloak en code avec OpenTofu

- **Statut** : Accepté
- **Date** : 2026-11-30

## Contexte

Une configuration faite à la main dans la console ne se relit pas, ne se teste pas et dérive dans le temps. Pour une revue d'accès ou un audit, il faut pouvoir montrer qui a changé quoi et quand.

## Décision

Décrire le royaume `demo` (réglages, rôles, groupes, clients, utilisateurs fictifs, flux d'authentification) en OpenTofu, avec le fournisseur officiel `keycloak/keycloak`. Toute modification passe par une demande de fusion avec relecture du `tofu plan`.

## Options écartées

| Option | Raison |
| --- | --- |
| Export et import JSON du royaume | Fichier énorme, difficile à relire, pas de calcul des différences |
| keycloak-config-cli | Bon outil, mais spécifique à Keycloak ; OpenTofu sert aussi pour l'infrastructure |
| Terraform | Licence BSL depuis 2023 ; OpenTofu reste compatible et sous licence MPL |
| Configuration à la main | Pas de traçabilité, pas de revue |

## Conséquences

- Chaque changement d'accès laisse une trace dans Git, en plus des événements d'administration Keycloak.
- L'état OpenTofu contient des valeurs sensibles (mots de passe initiaux, secrets clients) : il reste local, ignoré par Git ; le chiffrement de l'état est prévu.
- Au jalon 1, OpenTofu s'authentifie avec le compte d'administration initial ; au jalon 2, un compte de service dédié (identifiants client) le remplace et le compte initial est supprimé.
- Les utilisateurs réels d'une entreprise ne seraient pas gérés ainsi mais provisionnés depuis la source RH (SCIM ou annuaire) ; ici, les comptes fictifs en code servent la démonstration.
