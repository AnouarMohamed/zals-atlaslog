# LO-08 — Durcissement système (CIS / Zero Trust) & preuves Lynis

## Objectif

Atteindre un **Hardening index Lynis ≥ 75** sur les deux VM Linux critiques (`atl-admin-GRP04` et `atl-siem-GRP04`) en suivant les recommandations du benchmark **CIS** et les principes **Zero Trust** (moindre privilège, vérification explicite, réduction de la surface d'attaque, traçabilité).

## Synthèse des résultats Lynis

| Machine | OS | IP | Score avant | Score après | Statut `LO-08` (≥ 75) |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`atl-siem-GRP04`** | Ubuntu 24.04.5 LTS | `10.100.0.3/27` | `64` ([capture](../../evidence/P2/P2-lynis-avant-atl-siem-GRP04_louki.png), [rapport](../../systems/lynis/avant/atl-siem-GRP04_20261227.txt)) | **`78`** ([capture](../../evidence/P2/P2-lynis-apres-atl-siem-GRP04_louki.png), [rapport](../../systems/lynis/apres/atl-siem-GRP04_20261227.txt)) | Validé ✅ (+14 pts) |
| **`atl-admin-GRP04`** | Debian 13 (Trixie) | `10.100.0.4` | `65` ([capture](../../evidence/P2/P2-lynis-avant-atl-admin-GRP04_louki.png), [rapport](../../systems/lynis/avant/atl-admin-GRP04_20261227.txt)) | **`81`** ([capture](../../evidence/P2/P2-lynis-apres-atl-admin-GRP04_louki.png), [rapport](../../systems/lynis/apres/atl-admin-GRP04_20261227.txt)) | Validé ✅ (+16 pts) |

Le ré-audit final d'`atl-admin-GRP04` après AIDE élève le score de `65` à `81` (Lynis 3.1.4, 263 tests). Les deux VM critiques dépassent donc le seuil **≥ 75** et `LO-08` est **validé** pour `atl-siem-GRP04` et `atl-admin-GRP04`.

## Mesures techniques appliquées

### 1. Remédiation stockage & réseau sur `atl-siem-GRP04` (`10.100.0.3`)

- **Saturation disque** : la partition racine `/dev/mapper/ubuntu--vg-ubuntu--lv` (28 Go) était à **100 %** (dont 21 Go dans `/var`), bloquant même `ssh-copy-id`.
- **Extension à chaud** : suppression des snapshots VMware, agrandissement du disque virtuel de 30 Go à **45 Go**, puis extension LVM (`growpart /dev/sda 3` → `pvresize` → `lvextend -l +100%FREE` → `resize2fs`). Résultat : partition racine portée à **43 Go**, avec **~17 Go libres** (~60 % utilisés).
- **Nettoyage Netplan** : désactivation du fichier DHCP conflictuel (`/etc/netplan/50-cloud-init.yaml.bak`) pour ne conserver que la configuration statique (`/etc/netplan/01-zals.yaml`).
- **Redondance DNS (`NETW-2705`)** : ajout de **`atl-dc-GRP04` (`10.100.0.34`)** en DNS secondaire derrière OPNsense (`10.100.0.2`) avec le domaine de recherche `grp04.atlaslog.local` :
  - Sur `atl-siem-GRP04` via `01-zals.yaml` + `netplan try`.
  - Sur `atl-admin-GRP04` via NetworkManager (`nmcli connection modify "Wired connection 1" ipv4.dns "10.100.0.2 10.100.0.34"` et `ipv4.ignore-auto-dns yes`).

### 2. Authentification SSH & contrôle d'accès (Zero Trust)

- Génération d'une clé **Ed25519** (`~/.ssh/id_ed25519`) protégée par passphrase sur `atl-admin-GRP04` et déploiement via `ssh-copy-id` vers `atl-siem-GRP04`.
- Durcissement `/etc/ssh/sshd_config.d/99-hardening.conf` (et `98-zerotrust-ssh.conf` sur admin) :
  - `PermitRootLogin no`, `PasswordAuthentication no`, `PermitEmptyPasswords no`, `PubkeyAuthentication yes`
  - `AllowUsers louki-abdelhamid`, `X11Forwarding no`, `AllowTcpForwarding no`, `AllowAgentForwarding no`
  - `MaxAuthTries 3`, `MaxSessions 2`, `LoginGraceTime 30`, `ClientAliveInterval 300`, `ClientAliveCountMax 2`, `TCPKeepAlive no`, `LogLevel VERBOSE`
- Encadrement `sudo` (`/etc/sudoers.d/99-hardening`) : `logfile="/var/log/sudo.log"`, `timestamp_timeout=5`, `use_pty`.
- Permissions strictes sur `/etc/ssh/sshd_config`, `/etc/ssh/sshd_config.d/99-hardening.conf`, `/etc/crontab` (`600`) et `/etc/sudoers.d` (`750` / `440`).
- Politique mots de passe & sessions : `UMASK 027`, `SHA_CRYPT_MIN_ROUNDS 10000`, `PASS_MAX_DAYS 90`, `PASS_MIN_DAYS 1` dans `/etc/login.defs`, et timeout shell `TMOUT=900` dans `/etc/profile.d/tmout.sh`.
- Bannières légales ajoutées dans `/etc/issue` et `/etc/issue.net`.

### 3. Audit, détection & durcissement noyau

- **Traçabilité** : activation de **`auditd`** avec règles sur `/etc/passwd`, `/etc/group`, `/etc/shadow`, `/etc/sudoers*` et `/etc/ssh/sshd_config*`, plus activation de **`acct`** (audit des commandes).
- **Protection active** : activation de **`fail2ban`** (avec `jail.local`), installation de `libpam-tmpdir` et `needrestart`.
- **Noyau (`sysctl`)** : configuration dans `/etc/sysctl.d/99-atlaslog-hardening.conf` (`kptr_restrict=2`, `dmesg_restrict=1`, `unprivileged_bpf_disabled=1`, `suid_dumpable=0`, `yama.ptrace_scope=1`, `bpf_jit_harden=2`, `tcp_syncookies=1`, désactivation des redirections/source routing ICMPv4/IPv6, `log_martians=1`).
- **Surface d'attaque** : blocage des protocoles inutilisés (`dccp`, `sctp`, `rds`, `tipc`) et des pilotes de stockage amovible (`usb-storage`, `firewire-ohci`, `thunderbolt`) dans `/etc/modprobe.d/`.
- **Intégrité des fichiers (`atl-admin-GRP04`)** : installation d'**AIDE** (`aideinit` pour la base de référence `/var/lib/aide/aide.db.new`).

## Preuves archivées

### Captures présentes dans le dépôt

| Preuve | Fichier | Constat |
| :--- | :--- | :--- |
| Lynis avant `atl-siem-GRP04` | [P2-lynis-avant-atl-siem-GRP04_louki.png](../../evidence/P2/P2-lynis-avant-atl-siem-GRP04_louki.png) | Hardening index **64**, Lynis 3.0.9, 255 tests, invite `atl-siem-GRP04`. |
| Lynis après `atl-siem-GRP04` | [P2-lynis-apres-atl-siem-GRP04_louki.png](../../evidence/P2/P2-lynis-apres-atl-siem-GRP04_louki.png) | Hardening index **78**, comparaison avant/après 64 → 78 visible, invite `atl-siem-GRP04`. |
| Lynis avant `atl-admin-GRP04` | [P2-lynis-avant-atl-admin-GRP04_louki.png](../../evidence/P2/P2-lynis-avant-atl-admin-GRP04_louki.png) | Hardening index **65**, Lynis 3.1.4, 262 tests, invite `atl-admin-GRP04`. |
| Lynis après `atl-admin-GRP04` | [P2-lynis-apres-atl-admin-GRP04_louki.png](../../evidence/P2/P2-lynis-apres-atl-admin-GRP04_louki.png) | Hardening index **81**, comparaison avant/après 65 → 81 visible (263 tests), invite `atl-admin-GRP04`. |

### Sorties texte importées dans le dépôt

- `systems/lynis/avant/atl-siem-GRP04_20261227.txt` (score : **64**) — [rapport](../../systems/lynis/avant/atl-siem-GRP04_20261227.txt)
- `systems/lynis/apres/atl-siem-GRP04_20261227.txt` (score : **78**) — [rapport](../../systems/lynis/apres/atl-siem-GRP04_20261227.txt)
- `systems/lynis/avant/atl-admin-GRP04_20261227.txt` (score : **65**) — [rapport](../../systems/lynis/avant/atl-admin-GRP04_20261227.txt)
- `systems/lynis/apres/atl-admin-GRP04_20261227.txt` (score : **81**) — [rapport](../../systems/lynis/apres/atl-admin-GRP04_20261227.txt)

Les quatre rapports texte sont indexés dans `systems/lynis/` et repris dans `evidence/INDEX.md`. Les captures Lynis conservent leur nom actuel dans `evidence/P2/` et n'utilisent pas encore le nommage strict `P2-S1-0x_<vm>_<AAAAMMJJ>_<prenom>.png` du playbook.
