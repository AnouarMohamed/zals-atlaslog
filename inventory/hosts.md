# Inventaire des PC

Une ligne par membre, relue par Anouar. Ajouter le réseau NAT utilisé sur chaque PC sous le tableau.

| PC             | Membre                    | OS                                  | CPU logiques |      RAM | Disque libre | Virtualisation                                    | Hyperviseur et version    | Date       |
| -------------- | ------------------------- | ----------------------------------- | -----------: | -------: | -----------: | ------------------------------------------------- | ------------------------- | ---------- |
| PC-LOUKI (LX0) | Abdel-hamid Mahamat Louki | Windows 11 Professionnel 10.0.26300 |            8 | 15,76 Go |     88,42 Go | VBS/HVCI actif (Hyper-V désactivé, Host VBS Mode) | VMware Workstation 26.5.0 | 2026-12-20 |
## Réseaux NAT des postes

| PC             | Hyperviseur                   | Réseau NAT                                                   | Passerelle et DNS | Date       |
| -------------- | ----------------------------- | ------------------------------------------------------------ | ----------------- | ---------- |
| PC-LOUKI (LX0) | VMware Workstation Pro 26.5.0 | VMnet8 : 192.168.73.0/24 (DHCP .128–.254, hôte 192.168.73.1) | 192.168.73.2      | 2026-12-20 |
> Détails `PC-LOUKI (LX0)` : CPU Intel Core i7-10510U @ 1.80 GHz (4 cœurs / 8 logiques), disque `C:` de 475,76 Go (185 Go libres sur la capture `P0-01-01` du 2026-12-14 ; 88,42 Go libres au 2026-12-20). Réseaux isolés AtlasLog sans carte hôte ni DHCP : `VMnet2` (`10.100.0.0/27`), `VMnet3` (`10.100.0.32/27`), `VMnet4` (`10.100.0.64/27`). `VMnet1` (`192.168.80.0/24`, Host-only par défaut) et `VMnet10` (`10.10.0.0/27`, autre projet local) ne sont pas utilisés par AtlasLog.

