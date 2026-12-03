# Vault

Coffre à secrets de la démo. Il garde le secret client OIDC du portail et journalise chaque accès.

| Fichier | Contenu |
| --- | --- |
| `config/vault.hcl` | Configuration du serveur (Raft, écoute HTTP locale) |
| `policies/portail-lecture.hcl` | Le portail lit son secret client, et rien d'autre |
| `policies/rotation-oidc.hcl` | Le script de renouvellement écrit une nouvelle version du secret |

## Chemins utilisés

| Chemin | Contenu | Qui lit | Qui écrit |
| --- | --- | --- | --- |
| `secret/demo-iam/portail/oidc` | `client_id`, `client_secret` | Portail (AppRole `portail`) | Script de renouvellement |

## Mise en route

Initialisation, déverrouillage, activation de l'audit, des politiques et d'AppRole : voir [docs/exploitation.md](../docs/exploitation.md#initialiser-vault-une-seule-fois).

## Règles

- Le jeton racine sert uniquement à la configuration initiale, puis il est révoqué.
- Les clés de déverrouillage ne sont jamais commitées.
- Le portail reçoit un `secret_id` à usage unique, valable 24 heures, monté en fichier ; jamais en variable d'environnement.
- Le journal d'audit (`/vault/logs/audit.log`) est lu par Wazuh.
