"""Portail interne de la démo IAM : client OIDC de Keycloak.

Squelette du jalon 1 : l'application démarre, répond et expose une route de santé.
La connexion OIDC (auth.py) et le contrôle des rôles arrivent avec les tickets suivants.
"""
import logging
import os
import secrets
from pathlib import Path

from flask import Flask

# Fichier monté par Docker (voir compose.yaml) ; jamais de clé écrite dans le code.
CLE_SECRETE_FICHIER = "/run/secrets/flask-secret-key"


def _lire_cle_secrete() -> str:
    """Lit la clé de signature des sessions dans un fichier ; à défaut, en tire une au hasard."""
    chemin = Path(os.environ.get("SECRET_KEY_FILE", CLE_SECRETE_FICHIER))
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


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=_lire_cle_secrete(),
        # Configuration OIDC : lue ici, utilisée par auth.py (ticket suivant).
        OIDC_ISSUER=os.environ.get("OIDC_ISSUER", ""),
        OIDC_CLIENT_ID=os.environ.get("OIDC_CLIENT_ID", ""),
        # Exigence P8 : cookie de session HttpOnly, SameSite=Lax.
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    from . import pages

    app.register_blueprint(pages.bp)
    return app
