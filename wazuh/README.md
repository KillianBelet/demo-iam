# Wazuh

La détection s'appuie sur la pile officielle `wazuh-docker` en nœud unique, lancée à côté de la pile identités. Ce dossier contient seulement ce qui est propre à la démo : les règles et le branchement des journaux.

| Fichier | Contenu |
| --- | --- |
| `rules/keycloak_rules.xml` | Règles 100200 à 100213 sur les événements Keycloak |
| `ossec-localfile.xml` | Fichiers de journaux à lire (Keycloak, Vault) |

## Règles

| N° | Niveau | Déclencheur | Scénario |
| --- | --- | --- | --- |
| 100200 | 0 | Tout événement Keycloak (base des autres règles) | |
| 100201 | 5 | Échec de connexion | 4 |
| 100202 | 10 | 5 échecs en 2 minutes | 4 |
| 100203 | 8 | Tentative sur un compte désactivé | 3 |
| 100204 | 3 | Connexion réussie | 1 |
| 100210 | 3 | Action d'administration | |
| 100212 | 8 | Modification des rôles attribués | 6 |
| 100213 | 8 | Suppression d'un facteur d'authentification | |

À venir : règles 100220 et suivantes sur le journal d'audit Vault (lecture du secret par un autre client que le portail, échec d'authentification AppRole).

## Mise en route (jalon 4)

Prérequis : 8 Go de RAM libres, et `vm.max_map_count=262144` : `sudo sysctl -w vm.max_map_count=262144` sur Linux, ou la commande de [docs/poste-windows.md](../docs/poste-windows.md#6-réglage-pour-wazuh-jalon-4) avec Docker Desktop.

Version retenue : **4.14.11**, dernière version stable au 1er décembre 2026. Wazuh 5.0 est en version candidate : son nouveau moteur de détection change le format des données et des règles. Rester sur 4.14 pour la démo, et réévaluer seulement une fois la 5.0 sortie en version stable.

1. Cloner la pile officielle à la version correspondant aux images (4.14.x), dans un dossier à côté de ce dépôt :

   ```bash
   git clone https://github.com/wazuh/wazuh-docker.git -b v4.14.11 --depth 1
   cd wazuh-docker/single-node
   docker compose -f generate-indexer-certs.yml run --rm generator
   ```

2. **Ne publier les ports que sur votre poste** : dans `single-node/docker-compose.yml`, préfixer chaque port par `127.0.0.1:` (par exemple `"127.0.0.1:9200:9200"`). Par défaut, la pile écoute sur toutes les interfaces avec des mots de passe connus de tous (`SecretPassword`, `kibanaserver`…). Si le port 443 est déjà pris (WAMP), publier le tableau de bord sur `"127.0.0.1:8443:5601"`.

3. Changer les mots de passe par défaut en suivant la procédure Docker de la documentation Wazuh (« Changing the default password of Wazuh users ») : elle demande de modifier les fichiers `internal_users.yml` et les variables d'environnement, puis de redémarrer la pile.

4. Créer `docker-compose.override.yml` dans `single-node/` pour monter les journaux de la démo et les règles :

   ```yaml
   services:
     wazuh.manager:
       volumes:
         - demo-iam-keycloak-logs:/var/log/demo-iam/keycloak:ro
         - demo-iam-vault-logs:/var/log/demo-iam/vault:ro
         - ../../demo-iam/wazuh/rules/keycloak_rules.xml:/var/ossec/etc/rules/keycloak_rules.xml:ro

   volumes:
     demo-iam-keycloak-logs:
       external: true
     demo-iam-vault-logs:
       external: true
   ```

5. Ajouter le contenu de `ossec-localfile.xml` dans `config/wazuh_cluster/wazuh_manager.conf`.

6. Démarrer la pile identités d'abord (elle crée les volumes), puis Wazuh : `docker compose up -d`.

7. Vérifier une règle avec une ligne de journal réelle :

   ```bash
   docker compose exec wazuh.manager /var/ossec/bin/wazuh-logtest
   ```

8. Tableau de bord : https://localhost (ou https://localhost:8443), certificat auto-signé, menu Threat Hunting, filtre `rule.groups: keycloak`.

## Si aucune alerte n'apparaît

- Le fichier est-il visible dans le conteneur ? `docker compose exec wazuh.manager ls -l /var/log/demo-iam/keycloak/`
- Keycloak écrit-il les événements réussis ? Ils sont en DEBUG par défaut : vérifier `KC_SPI_EVENTS_LISTENER_JBOSS_LOGGING_SUCCESS_LEVEL` dans `compose.yaml`.
- Le champ `loggerName` vaut-il bien `org.keycloak.events` ? Comparer avec une ligne de `keycloak.log`.
- La règle est-elle chargée ? `wazuh-logtest` affiche la règle déclenchée.
