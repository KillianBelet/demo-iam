# Identités, comptes, sources d'autorité et propriétaires

Ce document recense, pour la démo, qui ou quoi existe (l'identité), quels comptes cette identité possède, quel système fait foi sur son existence et qui en répond. Il complète le [modèle d'accès](modele-acces.md) : le modèle dit qui doit avoir quel accès, ce document dit à quelle identité chaque compte se rattache.

Dernière mise à jour : 2026-12-07

## Périmètre

Systèmes couverts : Keycloak, PostgreSQL, Vault, le portail, OpenTofu et la CI.

Hors périmètre : Wazuh.

## Définitions

- **Identité** : la personne, l'application ou le traitement automatique tels qu'ils existent dans la réalité. Une identité n'est pas un compte.
- **Compte** : la représentation d'une identité dans un système. Une identité peut avoir plusieurs comptes.
- **Source d'autorité** : le système qui fait foi sur l'existence de l'identité. S'il indique qu'elle n'existe plus, ses comptes doivent être désactivés.
- **Propriétaire** : la personne ou le rôle qui répond de l'identité et valide son accès. Il est au-dessus de l'identité : jamais l'identité elle-même, jamais celui qui applique l'accès dans le système, jamais un système.

## Rôles

Ces deux rôles sont des fonctions de l'entreprise fictive. Aucune personne n'est encore nommée pour les occuper (voir les anomalies).

| Rôle | Ce qu'il fait |
| --- | --- |
| Direction générale | Valide l'accès du directeur. Est au-dessus de Marc. |
| Responsable technique | Répond des composants techniques et des comptes de service, et valide l'accès des développeurs. Rôle utilisé dans `audit/revue-acces-modele.csv`. |

## Identités humaines

| Identité | Compte(s) | Source d'autorité | Propriétaire |
| --- | --- | --- | --- |
| Claire | `claire.compta` (Keycloak, royaume `demo`) | SIRH | Marc |
| Inès | `ines.dev` (Keycloak, royaume `demo`) | SIRH | Responsable technique |
| Marc | `marc.direction` (Keycloak, royaume `demo`) | SIRH | Direction générale |
| Sam | `sam.presta` (Keycloak, royaume `demo`) | Contrat ou outil d'achats | Marc |
| Hugo | `hugo.stagiaire` (Keycloak, royaume `demo`) | SIRH | Inès |
| Nadia | `admin.portail` (Keycloak, royaume `demo`) | SIRH | Marc |

## Identités non humaines

| Identité | Compte(s) | Source d'autorité | Propriétaire |
| --- | --- | --- | --- |
| portail-interne | Client OIDC `portail-interne` (Keycloak, royaume `demo`) ; rôle AppRole `portail` (Vault) | `keycloak/tofu/clients.tf` | Responsable technique |
| ci-deploiement | Compte de service du client `ci-deploiement` (Keycloak, royaume `demo`), rôle `deploiements-lancement` | `keycloak/tofu/clients.tf` | Responsable technique |
| keycloak | Compte d'administration d'amorçage (Keycloak, royaume `master`) ; compte `keycloak` (PostgreSQL) | `compose.yaml` | Responsable technique |
| vault | Aucun compte : jeton racine révoqué après la configuration initiale | `compose.yaml` | Responsable technique |
| opentofu | Aujourd'hui : le compte d'administration d'amorçage de Keycloak (royaume `master`). Prévu : compte de service `opentofu` (royaume `master`) | `docs/modele-acces.md` | Responsable technique |
| renouveler-secret-oidc (prévu, jalon 3) | Keycloak, compte non précisé dans le script ; Vault, jeton limité à la politique `rotation-oidc` | `scripts/renouveler-secret-oidc.sh` | Responsable technique |

## Anomalies

Comptes sans identité, identités sans source ou sans propriétaire, états incohérents avec la source.

| Constat | Où | Action prévue |
| --- | --- | --- |
| La date de fin d'accès de `sam.presta` était le 2026-12-31, donc pas encore dépassée alors que le modèle d'accès et le scénario 6 la décrivent comme dépassée | `keycloak/tofu/utilisateurs-demo.tf`, `docs/modele-acces.md`, `docs/scenarios-demo.md` | Corrigé : `fin_acces` avancée au 2026-09-30 |
| `ines.dev` n'a que le groupe `developpement` dans le code. Le scénario 6 prévoit de lui ajouter `factures-validation` à la main dans la console avant la démonstration, pour simuler une dérive. Cet écart n'existe que pendant la démonstration et n'apparaît pas dans ce document, qui décrit l'état déclaré dans le code | `docs/scenarios-demo.md` (scénario 6) | Aucune correction dans le code. Le détecter avec l'export `scripts/exporter-acces.sh` pendant la revue |
| OpenTofu se connecte avec le compte d'administration d'amorçage du royaume `master`. Ce compte est non nominatif, et le dépôt ne nomme aucune personne qui le détient | `keycloak/tofu/providers.tf`, `docs/adr/0002-configuration-en-code-opentofu.md` | Au jalon 2, créer le compte de service `opentofu`, puis supprimer le compte d'amorçage |
| Les rôles « Responsable technique » et « Direction générale » sont propriétaires de plusieurs identités, mais aucune personne n'est nommée pour les occuper | Ce document | Nommer un titulaire pour chaque rôle, ou rattacher les identités concernées à des personnes |
| Le script de renouvellement n'est pas encore écrit et ne précise pas quel compte Keycloak il utilise | `scripts/renouveler-secret-oidc.sh` | Préciser ce compte au jalon 3, avec le moindre privilège |

## Mise à jour

À refaire à chaque arrivée, départ ou changement de poste, à chaque nouveau système, et à chaque revue des accès.

Ce document décrit l'état déclaré dans le code. Pour trouver les dérives, le comparer à l'export réel des comptes (`scripts/exporter-acces.sh`).
 