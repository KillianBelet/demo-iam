"""Connexion OIDC : flux « code d'autorisation » avec PKCE (exigences P1 à P3).

Authlib fait le travail de protocole ; ce module le configure et décide quoi faire d'un refus.
Ne jamais décoder un jeton « à la main » : toutes les vérifications sont dans authorize_access_token().
"""
import logging
from pathlib import Path

from authlib.integrations.base_client.errors import OAuthError
from authlib.integrations.flask_client import OAuth
from flask import Blueprint, abort, current_app, redirect, session, url_for
from joserfc.errors import JoseError

bp = Blueprint("auth", __name__)
journal = logging.getLogger(__name__)


def _lire_secret_client(chemin: str) -> str:
    """Lit le secret du client dans un fichier (Vault le remplace au jalon 3)."""
    try:
        secret = Path(chemin).read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        secret = ""
    if not secret:
        raise RuntimeError(f"Secret client OIDC introuvable ou vide : {chemin}")
    return secret


def init_oidc(app) -> None:
    """Enregistre Keycloak comme fournisseur, par découverte (.well-known) ; échoue au démarrage si la configuration manque."""
    emetteur = app.config["OIDC_ISSUER"].rstrip("/")
    client_id = app.config["OIDC_CLIENT_ID"]
    if not emetteur or not client_id:
        raise RuntimeError("OIDC_ISSUER et OIDC_CLIENT_ID sont obligatoires.")

    oauth = OAuth(app)
    oauth.register(
        name="keycloak",
        client_id=client_id,
        client_secret=_lire_secret_client(app.config["OIDC_CLIENT_SECRET_FILE"]),
        # Lu à la première connexion, pas au démarrage : le portail démarre même si Keycloak est arrêté.
        server_metadata_url=f"{emetteur}/.well-known/openid-configuration",
        client_kwargs={
            "scope": "openid profile email",
            # P1 : PKCE avec SHA-256 ; la méthode « plain » n'est jamais utilisée.
            "code_challenge_method": "S256",
        },
    )
    app.extensions["oauth"] = oauth


def _keycloak():
    return current_app.extensions["oauth"].keycloak


def _exigences_du_jeton() -> dict:
    """Émetteur et audience exigés, écrits explicitement.

    Par défaut, Authlib ne vérifie que l'émetteur ; l'audience n'est contrôlée qu'à travers « azp ».
    La règle d'OpenID Connect est plus stricte : « aud » doit contenir l'identifiant de ce client.
    """
    return {
        "iss": {"essential": True, "values": [current_app.config["OIDC_ISSUER"].rstrip("/")]},
        "aud": {"essential": True, "values": [current_app.config["OIDC_CLIENT_ID"]]},
    }


@bp.get("/login")
def login():
    # Authlib tire au hasard state, nonce et code_verifier, les garde dans la session,
    # et envoie code_challenge, state et nonce à Keycloak.
    return _keycloak().authorize_redirect(url_for("auth.callback", _external=True))


@bp.get("/auth/callback")
def callback():
    try:
        # Vérifie le state (P3), échange le code avec le code_verifier (PKCE), puis valide
        # le jeton d'identité (P2) : signature (JWKS), iss, aud, exp, nonce.
        token = _keycloak().authorize_access_token(claims_options=_exigences_du_jeton())
    except (OAuthError, JoseError) as erreur:
        journal.warning("Connexion refusée : %s (%s)", type(erreur).__name__, getattr(erreur, "error", "-"))
        abort(400)
    if "userinfo" not in token:  # pas de jeton d'identité dans la réponse
        journal.warning("Connexion refusée : jeton d'identité absent")
        abort(400)

    # Session recréée après l'authentification : une session ouverte avant la connexion
    # ne devient pas celle de l'utilisateur (fixation de session).
    session.clear()
    session["user"] = dict(token["userinfo"])
    session["id_token"] = token["id_token"]  # sert d'id_token_hint à la déconnexion (P6)
    return redirect(url_for("pages.accueil"))
