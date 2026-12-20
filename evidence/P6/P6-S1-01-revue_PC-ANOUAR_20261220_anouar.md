# Revue des captures S3 du 20 décembre 2026

Lot de console relevé à 22:10 UTC, huit images consultées individuellement.

| Vue | Résultat de la revue |
|---|---|
| Documents et backup, versioning | Acceptées. Bucket et région Paris identifiables, Bucket Versioning Enabled lisible. |
| Documents et backup, chiffrement | Acceptées. Bucket identifiable dans le fil de navigation, chiffrement SSE-S3 et tags GRP04 lisibles. |
| Documents et backup, accès public | Acceptées pour le blocage global. Block all public access On lisible. Détail des quatre options replié, confirmé séparément dans le rapport API. |
| Documents et backup, politique | À reprendre. Début de DenyInsecureTransport visible, conditions TLS et restriction au compte hors du cadre ou de la zone de code visible. Ces deux images restent hors des preuves publiées. |

Les six images acceptées conservent les réglages affichés dans la véritable console. Identifiants de compte et emails masqués. Aucun secret visible lors de la revue. Le bandeau d'enquête de satisfaction dans la vue de chiffrement backup ne masque pas le résultat utile.

Le rapport P6-S1-01-configuration confirme les paramètres des deux buckets et quatre refus, lecture anonyme, liste anonyme, ACL publique et politique publique. Le refus ACL est AccessDenied, sans permettre de conclure que cet essai a atteint la vérification spécifique des ACL désactivées. BucketOwnerEnforced est confirmé séparément par relecture API.

## Preuves encore à compléter pour S3

- Les captures des politiques ont été complétées par Anouar après cette première revue. Quatre vues acceptées, TLS et restriction au compte pour chacun des deux buckets. Elles montrent les conditions et leurs effets Deny. Recadrage sans redimensionnement, suppression du bandeau supérieur contenant le compte, navigation S3 et nom du bucket conservés. La valeur numérique du compte dans les deux vues PrincipalAccount est couverte par [ACCOUNT_ID]. Aucun autre texte de configuration modifié.
- Capture P6-S1-02 des quatre commandes et de leurs refus, demandée dans le playbook. Le rapport JSON constitue une trace complémentaire et ne remplace pas cette capture.
- Si le livrable impose exactement les sorties CloudShell de P6-S1-01, relever également les quatre get demandés. Les vues de console existantes sont des compléments, leur équivalence doit être validée par le relecteur.
- Permissions de svc-backup-grp04 disponibles dans le rapport, sans vue console IAM dédiée dans ce lot. Remise des identifiants au coffre et essai Restic encore en attente.

Cette revue porte sur les preuves S3. Elle ne valide pas les futurs livrables réseau, CloudTrail ou réception d'alerte.
