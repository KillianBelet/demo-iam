# Revues des accès

Chaque revue trimestrielle produit un compte rendu daté dans ce dossier, nommé `AAAA-TN-revue-acces.md` (exemple : `2027-T1-revue-acces.md`).

## Déroulé

1. `make export-acces` : export brut dans `audit/exports/` (ignoré par Git, il peut contenir des données personnelles dans un cas réel).
2. Copier `revue-acces-modele.csv`, le remplir à partir de l'export : une ligne par compte.
3. Pour chaque ligne, décider : Conserver, Réduire, Désactiver. Justifier toute décision autre que Conserver.
4. Passer la [grille d'audit](../docs/grille-audit-acces.md) pour les points qui ne se voient pas dans l'export (procédures, journaux).
5. Corriger par demande de fusion ; noter le numéro de la demande dans le compte rendu.
6. Rédiger le compte rendu : date, périmètre, réviseur, nombre de comptes revus, écarts, actions et échéances.

## Contenu de ce dossier

| Fichier | Contenu |
| --- | --- |
| `revue-acces-modele.csv` | Modèle de tableau de revue |
| `AAAA-TN-revue-acces.md` | Comptes rendus (à partir du jalon 5) |
