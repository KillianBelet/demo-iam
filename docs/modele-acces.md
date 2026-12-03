# Modèle d'accès

Ce document décrit qui a accès à quoi dans l'entreprise fictive de la démo, et pourquoi. C'est la référence que la configuration Keycloak (`keycloak/tofu/`) doit refléter et que la revue des accès vérifie.

Toutes les personnes sont fictives.

## Principes

1. **Moindre privilège** : un compte reçoit seulement les droits nécessaires à sa fonction.
2. **Droits par groupe, jamais en direct** : un rôle est attribué à un groupe ; un utilisateur reçoit des droits en rejoignant un groupe. Une attribution directe est une anomalie.
3. **Comptes nominatifs** : pas de compte partagé. Les traitements automatiques ont un compte de service dédié.
4. **Double authentification pour tous**, renforcée pour les administrateurs.
5. **Départ = désactivation le jour même**, par demande de fusion, avec révocation des sessions.
6. **Accès temporaires datés** : les prestataires ont une date de fin, vérifiée à chaque revue.

## L'application : le portail interne

| Page | Rôle requis | Contenu |
| --- | --- | --- |
| Accueil | aucun (connecté) | Nom, groupes et rôles de l'utilisateur, revendications du jeton |
| Factures | `factures-lecture` | Liste de factures fictives |
| Validation des factures | `factures-validation` | Bouton « Valider » |
| Déploiements | `deploiements-lecture` | Historique de déploiements fictifs |
| Lancer un déploiement | `deploiements-lancement` | Bouton « Déployer » |
| Administration | `administration` | Liste des sessions, journal des refus |

## Rôles (rôles du royaume `demo`)

| Rôle | Description |
| --- | --- |
| `factures-lecture` | Consulter les factures |
| `factures-validation` | Valider une facture pour paiement |
| `deploiements-lecture` | Consulter les déploiements |
| `deploiements-lancement` | Lancer un déploiement |
| `administration` | Administrer le portail (pas Keycloak) |

L'administration de Keycloak lui-même reste dans le royaume `master`, réservée au compte d'administration et au compte de service d'OpenTofu.

## Groupes et rôles attribués

| Groupe | Rôles | Second facteur exigé | Remarque |
| --- | --- | --- | --- |
| `comptabilite` | `factures-lecture`, `factures-validation` | OTP | |
| `direction` | `factures-lecture`, `deploiements-lecture` | OTP | Lecture seule |
| `developpement` | `deploiements-lecture`, `deploiements-lancement` | OTP | |
| `prestataires` | `deploiements-lecture` | OTP | Date de fin obligatoire (attribut `fin_acces`) |
| `administrateurs` | `administration` | Clé WebAuthn | Deux membres au plus |

Séparation des tâches : personne ne peut à la fois lancer un déploiement et valider une facture ; personne n'est à la fois dans `administrateurs` et dans un groupe métier avec le même compte.

## Personas

| Compte | Personne fictive | Groupe | État | Sert à montrer |
| --- | --- | --- | --- | --- |
| `claire.compta` | Claire, comptable | `comptabilite` | actif | Accès aux factures, refus sur les déploiements |
| `ines.dev` | Inès, développeuse | `developpement` | actif | Lancement d'un déploiement |
| `marc.direction` | Marc, directeur | `direction` | actif | Accès en lecture seule |
| `sam.presta` | Sam, prestataire | `prestataires` | actif, fin d'accès dépassée | Anomalie détectée par la revue |
| `hugo.stagiaire` | Hugo, stagiaire en fin de stage | `developpement`, retiré au départ | actif, désactivé pendant le scénario 3 | Départ d'un salarié |
| `admin.portail` | Nadia, administratrice | `administrateurs` | actif | WebAuthn obligatoire |

Comptes de service :

| Client | Type | Rôles | Sert à montrer |
| --- | --- | --- | --- |
| `portail-interne` | client confidentiel, flux standard | aucun | Connexion OIDC des utilisateurs |
| `ci-deploiement` | compte de service (identifiants client) | `deploiements-lancement` | Un robot avec un seul droit |
| `opentofu` (royaume `master`) | compte de service | administration du royaume `demo` | La configuration en code (jalon 2) |

## Authentification

| Règle | Valeur |
| --- | --- |
| Mot de passe | 12 caractères minimum, différent de l'identifiant et de l'e-mail, 5 derniers interdits |
| OTP | TOTP, 6 chiffres, 30 secondes ; configuration demandée à la première connexion une fois le flux navigateur-mfa activé (jalon 2) |
| WebAuthn | Exigé pour le groupe `administrateurs` (flux conditionnel sur le rôle `administration`), identifiant de partie de confiance `keycloak.localhost` |
| Verrouillage | 5 échecs de mot de passe ou 3 échecs d'OTP, attente croissante de 1 à 15 minutes, remise à zéro après 12 heures |
| Jeton d'accès | 5 minutes |
| Session | 30 minutes d'inactivité, 10 heures au maximum |
| Inscription libre | désactivée |

## Cycle de vie d'un compte

| Événement | Action | Délai | Trace |
| --- | --- | --- | --- |
| Arrivée | Demande de fusion : utilisateur + groupe ; mot de passe temporaire, OTP à configurer | Avant le premier jour | Historique Git, événement d'administration Keycloak |
| Changement de poste | Demande de fusion : changement de groupe (retrait de l'ancien) | Le jour du changement | Idem |
| Départ | Demande de fusion : `enabled = false` ; révocation des sessions | Le jour du départ | Idem, alerte Wazuh si connexion tentée ensuite |
| Fin de prestation | Retrait du groupe `prestataires` et désactivation | À la date `fin_acces` | Revue trimestrielle |
| Second facteur perdu | Réinitialisation après vérification d'identité | À la demande | Événement `REMOVE_CREDENTIAL`, alerte Wazuh |

## Revue des accès

Chaque trimestre, la liste des comptes et de leurs droits est exportée et comparée à ce document avec la [grille d'audit](grille-audit-acces.md) et le modèle `audit/revue-acces-modele.csv`. Les écarts sont corrigés par demande de fusion et le compte rendu est rangé dans `audit/`.
