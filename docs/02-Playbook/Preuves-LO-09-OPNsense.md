# LO-09 — Checklist de durcissement OPNsense (écart E-13)

## Référence

| Champ | Valeur |
| :--- | :--- |
| Équipement | `atl-vpn-GRP04` (`10.100.0.2`) |
| Date | 2026-12-27 |
| Responsable | Abdel-hamid Mahamat Louki |
| Relecteur | Anouar Mohamed — relecture en attente |
| Version OPNsense | 26.7.11p3 (`amd64`) |

## Déclaration du responsable (checklist E-13)

> Checklist transmise par Abdel-hamid Mahamat Louki le 27 décembre 2026. Les cases cochées reflètent sa déclaration ; le tableau « Constat vérifié sur les captures » ci-dessous précise ce que les captures archivées dans le dépôt démontrent réellement.

- [x] **1. Authentification & comptes** : Compte nominatif `louki-abdelhamid` membre du groupe `admins` (`GUI - All Pages`) avec mot de passe robuste ; compte `root` désactivé après vérification.
- [x] **2. WebGUI HTTPS sécurisé** : Protocole HTTPS activé dans *Système → Paramètres → Administration* avec le certificat serveur signé **`atl-vpn.cert.pem`** (SAN `DNS:atl-vpn-GRP04.grp04.atlaslog.local`, `IP:10.100.0.2`), émis par **`AtlasLog Issuing CA GRP04`**, et accès restreint à l'interface de management.
- [x] **3. Accès SSH durci** : SSH limité à l'interface de management, authentification par clé publique uniquement (connexion mot de passe `root` désactivée).
- [x] **4. Services & mises à jour** : OPNsense à jour (*Système → Micrologiciel → Statut*) et services inutiles désactivés (UPnP, Telnet, FTP, etc.).
- [x] **5. Pare-feu « Default Deny » + journalisation** : Règles explicites uniquement sur `WG_EXT` (`F12`, `F13`, `F22`, `UDP 51823`), aucune règle `any → any` permissive inutile, journalisation active sur les règles critiques.
- [x] **6. Journalisation SIEM** : Export Syslog distant configuré vers **`atl-siem-GRP04` (`10.100.0.3`)** (*Système → Paramètres → Journalisation / Cibles*).
- [x] **7. Sauvegarde de la configuration** : Sauvegarde XML exportée depuis *Système → Configuration → Sauvegardes*.

## Constat vérifié sur les captures

