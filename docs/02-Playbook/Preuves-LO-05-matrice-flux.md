# LO-05 — Matrice de filtrage par interface (OPNsense) : preuves partielles

## Périmètre

| Champ | Valeur |
| :--- | :--- |
| Équipement | `atl-vpn-GRP04` (`10.100.0.2`, OPNsense 26.7.11p3) |
| Date | 2026-12-27 |
| Responsable | Abdel-hamid Mahamat Louki (`louki-abdelhamid`) |
| Relecteur | Anouar Mohamed — relecture en attente |
| Exigence | `LO-05` — `P1-S5`, `P1 §10` (prérequis : `LO-03`) |
| Critère d'acceptation | `flows.sh` 100 % PASS ; refus journalisés |
| Statut `LO-05` | **Partiel — non validé** : les captures `P1-S5-01` et `P1-S5-03` ne contiennent ni matrice de règles par interface, ni sortie de `flows.sh`, ni export de configuration. |

> [!warning] Écart entre le nom des captures et leur contenu
> - `P1-S5-01_opnsense-alias-regles-matrice_20261227_louki.png` montre uniquement la page **`Pare-feu: Alias`** (onglet `Alias`) : ni les règles par interface, ni l'export.
> - `P1-S5-03_flows-sh-pass-et-refus-journalises_20261227_louki.png` montre uniquement la page OPNsense **`Pare-feu: Fichiers journaux: Vue en direct`** filtrée sur la destination `10.100.0.66` : aucune sortie de `flows.sh`, aucune ligne normalisée `[Fxx] … => PASS`, aucun décompte « 100 % PASS ».
> - Le script `tests/p1/flows.sh` et le fichier `tests/p1/resultats-20261227.md` n'existent pas dans le dépôt (`tests/p1/` ne contient que `.gitkeep`).

## 1. Alias OPNsense — `P1-S5-01`

Capture [P1-S5-01 — Alias OPNsense](../../evidence/P1/P1-S5-01_opnsense-alias-regles-matrice_20261227_louki.png) : page `Pare-feu: Alias`, onglet `Alias`. Le pied de tableau indique « Affichage des entrées 1 à 34 sur 34 », mais la capture n'affiche que **19 lignes d'alias** ; toutes les lignes visibles sont cochées `Activé`. La colonne `Dernière mise à jour` vaut **`2026-12-20 16:52:23`** pour toutes les lignes visibles.

### Hôtes (`Hôte(s)`)

| Alias | Contenu visible | Remarque |
| :--- | :--- | :--- |
| `H_ADMIN` | `10.100.0.4` | `atl-admin-GRP04` |
| `H_CLI` | `10.100.0.162` | `atl-cli-GRP04` |
| `H_DB` | `10.100.0.67` | `atl-db-GRP04` |
| `H_DC` | `10.100.0.34` | `atl-dc-GRP04` |
| `H_K3S` | `10.100.0.130` | `atl-k3s-GRP04` |
| `H_PING_TARGETS` | `10.100.0.34 10.1…` | 3 entrées, contenu **tronqué** |
| `H_SIEM` | `10.100.0.3` | `atl-siem-GRP04` |
| `H_SSH_TARGETS` | `10.100.0.66 10.1…` | 3 entrées, contenu **tronqué** |
| `H_WEB` | `10.100.0.66` | `atl-web-GRP04` |

### Réseaux (`Réseau(x)`)

| Alias | Contenu visible | Remarque |
| :--- | :--- | :--- |
| `NET_APP` | `10.100.0.128/27` | Zone APP |
| `NET_DMZ` | `10.100.0.64/27` | Zone DMZ (`WG_DMZ` / `WG_EXT` publiée) |
| `NET_EXT` | `10.100.0.160/27` | Zone EXT (`WG_EXT`) |
| `NET_MGMT` | `10.100.0.0/27` | Zone MGMT |
| `NET_PROD` | `10.100.0.32/27` | Zone PROD (`WG_PROD`) |
| `RFC1918` | `10.0.0.0/8 172.1…` | 3 entrées, contenu **tronqué** |

### Ports (`Port(s)`)

| Alias | Contenu visible | Remarque |
| :--- | :--- | :--- |
| `P_AD` | `53 88 389 636` | contenu éventuellement tronqué |
| `P_HTTP_HTTPS` | `80 443` | — |
| `P_SSH_RDP` | `22 3389` | — |
| `P_WG` | `51821 51822 518…` | contenu **tronqué** |

### Constats et limites

- Les alias visibles couvrent les cinq zones du plan d'adressage (`10.100.0.0/27`, `.32/27`, `.64/27`, `.128/27`, `.160/27`) et les hôtes clés (`10.100.0.3`, `.4`, `.34`, `.66`, `.67`, `.162`).
- **15 alias sur 34 ne sont pas visibles** dans la capture ; les descriptions et plusieurs contenus (`H_PING_TARGETS`, `H_SSH_TARGETS`, `P_WG`, `RFC1918`, peut-être `P_AD`) sont tronqués.
- Tous les alias visibles portent `Dernière mise à jour = 2026-12-20 16:52:23` : la capture démontre leur **présence**, pas une création ou une mise à jour le 27/12/2026.
- La capture ne montre **aucune règle de pare-feu par interface** et **aucun export de configuration**.

## 2. Journal des flux et refus vers `10.100.0.66` — `P1-S5-03`

