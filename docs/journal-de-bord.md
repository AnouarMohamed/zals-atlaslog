# Journal de bord

### 2026-12-16 — isolement de la racine — Anouar

- Nom de la VM désormais `atl-rca-GRP04`. Hostname et redémarrage confirmés par les sorties terminal fournies par Anouar.
- Capture `P0-07-01` enregistrée et indexée. Elle montre la VM arrêtée et la liste du matériel sans carte réseau dans virt-manager. Contrôleur USB présent.
- Relecture Louki en attente. La capture ne prouve pas la désinstallation d'OpenSSH.
- Prochaine étape, démarrer via la console, vérifier les interfaces et l'heure avant de préparer la configuration de la racine.

### 2026-12-16 — reprise AN-01 — Anouar

- Capture de préparation de la racine ajoutée dans `evidence/P1/` et indexée.
- Groupe confirmé par Anouar, GRP04. Utiliser GRP04 pour la suite. Conserver les anciennes captures et leurs noms tels quels. Cette capture affiche encore `atl-rca-GRP01`.
- Capture vérifiée par l'assistant. Relecture du livrable AN-01 par Louki à effectuer.
- Ubuntu 24.04.3 LTS, OpenSSL 3.0.13 et 3,1 Go disponibles sur la partition racine visibles. Les mises à jour et le redémarrage ne sont pas confirmés par cette capture.
- Préparation réalisée via SSH temporaire à la demande d'Anouar, écart à l'installation sans SSH du playbook. Retirer SSH et l'interface réseau avant la génération des clés de la CA.
- Prochaine étape, nommer la VM active pour GRP04, terminer la préparation et documenter son isolement réseau.

## Modèle d’entrée

### AAAA-MM-JJ — séance N — prénom

- **Fait :**
- **Décisions :**
- **Incidents :**
- **Temps passé :**
- **Prochaine étape :**
