# Tests

Chaque mesure de sécurité de la démo a un test qui prouve qu'elle fonctionne. Les tests manuels deviennent automatiques au fil des jalons.

| N° | Test | Menace | Type | Jalon |
| --- | --- | --- | --- | --- |
| T1 | Connexion sans OTP impossible | M1, M2 | Manuel (scénario 1) | 2 |
| T2 | Page sans le rôle requis : 403 | M5 | Automatique (HTTP) | 1 |
| T3 | URL de retour modifiée refusée par Keycloak | M8 | Automatique (HTTP) | 1 |
| T4 | Flux implicite et authentification par mot de passe refusés pour `portail-interne` | M8 | Automatique (HTTP) | 1 |
| T5 | Jeton expiré ou modifié refusé par le portail | M9 | Automatique (`pytest` dans `app/tests/`) | 1 |
| T6 | Compte désactivé : connexion refusée | M4 | Manuel (scénario 3) | 2 |
| T7 | 5 échecs : compte verrouillé | M1 | Automatique (scénario 4) | 2 |
| T8 | Jeton de `ci-deploiement` : seulement `deploiements-lancement` | M10 | Automatique | 2 |
| T9 | Aucun secret dans le dépôt | M7, M14 | CI (gitleaks) | 0 |
| T10 | Le portail ne peut lire que son chemin dans Vault | M7 | Automatique (`vault` CLI) | 3 |
| T11 | Alertes 100202, 100203, 100212 déclenchées | M1, M4, M6 | Manuel (`wazuh-logtest`) | 4 |

Les tests automatiques seront écrits dans ce dossier (script shell avec `curl` et `jq`, ou tests du langage du portail) et lancés par `make test`.
