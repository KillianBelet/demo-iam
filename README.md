# Démo IAM : Keycloak, Vault et Wazuh en code

Une démonstration complète et reproductible de la gestion des identités et des accès pour une petite entreprise tech : qui accède à quoi, comment on le prouve, et comment on détecte les abus.

> **Statut : en préparation.** Le squelette et la documentation sont en place ; l'avancement par jalon est suivi plus bas.

## Ce que montre la démo

- **Keycloak configuré entièrement en code** (OpenTofu) : royaume, rôles, groupes, clients, politique de mots de passe, verrouillage après échecs. Aucun clic dans la console.
- **Une application interne branchée en OIDC** (code d'autorisation + PKCE), avec des pages réservées selon le rôle.
- **Double authentification** : code à usage unique (OTP) pour tous, clé de sécurité (WebAuthn) exigée pour les administrateurs.
- **Secrets gérés dans Vault** : l'application lit son secret client au démarrage, le secret est renouvelé par script sans interruption.
- **Journaux de connexion envoyés vers Wazuh**, avec des alertes testées : force brute, changement de droits, suppression d'un second facteur.
- **Une grille d'audit des accès** et une revue trimestrielle exécutée sur la démo, reliées à ISO 27001 et à NIS2.

## Architecture en bref

```mermaid
flowchart LR
  U[Utilisateur] -->|navigateur| APP[Portail interne]
  APP -->|OIDC + PKCE| KC[Keycloak]
  KC --> PG[(PostgreSQL)]
  APP -->|AppRole : lit le secret client| V[Vault]
  TOFU[OpenTofu] -->|API d'administration| KC
  KC -->|journaux JSON| W[Wazuh]
  V -->|journal d'audit| W
```

Détails : [docs/architecture.md](docs/architecture.md).

## Démarrage rapide

Prérequis : Docker avec Compose v2, OpenTofu 1.13, `make`, `jq`. Prévoir 8 Go de RAM libres si Wazuh est lancé. Sous Windows : tout se fait dans WSL2, voir [docs/poste-windows.md](docs/poste-windows.md).

```bash
cp .env.example .env              # puis remplacer chaque valeur « a-changer »
make up                           # PostgreSQL, Keycloak, Vault
make vault-init                   # affiche la marche à suivre pour initialiser Vault
cp keycloak/tofu/terraform.tfvars.example keycloak/tofu/terraform.tfvars
make tofu-init tofu-plan          # relire le plan
make tofu-apply                   # crée le royaume « demo »
```

- Keycloak : http://keycloak.localhost:8080 (console d'administration ; `*.localhost` pointe vers votre poste dans Chrome, Edge et Firefox)
- Vault : http://localhost:8200
- Portail interne : http://localhost:5000 (à partir du jalon 1)

Toutes les commandes : `make help`. Procédures détaillées : [docs/exploitation.md](docs/exploitation.md).

## Organisation du dépôt

| Dossier | Contenu |
| --- | --- |
| `docs/` | Architecture, modèle d'accès, menaces, scénarios, conformité, grille d'audit, décisions (ADR) |
| `keycloak/tofu/` | Configuration du royaume Keycloak en OpenTofu |
| `vault/` | Configuration du serveur, politiques d'accès, procédure d'initialisation |
| `wazuh/` | Règles de détection et branchement sur la pile Wazuh officielle |
| `app/` | Portail interne de démonstration (client OIDC) |
| `audit/` | Modèle de revue des accès et résultats des revues |
| `scripts/` | Rotation du secret, export des accès, mise en place de la gestion de projet |
| `tests/` | Plan de tests et tests automatisés des scénarios |

## Avancement

- [ ] Jalon 0 : dépôt, squelette, CI verte
- [ ] Jalon 1 : Keycloak et PostgreSQL, royaume en code, connexion OIDC depuis le portail
- [ ] Jalon 2 : rôles, groupes, OTP pour tous, WebAuthn pour les administrateurs, verrouillage
- [ ] Jalon 3 : Vault, AppRole pour le portail, rotation du secret client
- [ ] Jalon 4 : Wazuh, journaux Keycloak et Vault, trois alertes testées
- [ ] Jalon 5 : grille d'audit, première revue des accès, correspondance ISO 27001
- [ ] Jalon 6 : TLS, scénarios enregistrés, documentation finale

Feuille de route et critères de fin : [docs/plan.md](docs/plan.md).

## Documentation

- [Architecture](docs/architecture.md)
- [Modèle d'accès](docs/modele-acces.md) : personas, groupes, rôles, règles d'authentification
- [Modèle de menaces](docs/menaces.md)
- [Scénarios de démonstration](docs/scenarios-demo.md)
- [Exploitation](docs/exploitation.md) : démarrer, ajouter ou retirer un compte, renouveler un secret
- [Conformité ISO 27001 et NIS2](docs/conformite-iso27001-nis2.md)
- [Grille d'audit des accès](docs/grille-audit-acces.md)
- [Décisions d'architecture](docs/adr/README.md)

## Méthode de travail

Chaque changement part d'un ticket et passe par une demande de fusion relue et testée : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Sécurité

Cette démo tourne en local, avec des comptes fictifs, et certains réglages sont volontairement simplifiés (HTTP sans TLS, Keycloak en mode développement au départ). Elle ne doit pas être exposée sur Internet telle quelle. Les écarts avec une installation de production sont listés dans [docs/menaces.md](docs/menaces.md). Pour signaler un problème : [SECURITY.md](SECURITY.md).

## Auteur

Killian Belet, DevSecOps et IAM. [GitHub](https://github.com/KillianBelet)

Licence : MIT, voir [LICENSE](LICENSE).
