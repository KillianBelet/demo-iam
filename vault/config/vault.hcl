# Serveur Vault de la démo : un seul nœud, stockage intégré (Raft).
# Démo locale uniquement : pas de TLS (voir docs/menaces.md).

ui            = true
disable_mlock = true # recommandé avec le stockage intégré

storage "raft" {
  path    = "/vault/file"
  node_id = "vault-1"
}

listener "tcp" {
  address     = "0.0.0.0:8200"
  tls_disable = true # jalon 6 : certificat local
}

api_addr     = "http://127.0.0.1:8200"
cluster_addr = "http://127.0.0.1:8201"
