"""Portail interne de la démo IAM : client OIDC de Keycloak.

Jalon 1 : squelette, route de santé, puis connexion OIDC (auth.py, exigences P1 à P3).
Le contrôle des rôles arrive avec les tickets suivants.
"""
import logging
import os
import secrets
from pathlib import Path

from flask import Flask

# Fichiers montés par Docker (voir compose.yaml) ; jamais de secret écrit dans le code.
CLE_SECRETE_FICHIER = "/run/secrets/flask-secret-key"
SECRET_CLIENT_FICHIER = "/run/secrets/oidc-client-secret"


def _lire_cle_secrete(chemin: Path) -> str:
    """Lit la clé de signature des sessions dans un fichier ; à défaut, en tire une au hasard."""
    try:
        cle = chemin.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        cle = ""
    if cle:
        return cle
    logging.getLogger(__name__).warning(
        "Clé secrète absente (%s) : clé aléatoire propre à ce processus, sessions perdues au redémarrage.",
        chemin,
    )
    return secrets.token_hex(32)


def create_app(config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.update(
        OIDC_ISSUER=os.environ.get("OIDC_ISSUER", ""),
        OIDC_CLIENT_ID=os.environ.get("OIDC_CLIENT_ID", ""),
        OIDC_CLIENT_SECRET_FILE=os.environ.get("OIDC_CLIENT_SECRET_FILE", SECRET_CLIENT_FICHIER),
        SECRET_KEY_FILE=os.environ.get("SECRET_KEY_FILE", CLE_SECRETE_FICHIER),
        # Exigence P8 : cookie de session HttpOnly, SameSite=Lax.
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if config:  # utilisé par les tests
        app.config.update(config)
    app.config["SECRET_KEY"] = _lire_cle_secrete(Path(app.config["SECRET_KEY_FILE"]))

    from . import auth, pages

    auth.init_oidc(app)
    app.register_blueprint(pages.bp)
    app.register_blueprint(auth.bp)
    return app
