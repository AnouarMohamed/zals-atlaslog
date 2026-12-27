# PKI GRP04

## Fichiers publics exportés le 20 décembre 2026

| Fichier | Contenu |
|---|---|
| `public/root.cert.pem` | Certificat racine AtlasLog Root CA GRP04 |
| `issued/issuing.cert.pem` | Certificat AtlasLog Issuing CA GRP04 signé par la racine |
| `public/ca-chain.cert.pem` | Certificat émettrice suivi du certificat racine |
| `csr/issuing.csr.pem` | Demande de signature de l'émettrice |
| `csr/test-revoke.csr.pem` | Demande publique du certificat de test |
| `issued/test-revoke.cert.pem` | Certificat de test révoqué, conservé pour reproduire la vérification |
| `crl/root.crl.pem` | CRL racine, prochaine mise à jour le 14 juin 2027 à 20 h 32 min 29 s UTC |
| `crl/issuing.crl.pem` | CRL émettrice, prochaine mise à jour le 19 janvier 2027 à 18 h 50 min 04 s UTC |

Les clés privées restent dans les VM hors ligne. Les sauvegardes chiffrées restent sur le support dédié et sont exclues du dépôt. Le fonctionnement des échanges publics est décrit dans [transfer/README.md](transfer/README.md).

## Vérifications de l'export

Le [rapport de contrôle](../evidence/P1/P1-S1-02-export_atl-ica-GRP04_20261220_anouar.txt) contient les commandes et résultats sur les fichiers versionnés. L'export a été contrôlé pour la chaîne, les signatures de CSR et CRL, la correspondance des clés publiques et le contenu du fichier de chaîne.

Pour répéter la vérification de chaîne depuis la racine du dépôt, exécuter la commande suivante.

```bash
openssl verify -CAfile pki/public/root.cert.pem -crl_check -CRLfile pki/crl/root.crl.pem pki/issued/issuing.cert.pem
```

Renouveler les CRL avant leurs échéances. La distribution de confiance et les certificats de serveurs relèvent de la suite AN-02.

## Certificat du WebGUI VPN

L'émettrice a signé le [certificat public WebGUI](issued/atl-vpn.cert.pem) le 27 décembre 2026, numéro de série `2001`. Sur `morgoth`, la clé publique correspond à la CSR et la chaîne est valide pour l'usage TLS serveur, le nom `atl-vpn-GRP04.grp04.atlaslog.local` et l'adresse `10.100.0.2`. La [capture de signature](../evidence/P1/P1-S1-03-vpn_atl-ica-GRP04_20261227_anouar.png) couvre le volet VPN de P1-S1-03. L'installation sur le WebGUI et la vérification du certificat servi restent à confirmer. Le certificat web et celui de PostgreSQL sont en attente de leurs CSR.

## Révocation et sauvegardes

La révocation du certificat de test a été démontrée dans la VM puis reproduite sur les fichiers exportés dans le dépôt. La CRL versionnée contient désormais cette révocation. Le [rapport de révocation](../evidence/P1/P1-S1-05-export_atl-ica-GRP04_20261220_anouar.txt) consigne le rejet attendu avec error 23 et la validité du certificat émettrice. Le contrôle positif du vrai certificat web reste à effectuer.

Les sauvegardes chiffrées de l'émettrice et de la racine actualisée ont passé le test de déchiffrement et de lecture de l'archive. Ceci ne constitue pas une restauration complète. Le [manifeste SHA-256](backup-checksums.sha256) contient leurs empreintes relevées dans les résultats fournis par Anouar.

La sauvegarde émettrice du 27 décembre sur ZALS-BACKUP inclut l'état de la CA après la signature du certificat VPN. La [capture du contrôle](../evidence/P1/P1-S1-02-backup_atl-ica-GRP04_20261227_anouar.png) montre le déchiffrement, la lecture de l'index et du fichier de série dans l'archive et son empreinte SHA-256.

Retenir `rca-backup-20261220-v2.tar.gz.enc` pour la racine. Le fichier du même jour sans suffixe v2 a échoué à la lecture et reste non validé. Les archives demeurent sur ZALS-BACKUP, hors Git. Mettre les sauvegardes à jour après les opérations modifiant la base CA. Les deux arborescences sont maintenant illustrées dans evidence/P1, émettrice le 20 décembre et racine le 21 décembre, sans contenu de clé. Relecture Louki encore attendue.
