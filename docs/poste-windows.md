# Préparer un poste Windows

La démo est faite pour Linux : `make`, les scripts shell et Docker. Sous Windows, tout se fait dans **WSL2** (une distribution Ubuntu intégrée à Windows), avec **Docker Desktop** branché dessus. Compter environ 45 minutes la première fois.

## 1. Installer WSL2 et Ubuntu

Dans PowerShell **en administrateur** :

```powershell
wsl --install -d Ubuntu-24.04
```

Redémarrer, ouvrir « Ubuntu » depuis le menu Démarrer et créer l'utilisateur Linux demandé.

## 2. Donner assez de mémoire à WSL2

Wazuh a besoin de mémoire. Créer le fichier `%UserProfile%\.wslconfig` (par exemple `C:\Users\killian\.wslconfig`) :

```ini
[wsl2]
memory=10GB
processors=4
```

Puis, dans PowerShell : `wsl --shutdown`, et rouvrir Ubuntu. Adapter `memory` à la machine : 8 Go minimum pour la pile complète avec Wazuh, 4 Go suffisent sans Wazuh.

## 3. Installer Docker Desktop

1. Installer Docker Desktop pour Windows.
2. Réglages > General : cocher « Use the WSL 2 based engine ».
3. Réglages > Resources > WSL integration : activer l'intégration pour Ubuntu-24.04.
4. Dans Ubuntu : `docker version` et `docker compose version` doivent répondre.

## 4. Installer les outils dans Ubuntu

```bash
sudo apt update && sudo apt install -y make jq git unzip curl
# OpenTofu (méthode officielle, paquet .deb)
curl -fsSL https://get.opentofu.org/install-opentofu.sh -o install-opentofu.sh
chmod +x install-opentofu.sh && ./install-opentofu.sh --install-method deb && rm install-opentofu.sh
tofu version
```

Lire le script d'installation avant de le lancer, comme tout script téléchargé.

## 5. Travailler dans le système de fichiers Linux

Cloner le dépôt **dans Ubuntu** (`~/projets/demo-iam`), pas dans `C:\` ni dans `C:\wamp64\www` : les fichiers Windows vus depuis WSL sont lents et posent des problèmes de droits et de fins de ligne.

```bash
mkdir -p ~/projets && cd ~/projets
git clone git@github.com:KillianBelet/demo-iam.git
cd demo-iam
code .   # ouvre VS Code connecté à WSL, si VS Code est installé
```

Le fichier `.gitattributes` du dépôt force les fins de ligne Unix : les scripts fonctionnent même s'ils ont été modifiés sous Windows.

## 6. Réglage pour Wazuh (jalon 4)

L'indexeur Wazuh exige `vm.max_map_count=262144`. Avec Docker Desktop, le réglage se fait dans la machine virtuelle de Docker, et il est perdu à chaque redémarrage :

```powershell
wsl -d docker-desktop sh -c "sysctl -w vm.max_map_count=262144"
```

À relancer après chaque redémarrage de Windows ou de Docker Desktop, avant `docker compose up` sur la pile Wazuh.

## 7. Conflits de ports avec WAMP

WAMP (Apache) occupe en général les ports 80 et parfois 443. La démo utilise 8080 (Keycloak), 9000 (santé de Keycloak), 8200 (Vault), 5000 (portail) et 443 (tableau de bord Wazuh).

- Arrêter WAMP pendant les démonstrations, ou
- dans la pile Wazuh, publier le tableau de bord sur un autre port : `"8443:5601"` au lieu de `"443:5601"`, puis ouvrir https://localhost:8443.

Vérifier les ports occupés : `netstat -ano | findstr ":443 :8080 :8200 :5000 :9000"` dans PowerShell.

## 8. Les adresses en `.localhost`

Keycloak est publié sur http://keycloak.localhost:8080. Chrome, Edge et Firefox envoient automatiquement tout nom en `.localhost` vers votre poste : rien à configurer. Si un autre outil ne le résout pas, ajouter cette ligne dans `C:\Windows\System32\drivers\etc\hosts` (éditeur lancé en administrateur) :

```
127.0.0.1 keycloak.localhost
```
