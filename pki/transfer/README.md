# Transfert public entre les CA KVM

L'image locale `pki/atlaslog-pki-transfer.img` est un disque brut FAT16 de 64 Mio, label ZALS-PKI, sans table de partitions. Elle est exclue de Git. Les configurations publiques servent de contenu initial.

Pour créer une nouvelle image depuis la racine du dépôt, avec dosfstools et mtools installés et un nom de fichier encore inutilisé, exécuter les commandes suivantes.

```bash
mkfs.vfat -C -F 16 -n ZALS-PKI pki/atlaslog-pki-transfer.img 65536
mcopy -i pki/atlaslog-pki-transfer.img pki/openssl/openssl-root.cnf ::/
mcopy -i pki/atlaslog-pki-transfer.img pki/openssl/openssl-issuing.cnf ::/
fsck.fat -n pki/atlaslog-pki-transfer.img
```

Copier l'image une seule fois dans le stockage libvirt puis utiliser cette copie pour les échanges. Éviter de remplacer la copie libvirt par le modèle initial après y avoir écrit une CSR ou un certificat.

Attacher le disque à une seule CA à la fois, comme vdb libre, et le monter directement sur `/dev/vdb` dans l'invité. Après les copies, synchroniser, démonter et détacher le disque avant de l'attacher à l'autre CA.

Y transférer uniquement les CSR, certificats, CRL et configurations publiques. Conserver les clés privées dans les VM et les sauvegardes chiffrées sur le support de sauvegarde dédié.
