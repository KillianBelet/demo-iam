# 0003. Vault pour la gestion des secrets

- **Statut** : Accepté
- **Date** : 2026-11-30

## Contexte

Le portail a besoin de son secret client OIDC. Le mettre dans une variable d'environnement ou un fichier du dépôt est la cause la plus courante de fuite. Il faut aussi pouvoir renouveler ce secret sans interruption et tracer chaque lecture.

## Décision

Stocker le secret client dans HashiCorp Vault (moteur KV version 2). Le portail s'authentifie avec la méthode AppRole et ne peut lire que son propre chemin. Un script renouvelle le secret dans Keycloak et dans Vault.

## Options écartées

| Option | Raison |
| --- | --- |
| Variables d'environnement dans `.env` | Visibles dans `docker inspect`, souvent copiées par erreur, pas de traçabilité |
| SOPS ou fichiers chiffrés | Utile pour la configuration, mais pas de lecture tracée ni de renouvellement |
| OpenBao | Fork open source (MPL) de Vault, API compatible. Bonne alternative si la licence BSL de Vault pose problème ; Vault reste la référence la plus répandue, et la bascule vers OpenBao resterait simple |
| Coffre du fournisseur cloud | La démo doit tourner en local |

## Conséquences

- Un jeton AppRole de courte durée, un seul chemin en lecture : le moindre privilège appliqué aux identités non humaines.
- Chaque lecture du secret apparaît dans le journal d'audit Vault, collecté par Wazuh.
- Vault doit être initialisé et déverrouillé à la main après chaque redémarrage : contrainte acceptée pour une démo, documentée dans [exploitation.md](../exploitation.md).
- Vault est sous licence BSL 1.1 : usage permis ici (démonstration, pas d'offre concurrente).
