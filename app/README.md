# Portail interne

Application web minimale qui délègue la connexion à Keycloak et protège ses pages selon les rôles. Elle doit rester petite : son rôle est de rendre visibles les contrôles d'accès, pas d'être une vraie application métier.

## Choix du langage

Python, Flask et Authlib : voir [ADR 0005](../docs/adr/0005-langage-du-portail.md).

## Structure

```text
app/
├── Dockerfile          # multi-étapes, utilisateur non root (uid 10001)
├── requirements.txt    # dépendances directes, versions exactes
├── requirements-dev.txt  # outils de test, hors de l'image
├── portail/
│   ├── __init__.py     # create_app() : configuration, secrets lus dans des fichiers
│   ├── auth.py         # /login et /auth/callback : OIDC, PKCE, state, nonce, jeton d'identité
│   ├── pages.py        # pages ; /sante sert au contrôle de santé du conteneur
│   └── templates/
└── tests/              # faux Keycloak : prouve P1 à P3 sans lancer la pile
```

Les pages protégées par rôle, la page d'accueil détaillée et la déconnexion arrivent avec les tickets suivants du jalon 1.

## Tests

```bash
cd app
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

Les tests jouent le rôle de Keycloak (découverte, clés publiques, échange du code) et vérifient notamment : `code_challenge_method=S256` et `code_verifier` cohérent (P1) ; `state` modifié, absent ou rejoué refusé (P3) ; jeton modifié, signé par une autre clé, sans signature (`alg: none`), expiré, avec un mauvais `nonce`, `aud` ou `iss` refusé (P2).

## Démarrer (jalon 1)

Les secrets sont des fichiers de `secrets/` (ignoré par Git) : Vault les remplace au jalon 3. Depuis la racine du dépôt, après `make up` et l'initialisation de Keycloak :

```bash
mkdir -p secrets
openssl rand -hex 32 > secrets/portail-secret-key   # clé de signature des sessions Flask

# Secret du client portail-interne, lu dans Keycloak (après « kcadm.sh config credentials »,
# comme dans scripts/revoquer-sessions.sh)
ID=$(docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh get clients -r demo -q clientId=portail-interne --fields id --format csv --noquotes)
docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh get clients/$ID/client-secret -r demo | jq -r .value > secrets/portail-client-secret

docker compose up -d --build portail
```

Le portail refuse de démarrer si le secret client est absent ou vide. Ce secret doit être la vraie valeur de Keycloak : avec une valeur factice, le portail démarre mais la connexion échoue à l'échange du code.

Vérifier :

```bash
curl -s http://localhost:5000/sante        # {"status":"ok"}
docker compose exec portail id             # uid=10001(portail) ...
```

Se connecter : fenêtre privée, <http://localhost:5000/login>, compte `claire.compta`. L'adresse doit être `localhost:5000` (pas `127.0.0.1`) : Keycloak n'accepte que `http://localhost:5000/auth/callback` comme retour.

Ne pas restreindre ces fichiers à `chmod 600` : sous Linux, le conteneur (uid 10001) ne pourrait plus les lire.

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
