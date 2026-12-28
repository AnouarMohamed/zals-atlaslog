# Services du client atl-cli-GRP04

Relevé intermédiaire du 21 décembre 2026 à 13:14:02 UTC : [ports, services actifs et démarrage](../../evidence/P2/P2-S3-02-partiel_atl-cli-GRP04_20261221_anouar.txt). Les captures correspondantes sont liées dans evidence/INDEX.md. Le relevé indique 21 services actifs et 49 unités service activées au démarrage ; ces deux nombres ne décrivent pas le même état.

Relevé après redémarrage du 21 décembre à 15:15:13 UTC : [export courant](../../evidence/P2/P2-S1-02-postboot-verifications_atl-cli-GRP04_20261221_anouar.txt). Il montre 19 services running et 46 unités service enabled ; les états oneshot et timers ne se déduisent pas du seul nombre running. Audit et nftables ont des captures postboot séparées. Les décisions encore en attente ci-dessous restent ouvertes ; cette collecte ne les clôture pas.

| Service | Utile ? | Décision | Justification / état |
|---|---|---|---|
| ssh | oui | garder | Administration par clé, test de connexion réussi dans les sorties transmises. Écoute TCP 22 IPv4/IPv6 ; accès temporaire depuis l’hôte Fedora filtré par nftables. Restriction finale à atl-admin en attente du VPN. |
| nftables | oui | garder | Pare-feu local activé. Règles vérifiées dans les sorties transmises ; service oneshot absent de la liste des services running. Sortie réseau encore permissive pendant la préparation. |
| auditd, rsyslog, systemd-journald | oui | garder | Audit et journaux. Six règles audit chargées d’après les sorties transmises ; collecte distante à finaliser avec l’équipe. |
| chrony | oui | garder | Synchronisation de l’horloge. Le port UDP 323 observé est limité à loopback ; serveur de temps final à confirmer. |
| systemd-networkd, systemd-resolved, networkd-dispatcher | oui | garder | Réseau de préparation DHCP et résolution. UDP 68 sur enp1s0, DNS TCP/UDP 53 sur loopback. |
| cron, unattended-upgrades | oui | garder | Tâches régulières et correctifs de sécurité. |
| postfix | oui, rapports locaux | garder sur loopback | AIDE utilise les rapports locaux. TCP 25 sur 127.0.0.1 et ::1 ; bannière sans nom du logiciel ni OS vérifiée dans les sorties transmises. |
| qemu-guest-agent | oui | garder | Intégration avec l’hyperviseur KVM/QEMU utilisé sur Fedora. |
| dbus, polkit, systemd-udevd, systemd-logind, user@1000, getty@tty1 | oui | garder | Bus système, autorisations, périphériques et sessions ; conserver la console de récupération. |
| ModemManager | non dans cette configuration | désactivé et arrêté | Client connecté par Ethernet virtuel ; absence de besoin modem. État confirmé dans les sorties transmises. |
| multipathd.service et multipathd.socket | non | désactivés et arrêtés | lsblk indique un disque vda avec LVM ; multipath -ll ne retourne aucun périphérique. État confirmé dans les sorties transmises. |
| udisks2 | non dans la préparation actuelle | désactivation confirmée après le relevé | Client avec disque virtuel et transferts par SSH. Anouar confirme inactive/disabled ; nouvelle capture après désactivation à collecter. |
| fwupd, upower | à examiner | décision en attente | Services actifs ; utilité dans cette VM à examiner. |
| snapd et unités associées | aucun snap installé | service et socket masqués après le relevé | snap list indique qu’aucun snap n’est installé. Anouar transmet service/socket inactive et masked, seeded disabled. Les autres unités associées restent à examiner si nécessaire. Choix du navigateur des preuves HTTPS à organiser. |
| apport | non | désactivation confirmée après le relevé | Désactivation demandée pour les rapports de plantage ; Anouar confirme le contrôle, sans nouvelle capture collectée. |
| open-vm-tools, vgauth | à examiner | décision en attente | Unités activées, adaptées à VMware ; vérifier les dépendances avant suppression ou désactivation sur cette VM KVM. |
| open-iscsi et autres unités de démarrage | à examiner | revue restante | La présence parmi les unités enabled ne suffit pas à conclure qu’un service tourne. Examiner les besoins et dépendances avant modification. |

## Limites de validation

- La liste des services actifs avant désactivation existe dans les échanges, mais aucun inventaire complet des ports avant modification n’a été collecté. Ne pas recréer artificiellement cet état.
- Ce tableau est une revue en cours, pas une clôture de P2-S3. Les décisions en attente nécessitent des vérifications sur la VM.
- WireGuard est installé mais le tunnel et sa politique finale ne sont pas encore validés. Ne pas désactiver le réseau NAT de préparation ou l’accès SSH de l’hôte avant test du chemin d’administration final.
- Relecture Louki en attente.
