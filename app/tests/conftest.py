"""Faux Keycloak : découverte, clés publiques (JWKS) et point d'échange du code, sans réseau."""
import base64
import hashlib
import json
import time
from urllib.parse import parse_qs, urlparse

import pytest
import responses
from joserfc import jwt
from joserfc.jwk import RSAKey

from portail import create_app

EMETTEUR = "http://keycloak.localhost:8080/realms/demo"
CLIENT_ID = "portail-interne"
SECRET_CLIENT = "secret-de-test"  # valeur fictive, propre aux tests
REDIRECTION = "http://localhost:5000/auth/callback"


def _b64(octets: bytes) -> str:
    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode()


class FauxKeycloak:
    def __init__(self):
        self.cle = RSAKey.generate_key(2048, parameters={"kid": "cle-1", "use": "sig", "alg": "RS256"})
        self.autre_cle = RSAKey.generate_key(2048, parameters={"kid": "cle-1", "use": "sig", "alg": "RS256"})
        self.jeton_identite = None  # fonction (nonce) -> jeton ; remplacée par chaque test
        self.requete_jeton = None   # dernière requête reçue sur le point d'échange du code

    def revendications(self, nonce, **modifs):
        maintenant = int(time.time())
        revendications = {
            "iss": EMETTEUR, "aud": CLIENT_ID, "sub": "id-claire", "azp": CLIENT_ID,
            "iat": maintenant, "exp": maintenant + 300, "nonce": nonce,
            "preferred_username": "claire.compta", "roles": ["factures-lecture"],
        }
        revendications.update(modifs)
        return {k: v for k, v in revendications.items() if v is not None}

    def signer(self, revendications, cle=None, en_tete=None):
        return jwt.encode(en_tete or {"alg": "RS256", "kid": "cle-1"}, revendications, cle or self.cle)


@pytest.fixture
def keycloak():
    faux = FauxKeycloak()
    with responses.RequestsMock(assert_all_requests_are_fired=False) as rsps:
        rsps.get(f"{EMETTEUR}/.well-known/openid-configuration", json={
            "issuer": EMETTEUR,
            "authorization_endpoint": f"{EMETTEUR}/protocol/openid-connect/auth",
            "token_endpoint": f"{EMETTEUR}/protocol/openid-connect/token",
            "end_session_endpoint": f"{EMETTEUR}/protocol/openid-connect/logout",
            "jwks_uri": f"{EMETTEUR}/protocol/openid-connect/certs",
            "id_token_signing_alg_values_supported": ["RS256"],
        })
        rsps.get(f"{EMETTEUR}/protocol/openid-connect/certs",
                 json={"keys": [faux.cle.as_dict(private=False)]})

        def repondre_jeton(requete):
            faux.requete_jeton = requete
            nonce = faux.nonce_attendu
            acces = "jeton-acces-de-test"
            reponse = {"access_token": acces, "token_type": "Bearer", "expires_in": 300}
            jeton = faux.jeton_identite(nonce)
            if jeton is not None:  # None : réponse sans jeton d'identité
                reponse["id_token"] = jeton
            return (200, {}, json.dumps(reponse))

        rsps.add_callback(responses.POST, f"{EMETTEUR}/protocol/openid-connect/token", callback=repondre_jeton)
        yield faux


@pytest.fixture
def app(tmp_path):
    secret = tmp_path / "secret-client"
    secret.write_text(SECRET_CLIENT)
    cle = tmp_path / "cle-flask"
    cle.write_text("cle-de-session-de-test")
    return create_app({
        "TESTING": True,
        "OIDC_ISSUER": EMETTEUR,
        "OIDC_CLIENT_ID": CLIENT_ID,
        "OIDC_CLIENT_SECRET_FILE": str(secret),
        "SECRET_KEY_FILE": str(cle),
        "SERVER_NAME": "localhost:5000",
    })


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def connexion(client, keycloak):
    """Démarre /login et rend les paramètres envoyés à Keycloak (state, nonce, code_challenge...)."""
    def demarrer():
        reponse = client.get("/login")
        assert reponse.status_code == 302
        adresse = urlparse(reponse.headers["Location"])
        parametres = {k: v[0] for k, v in parse_qs(adresse.query).items()}
        keycloak.nonce_attendu = parametres["nonce"]
        return adresse, parametres
    return demarrer


def defi_pkce(verifier: str) -> str:
    """code_challenge attendu pour un code_verifier : SHA-256, puis base64url sans bourrage."""
    return _b64(hashlib.sha256(verifier.encode()).digest())
