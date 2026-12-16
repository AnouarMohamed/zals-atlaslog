# Index des preuves

Chaque preuve est ajoutée ici avec sa capture ou sa sortie texte. Le relecteur valide le résultat avant le merge.

| Exigence | Niveau | Preuve (fichier) | VM ou PC | Auteur | Date | Rapport (section) | Statut |
|---|---|---|---|---|---|---|---|
| AN-01 / P1-S1 (complément) | S | [Vérification racine et CRL](P1/AN-01-verification-racine-crl_atl-rca-GRP04_20261216_anouar.png) | atl-rca-GRP04 | Anouar | 2026-12-16 | P1-S1 | Contrôle assistant effectué, relecture Louki en attente. openssl verify racine OK. CRL émise par AtlasLog Root CA GRP04, du 16/12/2026 au 14/06/2027. Signature de la CRL à vérifier séparément. |
| P1-S1-01 | S | [Certificat racine](P1/P1-S1-01_atl-rca-GRP04_20261216_anouar.png) | atl-rca-GRP04 | Anouar | 2026-12-16 | P1-S1 | Contenu affiché contrôlé par l'assistant, relecture Louki en attente. Sujet et émetteur AtlasLog Root CA GRP04, CA:TRUE et usages critiques de signature de certificats et CRL. Validité du 16/12/2026 au 13/12/2036. Vérification du certificat confirmée dans la capture complémentaire racine et CRL. Témoin à confirmer. |
| AN-01 / P1-S1 (complément) | S | [Contrôle hors ligne](P1/AN-01-controle-hors-ligne_atl-rca-GRP04_20261216_anouar.png) | atl-rca-GRP04 | Anouar | 2026-12-16 | P1-S1 | Contrôle assistant effectué, relecture Louki en attente. Hostname GRP04, interface lo seule, unité ssh.service introuvable. Heure affichée 19:45:03 UTC, sans validation par une horloge indépendante. |
| P0-07-01 / P1-S1 | S | [Racine sans carte réseau](P1/P0-07-01_atl-rca-GRP04_20261216_anouar.png) | atl-rca-GRP04 | Anouar | 2026-12-16 | P1-S1 | Capture contrôlée par l'assistant, relecture Louki en attente. VM arrêtée, liste complète du matériel sans NIC, contrôleur USB présent. |
| AN-01 (préparation) | S | [Capture de préparation](P1/AN-01-preparation_atl-rca-GRP01_20261216_anouar.png) | atl-rca-GRP01 (nom affiché) | Anouar | 2026-12-16 | P1-S1 | Contrôle assistant effectué, relecture Louki en attente. Ubuntu 24.04.3, OpenSSL 3.0.13, 3,1 Go libres sur /. Ne prouve pas les mises à jour, le redémarrage ou l'isolement réseau. |
