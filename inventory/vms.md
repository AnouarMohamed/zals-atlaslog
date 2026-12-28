# Inventaire des VM

Chaque propriétaire ajoute ses VM et actualise leur état après un changement.

## VM d'Anouar, relevé du 20 décembre et actualisation du client le 21 décembre 2026

| VM | Rôle | Hôte | OS affiché | vCPU | RAM | Disque | Réseau de préparation | État | Snapshot | Date |
|---|---|---|---|---|---|---|---|---|---|---|
| atl-rca-GRP04 | AC racine | PC-ANOUAR | Ubuntu 24.04.3 LTS, dernier relevé invité du 16 décembre | 1 | 2048 Mio | 8 Gio | aucune carte réseau | arrêtée | aucun snapshot libvirt déclaré | 2026-12-20 |
| atl-ica-GRP04 | AC émettrice | PC-ANOUAR | Ubuntu 24.04.5 LTS, noyau 6.8.0-155-generic | 1 | 2200 Mio | 8 Gio | aucune carte réseau | allumée hors ligne, certificat et révocation de test vérifiés | aucun snapshot libvirt déclaré | 2026-12-20 |
| ubuntu24.04 (hostname atl-cli-GRP04) | client de test | PC-ANOUAR | Ubuntu 24.04.5 LTS, noyau 6.8.0-155-generic | 4 | 4096 Mio | 25 Gio | NAT libvirt default, MAC 52:54:00:b2:d3:fa ; IP de préparation 192.168.122.99/24 | allumée, SSH par clé après redémarrage ; VPN non encore validé | 20261209-J0-installation-propre | 2026-12-21 |

Source du relevé, [rapport KVM du 20 décembre](../evidence/P4/P4-S2-01_PC-ANOUAR_20261220_anouar.txt). Les tailles ci-dessus sont les capacités virtuelles, distinctes de l'espace libre dans les invités. Les noms des disques système hérités, dont ubuntu24.04-2.qcow2 pour la racine, sont conservés.

La mémoire des CA dépasse les 512 Mio du tableau cible. Le client utilise 4 vCPU, 4 Gio et 25 Gio, contre 1 vCPU, 2 Go et 20 Go dans le plan initial. Ces allocations proviennent du relevé hyperviseur du 20 décembre, sans redimensionnement automatique ni nouveau relevé de capacité le 21. Hostname, noyau, IP et état du client actualisés avec les échanges et [l’export après redémarrage](../evidence/P2/P2-S1-02-postboot-verifications_atl-cli-GRP04_20261221_anouar.txt) du 21 décembre. Le nom libvirt ubuntu24.04 est conservé. Les états des CA restent ceux de leur relevé daté, pas un nouveau contrôle du 21.

### Autres VM présentes sur PC-ANOUAR

| Nom libvirt | État au relevé | Classement |
|---|---|---|
| atl-cloud-GRP01 | arrêtée | rôle et rattachement au projet à confirmer, ancien numéro de groupe dans le nom |
| kali | arrêtée | laboratoire supplémentaire, rattachement au projet à confirmer |
| tpt-metasploitable | arrêtée | laboratoire supplémentaire, rattachement au projet à confirmer |

Ces VM sont signalées pour rapprocher l'inventaire de la bibliothèque réelle. Aucune suppression ni modification effectuée.

## Inventaire partagé

| VM              | Rôle                                | PC hôte  |                          OS et version |      vCPU |       RAM |    Disque | Zone                    | Adresse                                                                                                                             | État    | Snapshot courant | Date       |
| --------------- | ----------------------------------- | -------- | -------------------------------------: | --------: | --------: | --------: | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------- | ---------------- | ---------- |
| atl-vpn-GRP04 | pare-feu / passerelle VPN WireGuard | PC-LOUKI | OPNsense 26.7.11p3-amd64, affiché dans la capture | à relever | à relever | à relever | WAN / MGMT / PROD / DMZ / EXT | WAN em0, 10.0.0.23/27 via 10.0.0.1. LAN em1, 10.100.0.2/27. WG_MGMT wg0, 10.100.10.1/27. WG_PROD wg1, 10.100.0.33/27. WG_DMZ wg2, 10.100.0.65/27. WG_EXT wg3, 10.100.0.161/27. em2 et em3 non attribuées | allumée dans la capture | à relever | 2026-12-20 |
| atl-siem-GRP04  | serveur SIEM                        | PC-LOUKI | Ubuntu 24.04.5 LTS (6.8.0-155-generic) | à relever | à relever | à relever | MGMT (`VMnet2`)         | `ens33` : 10.100.0.3/27                                                                                                             | allumée | à relever        | 2026-12-20 |
| atl-admin-GRP04 | poste d'administration (remplacé)   | PC-LOUKI |                              à relever | à relever | à relever | à relever | MGMT (`VMnet2`)         | 10.100.0.4/27                                                                                                                       | allumée | à relever        | 2026-12-20 |
| atl-web-GRP04 | nginx et application | PC-ANOUAR | Ubuntu Server 24.04.5 LTS | 1 | 1 Gio | 15 Gio | DMZ / NAT de préparation | wg0 10.100.0.66/27, NAT libvirt 192.168.122.49, Tailscale 100.66.160.42 | allumée, nginx TLS et app P3 actifs, handshake WG_DMZ observé dans le relevé de 16:37 UTC | — | 2026-12-27 |
| atl-db-GRP04 | PostgreSQL 16 | PC-ANOUAR | Ubuntu Server 24.04.5 LTS | 1 | 1 Gio | 20 Gio + 10 Gio LUKS2 | DMZ / NAT de préparation | wg0 10.100.0.67/27, NAT libvirt 192.168.122.78, Tailscale 100.71.74.50 | allumée, PostgreSQL TLS sur 10.100.0.67:5432, handshake WG_DMZ observé dans le relevé de 16:37 UTC | — | 2026-12-27 |
| atl-dc-GRP04 | contrôleur de domaine AD / DNS / NTP | PC-SOUFIANE | Windows Server 2025 (évaluation) | 4 | 8 Gio | 60 Gio (NVMe) | PROD | wg-prod 10.100.0.34/27 ; écoute DNS sur 10.100.0.34 seulement | DC promu et durci (GPO, pare-feu, PingCastle 45→35), éteint lors du snapshot | 20261221-J1-dc-avant-promotion ; 20261228-J6-dc-apres-durcissement (ne jamais restaurer) | 2026-12-28 |
