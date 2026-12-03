# 0001. Keycloak comme fournisseur d'identité

- **Statut** : Accepté
- **Date** : 2026-11-30

## Contexte

La démo doit montrer la connexion unique, la double authentification, les rôles et la journalisation, sur un poste local, sans licence, avec un outil open source largement déployé en entreprise.

## Décision

Utiliser Keycloak (dernière version 26.x), auto-hébergé dans Docker, avec PostgreSQL.

## Options écartées

| Option | Raison |
| --- | --- |
| Microsoft Entra ID | Service cloud : accès conditionnel et PIM demandent des licences P1 ou P2, et la démo ne serait pas reproductible par un lecteur. Piste pour une seconde démo |
| Authentik, Zitadel | Bons produits, plus récents ; écosystème et retours d'expérience en production plus réduits que ceux de Keycloak |
| Auth0, Okta | Services payants, configuration peu visible dans un dépôt |
| Développer l'authentification dans l'application | Contraire au propos de la démo |

## Conséquences

- Open source, projet de la CNCF, protocoles standards (OIDC, SAML) : les concepts et la configuration se transposent aux autres fournisseurs.
- Keycloak publie beaucoup de correctifs de sécurité : la démo suit les versions correctives, ce qui illustre la gestion des vulnérabilités.
- Certaines fonctions avancées (flux conditionnels) demandent une configuration fine des flux d'authentification.