| # | Contrôle | Capture | Constat vérifié | Statut preuve |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Authentification & comptes | [Utilisateurs OPNsense](../../evidence/P2/P2-E13_checklist-opnsense_20261227_louki.png) | `Système: Accès: Utilisateurs` : compte `louki-abdelhamid` (groupe `admins`, nom complet Abdelhamid LOUKI, autorité unrestricted) et compte `root` (groupe `admins`, System Administrator, unrestricted) tous deux listés. Capture prise en HTTP (« Non sécurisé »), antérieure à l'activation HTTPS. Le mot de passe robuste et la désactivation de `root` ne sont pas démontrés ; une session `root@atl-vpn-GRP04.grp04.atlaslog.local` reste visible en haut à droite des captures Administration, SSH, Micrologiciel, Journalisation et Sauvegarde. | ⚠️ Partiel |
| 2 | WebGUI HTTPS sécurisé | [Administration — HTTPS et certificat](../../evidence/P2/P2-E13_checklist-opnsense_20261227_admin_settings_cert_louki.png) | `Système: Paramètres: Administration` : protocole **HTTPS** sélectionné, port TCP **443**, URL `https://10.100.0.2/system_advanced_admin.php` avec cadenas. Certificat SSL sélectionné : `atl-vpn-GRP04 WebGUI (CSR)`. La capture ne montre ni le fichier `atl-vpn.cert.pem`, ni l'émetteur `AtlasLog Issuing CA GRP04`, ni les SAN ; la restriction d'accès à l'interface de management n'y figure pas. | ⚠️ Partiel |
| 3 | Accès SSH durci | [Shell sécurisé](../../evidence/P2/P2-E13_checklist-opnsense_20261227_ssh_louki.png) | Serveur SSH activé ; « Autoriser la connexion de l'utilisateur root » **décoché** ; « Autoriser les connexions avec mot de passe » **décoché** ; port SSH 22 ; interfaces d'écoute : `MGMT`. | ✅ Confirmé |
| 4 | Services & mises à jour | [Micrologiciel et menu Services](../../evidence/P2/P2-E13_checklist-opnsense_20261227_update&service_louki.png) | OPNsense **26.7.11p3**, architecture `amd64`, dépôt `OPNsense (Priority: 11)` ; dernière mise à jour installée le `Sun Dec 20 15:33:56 +00 2026` ; vérification du `Sun Dec 27 10:45:01 +00 2026`. Le menu `Services` affiché ne comporte ni UPnP, ni Telnet, ni FTP. La capture ne détaille pas l'état activé/désactivé de chaque service. | ✅ Confirmé (avec nuance) |
| 5 | Pare-feu « Default Deny » + journalisation | [Règles pare-feu — WAN](../../evidence/P2/P2-E13_checklist-opnsense_20261227_wan_rules_louki.png), [NAT F12/F13 sur WG_EXT](../../evidence/P1/P1-08-01_atl-vpn-GRP04_20261227_louki.png) | La capture `wan_rules` porte sur l'interface **WAN** : règle `F18 - Tunnels WireGuard (UDP 51821-51824)` vers `WAN adresse` / alias `P_WG`, suivie de la règle `F25 - Blocage WAN par défaut`. Aucune règle `any → any` permissive n'y apparaît. Les règles de l'interface **`WG_EXT`** (`F12`, `F13`, `F22`) et la journalisation active des règles critiques ne sont pas montrées ; `F12` (HTTPS) et `F13` (HTTP) figurent dans la capture NAT `P1-08-01`. | ⚠️ Partiel |
| 6 | Journalisation SIEM | [Journalisation distante](../../evidence/P2/P2-E13_checklist-opnsense_20261227_log_vers_siem_louki.png) | `Système: Paramètres: Journalisation`, onglet « À distance » : ligne cochée (activée), transport **TCP(4)**, nom d'hôte **10.100.0.3**, description « Wazuh SIEM atl-siem-GRP04 (TCP 514) ». | ✅ Confirmé |
| 7 | Sauvegarde de la configuration | [Export XML](../../evidence/P2/P2-E13_checklist-opnsense_20261227_backup_opnsense_louki.png) | Fichier `config-atl-vpn-GRP04.grp04.atlaslog.local-20261227105357.xml` présent. L'export XML est démontré ; le chiffrement de la sauvegarde n'est pas visible (non revendiqué dans la checklist). | ✅ Confirmé (export) |

## Synthèse et limites

- **4 contrôles confirmés par capture** : 3 (SSH), 4 (firmware et services), 6 (Syslog distant), 7 (export XML).
- **3 contrôles partiellement démontrés** :
  1. **Comptes** : le compte nominatif `louki-abdelhamid` est bien membre du groupe `admins`, mais la désactivation de `root` n'est pas prouvée — `root` figure toujours dans la liste et les captures ultérieures montrent une session ouverte sous `root`.
  2. **Certificat serveur** : HTTPS sur le port 443 est actif, mais la capture affiche un certificat libellé `atl-vpn-GRP04 WebGUI (CSR)` ; le nom `atl-vpn.cert.pem`, l'émetteur `AtlasLog Issuing CA GRP04` et les SAN restent à confirmer par une capture de *Système → Confiance → Certificats*.
  3. **Pare-feu `WG_EXT`** : la capture fournie montre l'interface WAN (F18 et F25) ; les règles `WG_EXT` `F22` et la journalisation des règles critiques restent à capturer (F12/F13 sont dans `P1-08-01`).
- **Statut `LO-09`** : checklist renseignée par le responsable, **validation en attente** du relecteur Anouar Mohamed et des trois compléments de preuve ci-dessus.
- Les sept captures conservent leur nom d'origine `P2-E13_checklist-opnsense_20261227_*.png` dans `evidence/P2/` et sont indexées dans `evidence/INDEX.md`. La capture `update&service` contient un `&` dans son nom de fichier.
