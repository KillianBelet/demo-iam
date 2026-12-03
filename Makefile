.DEFAULT_GOAL := help
SHELL := /bin/bash
TOFU := tofu -chdir=keycloak/tofu
HORODATAGE := $(shell date +%Y%m%d-%H%M%S)

.PHONY: help up down ps logs pull clean vault-init tofu-init tofu-plan tofu-apply \
        revoquer-sessions rotation-secret force-brute export-acces sauvegarde fmt test

help: ## Affiche cette aide
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "} {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

up: ## Démarre PostgreSQL, Keycloak et Vault, attend que Keycloak soit prêt
	docker compose up -d
	@echo "Attente de Keycloak (environ une minute au premier démarrage)..."
	@for i in $$(seq 1 60); do \
	  [ "$$(docker inspect -f '{{.State.Health.Status}}' $$(docker compose ps -q keycloak) 2>/dev/null)" = "healthy" ] && echo "Keycloak est prêt : http://keycloak.localhost:8080" && exit 0; \
	  sleep 5; \
	done; echo "Keycloak n'est pas prêt après 5 minutes : make logs" && exit 1

down: ## Arrête la pile (données conservées)
	docker compose down

ps: ## État des conteneurs
	docker compose ps

logs: ## Journaux en continu
	docker compose logs -f --tail=100

pull: ## Télécharge les nouvelles versions des images
	docker compose pull

clean: ## Arrête la pile et SUPPRIME toutes les données
	@read -p "Supprimer toutes les données de la démo ? [o/N] " r && [ "$$r" = "o" ]
	docker compose down -v

vault-init: ## Affiche la procédure d'initialisation de Vault
	@echo "Voir docs/exploitation.md, section « Initialiser Vault »."
	@docker compose exec vault vault status || true

tofu-init: ## Initialise OpenTofu
	$(TOFU) init

tofu-plan: ## Calcule les changements à appliquer à Keycloak
	$(TOFU) plan -out=plan.tfplan

tofu-apply: ## Applique le dernier plan calculé
	$(TOFU) apply plan.tfplan

revoquer-sessions: ## Révoque les sessions d'un utilisateur (UTILISATEUR=identifiant)
	@test -n "$(UTILISATEUR)" || (echo "Usage : make revoquer-sessions UTILISATEUR=identifiant" && exit 1)
	./scripts/revoquer-sessions.sh "$(UTILISATEUR)"

rotation-secret: ## Renouvelle le secret client du portail (jalon 3)
	./scripts/renouveler-secret-oidc.sh

force-brute: ## Simule une attaque par force brute (UTILISATEUR=identifiant)
	./scripts/simuler-force-brute.sh "$(or $(UTILISATEUR),ines.dev)"

export-acces: ## Exporte les comptes et leurs droits pour la revue (jalon 5)
	./scripts/exporter-acces.sh

sauvegarde: ## Sauvegarde PostgreSQL (et Vault si VAULT_TOKEN est défini)
	mkdir -p sauvegardes
	docker compose exec -T postgres pg_dump -U keycloak keycloak > sauvegardes/keycloak-$(HORODATAGE).sql
	@if [ -n "$$VAULT_TOKEN" ]; then \
	  docker compose exec -e VAULT_TOKEN="$$VAULT_TOKEN" vault vault operator raft snapshot save /tmp/vault.snap && \
	  docker compose cp vault:/tmp/vault.snap sauvegardes/vault-$(HORODATAGE).snap; \
	else echo "VAULT_TOKEN non défini : instantané Vault ignoré."; fi

fmt: ## Met en forme le code OpenTofu
	$(TOFU) fmt -recursive

test: ## Lance les tests automatiques de tests/*.sh
	@if ! ls tests/*.sh >/dev/null 2>&1; then echo "Aucun test automatique pour l'instant (voir tests/README.md)."; \
	else for t in tests/*.sh; do echo "== $$t"; bash "$$t" || exit 1; done; fi
