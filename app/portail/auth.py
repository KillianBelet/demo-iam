"""Connexion et déconnexion OIDC : flux « code d'autorisation » avec PKCE (exigences P1 à P3 et P6).

Authlib fait le travail de protocole ; ce module le configure et décide quoi faire d'un refus.
Ne jamais décoder un jeton « à la main » : toutes les vérifications sont dans authorize_access_token().
"""
import logging
from pathlib import Path
from urllib.parse import urlencode

from authlib.integrations.base_client.errors import OAuthError
from authlib.integrations.flask_client import OAuth
from flask import Blueprint, abort, current_app, redirect, session, url_for
from joserfc.errors import JoseError
from requests import RequestException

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


@bp.get("/logout")
def logout():
    """Déconnexion (P6) : ferme la session du portail, puis celle de Keycloak.

    Fermer seulement la session du portail ne suffit pas : le clic suivant sur « Se connecter »
    rouvrirait une session sans mot de passe, grâce au cookie de Keycloak.
    id_token_hint désigne la session Keycloak à fermer ; post_logout_redirect_uri (déclarée
    dans clients.tf) ramène l'utilisateur sur le portail. Le jeton n'est jamais journalisé.
    """
    id_token = session.get("id_token")
    # D'abord : même si Keycloak ne répond pas, la session locale est déjà fermée.
    session.clear()
    try:
        metadonnees = _keycloak().load_server_metadata()
    except (OAuthError, RequestException) as erreur:
        journal.warning("Déconnexion : métadonnées de Keycloak indisponibles (%s)", type(erreur).__name__)
        abort(502)
    fin_de_session = metadonnees.get("end_session_endpoint")
    if not fin_de_session:
        journal.warning("Déconnexion : Keycloak n'annonce pas d'end_session_endpoint")
        abort(502)

    parametres = {
        # Sans id_token_hint, Keycloak accepte client_id pour valider l'adresse de retour.
        "client_id": current_app.config["OIDC_CLIENT_ID"],
        "post_logout_redirect_uri": url_for("pages.accueil", _external=True),
    }
    if id_token:
        parametres["id_token_hint"] = id_token
    return redirect(f"{fin_de_session}?{urlencode(parametres)}")
