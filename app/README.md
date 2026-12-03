# Portail interne (à écrire au jalon 1)

Application web minimale qui délègue la connexion à Keycloak et protège ses pages selon les rôles. Elle doit rester petite : son rôle est de rendre visibles les contrôles d'accès, pas d'être une vraie application métier.

## Choix du langage

À décider au début du jalon 1 (voir [docs/plan.md](../docs/plan.md)). Options : Python avec Flask et Authlib, Node avec Express et openid-client, PHP avec Symfony. Critère : une bibliothèque OIDC certifiée ou très utilisée, sans réécrire la validation des jetons.

## Exigences

| N° | Exigence | Vérifiée par |
| --- | --- | --- |
| P1 | Connexion par le flux « code d'autorisation » avec PKCE `S256` | Scénario 1 |
| P2 | Validation du jeton d'identité : signature (JWKS), `iss`, `aud`, `exp`, `nonce` | Test : jeton modifié refusé |
| P3 | Paramètre `state` vérifié au retour | Test : `state` modifié refusé |
| P4 | Contrôle du rôle sur chaque page et chaque API, refus par défaut | Scénarios 1 et 7 |
| P5 | Refus journalisé (utilisateur, page, rôle manquant) | Journal du portail |
| P6 | Déconnexion côté Keycloak (`end_session_endpoint` avec `id_token_hint`) | Test : retour au portail sans session |
| P7 | Secret client lu dans Vault au démarrage (AppRole), jamais dans une variable d'environnement ni un fichier du dépôt | Scénario 5 |
| P8 | Cookie de session `HttpOnly`, `SameSite=Lax`, durée alignée sur la session Keycloak | Revue de code |
| P9 | API `/api/deploiements` et `/api/factures` acceptant un jeton d'accès (« Bearer ») pour le compte de service | Scénario 7 |

## Routes

| Route | Rôle requis | Comportement |
| --- | --- | --- |
| `/` | connecté | Nom, groupes, rôles, revendications du jeton (pédagogique) |
| `/login`, `/auth/callback`, `/logout` | aucun | Flux OIDC |
| `/factures` | `factures-lecture` | Liste fictive |
| `/factures/valider` | `factures-validation` | Action fictive |
| `/deploiements` | `deploiements-lecture` | Liste fictive |
| `/deploiements/lancer` | `deploiements-lancement` | Action fictive |
| `/admin` | `administration` | Journal des refus |
| `/api/factures`, `/api/deploiements` | rôles ci-dessus, jeton « Bearer » | JSON |

## Configuration

| Variable | Exemple | Secret |
| --- | --- | --- |
| `OIDC_ISSUER` | `http://keycloak.localhost:8080/realms/demo` (même valeur pour le navigateur et le conteneur) | non |
| `OIDC_CLIENT_ID` | `portail-interne` | non |
| `VAULT_ADDR` | `http://vault:8200` | non |
| `VAULT_ROLE_ID` | fourni par `make` au jalon 3 | sensible |
| `/run/secrets/vault-secret-id` | fichier monté | oui |

Le `Dockerfile` doit utiliser une image minimale, un utilisateur non root, et passer le scan Trivy sans vulnérabilité critique.
