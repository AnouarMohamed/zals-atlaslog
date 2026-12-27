# LO-02 — WireGuard (`atl-wg-*` / `WG_EXT`) : preuves partielles

## Périmètre

| Champ | Valeur |
| :--- | :--- |
| Équipement | `atl-vpn-GRP04` (`10.100.0.2`) |
| Date | 2026-12-27 |
| Responsable | Abdel-hamid Mahamat Louki (`louki-abdelhamid`) |
| Relecteur | Anouar Mohamed — relecture en attente |
| Statut `LO-02` | **Partiel** — handshakes et pings capturés ; capture Wireshark (`P1-S3-04`) **à compléter** |

## Instances et interfaces WireGuard

Capture [P1-S3-01 — Instances et interfaces WireGuard](../../evidence/P1/P1-S3-01_instances-interfaces-wg_20261227_louki.png) : page `VPN: WireGuard`, « Activer WireGuard » coché, 4 instances actives.

| Nom | Instance | Port d'écoute | Adresse du tunnel | Homologues |
| :--- | :---: | :---: | :--- | :--- |
| `atl-wg-mgmt` | `wg0` | `51820` | `10.100.10.1/27` | — |
| `atl-wg-prod` | `wg1` | `51821` | `10.100.0.33/27` | `atl-dc-GRP04` |
| `atl-wg-dmz` | `wg2` | `51822` | `10.100.0.65/27` | `atl-db-GRP04`, `atl-web-GRP04` |
| `atl-wg-ext` (`WG_EXT`) | `wg3` | `51823` | `10.100.0.161/27` | `atl-cli-GRP04` |

Les adresses de tunnel observées correspondent aux [Valeurs de référence](../01-Architecture/Valeurs-de-reference.md) (l'écart historique sur `WG_PROD`/`WG_DMZ` avait été signalé dans [Preuves OPNsense P1-01-01](Preuves-OPNsense-P1-01-01.md)).

## Handshakes des 4 peers

Capture [P1-S3-02 — Handshake des 4 peers](../../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) : page `VPN: WireGuard: Statut`, 8 lignes (4 interfaces et 4 peers), tous les peers avec un handshake récent.

| Interface | Peer | Endpoint | Âge du handshake | Envoyé | Reçu |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `wg3` | `atl-cli-GRP04` | `100.80.154.13:51823` | 52 s | **1.82 GB** | **138.04 MB** |
| `wg0` / `wg1` | `atl-dc-GRP04` | `100.79.226.79:51820` | 5 s | 23.65 MB | 2.71 MB |
| `wg2` | `atl-web-GRP04` | `100.66.160.42:55395` | 99 s | 65.11 MB | 3.34 MB |
| `wg2` | `atl-db-GRP04` | `100.71.74.50:52465` | 106 s | 23.91 MB | 468.01 KB |

Les endpoints des peers sont des adresses Tailscale (`100.x`), ce qui confirme l'usage de Tailscale comme transport. Les `AllowedIPs` annoncés (`10.100.0.162/32` pour `atl-cli`, `10.100.0.34/32` pour `atl-dc`) sont conformes aux [Valeurs de référence](../01-Architecture/Valeurs-de-reference.md) ; ils ne sont pas affichés dans la capture. L'adresse Tailscale propre à l'OPNsense (`100.82.28.102`) n'apparaît pas non plus dans les captures.

## Tests de connectivité inter-postes

Capture [P1-S3-03 — Ping inter-postes](../../evidence/P1/P1-S3-03_ping-inter-postes_20261227_louki.png) : exécutée depuis `atl-admin-GRP04` (`louki-abdelhamid@atl-admin-GRP04`).

| Commande | Résultat | Perte | RTT moyen |
| :--- | :--- | :---: | :---: |
| `ping -c 4 10.100.0.34` (`atl-dc-GRP04`) | 4 paquets reçus sur 4 | 0 % | 33.755 ms |
| `ping -c 4 10.100.0.66` (`atl-web-GRP04`) | 3 paquets reçus sur 4 | **25 %** | 64.813 ms |

La cible `atl-web-GRP04` présente donc une perte ponctuelle de 25 % sur ce test ; un contrôle complémentaire est utile avant clôture.

## Limites et points à compléter

- **Capture Wireshark du trafic chiffré non réalisée** : `P1-S3-04` dans le suivi du responsable — **à compléter**. Aucune preuve de trafic chiffré (aucun ICMP en clair) n'est donc encore archivée pour `LO-02`.
- **Pings non archivés** : les tests `ping` vers `10.100.0.3` et `ping -S 10.100.0.161 10.100.0.162` évoqués dans la synthèse ne figurent pas dans les captures déposées.
- **Numérotation** : le playbook prévoit `P1-S3-02` pour le ping, `P1-S3-03` pour Wireshark et `P1-S3-04` pour la vue OPNsense ; les captures du 27/12 suivent un autre ordre (`P1-S3-01` instances, `P1-S3-02` handshakes, `P1-S3-03` pings). Les fichiers du 21/12 (`P1-S3-01_atl-vpn-GRP04_20261221_louki.png`, `P1-S3-01_02_atl-vpn-GRP04_20261221_louki.png`, `P1-S3-02_atl-vpn-GRP04_20261221_louki.png`) sont conservés.
- **Statut `LO-02`** : **partiel** — handshakes des 4 peers et pings inter-postes documentés ; Wireshark à capturer et relecture Anouar en attente.
