# Scénarios de démonstration

Chaque scénario montre une mesure en action, avec un résultat attendu vérifiable et une preuve à capturer (capture d'écran, GIF ou extrait de journal).

Durée totale de la démonstration en direct : environ 15 minutes (scénarios 1, 3, 4 et 6).

## Scénario 1 : connexion avec double authentification

**Montre** : OIDC, OTP, contrôle d'accès par rôle.

1. Ouvrir le portail en navigation privée, cliquer sur « Se connecter ».
2. Se connecter avec `claire.compta` ; à la première connexion, changer le mot de passe et enregistrer l'OTP dans une application d'authentification.
3. Ouvrir « Factures », puis « Déploiements ».

**Résultat attendu** : accès aux factures ; erreur 403 sur les déploiements ; la page d'accueil affiche les rôles `factures-lecture` et `factures-validation`.

**Preuve** : GIF du parcours ; événements `LOGIN` puis `CODE_TO_TOKEN` dans les journaux.

## Scénario 2 : administrateur avec clé de sécurité

**Montre** : authentification renforcée pour les comptes à privilèges.

1. Se connecter avec `admin.portail`.
2. Keycloak exige l'enregistrement puis l'usage d'une clé WebAuthn (clé physique ou clé d'accès du navigateur).
3. Ouvrir « Administration ».

**Résultat attendu** : sans clé, la connexion n'aboutit pas ; avec la clé, la page s'affiche.

**Preuve** : capture de l'étape WebAuthn ; flux d'authentification dans le code (`authentification.tf`).

## Scénario 3 : départ d'un salarié

**Montre** : cycle de vie, révocation, traçabilité.

1. Montrer que `hugo.stagiaire` est actif et connecté dans un second navigateur.
2. Ouvrir une demande de fusion qui passe `enabled = false` ; montrer le `tofu plan` (une seule modification).
3. Appliquer, puis révoquer ses sessions (`make revoquer-sessions UTILISATEUR=hugo.stagiaire`).
4. Dans le second navigateur, rafraîchir le portail puis tenter de se reconnecter.

**Résultat attendu** : session terminée au plus tard à l'expiration du jeton (5 minutes), reconnexion refusée ; alerte Wazuh 100203 « tentative de connexion sur un compte désactivé ».

**Preuve** : diff de la demande de fusion, événement d'administration, alerte Wazuh.

## Scénario 4 : attaque par force brute

**Montre** : verrouillage et détection.

1. Lancer `scripts/simuler-force-brute.sh ines.dev` (six mots de passe faux en une minute, depuis le poste local uniquement).
2. Tenter ensuite le bon mot de passe.

**Résultat attendu** : compte verrouillé temporairement ; alerte Wazuh 100202 de niveau 10 « échecs de connexion répétés ».

**Preuve** : capture de l'alerte dans le tableau de bord Wazuh.

## Scénario 5 : renouvellement du secret client

**Montre** : gestion des secrets sans interruption.

1. Montrer que le secret n'apparaît ni dans le code ni dans `compose.yaml` (`git grep`, gitleaks).
2. Lancer `scripts/renouveler-secret-oidc.sh` : nouveau secret dans Keycloak, écrit dans Vault, portail rechargé.
3. Se reconnecter au portail.

**Résultat attendu** : la connexion fonctionne avec le nouveau secret ; l'ancien est refusé par Keycloak ; la lecture du secret apparaît dans le journal d'audit Vault.

**Preuve** : sortie du script, versions du secret dans Vault (`vault kv metadata get`).

## Scénario 6 : revue trimestrielle des accès

**Montre** : gouvernance, preuve pour ISO 27001.

1. Lancer `scripts/exporter-acces.sh` : export CSV des comptes, groupes, rôles, dernière connexion et état de l'OTP.
2. Comparer au [modèle d'accès](modele-acces.md) avec la [grille d'audit](grille-audit-acces.md).
3. Constater deux anomalies préparées : `sam.presta` a dépassé sa date de fin (prévu dans le code) ; `ines.dev` a reçu `factures-validation` en direct (ajouté à la main dans la console avant la démonstration, pour simuler une dérive hors du code).
4. Corriger par une demande de fusion et ranger le compte rendu daté dans `audit/`.

**Résultat attendu** : deux écarts trouvés, corrigés et tracés ; alerte Wazuh 100212 sur le changement de rôles.

**Preuve** : compte rendu de revue daté dans `audit/`.

## Scénario 7 : compte de service limité

**Montre** : identités non humaines, moindre privilège.

1. Obtenir un jeton pour `ci-deploiement` avec le flux « identifiants client ».
2. Appeler l'API de lancement de déploiement, puis l'API des factures.

**Résultat attendu** : déploiement autorisé ; factures refusées (403) ; le jeton ne contient que `deploiements-lancement`.

**Preuve** : jeton décodé, réponses de l'API.

## Préparation avant une démonstration

- [ ] `make up` et Wazuh démarrés depuis au moins 5 minutes
- [ ] Vault déverrouillé
- [ ] Comptes de démonstration remis à zéro (`make tofu-apply` sur la branche principale)
- [ ] Application d'authentification et clé WebAuthn sous la main
- [ ] Navigation privée, notifications coupées
