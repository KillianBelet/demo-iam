"""Exigence P6 de app/README.md : déconnexion côté Keycloak (end_session_endpoint avec id_token_hint)."""
from urllib.parse import parse_qs, urlparse

import responses

from .conftest import CLIENT_ID, EMETTEUR

FIN_DE_SESSION = f"{EMETTEUR}/protocol/openid-connect/logout"
ACCUEIL = "http://localhost:5000/"


def connecter(client, keycloak, connexion):
    """Connexion complète avec le faux Keycloak ; rend le jeton d'identité gardé dans la session."""
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    client.get("/auth/callback", query_string={"code": "code-de-test", "state": p["state"]})
    with client.session_transaction() as session:
        assert "user" in session
        return session["id_token"]


def adresse_de_redirection(reponse):
    assert reponse.status_code == 302
    adresse = urlparse(reponse.headers["Location"])
    return adresse, {k: v[0] for k, v in parse_qs(adresse.query).items()}


def test_deconnexion_redirige_vers_keycloak_avec_id_token_hint(client, keycloak, connexion):
    id_token = connecter(client, keycloak, connexion)
    adresse, p = adresse_de_redirection(client.get("/logout"))
    assert f"{adresse.scheme}://{adresse.netloc}{adresse.path}" == FIN_DE_SESSION
    assert p["id_token_hint"] == id_token
    assert p["post_logout_redirect_uri"] == ACCUEIL  # déclarée dans valid_post_logout_redirect_uris
    assert p["client_id"] == CLIENT_ID


def test_la_session_du_portail_est_videe_et_l_accueil_redemande_la_connexion(client, keycloak, connexion):
    connecter(client, keycloak, connexion)
    client.get("/logout")
    with client.session_transaction() as session:
        assert dict(session) == {}
    reponse = client.get("/")
    assert reponse.status_code == 302 and reponse.headers["Location"] == "/login"


def test_sans_id_token_pas_de_hint_mais_adresse_de_retour_et_client(client, keycloak):
    with client.session_transaction() as session:
        session["user"] = {"preferred_username": "claire.compta"}
    _, p = adresse_de_redirection(client.get("/logout"))
    assert "id_token_hint" not in p
    assert p["post_logout_redirect_uri"] == ACCUEIL and p["client_id"] == CLIENT_ID


def test_deconnexion_sans_session_ne_plante_pas(client, keycloak):
    adresse, _ = adresse_de_redirection(client.get("/logout"))
    assert adresse.path.endswith("/logout")


def test_le_jeton_n_est_pas_journalise(client, keycloak, connexion, caplog):
    id_token = connecter(client, keycloak, connexion)
    with caplog.at_level("DEBUG"):
        client.get("/logout")
    assert id_token not in caplog.text


def test_keycloak_injoignable_ferme_quand_meme_la_session_locale(client):
    with client.session_transaction() as session:
        session["user"] = {"preferred_username": "claire.compta"}
        session["id_token"] = "jeton"
    with responses.RequestsMock() as rsps:
        rsps.get(f"{EMETTEUR}/.well-known/openid-configuration", status=503)
        assert client.get("/logout").status_code == 502
    with client.session_transaction() as session:
        assert dict(session) == {}


def test_keycloak_sans_end_session_endpoint_refuse_proprement(client):
    with client.session_transaction() as session:
        session["user"] = {"preferred_username": "claire.compta"}
    with responses.RequestsMock() as rsps:
        rsps.get(f"{EMETTEUR}/.well-known/openid-configuration", json={
            "issuer": EMETTEUR,
            "authorization_endpoint": f"{EMETTEUR}/protocol/openid-connect/auth",
            "token_endpoint": f"{EMETTEUR}/protocol/openid-connect/token",
            "jwks_uri": f"{EMETTEUR}/protocol/openid-connect/certs",
        })
        assert client.get("/logout").status_code == 502
    with client.session_transaction() as session:
        assert dict(session) == {}


def test_l_accueil_propose_la_deconnexion(client):
    with client.session_transaction() as session:
        session["user"] = {"preferred_username": "claire.compta"}
    assert '<a href="/logout">Se déconnecter</a>' in client.get("/").data.decode()
