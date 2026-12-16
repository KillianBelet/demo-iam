import pytest

from portail import create_app


def test_sante_ne_depend_pas_de_keycloak(client):
    assert client.get("/sante").get_json() == {"status": "ok"}


def test_demarrage_refuse_sans_secret_client(tmp_path):
    with pytest.raises(RuntimeError, match="Secret client"):
        create_app({"OIDC_ISSUER": "http://k/realms/demo", "OIDC_CLIENT_ID": "c",
                    "OIDC_CLIENT_SECRET_FILE": str(tmp_path / "absent")})


def test_demarrage_refuse_sans_configuration_oidc(tmp_path):
    with pytest.raises(RuntimeError, match="OIDC_ISSUER"):
        create_app({"OIDC_ISSUER": "", "OIDC_CLIENT_ID": ""})


def test_cookie_de_session(app):
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
