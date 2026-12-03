# Architecture

La démo reproduit en petit le système d'identités d'une PME tech : un fournisseur d'identité unique, une application métier qui lui délègue la connexion, un coffre à secrets et une supervision des événements de sécurité.

## Composants

| Composant | Rôle | Version cible | Port local |
| --- | --- | --- | --- |
| Keycloak | Fournisseur d'identité : comptes, groupes, rôles, double authentification, sessions | 26.8.2 | 8080 (HTTP, http://keycloak.localhost:8080), 9000 (santé) |
| PostgreSQL | Base de données de Keycloak | 17 | non exposé |
| Vault | Coffre à secrets : secret client du portail, journal d'audit | 2.2.x | 8200 |
| Portail interne | Application de démonstration, client OIDC confidentiel | à écrire | 5000 |
| OpenTofu | Applique la configuration de Keycloak depuis le code | 1.13.x | sans objet |
| Wazuh | Collecte des journaux, règles de détection, alertes | 4.14.11 (pas la 5.0, encore en version candidate) | 443 ou 8443 (tableau de bord) |

Les versions sont épinglées dans `compose.yaml` et `keycloak/tofu/versions.tf`, et suivies par Dependabot. Keycloak publie très souvent des correctifs de sécurité : mettre à jour la version corrective dès sa sortie fait partie de la démo (voir [exploitation.md](exploitation.md)).

Tous les ports sont liés à `127.0.0.1` : rien n'est accessible depuis le réseau local.

**Nom de Keycloak.** Keycloak est publié sous `keycloak.localhost`. Les navigateurs envoient tout nom en `.localhost` vers le poste local, et les conteneurs le résolvent grâce à un alias sur le réseau Docker. Le navigateur et le portail utilisent donc la même adresse, et l'émetteur (`iss`) des jetons est identique partout. Avec `localhost` seul, le portail ne pourrait pas joindre Keycloak depuis son conteneur. Ce nom sert aussi d'identifiant de partie de confiance pour WebAuthn, qui exige un contexte sécurisé : c'est le cas de `*.localhost`, même en HTTP.

## Schéma

```mermaid
flowchart TB
  subgraph Poste["Poste local (Docker Compose)"]
    subgraph Identite["Pile identités (compose.yaml)"]
      KC[Keycloak]
      PG[(PostgreSQL)]
      V[Vault]
      APP[Portail interne]
    end
    subgraph Supervision["Pile Wazuh (dépôt officiel wazuh-docker)"]
      WM[Wazuh manager]
      WI[(Wazuh indexer)]
      WD[Wazuh dashboard]
    end
    LOGKC[/volume demo-iam-keycloak-logs/]
    LOGV[/volume demo-iam-vault-logs/]
  end
  DEV[Poste d'administration : OpenTofu] -->|API admin| KC
  KC --> PG
  KC -->|keycloak.log JSON| LOGKC
  V -->|audit.log JSON| LOGV
  LOGKC --> WM
  LOGV --> WM
  WM --> WI --> WD
  APP -->|OIDC| KC
  APP -->|AppRole| V
```

## Flux principaux

### 1. Connexion d'un utilisateur au portail

1. L'utilisateur ouvre le portail ; sans session, il est redirigé vers Keycloak (flux « code d'autorisation » avec PKCE `S256`).
2. Keycloak demande l'identifiant et le mot de passe, puis le second facteur : OTP pour tous, clé WebAuthn pour les membres du groupe `administrateurs`.
3. Keycloak renvoie un code au portail, qui l'échange contre les jetons en s'authentifiant avec son secret client (lu dans Vault).
4. Le portail vérifie le jeton d'identité (signature via JWKS, émetteur, audience, expiration) et lit la revendication `roles`.
5. Chaque page vérifie le rôle requis ; un refus renvoie une erreur 403 et est journalisé.

Durées : jeton d'accès 5 minutes, session inactive 30 minutes, session maximale 10 heures.

### 2. Démarrage du portail et lecture du secret

1. Le portail reçoit un `role_id` (variable d'environnement) et un `secret_id` (fichier monté, à usage limité).
2. Il s'authentifie auprès de Vault avec la méthode AppRole et obtient un jeton de courte durée.
3. Il lit `secret/data/demo-iam/portail/oidc` ; la politique Vault ne lui donne que ce chemin, en lecture.
4. Aucun secret n'est écrit dans le code, dans `compose.yaml` ni dans l'image.

### 3. Changement de configuration

1. Toute modification (nouvel utilisateur, rôle, client) passe par une demande de fusion sur `keycloak/tofu/`.
2. La CI vérifie le format et la validité ; la relecture du `tofu plan` sert de contrôle à quatre yeux.
3. `tofu apply` est lancé depuis le poste d'administration. Les événements d'administration Keycloak gardent la trace de chaque changement.

### 4. Détection

1. Keycloak écrit ses événements (connexions, erreurs, actions d'administration) en JSON dans `keycloak.log`.
2. Vault écrit chaque requête dans son journal d'audit.
3. Le gestionnaire Wazuh lit les deux fichiers via des volumes partagés, applique les règles de `wazuh/rules/` et affiche les alertes.

## Choix structurants

Les raisons de chaque choix sont dans les [décisions d'architecture](adr/README.md) :

- [ADR 0001](adr/0001-keycloak-fournisseur-identite.md) : Keycloak comme fournisseur d'identité
- [ADR 0002](adr/0002-configuration-en-code-opentofu.md) : configuration en code avec OpenTofu
- [ADR 0003](adr/0003-vault-gestion-secrets.md) : Vault pour les secrets
- [ADR 0004](adr/0004-wazuh-journalisation-alertes.md) : Wazuh pour la journalisation et les alertes

## Hors périmètre

- Haute disponibilité (un seul Keycloak, un seul Vault).
- Exposition sur Internet, nom de domaine, certificats publics.
- Sauvegardes automatisées (la procédure manuelle est décrite dans [exploitation.md](exploitation.md)).
- Fédération avec un annuaire existant (LDAP, Entra ID) : piste pour une seconde démo.
