# Méthode de travail

Tout changement suit le même chemin, du ticket à la fusion, pour que chaque modification soit traçable : qui, quoi, pourquoi, vérifié comment. C'est la même discipline que celle demandée par ISO 27001 pour la gestion des changements (mesure 8.32).

## Le cycle d'un ticket

```mermaid
flowchart LR
  T[Ticket #N] --> B[Branche N-sujet]
  B --> C[Commits avec #N]
  C --> P[Demande de fusion : Closes #N]
  P --> V{CI verte et relecture}
  V -->|oui| F[Fusion squash]
  F --> D[Ticket fermé]
```

1. **Ouvrir le ticket** au moment de commencer le travail, avec le modèle « Tâche » ou « Anomalie » :

   ```bash
   gh issue create --template tache.yml
   ```

2. **Créer la branche liée au ticket** :

   ```bash
   gh issue develop 13 --checkout --name 13-connexion-oidc
   ```

   La branche apparaît dans la section « Development » du ticket.
3. **Committer** en citant le ticket :

   ```
   feat(portail): connexion OIDC avec PKCE (#13)
   ```

   Types : `feat` (fonctionnalité), `fix` (correction), `sec` (sécurité), `docs`, `test`, `ci`, `refactor`, `chore` (maintenance). Portée : `keycloak`, `portail`, `vault`, `wazuh`, `docs`, `ci`, `audit`.
4. **Ouvrir la demande de fusion** :

   ```bash
   git push -u origin 13-connexion-oidc
   gh pr create --fill --body "Closes #13"
   ```

   Compléter ensuite la description avec le modèle (plan OpenTofu, preuve du critère « Fini quand »).
5. **Attendre la CI** : OpenTofu, gitleaks, compose, shellcheck et « Lien avec un ticket » doivent être verts.
6. **Relire son propre diff** dans l'interface GitHub, comme le ferait un relecteur ; laisser un commentaire sur les choix importants.
7. **Fusionner en « Squash and merge »** : un commit par ticket sur `main`, avec le numéro du ticket. Le ticket se ferme automatiquement.
8. **Mettre à jour la planification personnelle** : tâche à « Fait », lien vers le ticket.

## Règles

- Une demande de fusion = un ticket. Un travail imprévu commence par un ticket.
- Rien directement sur `main` (règle de protection active).
- Aucun secret, aucune donnée réelle : comptes, noms et organisations sont fictifs.
- Un changement d'accès (utilisateur, groupe, rôle, client) montre son `tofu plan` dans la demande de fusion.
- Une décision structurante fait l'objet d'un ADR (`docs/adr/`).

## Protection de `main`

Règle `protection-main` (Settings > Rules) : demande de fusion obligatoire, pas de poussée forcée, historique linéaire, et contrôles requis : `OpenTofu (format et validation)`, `Recherche de secrets (gitleaks)`, `Validation de compose.yaml`, `Analyse des scripts (shellcheck)`, `verifier` (Lien avec un ticket).

## Planification

La planification (ordre des tâches, échéances, instructions détaillées) est tenue hors du dépôt. Un ticket n'est créé qu'au moment où le travail commence : les tickets ouverts reflètent donc le travail en cours, pas une liste de souhaits.
