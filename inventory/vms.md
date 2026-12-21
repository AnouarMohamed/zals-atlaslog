# Inventaire des VM

Chaque propriétaire ajoute ses VM et actualise leur état après un changement.

## AC émettrice d'Anouar, relevé du 20 décembre 2026

| VM | Rôle | Hôte | OS affiché | vCPU | RAM | Disque | Réseau de préparation | État | Snapshot | Date |
|---|---|---|---|---|---|---|---|---|---|---|
| atl-ica-GRP04 | AC émettrice | PC-ANOUAR | Ubuntu 24.04.5 LTS, noyau 6.8.0-155-generic | à relever | à relever | 8 Go | aucune carte réseau, ancienne IP de préparation 192.168.122.5 retirée avec la NIC | allumée hors ligne, certificat et CRL initiale vérifiés | à relever | 2026-12-20 |

## Inventaire partagé

| VM              | Rôle                                | PC hôte  |                          OS et version |      vCPU |       RAM |    Disque | Zone                    | Adresse                                                                                                                             | État    | Snapshot courant | Date       |
| --------------- | ----------------------------------- | -------- | -------------------------------------: | --------: | --------: | --------: | ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ------- | ---------------- | ---------- |
| atl-vpn-GRP04 | pare-feu / passerelle VPN WireGuard | PC-LOUKI | OPNsense 26.7.11p3-amd64, affiché dans la capture | à relever | à relever | à relever | WAN / MGMT / PROD / DMZ / EXT | WAN em0, 10.0.0.23/27 via 10.0.0.1. LAN em1, 10.100.0.2/27. WG_MGMT wg0, 10.100.10.1/27. WG_PROD wg1, 10.100.0.33/27. WG_DMZ wg2, 10.100.0.65/27. WG_EXT wg3, 10.100.0.161/27. em2 et em3 non attribuées | allumée dans la capture | à relever | 2026-12-20 |
| atl-siem-GRP04  | serveur SIEM                        | PC-LOUKI | Ubuntu 24.04.5 LTS (6.8.0-155-generic) | à relever | à relever | à relever | MGMT (`VMnet2`)         | `ens33` : 10.100.0.3/27                                                                                                             | allumée | à relever        | 2026-12-20 |
| atl-admin-GRP04 | poste d'administration (remplacé)   | PC-LOUKI |                              à relever | à relever | à relever | à relever | MGMT (`VMnet2`)         | 10.100.0.4/27                                                                                                                       | allumée | à relever        | 2026-12-20 |
