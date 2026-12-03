# Feuille de route

## Jalons

| Jalon | Contenu | Fini quand |
| --- | --- | --- |
| 0. Dépôt | Dépôt, CI, Dependabot, protection de la branche principale | CI verte sur la branche principale |
| 1. Socle | PostgreSQL + Keycloak en Compose, royaume en code, client OIDC, portail minimal | Connexion de `claire.compta` au portail, page d'accueil avec les revendications |
| 2. Accès | Flux navigateur-mfa (OTP pour tous, WebAuthn pour les administrateurs), pages par rôle, compte de service OpenTofu | Scénarios 1, 2 et 7 passent |
| 3. Secrets | Vault initialisé, AppRole pour le portail, script de rotation | Scénario 5 passe, aucun secret hors de Vault |
| 4. Détection | Pile Wazuh, journaux Keycloak et Vault, règles 100200 à 100213 | Scénarios 3 et 4 déclenchent leurs alertes |
| 5. Gouvernance | Export des accès, première revue avec la grille, correspondance ISO 27001 relue | Scénario 6 passe, compte rendu dans `audit/` |
| 6. Finalisation | Keycloak en mode `start` avec TLS, enregistrements des scénarios, README final | Tous les scénarios rejoués depuis un environnement vierge |

## Critères de qualité, pour chaque jalon

- Tout est en code : aucun réglage fait uniquement à la main dans une console.
- La CI passe (format, validation, recherche de secrets).
- La documentation du jalon est à jour (README, scénarios, exploitation).
- Le scénario du jalon a été rejoué depuis un environnement vierge (`make clean up`).

## Décisions restant à prendre

| Décision | Options | Échéance |
| --- | --- | --- |
| Langage du portail | Python (Flask + Authlib), Node (Express + openid-client), PHP (Symfony) | Début du jalon 1 |
| Hébergement d'une version en ligne | Aucune (démo locale uniquement), VPS | Jalon 6 |

## Idées pour la suite

- **SCIM** : provisionner les comptes vers une application tierce avec l'API SCIM de Keycloak.
- **Workflows Keycloak** : désactiver automatiquement les comptes inactifs ou arrivés à leur date de fin.
- **Identités des agents IA** : Keycloak comme serveur d'autorisation pour un serveur MCP, avec des droits limités par agent.
- **Entra ID** : seconde démo avec accès conditionnel et PIM.
- **Chaîne d'approvisionnement** : signer les images du portail (cosign) et produire un SBOM (Syft).

## Principes

- Comptes, noms et données strictement fictifs.
- Aucune information réelle d'une organisation.
