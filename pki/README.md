# PKI GRP04

## Fichiers publics exportés le 20 décembre 2026

| Fichier | Contenu |
|---|---|
| `public/root.cert.pem` | Certificat racine AtlasLog Root CA GRP04 |
| `issued/issuing.cert.pem` | Certificat AtlasLog Issuing CA GRP04 signé par la racine |
| `public/ca-chain.cert.pem` | Certificat émettrice suivi du certificat racine |
| `csr/issuing.csr.pem` | Demande de signature de l'émettrice |
| `crl/root.crl.pem` | CRL racine, prochaine mise à jour le 14 juin 2027 à 20 h 32 min 29 s UTC |
| `crl/issuing.crl.pem` | CRL émettrice, prochaine mise à jour le 19 janvier 2027 à 17 h 59 min 19 s UTC |

Les clés privées restent dans les VM hors ligne. Les sauvegardes chiffrées restent sur le support dédié et sont exclues du dépôt. Le fonctionnement des échanges publics est décrit dans [transfer/README.md](transfer/README.md).

## Vérifications de l'export

Le [rapport de contrôle](../evidence/P1/P1-S1-02-export_atl-ica-GRP04_20261220_anouar.txt) contient les commandes et résultats sur les fichiers versionnés. L'export a été contrôlé pour la chaîne, les signatures de CSR et CRL, la correspondance des clés publiques et le contenu du fichier de chaîne.

Pour répéter la vérification de chaîne depuis la racine du dépôt, exécuter la commande suivante.

```bash
openssl verify -CAfile pki/public/root.cert.pem -crl_check -CRLfile pki/crl/root.crl.pem pki/issued/issuing.cert.pem
```

Renouveler les CRL avant leurs échéances. La distribution de confiance et les certificats de serveurs relèvent de la suite AN-02.

## Sauvegardes initiales

La révocation du certificat de test a été démontrée dans la VM après l'export public initial. La CRL émettrice actuellement versionnée précède cette révocation, son remplacement par la version actualisée reste à effectuer. La sauvegarde émettrice initiale précède également ce test et devra être actualisée après les opérations restantes.

Les sauvegardes chiffrées de l'émettrice et de la racine actualisée ont passé le test de déchiffrement et de lecture de l'archive. Ceci ne constitue pas une restauration complète. Le [manifeste SHA-256](backup-checksums.sha256) contient leurs empreintes relevées dans les résultats fournis par Anouar.

Retenir `rca-backup-20261220-v2.tar.gz.enc` pour la racine. Le fichier du même jour sans suffixe v2 a échoué à la lecture et reste non validé. Les archives demeurent sur ZALS-BACKUP, hors Git. Mettre les sauvegardes à jour après les opérations modifiant la base CA. Les captures d'arborescence et la relecture de Louki restent à compléter pour la clôture.
