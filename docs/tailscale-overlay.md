# Réseau Overlay Tailscale — Interconnexion WireGuard (`atl-vpn-GRP04`)

- **Projet** : `zals-atlaslog` (GRP04)
- **Date** : 2026-12-27
- **Responsable** : Abdel-hamid Mahamat Louki (`louki-abdelhamid`)
- **Relecteur** : Anouar Mohamed — relecture en attente

## 1. Objectif

Utiliser **Tailscale** comme couche d'interconnexion (overlay) entre les postes distants des membres du groupe (`atl-cli-GRP04`, `atl-dc-GRP04`, `atl-web-GRP04`, `atl-db-GRP04`) et la passerelle OPNsense **`atl-vpn-GRP04`**, afin de transporter les tunnels **WireGuard** (`UDP 51820–51823`) sans dépendre d'une IP publique fixe ni d'une redirection de port box/routeur.

L'usage de l'overlay est corroboré par les captures WireGuard du 27/12/2026 ([P1-S3-01](../evidence/P1/P1-S3-01_instances-interfaces-wg_20261227_louki.png), [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png)) : les endpoints des 4 peers sont des adresses Tailscale (`100.x`) et les handshakes sont actifs. Voir [Preuves LO-02 — WireGuard](02-Playbook/Preuves-LO-02-WireGuard.md).

## 2. Inventaire des nœuds Tailscale

| Équipement | Rôle | IP Tailscale | IP tunnel WireGuard | Port UDP WG | OS | Source / preuve |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `atl-vpn-GRP04` | Passerelle OPNsense (plugin Tailscale, page traduite « Échelle de la queue ») | `100.82.28.102` | `10.100.0.161/27` (`wg3`) et instances `wg0`–`wg3` | `51820–51823` | FreeBSD | IP Tailscale déclarée par le responsable, non visible sur `P1-TS-01` |
| `atl-cli-GRP04` | Client externe (Anouar) | `100.80.154.13` | `10.100.0.162/32` (`wg3`) | `51823` | Linux | [P1-TS-01](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png), [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) |
| `atl-dc-GRP04` | Contrôleur de domaine (Soufiane) | `100.79.226.79` | `10.100.0.34/32` (`wg1`) | `51820/51821` | Windows | [P1-TS-01](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png), [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) |
| `atl-web-GRP04` | Serveur web (Zakaria) | `100.66.160.42` | `10.100.0.66/32` (`wg2`) | `51822` | Linux | [P1-TS-01](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png), [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) |
| `atl-db-GRP04` | Base PostgreSQL (Zakaria) | `100.71.74.50` | `10.100.0.67/32` (`wg2`) | `51822` | Linux | [P1-TS-01](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png), [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) |

Les adresses tunnel et les rôles sont ceux des [Valeurs de référence](01-Architecture/Valeurs-de-reference.md) et de l'inventaire [VM](../inventory/vms.md). Le DNS Tailscale observé est `*.tailb0ba08.ts.net`.

## 3. Vérifications de connectivité

Sur `atl-vpn-GRP04` :

```sh
tailscale status
tailscale ping 100.80.154.13
```

### Constat vérifié

- **P1-TS-01** — capture [Statut Tailscale OPNsense](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png) : page `VPN: Échelle de la queue: Statut`, onglet `Homologues`. Elle liste 4 homologues avec leur IP Tailscale et leur OS : `atl-cli-grp04` (`100.80.154.13`, linux), `atl-db-grp04` (`100.71.74.50`, linux), `atl-web-grp04` (`100.66.160.42`, linux), `atl-dc-grp04` (`100.79.226.79`, windows).
- La capture `P1-TS-01` **ne montre pas** l'IP Tailscale propre de l'OPNsense (`100.82.28.102`), ni l'état `active; direct`, ni un horodatage de dernière visite exploitable (colonne `Dernière visite` à `0001-01-01T00:00:00Z`).
- L'activité des tunnels WireGuard via les endpoints Tailscale est démontrée par [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png) (4 peers avec handshake récent, dont `atl-cli` à `100.80.154.13:51823` et `atl-dc` à `100.79.226.79:51820`).

### Preuves restant à archiver

| Preuve | Fichier attendu | Ce qu'elle doit montrer | Statut |
| :--- | :--- | :--- | :--- |
| `P1-TS-02` — Ping Tailscale | `evidence/P1/P1-TS-02_tailscale-ping_20261227_louki.png` | Sortie de `tailscale ping 100.80.154.13` (pong attendu en ~22 ms) | **À compléter** — capture non archivée |
| `P1-TS-03` — Interface et pare-feu OPNsense | `evidence/P1/P1-TS-03_opnsense-tailscale-fw_20261227_louki.png` | Règles de pare-feu autorisant `UDP 51823` (et `51821`) depuis `100.64.0.0/10` ou `100.80.154.13` sur l'interface `tailscale0` | **À compléter** — capture non archivée |

La liaison annoncée `direct` / `pong ~22 ms` n'est donc pas encore démontrée par une capture ; seule la présence des nœuds Tailscale et l'utilisation de leurs adresses comme endpoints WireGuard sont archivées.

## 4. Points de vigilance sécurité et dépannage

Ces points sont des recommandations de configuration à vérifier sur les équipements ; ils ne sont pas tous démontrés par les captures actuelles.

- **OPNsense** : autoriser explicitement `UDP 51823` (et `51821`) en entrée sur l'interface `tailscale0` depuis `100.80.154.13/32` (ou `100.64.0.0/10`). Capture `P1-TS-03` à produire.
- **Windows (`atl-dc-GRP04`)** : désactiver le *kill switch* WireGuard (« Block untunneled traffic ») pour ne pas couper `tailscale0`.
- **Linux (`atl-cli-GRP04`)** : éviter `AllowedIPs = 0.0.0.0/0` et vérifier `ufw`/`nftables` ainsi que `rp_filter=2` sur `tailscale0`.

## 5. Preuves associées

- [P1-TS-01 — Statut Tailscale OPNsense (archivée)](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png)
- `P1-TS-02` — `evidence/P1/P1-TS-02_tailscale-ping_20261227_louki.png` (**à compléter**)
- `P1-TS-03` — `evidence/P1/P1-TS-03_opnsense-tailscale-fw_20261227_louki.png` (**à compléter**)

## 6. Portée et limites

- L'IP Tailscale `100.82.28.102` de l'OPNsense et l'état `active; direct` des pairs proviennent de la déclaration du responsable ; ils ne figurent pas dans `P1-TS-01`.
- Les captures `P1-TS-02` et `P1-TS-03` n'existent pas encore dans le dépôt ; le statut de cette documentation est **partiel** en attendant leur archivage et la relecture d'Anouar Mohamed.