Capture [P1-S5-03 — Journal OPNsense](../../evidence/P1/P1-S5-03_flows-sh-pass-et-refus-journalises_20261227_louki.png) : page `Pare-feu: Fichiers journaux: Vue en direct` (`10.100.0.2/ui/diagnostics/firewall/log`), filtre actif `dst contient "10.100.0.66"`, taille de table 25. Quinze lignes sont visibles, horodatées du **2026-12-27 21:18:16** au **2026-12-27 21:35:19**.

| Règle / libellé | Interface | Action | Flux visibles | Occurrences |
| :--- | :--- | :---: | :--- | :---: |
| `F12 - Publication HTTPS (apres NAT 443->8443)` | `WG_EXT` | `pass` | TCP `10.100.0.162` → `10.100.0.66:8443` | 2 (21:18:16, 21:18:18) |
| `F13 - Redirection HTTP (apres NAT 80->8080)` | `WG_EXT` | `pass` | TCP `10.100.0.162` → `10.100.0.66:8080` | 2 (21:18:16, 21:18:18) |
| `F22 - Zone EXT non fiable (interdit + log)` | `WG_EXT` | `block` | TCP `10.100.0.162` → `10.100.0.66:22` | 2 (21:18:16, 21:18:18) |
| `F22 - Zone EXT non fiable (interdit + log)` | `WG_EXT` | `block` | TCP `10.100.0.162` → `10.100.0.66:5000` | 2 (21:18:16, 21:18:18) |
| `let out anything from firewall host itself` | `WG_DMZ` | `pass` | TCP `10.100.0.162` → `10.100.0.66:8080` | 2 (21:18:16, 21:18:18) |
| `let out anything from firewall host itself` | `WG_DMZ` | `pass` | TCP `10.100.0.162` → `10.100.0.66:8443` | 2 (21:18:16, 21:18:18) |
| `let out anything from firewall host itself` | `WG_DMZ` | `pass` | UDP `10.100.0.65:41641` → `10.100.0.66:41641` | 3 (21:26:07, 21:34:20, 21:35:19) |

### Constats vérifiés

- **`LO-03` fonctionnel de bout en bout** : depuis `10.100.0.162` (`atl-cli`), les flux TCP vers `10.100.0.66:8443` et `:8080` sont autorisés (`pass`) par `F12` et `F13` sur `WG_EXT` après NAT — cohérent avec les règles NAT `F12`/`F13` de `P1-08-01`.
- **Refus journalisés sur `WG_EXT`** : la règle `F22 - Zone EXT non fiable (interdit + log)` journalise le blocage des flux `10.100.0.162` → `10.100.0.66:22` (SSH) et `:5000`. Le critère « refus journalisés » est donc **partiellement démontré** pour ces deux flux.
- Les lignes `WG_DMZ` `let out anything from firewall host itself` sont des flux émis par l'hôte pare-feu (réflexion NAT / trafic OPNsense), pas des règles métier `Fxx`.

### Limites

- **Aucune sortie de `flows.sh`** : pas de terminal, pas de ligne `[Fxx] … attendu=… obtenu=… => PASS`, pas de total « 100 % PASS ».
- Le journal est filtré sur **une seule destination** (`10.100.0.66`) et couvre seulement `F12`, `F13` et `F22` pour `:22` et `:5000`. Les autres flux de la matrice (`10.100.0.67:5432` F22b, `10.100.0.34` F22c, `10.100.0.3` F22d, `10.100.0.66/67` autres ports, tests depuis `atl-web`, `atl-db`, `atl-admin`, `atl-dc`) ne sont pas démontrés.
- Aucune capture de **règles par interface** (`LAN`, `WG_PROD`, `WG_DMZ`, `WG_EXT`, `WAN`) avec descriptions `Fxx` et case `Log` ; l'option `Log` de `F22` n'est déduite que du libellé et des lignes `block` journalisées.

## 3. Preuves manquantes pour valider `LO-05`

| Preuve attendue | Fichier / élément | Statut |
| :--- | :--- | :--- |
| Règles par interface (matrice) | Captures `Pare-feu: Règles` pour `WG_EXT`, `WG_DMZ`, `WG_PROD`, `MGMT`/`LAN`, `WAN` avec `Fxx` et `Log` coché | **Absent** |
| Export de configuration | Capture `Système: Configuration: Sauvegardes` (export chiffré et daté). Un fichier local `config-atl-vpn-GRP04.grp04.atlaslog.local-20261227105357.xml` (chiffré AES-256-CBC) existe dans `network/opnsense/backup_config/`, mais il est ignoré par `.gitignore` (`config-*.xml`) et antérieur de plus de 11 h à la capture `P1-S5-01` (21:57) : il ne démontre pas l'état final des règles. | **Absent de la capture** |
| Script de test | `tests/p1/flows.sh` | **Absent du dépôt** |
| Résultats de test | `tests/p1/resultats-20261227.md` (lignes `[Fxx] … => PASS`) | **Absent du dépôt** |
| Sortie `flows.sh` 100 % PASS | Capture terminal sur chaque machine source | **Absent** |
| Refus journalisés restants | Lignes de blocage pour les autres flux interdits (autres destinations/ports/interface `WG_DMZ`) | **Partiel** |

## 4. Statut

`LO-05` reste **partiel et non validé** en attente de la relecture d'Anouar Mohamed. Sont acquis : la présence des alias OPNsense principaux (`P1-S5-01`), le fonctionnement des publications `F12`/`F13` et la journalisation des refus `F22` vers `10.100.0.66:22` et `:5000` (`P1-S5-03`). Restent à fournir : la matrice de règles par interface, l'export, le script `tests/p1/flows.sh`, ses résultats et la capture de sa sortie à 100 % PASS.
