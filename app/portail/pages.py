from datetime import datetime, timezone

from flask import Blueprint, jsonify, redirect, render_template, session, url_for

bp = Blueprint("pages", __name__)

# Revendications du jeton d'identité montrées à l'écran (liste blanche) : le jeton brut,
# lui, n'est jamais affiché ni journalisé. Le jeton signé reste dans la session (id_token_hint).
REVENDICATIONS_AFFICHEES = ("iss", "aud", "exp", "acr", "amr")

# Pages du portail et rôle qui y donne accès. Affichage seulement : le refus réel est fait
# par chaque page (exigence P4), pas par cette liste.
PAGES = (
    ("Factures (lecture)", "/factures", "factures-lecture"),
    ("Valider une facture", "/factures/valider", "factures-validation"),
    ("Déploiements (lecture)", "/deploiements", "deploiements-lecture"),
    ("Lancer un déploiement", "/deploiements/lancer", "deploiements-lancement"),
    ("Administration", "/admin", "administration"),
)


def _liste(valeur) -> list[str]:
    """Une revendication peut être absente, une chaîne ou une liste : on rend toujours une liste de textes."""
    if valeur is None:
        return []
    if isinstance(valeur, (list, tuple)):
        return [str(element) for element in valeur]
    return [str(valeur)]


def _date_lisible(horodatage) -> str:
    """Date UTC lisible pour « exp » ; une valeur invalide est affichée telle quelle, sans planter la page."""
    try:
        return datetime.fromtimestamp(int(horodatage), tz=timezone.utc).strftime("%d/%m/%Y %H:%M:%S UTC")
    except (TypeError, ValueError, OverflowError, OSError):
        return str(horodatage)


def _revendications(utilisateur: dict) -> list[tuple[str, str]]:
    lignes = []
    for nom in REVENDICATIONS_AFFICHEES:
        if nom not in utilisateur:
            continue
        valeur = _date_lisible(utilisateur[nom]) if nom == "exp" else ", ".join(_liste(utilisateur[nom]))
        lignes.append((nom, valeur))
    return lignes


@bp.get("/")
def accueil():
    utilisateur = session.get("user")
    if not utilisateur:
        return redirect(url_for("auth.login"))

    roles = sorted(_liste(utilisateur.get("roles")))
    identifiant = str(utilisateur.get("preferred_username", ""))
    return render_template(
        "index.html",
        nom=str(utilisateur.get("name") or identifiant),
        identifiant=identifiant,
        email=str(utilisateur.get("email") or ""),
        groupes=sorted(_liste(utilisateur.get("groups"))),
        roles=roles,
        revendications=_revendications(utilisateur),
        pages=[{"titre": titre, "chemin": chemin, "accessible": role in roles} for titre, chemin, role in PAGES],
    )


@bp.get("/sante")
def sante():
    """Contrôle de santé du conteneur : ne dépend ni de Keycloak ni de Vault."""
    return jsonify(status="ok")
