# 0004. Wazuh pour la journalisation et les alertes

- **Statut** : Accepté
- **Date** : 2026-11-30

## Contexte

Des contrôles d'accès sans détection ne permettent ni de réagir ni de prouver. La démo doit montrer des alertes sur les événements d'identité qui comptent : force brute, connexion sur un compte désactivé, changement de rôles, suppression d'un second facteur.

## Décision

Utiliser Wazuh 4.14 (4.14.11 au 1er décembre 2026), déployé avec la pile officielle `wazuh-docker` en nœud unique. Le gestionnaire lit directement les fichiers JSON de Keycloak et de Vault via des volumes partagés ; les règles de la démo sont dans `wazuh/rules/` (numéros 100200 à 100299).

## Options écartées

| Option | Raison |
| --- | --- |
| Loki et Grafana | Très bons pour consulter les journaux, mais sans moteur de règles de sécurité ni correspondances de conformité |
| OpenSearch ou ELK seul | Règles de détection à construire entièrement |
| Splunk, Sentinel | Payants, non reproductibles en local |

## Conséquences

- Wazuh a déjà été éprouvé en laboratoire : règles et décodeurs connus.
- L'indexeur demande de la mémoire (prévoir 8 Go libres pour l'ensemble) et le réglage `vm.max_map_count=262144`.
- Les événements Keycloak arrivent sous forme de texte dans le champ `message` du JSON : les règles s'appuient sur ce texte. Un décodeur dédié permettra plus tard d'extraire l'adresse IP et l'utilisateur pour corréler par source.
- Wazuh 5.0, en version candidate fin 2026, refond le modèle de données et le moteur de détection : les règles de ce dépôt seront à réécrire si la démo passe en 5.x. Décision à reprendre après la sortie stable.
- Wazuh ne remplace pas une surveillance continue par un SOC ; la démo le dit clairement.
