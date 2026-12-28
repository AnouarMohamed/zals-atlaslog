# Inventaire des PC

Une ligne par membre, relue par Anouar. Ajouter le réseau NAT utilisé sur chaque PC sous le tableau.

| PC             | Membre                    | OS                                  | CPU logiques |      RAM | Disque libre | Virtualisation                                    | Hyperviseur et version    | Date       |
| -------------- | ------------------------- | ----------------------------------- | -----------: | -------: | -----------: | ------------------------------------------------- | ------------------------- | ---------- |
| PC-ANOUAR (morgoth) | Anouar Mohamed | Fedora Linux 43 | 8 | 31 Gio affichés | 83 Gio disponibles sur /home | Intel VT-x ; KVM/QEMU relevé le 20 décembre | QEMU 10.1.5, libvirt 11.6.0, relevé du 20 décembre | 2026-12-21 |
| PC-LOUKI (LX0) | Abdel-hamid Mahamat Louki | Windows 11 Professionnel 10.0.26300 |            8 | 15,76 Go |     88,42 Go | VBS/HVCI actif (Hyper-V désactivé, Host VBS Mode) | VMware Workstation 26.5.0 | 2026-12-20 |
| PC-ZAKARIA | Zakaria | Windows 11 Home 10.0.26300 | 8 | 7,70 Go | 289,06 Go | Hyperviseur actif, VirtualizationFirmwareEnabled=False, démarrage VM à vérifier | VMware Workstation 26.0.1 build 25688693 | 2026-12-21 |

## Réseaux NAT des postes

| PC             | Hyperviseur                   | Réseau NAT                                                   | Passerelle et DNS | Date       |
| -------------- | ----------------------------- | ------------------------------------------------------------ | ----------------- | ---------- |
| PC-ANOUAR (morgoth) | KVM/QEMU avec libvirt | default, 192.168.122.0/24, pont virbr0 | passerelle 192.168.122.1, DNS à confirmer | 2026-12-20 |
| PC-LOUKI (LX0) | VMware Workstation Pro 26.5.0 | VMnet8 : 192.168.73.0/24 (DHCP .128–.254, hôte 192.168.73.1) | 192.168.73.2      | 2026-12-20 |
| PC-ZAKARIA | VMware Workstation 26.0.1 | VMnet8 192.168.144.0/24 (hôte 192.168.144.1) | Passerelle 192.168.144.2, DNS à vérifier | 2026-12-21 |

> Détails `PC-LOUKI (LX0)` : CPU Intel Core i7-10510U @ 1.80 GHz (4 cœurs / 8 logiques), disque `C:` de 475,76 Go (185 Go libres sur la capture `P0-01-01` du 2026-12-14 ; 88,42 Go libres au 2026-12-20). Réseaux isolés AtlasLog sans carte hôte ni DHCP : `VMnet2` (`10.100.0.0/27`), `VMnet3` (`10.100.0.32/27`), `VMnet4` (`10.100.0.64/27`). `VMnet1` (`192.168.80.0/24`, Host-only par défaut) et `VMnet10` (`10.10.0.0/27`, autre projet local) ne sont pas utilisés par AtlasLog.

PC-ANOUAR, capture matérielle du 21 décembre, Intel Core i7-8650U @ 1.90 GHz, huit CPU logiques, VT-x, mémoire 31 Gio et volume /home de 475 Gio dont 83 Gio libres. Les versions de l'hyperviseur et l'état des VM sont documentés séparément dans la capture et le relevé originaux du 20 décembre, importés depuis la branche d'inventaire sans modification. Les ressources matérielles et les états des VM n'ont donc pas tous le même horodatage. Voir [l'index des preuves](../evidence/INDEX.md).

