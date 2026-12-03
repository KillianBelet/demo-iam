# Grille d'audit des accès

Grille de contrôle utilisée pour la revue trimestrielle de la démo. Elle est écrite pour être réutilisable telle quelle dans une autre organisation.

**Utilisation** : pour chaque point, noter le constat (Conforme, Partiel, Non conforme, Sans objet), la preuve consultée et, si besoin, l'action corrective. La sévérité indique l'ordre de traitement.

Sévérité : **Critique** (exploitable tout de suite, à traiter sous 7 jours), **Élevée** (sous 30 jours), **Moyenne** (sous 90 jours), **Faible** (amélioration).

## A. Inventaire

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| A1 | Les applications qui contiennent des données sensibles sont listées | Entretien, liste des outils, factures SaaS | Liste à jour avec propriétaire | Élevée | 5.9 |
| A2 | Chaque application a un responsable des accès | Liste des applications | Nom par application | Moyenne | 5.15 |
| A3 | La liste du personnel et des prestataires est disponible et à jour | Export RH | Export daté | Élevée | 5.16 |

## B. Comptes

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| B1 | Chaque compte actif correspond à une personne présente ou à un service identifié | Croiser l'export des comptes avec la liste RH | Aucun compte orphelin | Critique | 5.16 |
| B2 | Aucun compte partagé entre plusieurs personnes | Noms génériques (`compta@`, `admin`), entretien | Comptes nominatifs | Élevée | 5.16 |
| B3 | Les comptes inactifs depuis plus de 90 jours sont désactivés | Date de dernière connexion | Liste vide ou justifiée | Moyenne | 5.18 |
| B4 | Les prestataires ont une date de fin d'accès | Attribut ou registre | Date renseignée, non dépassée | Élevée | 5.18 |
| B5 | Les comptes invités ou externes sont connus et limités | Liste des invités (Microsoft 365, Google, outils SaaS) | Liste justifiée | Moyenne | 5.18 |

## C. Authentification

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| C1 | Tous les administrateurs utilisent un second facteur | Rapport d'inscription MFA | 100 % des administrateurs | Critique | 8.5 |
| C2 | Tous les utilisateurs utilisent un second facteur sur la messagerie et les accès distants | Rapport d'inscription MFA | Taux et exceptions justifiées | Élevée | 8.5 |
| C3 | Les administrateurs ont un facteur résistant à l'hameçonnage (clé, clé d'accès) | Méthodes enregistrées | Méthode WebAuthn ou FIDO2 | Moyenne | 8.5 |
| C4 | La politique de mots de passe est raisonnable (longueur ≥ 12, pas de rotation forcée sans raison) | Configuration | Capture de la politique | Moyenne | 5.17 |
| C5 | Les tentatives répétées sont bloquées | Configuration du verrouillage | Seuil et durée | Élevée | 8.5 |
| C6 | Les anciens protocoles sans second facteur sont désactivés (IMAP, POP, SMTP authentifié, authentification de base) | Configuration du fournisseur | Protocoles désactivés | Élevée | 8.5 |
| C7 | La réinitialisation d'un second facteur passe par une vérification d'identité | Procédure, entretien avec le support | Procédure écrite | Élevée | 5.17 |

## D. Privilèges

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| D1 | Le nombre d'administrateurs globaux est limité (2 à 4) | Liste des rôles d'administration | Liste nominative | Élevée | 8.2 |
| D2 | Les administrateurs utilisent un compte dédié, distinct de leur compte quotidien | Liste des comptes à privilèges | Comptes séparés | Moyenne | 8.2 |
| D3 | Les droits sont attribués par groupe ou par rôle, pas en direct | Export des attributions | Pas d'attribution directe | Moyenne | 5.15 |
| D4 | Les incompatibilités de fonctions sont respectées (ex. : créer et valider un paiement) | Matrice des rôles | Aucun cumul interdit | Élevée | 5.3 |
| D5 | Un compte de secours (« bris de glace ») existe, protégé et surveillé | Configuration, alertes | Compte exclu des règles risquées mais alerté | Moyenne | 8.2 |

## E. Cycle de vie

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| E1 | Une procédure d'arrivée attribue les accès selon la fonction | Procédure, dernier arrivant | Procédure suivie | Moyenne | 5.16 |
| E2 | Les accès sont retirés le jour du départ | Trois derniers départs : date de départ et date de désactivation | Écart ≤ 1 jour | Critique | 5.18 |
| E3 | Les changements de poste retirent les anciens droits | Deux derniers changements de poste | Anciens droits retirés | Élevée | 5.18 |
| E4 | Les accès sont revus régulièrement par les responsables | Comptes rendus de revue | Revue datée et signée, au moins annuelle | Élevée | 5.18 |

## F. Comptes de service et secrets

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| F1 | Chaque compte de service a un propriétaire et un usage documenté | Liste des comptes techniques et clés d'API | Registre | Élevée | 5.16 |
| F2 | Les comptes de service ont le minimum de droits | Rôles attribués | Pas de rôle d'administration sans justification | Élevée | 8.2 |
| F3 | Aucun secret dans le code ou les dépôts | Analyse gitleaks des dépôts | Rapport sans fuite active | Critique | 5.17 |
| F4 | Les secrets sont stockés dans un coffre et renouvelés | Configuration du coffre, dates de création | Âge < 1 an, renouvellement documenté | Moyenne | 5.17 |
| F5 | Les jetons d'accès personnels et clés d'API ont une date d'expiration | Paramètres des outils (GitHub, cloud) | Expiration obligatoire | Moyenne | 5.17 |

## G. Journalisation et détection

| N° | Point de contrôle | Comment vérifier | Preuve attendue | Sévérité si absent | ISO 27001 |
| --- | --- | --- | --- | --- | --- |
| G1 | Les connexions réussies et échouées sont journalisées | Configuration, exemple d'événement | Événements présents | Élevée | 8.15 |
| G2 | Les actions d'administration sont journalisées | Exemple d'événement | Événements présents | Élevée | 8.15 |
| G3 | Les journaux sont conservés hors du système source, sur une durée définie | Configuration de la collecte | Durée ≥ 6 mois, ou celle de la politique | Moyenne | 8.15 |
| G4 | Des alertes existent pour les événements critiques (force brute, ajout d'administrateur, suppression d'un second facteur) | Règles, alerte de test | Alerte reçue par une personne | Élevée | 8.16 |
| G5 | Quelqu'un lit les alertes et sait quoi faire | Entretien, procédure | Procédure de traitement | Moyenne | 5.26 |

## Synthèse à remettre

1. Tableau des constats par sévérité (nombre de points Critique, Élevée, Moyenne, Faible).
2. Les 5 actions prioritaires, avec responsable et échéance.
3. Plan d'action à 90 jours.
4. Annexe : matrice des accès (comptes × applications × droits) et liste des preuves consultées.
