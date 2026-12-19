"""Exigences P1 (PKCE S256), P2 (jeton d'identité) et P3 (state) de app/README.md."""
import base64
import json
from urllib.parse import parse_qs

import pytest

from .conftest import CLIENT_ID, EMETTEUR, REDIRECTION, SECRET_CLIENT, defi_pkce


def revenir(client, parametres, **modifs):
    """Simule le retour de Keycloak sur /auth/callback."""
    requete = {"code": "code-de-test", "state": parametres["state"], **modifs}
    return client.get("/auth/callback", query_string={k: v for k, v in requete.items() if v is not None})


def connecte(client):
    with client.session_transaction() as session:
        return "user" in session


# --- P1 : code d'autorisation avec PKCE S256 ---------------------------------------------

def test_requete_d_autorisation(connexion):
    adresse, p = connexion()
    assert adresse.geturl().startswith(f"{EMETTEUR}/protocol/openid-connect/auth?")
    assert p["response_type"] == "code"
    assert p["client_id"] == CLIENT_ID
    assert p["redirect_uri"] == REDIRECTION
    assert p["scope"] == "openid profile email"
    assert p["code_challenge_method"] == "S256"
    assert p["code_challenge"] and p["state"] and p["nonce"]


def test_le_code_verifier_correspond_au_code_challenge(client, keycloak, connexion):
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    assert revenir(client, p).status_code == 302
    envoye = parse_qs(keycloak.requete_jeton.body)
    assert defi_pkce(envoye["code_verifier"][0]) == p["code_challenge"]
    assert envoye["grant_type"] == ["authorization_code"]
    # Client confidentiel : il s'authentifie auprès de Keycloak avec son secret.
    assert keycloak.requete_jeton.headers["Authorization"].startswith("Basic ")
    identifiants = base64.b64decode(keycloak.requete_jeton.headers["Authorization"].split()[1]).decode()
    assert identifiants == f"{CLIENT_ID}:{SECRET_CLIENT}"


def test_connexion_reussie(client, keycloak, connexion):
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    reponse = revenir(client, p)
    assert reponse.status_code == 302 and reponse.headers["Location"] == "/"
    with client.session_transaction() as session:
        assert session["user"]["preferred_username"] == "claire.compta"
        assert session["user"]["roles"] == ["factures-lecture"]
        assert session["id_token"]


def test_session_recreee_apres_connexion(client, keycloak, connexion):
    with client.session_transaction() as session:
        session["avant_connexion"] = "valeur d'un attaquant"
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    revenir(client, p)
    with client.session_transaction() as session:
        assert "avant_connexion" not in session


# --- P3 : state ------------------------------------------------------------------------------

@pytest.mark.parametrize("state", ["state-modifie", "", None])
def test_state_modifie_ou_absent_refuse(client, keycloak, connexion, state):
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    assert revenir(client, p, state=state).status_code == 400
    assert not connecte(client)


def test_state_utilisable_une_seule_fois(client, keycloak, connexion):
    _, p = connexion()
    keycloak.jeton_identite = lambda nonce: keycloak.signer(keycloak.revendications(nonce))
    assert revenir(client, p).status_code == 302
    with client.session_transaction() as session:
        session.clear()
    assert revenir(client, p).status_code == 400  # rejeu du même retour


def test_retour_sans_passer_par_login(client, keycloak):
    keycloak.jeton_identite = lambda nonce: "jeton"
    assert client.get("/auth/callback", query_string={"code": "x", "state": "y"}).status_code == 400


def test_refus_de_keycloak(client, connexion):
    _, p = connexion()
    reponse = revenir(client, p, code=None, error="access_denied")
    assert reponse.status_code == 400 and not connecte(client)


# --- P2 : jeton d'identité ---------------------------------------------------------------

def _refuse(client, keycloak, connexion, fabriquer):
    _, p = connexion()
    keycloak.jeton_identite = fabriquer
    assert revenir(client, p).status_code == 400
    assert not connecte(client)


