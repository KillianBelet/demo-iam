# Correspondance avec ISO 27001 et NIS2

Ce tableau relie chaque mesure de la démo aux exigences qu'elle aide à couvrir, avec la preuve que l'on montrerait à un auditeur.

La démo ne rend pas une organisation conforme : elle montre comment des mesures techniques soutiennent des exigences qui demandent aussi des politiques, des responsabilités et des revues.

## ISO/IEC 27001:2022, annexe A

Référence : ISO/IEC 27001:2022 et son amendement 1 de 2024 (prise en compte du changement climatique dans le contexte, clauses 4.1 et 4.2), sans effet sur les mesures ci-dessous.

| Mesure de l'annexe A | Ce que fait la démo | Preuve | Couverture |
| --- | --- | --- | --- |
| 5.15 Contrôle d'accès | Règles d'accès écrites, rôles par page, refus par défaut | [modele-acces.md](modele-acces.md), contrôles du portail | Bonne |
| 5.16 Gestion des identités | Comptes nominatifs, cycle de vie arrivée, changement, départ ; comptes de service identifiés | `utilisateurs-demo.tf`, historique Git | Bonne |
| 5.17 Informations d'authentification | Politique de mots de passe, OTP, WebAuthn, secret client dans Vault, réinitialisation tracée | `realm.tf`, `vault/policies/` | Bonne |
| 5.18 Droits d'accès | Attribution par groupe, revue trimestrielle, retrait au départ | Comptes rendus dans `audit/` | Bonne |
| 8.2 Droits d'accès privilégiés | Groupe `administrateurs` limité, WebAuthn, administration Keycloak séparée, journalisée | `authentification.tf`, événements d'administration | Bonne |
| 8.3 Restriction d'accès à l'information | Pages et API protégées par rôle | Tests du portail | Bonne |
| 8.5 Authentification sécurisée | Double authentification, verrouillage, durées de session, PKCE | `realm.tf`, scénarios 1, 2, 4 | Bonne |
| 8.9 Gestion de la configuration | Configuration Keycloak et Vault en code, versionnée | Dépôt Git | Bonne |
| 8.15 Journalisation | Événements Keycloak et audit Vault collectés hors de la source | Wazuh, volumes de journaux | Partielle : durée de conservation à définir |
| 8.16 Activités de surveillance | Règles de détection et alertes testées | `wazuh/rules/`, scénarios 3, 4, 6 | Partielle : pas de surveillance continue |
| 8.24 Utilisation de la cryptographie | Secrets chiffrés au repos dans Vault | Configuration Vault | Partielle : pas de TLS dans la démo locale |
| 8.32 Gestion des changements | Demandes de fusion, CI, relecture du plan | Historique des demandes de fusion | Bonne |

## NIS2

La directive (UE) 2022/2555 est en cours de transposition en France : la loi « Résilience » a été votée en seconde lecture par l'Assemblée nationale le 17 novembre 2026 ; restent la commission mixte paritaire, la promulgation, puis les décrets et le référentiel de l'ANSSI (ReCyF) qui détailleront les mesures. État au 1er décembre 2026. Son article 21 liste les mesures de gestion des risques attendues des entités concernées. La démo illustre directement deux d'entre elles :

| Article 21, paragraphe 2 | Ce que fait la démo |
| --- | --- |
| i) Sécurité des ressources humaines, politiques de contrôle d'accès et gestion des actifs | Modèle d'accès, cycle de vie des comptes, revue trimestrielle |
| j) Authentification multifacteur ou continue, communications sécurisées | OTP pour tous, WebAuthn pour les administrateurs |

Elle contribue aussi, plus indirectement, à la gestion des incidents (point b, par la détection) et à l'hygiène informatique (point g, par la gestion des secrets et des versions).

## Ce qu'une organisation réelle devrait ajouter

- Une politique de contrôle d'accès validée par la direction, avec un responsable nommé.
- Une durée de conservation des journaux et une procédure de traitement des alertes.
- Des revues d'accès signées par les responsables métier, pas seulement par l'équipe technique.
- L'intégration au registre des risques et à la déclaration d'applicabilité (SoA).
