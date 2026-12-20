# Inventaire des VM

Chaque propriétaire ajoute ses VM et actualise leur état après un changement.

## AC émettrice d'Anouar, relevé du 20 décembre 2026

| VM | Rôle | Hôte | OS affiché | vCPU | RAM | Disque | Réseau de préparation | État | Snapshot | Date |
|---|---|---|---|---|---|---|---|---|---|---|
| atl-ica-GRP04 | AC émettrice | PC-ANOUAR | Ubuntu 24.04.5 LTS, noyau 6.8.0-155-generic | à relever | à relever | 8 Go | aucune carte réseau, ancienne IP de préparation 192.168.122.5 retirée avec la NIC | allumée hors ligne, certificat et CRL initiale vérifiés | à relever | 2026-12-20 |

## Inventaire partagé

| VM              | Rôle                                | PC hôte  |                          OS et version |      vCPU |       RAM |    Disque | Zone                    | Adresse                                                                                                                             | État    | Snapshot courant | Date       |
| --------------- | ----------------------------------- | -------- | -------------------------------------: | --------: | --------: | --------: | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------- | ---------------- | ---------- |
| atl-vpn-GRP04   | pare-feu / passerelle VPN WireGuard | PC-LOUKI |             OPNsense 26.7.11p1 (amd64) | à relever | à relever | à relever | WAN / MGMT / PROD / DMZ | LAN `em1` : 10.100.0.2/27 ; OPT1 `em2` : 10.100.0.33/27 ; OPT2 `em3` : 10.100.0.65/27 ; WAN `em0` : 172.16.3.222/22 (au 2026-12-14) | allumée | à relever        | 2026-12-20 |
| atl-siem-GRP04  | serveur SIEM                        | PC-LOUKI | Ubuntu 24.04.5 LTS (6.8.0-155-generic) | à relever | à relever | à relever | MGMT (`VMnet2`)         | `ens33` : 10.100.0.3/27                                                                                                             | allumée | à relever        | 2026-12-20 |
| atl-admin-GRP04 | poste d'administration (remplacé)   | PC-LOUKI |                              à relever | à relever | à relever | à relever | MGMT (`VMnet2`)         | 10.100.0.4/27                                                                                                                       | allumée | à relever        | 2026-12-20 |