def test_nonce_different_refuse(client, keycloak, connexion):
    _refuse(client, keycloak, connexion, lambda n: keycloak.signer(keycloak.revendications("autre-nonce")))


def test_nonce_absent_refuse(client, keycloak, connexion):
    _refuse(client, keycloak, connexion, lambda n: keycloak.signer(keycloak.revendications(None)))


def test_audience_differente_refusee(client, keycloak, connexion):
    _refuse(client, keycloak, connexion, lambda n: keycloak.signer(keycloak.revendications(n, aud="autre-client")))


def test_audience_sans_notre_client_refusee_meme_avec_notre_azp(client, keycloak, connexion):
    # Authlib seul accepterait ce jeton (azp = notre client) : l'exigence explicite sur aud le refuse.
    _refuse(client, keycloak, connexion,
            lambda n: keycloak.signer(keycloak.revendications(n, aud=["autre-client"], azp=CLIENT_ID)))


def test_audience_liste_contenant_notre_client_acceptee(client, keycloak, connexion):
    _, p = connexion()
    keycloak.jeton_identite = lambda n: keycloak.signer(keycloak.revendications(n, aud=[CLIENT_ID, "account"]))
    assert revenir(client, p).status_code == 302


def test_emetteur_different_refuse(client, keycloak, connexion):
    _refuse(client, keycloak, connexion,
            lambda n: keycloak.signer(keycloak.revendications(n, iss="http://pirate.example/realms/demo")))


def test_jeton_expire_refuse(client, keycloak, connexion):
    ancien = {"iat": 1_000_000_000, "exp": 1_000_000_300}
    _refuse(client, keycloak, connexion, lambda n: keycloak.signer(keycloak.revendications(n, **ancien)))


def test_jeton_signe_par_une_autre_cle_refuse(client, keycloak, connexion):
    _refuse(client, keycloak, connexion,
            lambda n: keycloak.signer(keycloak.revendications(n), cle=keycloak.autre_cle))


def test_jeton_modifie_apres_signature_refuse(client, keycloak, connexion):
    def modifie(nonce):
        en_tete, charge, signature = keycloak.signer(keycloak.revendications(nonce)).split(".")
        revendications = json.loads(base64.urlsafe_b64decode(charge + "=" * (-len(charge) % 4)))
        revendications["roles"] = ["administration"]  # élévation de privilège
        nouvelle = base64.urlsafe_b64encode(json.dumps(revendications).encode()).rstrip(b"=").decode()
        return f"{en_tete}.{nouvelle}.{signature}"
    _refuse(client, keycloak, connexion, modifie)


def test_algorithme_none_refuse(client, keycloak, connexion):
    def sans_signature(nonce):
        def enc(donnees):
            return base64.urlsafe_b64encode(json.dumps(donnees).encode()).rstrip(b"=").decode()
        return f"{enc({'alg': 'none'})}.{enc(keycloak.revendications(nonce))}."
    _refuse(client, keycloak, connexion, sans_signature)


def test_reponse_sans_jeton_d_identite_refusee(client, keycloak, connexion):
    _, p = connexion()
    keycloak.jeton_identite = lambda n: None
    assert revenir(client, p).status_code == 400


# --- Retour d'information minimal sur la page d'accueil --------------------------------------

def test_accueil_redirige_vers_la_connexion_puis_affiche_l_utilisateur(client, keycloak, connexion):
    reponse = client.get("/")
    assert reponse.status_code == 302 and reponse.headers["Location"] == "/login"
    _, p = connexion()
    keycloak.jeton_identite = lambda n: keycloak.signer(keycloak.revendications(n))
    revenir(client, p)
    page = client.get("/").data.decode()
    assert "Connecté en tant que <strong>claire.compta</strong>" in page


def test_nom_d_utilisateur_echappe_dans_la_page(client):
    with client.session_transaction() as session:
        session["user"] = {"preferred_username": "<script>alert(1)</script>"}
    page = client.get("/").data.decode()
    assert "<script>alert(1)</script>" not in page and "&lt;script&gt;" in page
