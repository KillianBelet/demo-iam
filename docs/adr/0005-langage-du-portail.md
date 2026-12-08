# 0005. Python, Flask et Authlib pour le portail

- **Statut** : Accepté
- **Date** : 2026-12-07

## Contexte

Le portail est une application de démonstration : elle délègue la connexion à Keycloak, lit son secret client dans Vault et protège ses pages selon les rôles (exigences P1 à P9 de `app/README.md`). Elle doit rester petite et lisible, parce que son rôle est de rendre visibles les contrôles d'accès, pas d'être une application métier.

Trois contraintes guident le choix :

- la validation du jeton d'identité (signature, `iss`, `aud`, `exp`, `nonce`) doit être faite par une bibliothèque OIDC maintenue et reconnue, sans être réécrite ;
- le code doit pouvoir être lu et expliqué en quelques minutes, en démonstration comme en entretien ;
- l'image doit être légère, tourner sans droits administrateur et passer le scan Trivy sans vulnérabilité critique.

## Décision

Écrire le portail en Python avec Flask, et déléguer le flux OIDC à Authlib. Le secret client est lu dans Vault avec la bibliothèque `hvac`.

## Options écartées

| Option | Raison |
| --- | --- |
| Node avec Express et `openid-client` | Bibliothèque certifiée OpenID et très connue, mais plus de code de liaison à écrire (sessions, contrôle des rôles, lecture dans Vault) pour le même résultat |
| PHP avec Symfony | Le plus proche de mon expérience professionnelle, mais plus lourd pour une petite démonstration, avec plus de fichiers et de configuration à expliquer |

## Conséquences

- Le portail tient en peu de fichiers, ce qui rend la démonstration facile à suivre.
- Les contrôles P2 (jeton modifié refusé) et P3 (`state` modifié refusé) reposent sur la bibliothèque ; les tests du portail doivent le confirmer.
- Python est moins proche de mon expérience professionnelle que PHP : je dois pouvoir expliquer le code sans m'appuyer sur la bibliothèque comme sur une boîte noire.
- Les dépendances (Flask, Authlib, `hvac`) sont à suivre avec Dependabot et le scan Trivy de la CI.
- Le module `authlib.jose` est annoncé comme déprécié : à vérifier dans la documentation d'Authlib avant d'écrire la validation des jetons, et à noter ici si cela change le choix.