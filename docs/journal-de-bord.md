# Journal de bord

### 2026-12-16 — préparation de la configuration racine — Anouar

- Anouar confirme la création des dossiers et fichiers initiaux de la CA, sans erreur signalée.
- `pki/openssl/openssl-root.cnf` créé depuis le modèle de P1 §6.2, groupe remplacé par GRP04.
- Pour éviter la saisie longue dans la console, préparation locale de `pki/atlaslog-pki-config.iso`, contenant uniquement cette configuration publique. Contenu de l'ISO contrôlé avec xorriso. ISO exclue de Git par les règles existantes.
- Adaptation du transfert pour KVM, lecture par le CD-ROM virtuel sans ajout de carte réseau. Import dans la VM à confirmer. Aucune clé de CA générée à cette étape.

### 2026-12-16 — contrôle dans la console hors ligne — Anouar

- Capture complémentaire enregistrée et indexée. `hostname` affiche `atl-rca-GRP04`, `ip -br a` montre uniquement `lo`, et `systemctl status ssh` indique que l'unité est introuvable.
- Une première saisie `systemctl ssh` comporte une erreur corrigée dans la même capture. Elle n'affecte pas le résultat de la commande suivante.
- Date affichée, 16 décembre 2026 à 19:45:03 UTC. Exactitude de l'heure à confirmer avant émission des certificats.
- Prochaine étape, préparer les dossiers et la configuration de la racine avec des commandes courtes.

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
