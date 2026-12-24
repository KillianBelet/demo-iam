# Étape 1 : installation des dépendances dans un environnement virtuel isolé.
FROM python:3.15.2-slim-trixie@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e AS construction
ENV PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv /opt/venv
COPY requirements.txt .
RUN /opt/venv/bin/pip install -r requirements.txt

# Étape 2 : image finale, sans outils de construction, sans droits administrateur.
FROM python:3.15.2-slim-trixie@sha256:08a4c22c92b79ec821a7ad49768480039ee5b7accac3955228e75366e30abc8e
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
RUN useradd --system --uid 10001 --no-create-home --shell /usr/sbin/nologin portail
COPY --from=construction /opt/venv /opt/venv
WORKDIR /app
COPY portail/ portail/
USER 10001
EXPOSE 5000
# Un seul processus : la clé de session tirée au hasard (sans fichier) reste cohérente.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", \
     "--worker-tmp-dir", "/dev/shm", "--no-control-socket", "portail:create_app()"]
