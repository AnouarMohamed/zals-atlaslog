# Support de transfert public pour la PKI KVM

- Anouar dispose d'une seule clé USB, dédiée à la sauvegarde chiffrée sous le label ZALS-BACKUP.
- Adaptation retenue pour poursuivre le laboratoire, utiliser un petit disque virtuel de transfert pour les CSR, certificats, CRL et configurations publiques. Mise en œuvre et tests à effectuer.
- Attacher ce disque à une seule VM à la fois et le démonter avant chaque transfert. Les VM de CA restent sans interface réseau après leur préparation.
- Conserver les clés privées dans leur VM respective. Utiliser la clé USB dédiée pour les sauvegardes chiffrées.
- Cette adaptation remplace la seconde clé USB prévue par P1 §6.1 pour les échanges publics. Elle ne constitue pas une validation pédagogique supplémentaire, et doit être signalée dans le rapport.
- Préparation suivante, créer atl-ica-GRP04 depuis l'ISO Ubuntu Server 24.04.3 déjà présente. Installation prévue via console série, avec 1 vCPU, 8 Go de disque et 2 Go de RAM temporairement, au lieu des 512 Mo indiqués dans le tableau cible. Ajustement final à vérifier après installation.
