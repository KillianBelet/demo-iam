# Modèle de menaces

Ce document liste ce qui peut mal tourner autour des identités et des accès, les mesures prévues dans la démo et la façon de vérifier qu'elles fonctionnent.

## Ce qu'on protège

| Bien | Pourquoi il compte |
| --- | --- |
| Comptes utilisateurs et leurs facteurs | Un compte volé donne accès aux factures ou aux déploiements |
| Comptes d'administration (Keycloak, portail, Vault) | Ils permettent de tout modifier, y compris les traces |
| Secret client du portail | Il permet de se faire passer pour l'application |
| Compte de service `ci-deploiement` | Il peut lancer des déploiements sans humain |
| Configuration en code et état OpenTofu | L'état contient des valeurs sensibles |
| Journaux | Sans eux, ni détection ni preuve |

## Menaces, mesures et vérifications

| N° | Menace | Scénario | Mesures dans la démo | Vérification |
| --- | --- | --- | --- | --- |
| M1 | Devinette de mots de passe ou de codes OTP | Essais en série sur un compte (force brute), un mot de passe courant sur tous les comptes, ou des codes OTP au hasard | Politique de mot de passe, verrouillage progressif, 3 échecs d'OTP au plus, OTP obligatoire, règle Wazuh sur les échecs répétés | Scénario 4 |
| M2 | Réutilisation d'identifiants volés | Mot de passe fuité ailleurs | OTP obligatoire, historique des mots de passe | Scénario 1 : sans OTP, pas de session |
| M3 | Hameçonnage de l'OTP | Faux portail qui relaie le code | WebAuthn pour les administrateurs (lié au domaine) ; piste : WebAuthn pour tous | Scénario 2 |
| M4 | Compte orphelin | Un ancien stagiaire se connecte encore | Désactivation par demande de fusion, revue trimestrielle, alerte sur tentative | Scénarios 3 et 6 |
| M5 | Droits excessifs ou accumulés | Un salarié change de poste et garde ses anciens droits | Droits par groupe uniquement, revue trimestrielle, séparation des tâches | Scénario 6 |
| M6 | Élévation de privilèges | Un utilisateur s'ajoute un rôle | Administration Keycloak séparée (royaume `master`), événements d'administration journalisés, alerte Wazuh sur changement de rôles | Scénario 6, alerte 100212 |
| M7 | Fuite du secret client | Secret commité ou copié dans un fichier | Secret uniquement dans Vault, gitleaks en CI, rotation par script | Scénario 5 |
| M8 | Redirection détournée | Un attaquant récupère le code via une URL de retour permissive | URL de retour exactes, PKCE `S256`, flux implicite désactivé | Test : URL modifiée refusée |
| M9 | Vol de jeton ou de session | Jeton intercepté ou session laissée ouverte | Jeton d'accès de 5 minutes, sessions limitées, déconnexion côté fournisseur | Test : jeton expiré refusé |
| M10 | Abus du compte de service | Le secret de `ci-deploiement` fuite | Un seul rôle, pas de flux interactif, rotation, alerte sur usage inhabituel (piste) | Scénario 7 |
| M11 | Contournement du second facteur | Suppression du facteur par un tiers ou par le support | Réinitialisation tracée, alerte Wazuh sur `REMOVE_CREDENTIAL` | Alerte 100213 |
| M12 | Effacement des traces | Un administrateur désactive les événements | Journaux copiés hors de Keycloak (Wazuh), alerte sur modification de la configuration des événements (piste) | Revue |
| M13 | Faille dans Keycloak lui-même | Vulnérabilité publiée sur la version utilisée | Version épinglée, Dependabot, mise à jour des versions correctives sous 7 jours | Procédure de mise à jour |
| M14 | Fuite de l'état OpenTofu | `terraform.tfstate` commité | `.gitignore`, gitleaks ; piste : chiffrement de l'état | CI |

## Écarts volontaires avec une installation de production

Ces simplifications rendent la démo facile à lancer. Chacune est assumée et doit être corrigée avant tout usage réel.

| Écart | Risque | Correction en production |
| --- | --- | --- |
| HTTP sans TLS entre les composants | Interception sur le réseau | TLS partout (Traefik ou équivalent), HSTS |
| Keycloak en mode `start-dev` au jalon 1 | Réglages de sécurité relâchés, cache local | `start` avec nom d'hôte, TLS et réglages durcis (jalon 6) |
| Un seul nœud Vault, déverrouillage manuel | Indisponibilité, clés gérées à la main | Cluster, déverrouillage automatique par KMS ou HSM |
| Clés de déverrouillage Vault gardées localement | Perte ou vol des clés | Partage de Shamir entre plusieurs personnes, stockage séparé |
| Mot de passe d'administration Keycloak dans `.env` | Fuite locale | Compte d'amorçage supprimé après création du compte de service |
| État OpenTofu local et non chiffré | Fuite de valeurs sensibles | Stockage distant chiffré, accès restreint |
| Client `admin-cli` du royaume `demo` laissé avec l'authentification par mot de passe (utilisé par le scénario 4) | Essais de mots de passe hors du formulaire de connexion | Désactiver ce flux sur `admin-cli`, ou supprimer le client s'il n'est pas utilisé ; simuler la force brute via le formulaire |
| Pas de sauvegarde automatisée | Perte de configuration et de comptes | Sauvegardes chiffrées et testées |

## Hors périmètre

Les attaques sur le poste de l'utilisateur (logiciel malveillant, vol de session dans le navigateur), le déni de service et la sécurité physique ne sont pas traités.
