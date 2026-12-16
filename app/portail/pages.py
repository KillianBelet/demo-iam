from flask import Blueprint, jsonify, render_template

bp = Blueprint("pages", __name__)


@bp.get("/")
def accueil():
    return render_template("index.html")


@bp.get("/sante")
def sante():
    """Contrôle de santé du conteneur : ne dépend ni de Keycloak ni de Vault."""
    return jsonify(status="ok")
