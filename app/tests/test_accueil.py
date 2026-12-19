"""Page d'accueil : nom, groupes, rôles et revendications du jeton (ticket « Page d'accueil »)."""
import re

import pytest

# Un jeton d'identité tel que la session le garde après la connexion (voir auth.callback).
CLAIRE = {
    "iss": "http://keycloak.localhost:8080/realms/demo",
    "aud": "portail-interne",
    "sub": "id-claire",
    "exp": 1_800_000_000,  # 15/01/2027 08:00:00 UTC
    "acr": "1",
    "amr": ["pwd", "otp"],
    "preferred_username": "claire.compta",
    "name": "Claire Compta",
    "email": "claire.compta@demo.example",
    "roles": ["factures-validation", "factures-lecture"],
    "groups": ["comptabilite"],
}

INES = {
    "preferred_username": "ines.dev",
    "name": "Inès Dev",
    "email": "ines.dev@demo.example",
    "roles": ["deploiements-lecture", "deploiements-lancement"],
    "groups": ["developpement"],
}


def ouvrir_accueil(client, utilisateur):
    with client.session_transaction() as session:
        session["user"] = utilisateur
    reponse = client.get("/")
    assert reponse.status_code == 200
    return reponse.data.decode()


def section(page, identifiant):
    """Contenu de la liste ou du bloc portant cet id : évite de confondre rôles, groupes et liens."""
    resultat = re.search(rf'<(ul|dl|p) id="{identifiant}">(.*?)</\1>', page, re.S)
    assert resultat, f"section {identifiant} absente"
    return resultat.group(2)


def test_sans_session_redirection_vers_login(client):
    reponse = client.get("/")
    assert reponse.status_code == 302 and reponse.headers["Location"] == "/login"


def test_claire_voit_son_identite_ses_groupes_et_ses_roles(client):
    page = ouvrir_accueil(client, CLAIRE)
    assert "Claire Compta" in page and "claire.compta@demo.example" in page
    assert "<code>comptabilite</code>" in section(page, "groupes")
    roles = section(page, "roles")
    assert "factures-lecture" in roles and "factures-validation" in roles
    assert "deploiements-" not in roles


def test_ines_voit_ses_roles_et_pas_ceux_de_claire(client):
    page = ouvrir_accueil(client, INES)
    roles = section(page, "roles")
    assert "deploiements-lecture" in roles and "deploiements-lancement" in roles
    assert "factures-" not in roles
    assert "<code>developpement</code>" in section(page, "groupes")


def test_revendications_du_jeton_avec_date_d_expiration_lisible(client):
    revendications = section(ouvrir_accueil(client, CLAIRE), "revendications")
    assert "http://keycloak.localhost:8080/realms/demo" in revendications
    assert "portail-interne" in revendications
    assert "15/01/2027 08:00:00 UTC" in revendications
    assert "pwd, otp" in revendications  # amr est une liste
    assert "1800000000" not in revendications


def test_revendications_absentes_non_affichees_et_sub_non_affiche(client):
    revendications = section(ouvrir_accueil(client, INES), "revendications")
    assert "<code>" not in revendications  # INES n'a aucune des revendications listées
    assert "id-claire" not in section(ouvrir_accueil(client, CLAIRE), "revendications")


def test_exp_invalide_ne_fait_pas_planter_la_page(client):
    page = ouvrir_accueil(client, {**CLAIRE, "exp": "pas-un-nombre"})
    assert "pas-un-nombre" in section(page, "revendications")


def test_liens_grises_pour_les_pages_inaccessibles(client):
    pages = section(ouvrir_accueil(client, CLAIRE), "pages")
    assert '<a href="/factures">' in pages and '<a href="/factures/valider">' in pages
    assert '<a href="/deploiements' not in pages and '<a href="/admin"' not in pages
    assert pages.count('aria-disabled="true"') == 3


def test_sans_groupe_ni_role_la_page_reste_lisible(client):
    page = ouvrir_accueil(client, {"preferred_username": "hugo.stagiaire"})
    assert "Aucun groupe" in page and "Aucun rôle" in page
    assert section(page, "pages").count('aria-disabled="true"') == 5


@pytest.mark.parametrize("champ", ["name", "preferred_username", "email", "roles", "groups", "aud", "acr", "amr", "iss"])
def test_toutes_les_valeurs_sont_echappees(client, champ):
    piege = "<img src=x onerror=alert(1)>"
    valeur = [piege] if champ in {"roles", "groups", "amr"} else piege
    page = ouvrir_accueil(client, {**CLAIRE, champ: valeur})
    assert "<img" not in page and "&lt;img" in page


def test_le_jeton_brut_n_est_jamais_affiche(client):
    with client.session_transaction() as session:
        session["user"] = CLAIRE
        session["id_token"] = "eyJ.jeton.signe"
    assert "eyJ.jeton.signe" not in client.get("/").data.decode()
