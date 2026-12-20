# Inventaire des VM

Chaque propriétaire ajoute ses VM et actualise leur état après un changement.

| VM | Rôle | PC hôte | OS et version | vCPU | RAM | Disque | Zone | Adresse | État | Snapshot courant | Date |
|---|---|---|---:|---:|---:|---:|---|---|---|---|---|
| atl-cli (provisoire) | client de test | PC-ANOUAR | Ubuntu Server 24.04 | 4 | 4 Go | 25 Go | EXT à configurer | NAT : 192.168.122.99 | allumée | 20261209-J0-installation-propre | 2026-12-09 |
| atl-vpn-GRP04 | pare-feu / passerelle VPN WireGuard | PC-LOUKI | OPNsense 26.7.11p1 (amd64) | à relever | à relever | à relever | WAN / MGMT / PROD / DMZ | LAN `em1` : 10.100.0.2/27 ; OPT1 `em2` : 10.100.0.33/27 ; OPT2 `em3` : 10.100.0.65/27 ; WAN `em0` : 172.16.3.222/22 (au 2026-12-14) | allumée | à relever | 2026-12-20 |
| atl-siem-GRP04 | serveur SIEM | PC-LOUKI | Ubuntu 24.04.5 LTS (6.8.0-155-generic) | à relever | à relever | à relever | MGMT (`VMnet2`) | `ens33` : 10.100.0.3/27 | allumée | à relever | 2026-12-20 |
| atl-admin-GRP04 | poste d'administration (remplacé) | PC-LOUKI | à relever | à relever | à relever | à relever | MGMT (`VMnet2`) | 10.100.0.4/27 | allumée | à relever | 2026-12-20 |

Nom actuel de la VM dans libvirt : `ubuntu24.04` ; nom de l'hôte invité : `atl-cli`. Les deux seront renommés `atl-cli-{{GRPnn}}` après attribution du numéro officiel. Dimensionnement réel retenu par Anouar : 4 vCPU, 4 Go, 25 Go ; le plan initial indiquait 1 vCPU, 2 Go, 20 Go.