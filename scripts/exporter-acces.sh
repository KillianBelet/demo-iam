#!/usr/bin/env bash
# Jalon 5 : exporte les comptes du royaume demo et leurs droits pour la revue trimestrielle.
#
# Colonnes attendues (voir audit/revue-acces-modele.csv) :
#   compte, actif, groupes, rôles attribués directement, dernière connexion,
#   second facteur configuré (OTP, WebAuthn), attribut fin_acces.
#
# Sources :
#   - kcadm.sh get users -r demo
#   - kcadm.sh get users/<id>/groups -r demo
#   - kcadm.sh get users/<id>/role-mappings/realm -r demo   (rôles directs = anomalie)
#   - kcadm.sh get users/<id>/credentials -r demo           (types de facteurs)
#   - dernière connexion : événements LOGIN (kcadm.sh get events -r demo --fields time,userId -q type=LOGIN)
#
# Sortie : audit/exports/acces-AAAAMMJJ.csv (dossier ignoré par Git).
set -euo pipefail
echo "À implémenter au jalon 5 (voir l'en-tête de ce script)." >&2
exit 1
