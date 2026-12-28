# Journal de bord

### 2026-12-27 — Matrice alias et règles par interface : preuves partielles `LO-05`

- **Auteur** : Abdel-hamid Mahamat Louki (`louki-abdelhamid`)
- **Relecteur** : Anouar Mohamed — relecture en attente
- **Livrable / Référence** : `LO-05` (`P1-S5`, `P1 §10`, prérequis `LO-03`, preuves `P1-S5-01`, `P1-S5-03`) — **statut partiel, non validé**.
- **Ce qui est constaté sur les captures** :
  - [P1-S5-01](../evidence/P1/P1-S5-01_opnsense-alias-regles-matrice_20261227_louki.png) : page `Pare-feu: Alias` (onglet `Alias`), 19 alias visibles sur 34 déclarés : hôtes `H_ADMIN` (`10.100.0.4`), `H_CLI` (`10.100.0.162`), `H_DB` (`10.100.0.67`), `H_DC` (`10.100.0.34`), `H_K3S` (`10.100.0.130`), `H_PING_TARGETS`, `H_SIEM` (`10.100.0.3`), `H_SSH_TARGETS`, `H_WEB` (`10.100.0.66`) ; réseaux `NET_APP` (`10.100.0.128/27`), `NET_DMZ` (`10.100.0.64/27`), `NET_EXT` (`10.100.0.160/27`), `NET_MGMT` (`10.100.0.0/27`), `NET_PROD` (`10.100.0.32/27`), `RFC1918` ; ports `P_AD`, `P_HTTP_HTTPS` (`80 443`), `P_SSH_RDP` (`22 3389`), `P_WG`. Tous sont `Activé` et portent `Dernière mise à jour = 2026-12-20 16:52:23` (aucune modification le 27/12 démontrée). La capture ne montre **ni les règles par interface, ni l'export**.
  - [P1-S5-03](../evidence/P1/P1-S5-03_flows-sh-pass-et-refus-journalises_20261227_louki.png) : page `Pare-feu: Fichiers journaux: Vue en direct`, filtre `dst contient "10.100.0.66"`. Flux `F12` (TCP `10.100.0.162` → `10.100.0.66:8443`) et `F13` (TCP → `:8080`) en `pass` sur `WG_EXT` (21:18:16 et 21:18:18) ; refus `F22 - Zone EXT non fiable (interdit + log)` journalisés en `block` sur `WG_EXT` pour TCP `10.100.0.162` → `10.100.0.66:22` et `:5000` (21:18:16 et 21:18:18). Lignes `WG_DMZ` `let out anything from firewall host itself` (réflexion NAT et UDP `10.100.0.65:41641` → `10.100.0.66:41641`). La capture **ne montre pas de sortie de `flows.sh`** et ne contient aucun résultat `PASS`.
- **Limites et éléments manquants** : `tests/p1/flows.sh` et `tests/p1/resultats-20261227.md` absents (`tests/p1/` ne contient que `.gitkeep`) ; pas de capture des règles par interface avec `Fxx` et `Log` ; pas de capture de l'export (`network/opnsense/backup_config/config-atl-vpn-GRP04.grp04.atlaslog.local-20261227105357.xml`, chiffré, est ignoré par `.gitignore` et antérieur aux captures) ; refus journalisés démontrés pour deux flux seulement (`:22`, `:5000` vers `10.100.0.66`). Synthèse complète dans [Preuves LO-05 — matrice de flux](02-Playbook/Preuves-LO-05-matrice-flux.md).

### 2026-12-27 — Documentation du réseau overlay Tailscale (`P1-TS`)

- **Auteur** : Abdel-hamid Mahamat Louki (`louki-abdelhamid`)
- **Action** : Documentation du réseau overlay Tailscale utilisé pour transporter les tunnels WireGuard entre `atl-vpn-GRP04`, `atl-cli-GRP04`, `atl-dc-GRP04`, ainsi que les peers `atl-web-GRP04` et `atl-db-GRP04`.
- **Fichiers créés / mis à jour** : [tailscale-overlay.md](tailscale-overlay.md), `evidence/INDEX.md`, capture [P1-TS-01](../evidence/P1/P1-TS-01_tailscale-status_20261227_louki.png).
- **Constat vérifié** : la capture OPNsense `VPN: Échelle de la queue: Statut` (onglet `Homologues`) liste 4 homologues Tailscale avec leurs IP : `atl-cli-grp04` (`100.80.154.13`), `atl-db-grp04` (`100.71.74.50`), `atl-web-grp04` (`100.66.160.42`), `atl-dc-grp04` (`100.79.226.79`). L'IP Tailscale propre à l'OPNsense (`100.82.28.102`) et l'état `active; direct` ne sont pas visibles sur cette capture.
- **À compléter** : `P1-TS-02` (sortie de `tailscale ping 100.80.154.13`, pong annoncé à ~22 ms) et `P1-TS-03` (règles pare-feu OPNsense `UDP 51823`/`51821` sur `tailscale0`) ne sont pas encore archivées.

### 2026-12-27 — Validation partielle `LO-02` (WireGuard) et état `LO-09`

- **Auteur** : Abdel-hamid Mahamat Louki (`louki-abdelhamid`)
- **Relecteur** : Anouar Mohamed
- **Référence** : `LO-02` (`P1-S3`, `P1 §3-4`, preuves `P1-S3-01..04`) ; en complément de `LO-09` (`E-13`, checklist du 27/12/2026 — état dans l'entrée ci-dessous).
- **Instances et interfaces WireGuard** vérifiées sur `atl-vpn-GRP04` (capture [P1-S3-01](../evidence/P1/P1-S3-01_instances-interfaces-wg_20261227_louki.png)) : WireGuard activé ; `atl-wg-mgmt` (`wg0`, port `51820`, tunnel `10.100.10.1/27`), `atl-wg-prod` (`wg1`, `51821`, `10.100.0.33/27`, peer `atl-dc-GRP04`), `atl-wg-dmz` (`wg2`, `51822`, `10.100.0.65/27`, peers `atl-db-GRP04` et `atl-web-GRP04`), `atl-wg-ext` / `WG_EXT` (`wg3`, `51823`, `10.100.0.161/27`, peer `atl-cli-GRP04`).
- **Handshake des 4 peers** (capture [P1-S3-02](../evidence/P1/P1-S3-02_handshake-4-peers_20261227_louki.png)) : les 4 peers ont un handshake récent (5 à 106 s) via des endpoints Tailscale — `atl-dc-GRP04` (`100.79.226.79:51820`, 23.65 MB envoyés / 2.71 MB reçus), `atl-cli-GRP04` (`100.80.154.13:51823`, **1.82 GB envoyés / 138.04 MB reçus**), `atl-web-GRP04` (`100.66.160.42:55395`, 65.11 MB / 3.34 MB), `atl-db-GRP04` (`100.71.74.50:52465`, 23.91 MB / 468.01 KB). Les `AllowedIPs` (`10.100.0.162/32` pour `atl-cli`, `10.100.0.34/32` pour `atl-dc`) correspondent aux [Valeurs de référence](01-Architecture/Valeurs-de-reference.md) ; l'adresse Tailscale de l'OPNsense (`100.82.28.102`) n'est pas visible sur les captures.
- **Tests de connectivité inter-postes** (capture [P1-S3-03](../evidence/P1/P1-S3-03_ping-inter-postes_20261227_louki.png)) : depuis `atl-admin-GRP04` : `ping -c 4 10.100.0.34` → 4/4 reçus, 0 % de perte (RTT moy. 33.755 ms) ; `ping -c 4 10.100.0.66` → 3/4 reçus, **25 % de perte** (RTT moy. 64.813 ms). Les tests `ping` vers `10.100.0.3` et `ping -S 10.100.0.161 10.100.0.162` ne figurent pas dans les captures archivées.
- **Point restant** : capture **Wireshark** du trafic chiffré (`P1-S3-04`) **non réalisée** à ce stade — **à compléter**. `LO-02` reste donc **partiel** ; synthèse et limites dans [Preuves LO-02 — WireGuard](02-Playbook/Preuves-LO-02-WireGuard.md).

### 2026-12-27 — Abdel-hamid Mahamat Louki

#### Travaux réalisés

* **LO-08 (Audit & durcissement Lynis — P2)** : **Validé ✅**
  * `atl-siem-GRP04` (`10.100.0.3/27`, Ubuntu 24.04.5 LTS) : score Lynis **64 → 78** (objectif ≥ 75 atteint).
  * `atl-admin-GRP04` (`10.100.0.4/27`, Debian 13 Trixie) : score Lynis **81** (263 tests effectués, objectif ≥ 75 atteint).
  * Rapports exportés dans `systems/lynis/avant/` et `systems/lynis/apres/` (`*_20261227.txt`).
* **LO-01c (Connectivité VMnet2 — P0-07-02)** : **Validé ✅**
  * `atl-admin-GRP04` (`10.100.0.4/27`) : `ping -c 4 10.100.0.2` OK (0 % de perte, RTT moy. `0.800 ms`).
  * `atl-siem-GRP04` (`10.100.0.3/27`) : voisinage ARP confirmé (`10.100.0.2` et `10.100.0.4` `REACHABLE` sur `ens33`).
* **LO-03 (Destination NAT sur `WG_EXT` — P1 §8)** : **Configuré / En attente de test `P1-S2`**
  * Règles créées sur OPNsense (`atl-vpn-GRP04`) :
    * **F12 (HTTPS)** : `10.100.0.161:443` → `10.100.0.66:8443` (`atl-web`).
    * **F13 (HTTP)** : `10.100.0.161:80` → `10.100.0.66:8080` (`atl-web`).
  * Preuve `P1-08-01` archivée dans `evidence/P1/`.
  * **Blocage** : tests `P1-S2` depuis `atl-cli` en attente de la liaison **Tailscale** par **Anouar**.
* **LO-06 (Pare-feu local `nftables` — P1 §10.2)** : **Validé ✅**
  * `nftables.service` activé au démarrage (`enabled`, `active`) sur `atl-siem-GRP04` et `atl-admin-GRP04`.
  * Politique `drop` par défaut en `input`/`forward`, `accept` en `output`, loopback/established/ICMP/SSH autorisés.
  * Configurations exportées dans `systems/hardening/atl-siem-GRP04/` et `systems/hardening/atl-admin-GRP04/`.
  * Preuves `P1-S5-02` archivées dans `evidence/P1/`.

#### Points en cours / Blocages

* **LO-09 (Checklist de durcissement OPNsense — E-13)** : **Checklist renseignée — validation en attente**
  * Le blocage HTTPS est levé : WebGUI en HTTPS sur le port 443. Selon la checklist du responsable, le certificat serveur est `atl-vpn.cert.pem` (SAN `DNS:atl-vpn-GRP04.grp04.atlaslog.local`, `IP:10.100.0.2`), émis par `AtlasLog Issuing CA GRP04`. La capture Administration montre HTTPS/443 et un certificat sélectionné libellé `atl-vpn-GRP04 WebGUI (CSR)` ; les détails d'émetteur, de SAN et le fichier `atl-vpn.cert.pem` restent à joindre.
  * Checklist E-13 du 27/12/2026 renseignée par Abdel-hamid Mahamat Louki (7 contrôles cochés ; relecteur Anouar Mohamed). Captures archivées dans `evidence/P2/P2-E13_checklist-opnsense_20261227_*.png` et indexées dans `evidence/INDEX.md` ; synthèse et limites dans [Preuves LO-09 — OPNsense](02-Playbook/Preuves-LO-09-OPNsense.md).
  * Confirmés par capture : compte nominatif `louki-abdelhamid` dans `admins`, SSH durci (interface MGMT, clé uniquement, root et mot de passe interdits, port 22), firmware 26.7.11p3 vérifié le 27/12 à 10:45 UTC, cible Syslog distante `10.100.0.3` active en TCP, export XML `config-atl-vpn-GRP04.grp04.atlaslog.local-20261227105357.xml`, blocage WAN par défaut F25.
  * **Réserves avant clôture** : désactivation de `root` non démontrée (`root` toujours listé et session `root` visible sur les captures Administration) ; certificat serveur à détailler (nom, émetteur, SAN) ; règles `WG_EXT` `F22` et journalisation des règles non capturées (la capture fournie porte sur l'interface WAN : F18 UDP 51821-51824 et F25 ; F12/F13 figurent dans le NAT `P1-08-01`). `LO-09` reste à valider par Anouar.

### 2026-12-27 — Louki — Session durcissement LO-08 (atl-siem-GRP04, atl-admin-GRP04)

- Incident disque sur `atl-siem-GRP04` : partition racine `/` saturée à 100 % (28 Go, dont 21 Go dans `/var`), ce qui bloquait `ssh-copy-id`. Résolution : suppression des snapshots VMware, extension du disque virtuel de 30 Go à 45 Go, puis extension à chaud de la partition racine à 43 Go via `growpart /dev/sda 3`, `pvresize`, `lvextend -l +100%FREE` et `resize2fs` (~17 Go libres, ~60 % utilisés).
- Configuration d'une clé SSH **Ed25519** protégée par passphrase sur `atl-admin-GRP04`, déployée vers `atl-siem-GRP04`, avec durcissement SSH/sudo (clé uniquement, root et mots de passe interdits, journalisation sudo) et bannière légale.
- Redondance DNS : ajout d'`atl-dc-GRP04` (`10.100.0.34`) en DNS secondaire derrière OPNsense (`10.100.0.2`), avec le domaine de recherche `grp04.atlaslog.local`, sur `atl-siem-GRP04` via `01-zals.yaml` et sur `atl-admin-GRP04` via NetworkManager. Le conflit Netplan (`50-cloud-init.yaml` DHCP vs `01-zals.yaml` statique) a été résolu en désactivant le fichier DHCP.
- Durcissement d'`atl-siem-GRP04` : score Lynis **64 → 78** ; `atl-admin-GRP04` : **65 → 81** après le ré-audit suivant l'initialisation d'**AIDE** (`aideinit`). Seuil ≥ 75 atteint sur les deux VM critiques : `LO-08` est validé.
- Preuves importées : les quatre rapports texte sont dans `systems/lynis/avant/` et `systems/lynis/apres/` (`atl-siem-GRP04_20261227.txt` et `atl-admin-GRP04_20261227.txt`), et la capture après d'`atl-admin-GRP04` est ajoutée dans `evidence/P2/` avec mise à jour d'`evidence/INDEX.md`.
- Documentation mise à jour : [Preuves LO-08 — durcissement](02-Playbook/Preuves-LO-08-durcissement.md), suivi dans [P2 — Systèmes d'exploitation](02-Playbook/P2-Systemes-socle.md), [Modèle de rapport d'audit](04-Rapport-audit/Modele-rapport-audit.md) et [Registre des écarts](99-Annexes/Registre-ecarts.md). Les captures Lynis conservent leur nom actuel, hors convention stricte `P2-S1-0x_<vm>_<AAAAMMJJ>_<prenom>.png`.

### 2026-12-27 — DC GRP04 : vérification avant promotion, tunnel wg-prod recréé

- `01a-verification-avant-promotion.ps1` exécuté sur `ATL-DC-GRP04` : nom d'hôte et fuseau `Morocco Standard Time` conformes, rôles `AD-Domain-Services`, `DNS` et `RSAT-AD-PowerShell` installés, `Members` renseignés dans `00-config.ps1`, scripts `02` à `09` présents dans `C:\ZALS\identity\ad`. Forêt AD toujours pas créée.
- 2 contrôles bloquants relevés par le script : aucun service `WireGuardTunnel*` sur le DC (`wg.exe show all` vide, seul `WireGuardManager` est présent) et DNS OPNsense `10.100.0.33:53` injoignable.
- Tunnel `wg-prod` supprimé puis recréé le 2026-12-27 avec une nouvelle paire de clés générée sur le DC (clé privée jamais versionnée) : adresse `10.100.0.34/27`, clé publique serveur inchangée, endpoint `zals-grp04.ddns.net:51821`, `AllowedIPs = 0.0.0.0/0`, keepalive 25, sans DNS forcé sur l'interface. Nouvelle clé publique du DC consignée dans `inventory/wireguard-public-keys.md` et transmise à Louki pour remplacer l'ancienne dans le peer `atl-dc-GRP04` de l'instance `wg-prod` d'OPNsense (`AllowedIPs 10.100.0.34/32`) ; handshake et redirection UDP 51821 restent à vérifier après cette mise à jour.
- Promotion toujours bloquée dans l'attente du tunnel `wg-prod` fonctionnel. Snapshot avant promotion à prendre, mot de passe DSRM au coffre KeePassXC et plan P5 à confirmer. Aucune tâche clôturée par cette entrée.

### 2026-12-21 — DC GRP04 préparé, promotion AD en attente du tunnel wg-prod

- `atl-dc-GRP04` sous Windows Server 2025 : nom d'hôte et fuseau `Morocco Standard Time` conformes, rôles `AD-Domain-Services`, `DNS` et `RSAT-AD-PowerShell` installés, forêt AD pas encore créée.
- Tunnel `wg-prod` configuré côté DC : endpoint `zals-grp04.ddns.net:51821`, clé publique serveur `W/9meobiq/99sC2Ux/6/CjtxyyOzNIZREbhTD7zYcmI=`, adresse `10.100.0.34/27`, `AllowedIPs = 0.0.0.0/0`, keepalive 25. Service `WireGuardTunnel$wg-prod` démarré.
- Aucun handshake : `0 B reçu` côté DC ; sur l'OPNsense le peer `atl-dc-GRP04` est sans endpoint avec `Reçu = 0`, et le peer `atl-cli-GRP04` est également à `Reçu = 0`. La clé publique enregistrée côté OPNsense diffère de celle du DC (`…K1UfS0…PDpI1…` au lieu de `…K1UFs0…PDpl1…`) ; la redirection UDP 51821 de la box reste à confirmer.
- Promotion bloquée tant que `10.100.0.33:53` n'est pas joignable (contrôle DNS ; l'ICMP n'est pas autorisé sur WG_PROD). Snapshot avant promotion, mot de passe DSRM au coffre et plan P5 à confirmer. Aucune tâche clôturée par cette entrée.

### 2026-12-21 — matériel du poste capturé et inventaire antérieur intégré

- Capture matérielle fournie par Anouar, morgoth sous Fedora 43, i7-8650U, huit CPU logiques, VT-x, RAM 31 Gio et 83 Gio libres sur /home. Image conservée sans modification, inventaire hôte actualisé.
- Original de la capture des versions et VM du 20 décembre récupéré depuis la branche d'inventaire, avec ses deux rapports techniques existants. Aucun remplacement de capture par un rapport et aucune nouvelle collecte simulée. Dates historiques conservées.
- Section VM d'Anouar enrichie avec les allocations relevées le 20 décembre, trois VM supplémentaires explicitement signalées. Section partagée de Louki conservée, en particulier les observations OPNsense intégrées via PR 7. Prochaine étape, relever l'état actuel des VM avant de reprendre le client.

### 2026-12-21 — arborescence racine PKI capturée

- Capture fournie depuis root@atl-rca-GRP04, find de /root/pki jusqu'à profondeur 3 limité aux dossiers. root, crl, certs, csr, newcerts et private visibles, aucun contenu de clé exposé.
- Image ajoutée sans modification et indexée P1-S1-04, complète l'arborescence émettrice déjà capturée. Arrêt de la CA racine à demander après cette lecture, aucune interface réseau ajoutée pour ce relevé.

### 2026-12-21 — quatre lectures S3 illustrées et commandes réseau conservées

- Capture complète get-bucket-policy reçue, deux refus et conditions lisibles pour atlaslog-docs-grp04. Compte masqué avant classement. Avec la capture précédente, quatre get exigés par P6-S1-01 désormais présents.
- Fichier cloud/vpc/create-vpc.sh ajouté pour reproduire le plan construit dans CloudShell. Inspection en lecture seule par défaut, création explicite avec refus des noms ou CIDR déjà présents et de l'identité incorrecte. Aucune exécution réelle de création via ce fichier.
- Contrôles locaux passés, syntaxe Bash, neuf scénarios simulés couvrant lecture seule, doublons, CIDR ou utilisateur incorrect, absence de VPC, création attendue, arrêt sur échec partiel et option inconnue. Séparation des routes et règles vérifiée dans les appels simulés, requête de projection des groupes validée par le modèle du CLI sans appel réseau. Aucun nouveau rapport de diagnostic ajouté aux preuves.

### 2026-12-21 — paramètres du bucket documents capturés dans CloudShell

- Deux vues reçues du même relevé, vue complète avec en-tête CloudShell retenue sans modification pour éviter un doublon. atlaslog-docs-grp04, région Paris et trois commandes visibles.
- Quatre protections publiques true, chiffrement AES256 et versioning Enabled lisibles. Dernière capture attendue pour cette série, lecture de la politique du bucket via get-bucket-policy.

### 2026-12-21 — compteurs de sécurité root illustrés

- Capture CloudShell de get-account-summary reçue et indexée sans modification. Projection AccountMFAEnabled et AccountAccessKeysPresent affichant respectivement 1 et 0.
- Complète visuellement le rapport API antérieur sur l'absence de clé root, sans utilisation de la session root ni exposition de données d'identification. Relecture Soufiane encore en attente.

### 2026-12-21 — membre du groupe administrateurs illustré

- Vue Users de grp-admins-grp04 reçue, un membre anouar.mohamed visible. Comptes masqués dans le bandeau et l'ARN avant indexation.
- Ensemble de preuves du groupe réuni, politiques, simulations et appartenance. Relecture Soufiane en attente. L'avancement du socle AWS ne vaut pas clôture des tâches client, durcissement, certificats serveurs ou rapport final.

### 2026-12-21 — utilisateur ajouté au groupe GRP04

- Sortie transmise, add-user-to-group terminé sans erreur puis list-groups-for-user réussi avec grp01-admins et grp-admins-grp04 pour anouar.mohamed. Autres groupes conservés.
- Vue Permissions reçue et indexée après masquage du compte, AdministratorAccess et deny-without-mfa présents, Users affiche un membre. Vue Users nominative encore à collecter. Le test sans MFA reste une simulation, pas une connexion réelle de test.

### 2026-12-21 — politiques du groupe testées avec contexte MFA

- Attachement AdministratorAccess confirmé par Anouar, suivi de put-group-policy deny-without-mfa. Capture de simulation reçue, groupe grp-admins-grp04, action ec2:DescribeVpcs, explicitDeny avec MFA false et allowed avec true.
- Image classée et indexée sans modification. Ce test vérifie les décisions simulées, pas une session réelle sans MFA. Ajout de l'utilisateur et test de session actuelle encore à effectuer, compte technique backup conservé séparément.

### 2026-12-21 — groupe administrateurs GRP04 créé

- Liste des groupes transmise, Administrators et grp01-admins existaient. Création de grp-admins-grp04 confirmée par la sortie de create-group. Aucune appartenance utilisateur ni politique attachée encore confirmée à ce stade.
- Politique de refus sans MFA du playbook préparée dans cloud/iam/deny-without-mfa.json. Vérification de la documentation IAM, dispositif MFA enrôlé et contexte MFA de la session sont distincts. Groupe à préparer avant ajout de l'utilisateur, autres groupes et compte technique préservés.

### 2026-12-21 — clé du compte technique enregistrée au coffre

- Anouar confirme avoir créé puis enregistré la clé du compte svc-backup-grp04 dans l'entrée aws/svc-backup-grp04. Aucun identifiant de clé ni secret transmis dans la conversation ou copié au dépôt. Accès à l'entrée par Zakaria encore à confirmer.
- Deux politiques demandées par le playbook exportées depuis le rapport vérifié, policy-docs.json et policy-backup-user.json. Compte remplacé par <ACCOUNT_ID> dans la copie documentaire lorsque présent.
- Correction de suivi local, une réexécution de setup_buckets ne remplace plus les informations de coffre et de remise par not_issued. Aucune modification AWS effectuée par cette correction locale.

### 2026-12-21 — structure du coffre KeePassXC capturée

- Capture du coffre ZALS fournie, neuf groupes attendus visibles, aucun secret ni détail d'entrée exposé. Image ajoutée sans modification et indexée P0-04-01.
- Préparation de l'entrée aws/svc-backup-grp04 avant création de la clé d'accès du compte technique. Aucune clé créée ni transmise à ce stade, remise à Zakaria via coffre toujours à réaliser.

### 2026-12-20 — revue des preuves OPNsense de la PR 7

- La PR était fusionnable sans conflit Git, mais bloquée par la revue requise. CodeRabbit indiquait succès, sans revue humaine enregistrée dans les métadonnées fournies par Anouar.
- Régression repérée dans le diff, restauration de variables GRPnn/grpnn dans les noms de VM, DNS et ressources cloud. Valeurs de référence rétablies à la version GRP04 de main, en conservant les données réseau déjà intégrées.
- Deux captures consultées et conservées sans modification de leur contenu. Fichiers renommés selon la convention et le hostname serveur réellement visible, puis indexés et légendés.
- Inventaire OPNsense actualisé sur les informations observées, version 26.7.11p3, WAN 10.0.0.23/27 et interfaces WireGuard. em2 et em3 sont non attribuées dans cette capture.
- LO-01 reste partiel, restriction LAN seule, origine atl-admin, HTTPS et vérification des mises à jour non démontrés. Divergence entre adresses de tunnels de référence et interfaces observées signalée, sans changement arbitraire du plan réseau.

### 2026-12-21 — preuve de chiffrement des logs complétée

- Nouvelle capture fournie avec cloud-trail-logs-grp01 visible dans la navigation et chiffrement SSE-S3 lisible. Acceptée et indexée sans modification, la vue trop recadrée précédente reste hors des preuves publiées.
- Avec la capture de versioning Enabled, les retours CLI sur les protections publiques et la politique, et la confirmation d'ownership par Anouar, contrôle du bucket documenté selon ces sources. Preuves du trail et de l'alerte testée réunies, relecture Louki et écart de nommage du trail encore à valider.

### 2026-12-21 — versioning du bucket de logs illustré

- Vue Properties de cloud-trail-logs-grp01 reçue et indexée, nom, région Paris et Bucket Versioning Enabled lisibles. Image conservée sans modification.
- Seconde vue de chiffrement SSE-S3 lisible mais dépourvue de nom de bucket, non classée comme preuve attribuable avant une nouvelle capture avec le fil de navigation. Ownership BucketOwnerEnforced confirmé verbalement par Anouar, sans nouvelle capture de cette valeur à ce stade.

### 2026-12-21 — protections du bucket de logs contrôlées

- Sorties CLI transmises pour cloud-trail-logs-grp01, chiffrement AES256 et quatre protections publiques activées. Versioning initialement absent, activé par Anouar puis relu Enabled.
- Politique existante relue, service CloudTrail autorisé avec SourceArn précis, écritures sous AWSLogs et condition bucket-owner-full-control. Refus du HTTP pour les principaux hors services AWS. Politique conservée.
- Copie expurgée de revue ajoutée dans cloud/s3/policy-trail.json, chemin demandé par le playbook, sans compte réel. Ownership et captures finales encore attendus, aucune clôture globale du bucket avant ce contrôle.

### 2026-12-21 — configuration CLI du trail capturée

- Capture CloudShell reçue et classée sans modification, get-trail-status et get-event-selectors exécutés explicitement en eu-west-3. Logging true, dernière livraison à 00:09:35 UTC, événements de gestion All inclus, aucune source exclue et aucun DataResources.
- Complète la vue console montrant multi-régions et validation des fichiers. Contrôle des protections du bucket cloud-trail-logs-grp01 encore à réaliser, sans modifier les ressources existantes avant ce relevé.

### 2026-12-20 — corrélation de l'alerte avec CloudTrail démontrée

- Capture CloudShell reçue, lookup-events exécuté explicitement en eu-west-3 avec EventId a78ffed3-2e9a-4820-95a3-98fe34b29d16. Résultat PutBucketPolicy, anouar.mohamed et 23:48:05 UTC identiques à l'email.
- Capture recadrée pour exclure le bandeau contenant le compte, sans modification des commandes ni du résultat. Chaîne action, événement, notification et réception corrélée démontrée. Relecture Louki encore en attente.
- Identifiants de surveillance consignés dans cloud/resources.json. Captures CLI de configuration du trail et contrôle du bucket de logs encore à effectuer avant clôture documentaire de cette partie.

### 2026-12-20 — alerte de sécurité reçue dans Gmail

- Email AWS Notification Message reçu après l'action de test, capture contrôlée. PutBucketPolicy, bucket atlaslog-docs-grp04, eventTime 23:48:05Z, awsRegion eu-west-3 et httpStatusCode 204 lisibles. Correspond à l'appel montré à 23:48:04 UTC, retour zéro.
- EventID a78ffed3-2e9a-4820-95a3-98fe34b29d16 relevé pour la recherche CloudTrail. Le payload reçu établit la livraison à la messagerie et la région Paris de l'événement, malgré l'affichage Ohio du terminal de lancement.
- Capture classée après masquage des comptes, métadonnées d'identité, identifiant de clé temporaire et IP. Pied de mail contenant le lien de désabonnement exclu par recadrage. Recherche CloudTrail corrélée et relecture Louki encore attendues.

### 2026-12-20 — action de test PutBucketPolicy exécutée

- Capture fournie, politique du bucket documents lue dans un fichier local puis réappliquée, horodatage 23:48:04 UTC et retour zéro de l'appel PutBucketPolicy. Compte masqué avant classement.
- Console et onglet CloudShell affichent us-east-2, aucune conclusion sur la région effective de l'événement S3 avant une recherche CloudTrail explicite en eu-west-3. Email reçu et corrélation de l'événement encore attendus. Test de bout en bout non encore déclaré réussi.

### 2026-12-20 — droits de publication du rôle EventBridge contrôlés

- Politique du rôle Amazon_EventBridge_Invoke_Sns_790120380 reçue en capture, une politique attachée affichée, Allow sns:Publish sur le seul topic alertes-securite-grp04. Compte masqué avant classement.
- Test prévu, réappliquer à l'identique la politique privée du bucket documents via PutBucketPolicy, opération incluse dans le motif, au lieu d'ouvrir un port temporaire sans connaître l'IP du hub. Aucune exécution ni réception d'email de test encore déclarée.

### 2026-12-20 — cible SNS de la règle déployée vérifiée

- Capture Targets de alerte-sg-bucket-grp04 reçue, topic alertes-securite-grp04, Matched event et rôle Amazon_EventBridge_Invoke_Sns_790120380 confirmés sur la règle créée.
- Comptes masqués avant classement. Vérification des droits du rôle et test réel avec email reçu encore en attente.

### 2026-12-20 — règle EventBridge créée

- Revue avant création contrôlée, alerte-sg-bucket-grp04, bus default, cinq événements conformes au playbook, cible SNS alertes-securite-grp04 avec matched event et rôle par défaut proposé.
- Capture de la règle créée reçue, Enabled et motif confirmés. Comptes masqués dans les ARN avant classement et indexation. Le motif versionné correspond au motif affiché.
- Cible après création, permissions IAM du rôle et email reçu après action de test encore à vérifier. Aucun test d'alerte déclaré réussi à ce stade.

### 2026-12-20 — abonnement email SNS confirmé

- Topic alertes-securite-grp04 créé via CloudShell selon la sortie transmise. Tentative d'abonnement CLI arrêtée sur une adresse invalide, puis abonnement créé et confirmé via console et email.
- Capture du détail reçue, protocole EMAIL et statut Confirmed vérifiés. Email et identifiants de compte masqués avant ajout aux preuves. Aucun email de test de sécurité encore démontré.
- Motif de règle EventBridge conforme aux cinq opérations du playbook préparé dans cloud/cloudtrail/alerte-eventbridge.json. Règle, cible SNS, permissions de publication et test restent à configurer et vérifier.

### 2026-12-20 — trail CloudTrail préexistant identifié

- Relevé CloudShell transmis, un trail cloud-trail-grp01, Paris, multi-régions. Statut IsLogging true avec livraison récente, validation des fichiers true et sélecteurs All avec événements de gestion inclus.
- Vue de console reçue et classée après masquage du compte dans l'ARN et le chemin de stockage. Logging, multi-régions et validation visibles, bucket cloud-trail-logs-grp01 conservé.
- Réutilisation du trail existant documentée pour éviter une seconde collecte. Écart de nom au playbook à relire par Louki. Contrôle du bucket, captures CLI et alerte EventBridge/SNS testée encore à réaliser. Aucun trail créé ni modifié pendant cette étape.

### 2026-12-20 — endpoint S3 confirmé dans la console

- Capture de vpce-0ed0bf2a99b177f4a reçue et indexée sans modification, type Gateway, état Available, service com.amazonaws.eu-west-3.s3 et VPC GRP04 visibles. La capture précédente de la table privée montre sa route vers cet endpoint.
- Collection des vues de sous-réseaux, routes et endpoint réalisée. Identifiants réseau regroupés dans cloud/resources.json à partir des captures et sorties transmises. Relecture Louki et IP du hub pour l'administration restreinte encore en attente.
- Prochaine étape, relever les trails CloudTrail existants avant de préparer la journalisation et l'alerte testée.

### 2026-12-20 — routes du sous-réseau privé vérifiées

- Capture complète de snet-private-grp04 reçue, deux routes dans rt-private-grp04, 10.60.0.0/16 vers local et pl-23ad484a vers vpce-0ed0bf2a99b177f4a. Aucune route par défaut vers Internet visible dans cette liste complète.
- Image ajoutée et indexée sans modification. Vérification du service S3, du type Gateway et de l'état Available encore à collecter dans les détails de l'endpoint.

### 2026-12-20 — route Internet du sous-réseau public vérifiée

- Capture console du sous-réseau public reçue et indexée sans modification. Table rt-public-grp04 et deux routes cohérentes, réseau local 10.60.0.0/16 et route 0.0.0.0/0 vers igw-0dff78f1630f18e65.
- Route privée sans passerelle Internet et endpoint S3 encore à vérifier visuellement avant clôture des preuves réseau.

### 2026-12-20 — détails des deux sous-réseaux AWS

- Deux captures de console reçues et contrôlées, snet-public-grp04 et snet-private-grp04. CIDR, état Available, zone eu-west-3a et VPC cohérents avec les sorties de création.
- Association publique à rtb-08b575048dff55958 et privée à rtb-0e40aa94433cf83e6 visibles dans les détails. Numéros de compte masqués avant classement, aucun réglage modifié.
- Preuves ajoutées et indexées. Contenu des tables de routage et endpoint S3 encore à vérifier, aucune clôture globale de P6-S2 à ce stade.

### 2026-12-20 — revue de couverture des tâches d'Anouar

- Résumé CLI des quatre groupes reçu en capture, contrôlé et indexé. Réunit avec les vues de console et le filtre SSH/RDP la partie de preuves collectée pour P6-S2-01, sans clôturer l'administration restreinte au hub ni la relecture Louki.
- Comparaison du backlog AN-00 à AN-22 et des exigences P1/P6 au contenu de cette branche. Pas de clôture globale, certificats serveurs et confiance, préparation du client, durcissement, inventaire consolidé, rapport final et relectures restent à terminer ou à vérifier. Les challenges et bonus demandent leur propre suivi, sans les déduire de l'avancement du socle AWS.
- Tableau P6 ajouté dans cloud/README.md, avec critères encore ouverts et fichiers de configuration demandés mais absents. Les rapports JSON de diagnostic sont identifiés comme compléments, sans les présenter comme des livrables de capture obligatoires.

### 2026-12-20 — contrôle du classement des preuves

- Vérification de l'historique local evidence, aucune suppression de capture PNG relevée. Trois TXT de vérification PKI ajoutés comme journaux distincts, six JSON de relevés AWS conservés comme compléments, sans les assimiler à des captures.
- Trois vues de console des groupes web, données et défaut archivées après masquage des comptes et recadrage des marges inférieures. Règles et contexte console contrôlés visuellement.
- Index clarifié, notes périmées sur les captures S3 corrigées et lacunes réelles listées explicitement. Les rapports ne remplacent pas les images exigées. Résumé CLI des groupes et preuves des sous-réseaux et routes toujours attendus.

### 2026-12-20 — réseau AWS créé et premières preuves des groupes

- Sorties CloudShell transmises par Anouar, VPC vpc-03d80fbb4e8fb75d0, public subnet-0fb543c719d8763b5 et privé subnet-070bf1a3de61e0437. Passerelle igw-0dff78f1630f18e65, table publique rtb-08b575048dff55958 associée au public, table principale privée rtb-0e40aa94433cf83e6 et endpoint S3 vpce-0ed0bf2a99b177f4a. Vérifications finales des routes encore à capturer.
- Groupe web sg-0af43447bd3961552, TCP 443 public. Groupe données sg-000324ad54ddb9080, TCP 5432 depuis le web. Groupe administration sg-078a38626053998fd sans règle entrante, IP publique du hub Louki encore attendue. Groupe par défaut sg-006ed3ff83a55e2ee, règles entrantes et sortantes retirées avec succès selon les sorties transmises.
- Résumé des règles fourni dans la conversation et trois vues de console contrôlées, web, données et défaut sans sortie. Capture CloudShell du filtre public 22/3389 retournant [] ajoutée à l'index. Résumé CLI complet et preuves des sous-réseaux et routes encore à collecter.

### 2026-12-20 — quatre refus S3 documentés dans CloudShell

- Deux captures fournies par Anouar et contrôlées. Lectures anonymes GetObject et liste refusées, ACL publique bloquée par BlockPublicAcls, politique publique bloquée par BlockPublicPolicy.
- Politique initiale enregistrée avant le test. Première commande de remise en place arrêtée sur le chemin local original.jso, puis commande corrigée avec original.json, retour à l'invite sans erreur visible. La tentative de politique publique avait elle-même été refusée.
- Numéros de compte masqués, autres éléments des captures conservés. Deux preuves P6-S1-02 ajoutées et indexées. Relecture Zakaria en attente, remise des identifiants backup au coffre et essai Restic toujours à réaliser.

### 2026-12-20 — compléments de politiques S3 fournis par Anouar

- Quatre captures de console reçues, partie TLS et partie restriction au compte pour chacun des deux buckets. Conditions et effets Deny lisibles, noms des buckets cohérents avec le rapport vérifié.
- Recadrage des seules marges haute et basse, navigation S3 et noms des buckets conservés. Numéro de compte masqué dans les deux vues PrincipalAccount. Aucun réglage ni résultat remplacé. Images contrôlées et indexées.
- La lacune des conditions de politiques est levée. Capture des quatre refus en terminal encore à effectuer pour P6-S1-02.

### 2026-12-20 — relecture des huit captures S3

- Rapport réel de 22:09 UTC vérifié, deux buckets privés avec paramètres attendus et quatre essais d'accès public refusés. Aucun nouvel objet cloud créé pendant cette reprise hors nouvelle version du document fictif.
- Huit captures consultées individuellement. Six acceptées et indexées, versioning, chiffrement et blocage public pour chacun des deux buckets. Identifiants masqués et valeurs utiles lisibles.
- Deux captures de politique non classées comme preuves, les conditions sont tronquées. Vues complètes TLS et compte à reprendre. Capture des quatre refus et éventuelles sorties CloudShell exactes demandées par le playbook encore à collecter.
- Revue détaillée enregistrée, remise de la clé backup au coffre et test Restic toujours en attente.

### 2026-12-20 — buckets créés et reprise des tests publics

- Le relevé réel de 22:07 UTC confirme atlaslog-backup-grp04 et atlaslog-docs-grp04 à Paris, paramètres de sécurité relus et vérifiés pour les deux buckets. Identité svc-backup-grp04 créée avec politique limitée au backup, sans émission de clé.
- La lecture anonyme a été arrêtée par le parseur CLI, get-object exige les arguments explicites --bucket et --key dans cette version. Aucun test de refus ni capture S3 n'a été validé lors de cette exécution.
- Appel corrigé et arguments contrôlés avec le CLI installé contre une adresse locale sans service. La reprise conserve les buckets existants. Rapport partiel conservé et indexé, paramètres réels enregistrés dans cloud/resources.json.

### 2026-12-20 — destinataire budgétaire actif et préparation S3

- Le relevé réel de 20:40 UTC confirme le contact email active après vérification du destinataire. Rapport ajouté et indexé. Réception d'une alerte de dépassement encore à confirmer.
- Préparation des deux buckets documents et backup à Paris, chiffrement SSE-S3, versioning, blocage public, propriété imposée au bucket et refus du HTTP et des autres comptes. Vérification par relecture et quatre essais d'accès public prévus.
- Permissions prévues pour svc-backup-grp04, liste et localisation du bucket backup, lecture, écriture et suppression des objets sous restic/*. Aucune clé d'accès créée, remise au coffre et essai Restic encore à effectuer.
- Relevé Brave étendu aux propriétés et permissions S3. Aucun bucket ni capture S3 n'est déclaré réalisé avant exécution et revue des résultats réels.

### 2026-12-20 — captures IAM et budget contrôlées

- Nouveau lot de trois captures de la console consulté. Identifiants de compte et adresses email masqués, valeurs de MFA, de clés et de budget conservées. Fichiers classés dans evidence/P6 et indexés.
- Tableau de bord, MFA root et utilisateur activées. Page utilisateur, anouar.mohamed, une MFA, accès console avec MFA et zéro clé d'accès utilisateur. Aucune clé root selon le rapport API séparé.
- Liste des budgets, atlaslog-budget-grp04 à 1 USD, état Healthy et seuil Exceeded, montant du compte 1,71 USD avant crédits. Les budgets préexistants sont présents.
- État du contact relevé avec AWS User Notifications Contacts, inactive. Ce résultat ne démontre pas la réception d'une alerte. Activation du destinataire à effectuer avant de considérer les notifications opérationnelles.
- Le budget couvre les coûts du compte entier, dont les autres projets, et ne constitue ni une attribution de crédits ni un arrêt de la consommation au seuil.

### 2026-12-20 — revue des premières vues de console AWS

- Trois vues réelles relevées dans Brave, tableau de bord IAM, informations d'identification de anouar.mohamed et liste des budgets. MFA root et utilisateur visibles, aucune clé pour l'utilisateur et budget AtlasLog à 1 USD dépassé à 1,71 USD.
- Publication du premier lot différée, le numéro de compte reste partiellement visible sur la page utilisateur malgré les rectangles de masquage. Aucun de ces fichiers bruts n'est ajouté à Git.
- Masquage corrigé pour dissimuler les identifiants et emails dans la vue de capture, avec contrôle du texte restant. Relevés limités à la fenêtre utile pour conserver une bonne lisibilité. Nouveau relevé requis avant publication.
- Profil Brave distinct conservé localement pour les prochaines connexions, hors dépôt et réservé au propriétaire. Aucune modification AWS effectuée par le relevé de pages.
- Bandeau Budgets signalant la vérification des nouvelles adresses. Confirmation par la documentation AWS officielle, seuls les destinataires vérifiés reçoivent les messages. Contrôle en lecture seule de l'état du contact ajouté au relevé, réception d'un message toujours distincte.
- Le tableau de bord prouve la MFA root, pas à lui seul l'absence de clés root. Cette absence reste justifiée par le rapport API confirmé.

### 2026-12-20 — budget AtlasLog créé et relu

- Résultat réel confirmé, atlaslog-budget-grp04, limite mensuelle 1 USD sur tout le compte, crédits et remboursements exclus. Notification de coût réel supérieure à 100 % et destinataire email vérifiés par relecture API.
- Budget en état HEALTHY. Montant mensuel observé 1,712 USD et prévision 2,876 USD. Ce périmètre inclut les autres usages du compte et ne permet pas d'isoler les seuls coûts AtlasLog ou le montant net après crédits.
- MFA root active, aucune clé root et une MFA pour anouar.mohamed confirmées dans ce nouveau relevé. Groupe grp01-admins avec AdministratorAccess, aucune politique inline. Aucun accès IAM modifié pendant cette étape.
- Rapport masqué enregistré et indexé. Les budgets préexistants de 100 et 20 USD sont conservés. Réception du message budgétaire non encore confirmée.
- Prochaine étape, relever les écrans réels IAM, utilisateur et budget dans Brave, puis contrôler les images avant classement dans les preuves. Le reste du socle AWS demeure à configurer.

### 2026-12-20 — correction du paramétrage budgétaire et préparation des captures

- La première exécution du paramétrage s'est arrêtée avant toute modification AWS, lors du chargement JSON pour list-mfa-devices.
- Erreur reproduite avec le parseur de la version installée du CLI, la lecture de file:///dev/stdin échoue. Remplacement par des fichiers de requête temporaires privés, permissions 0600, supprimés après chaque appel.
- Validation réussie du parseur CLI avec un fichier régulier et sans appel de service. Tests de création, réexécution et refus réalisés avec des réponses simulées, y compris suppression des fichiers temporaires et masquage des données personnelles. Budget réel encore à configurer puis vérifier.
- Préparation d'un relevé de pages réelles IAM et budget dans Brave, après connexion et MFA du titulaire. Les images candidates restent dans screenshots/aws jusqu'à leur revue, sans les déclarer valides ou les ajouter aux preuves avant inspection. Aucune capture AWS réelle obtenue à ce stade.

### 2026-12-20 — accès IAM et relevé initial AWS

- Ancien profil cloud lié à une session root expirée. Nouveau profil atlaslog connecté par Anouar avec la procédure de connexion à code, sous anouar.mohamed, région eu-west-3.
- Rapport réel en lecture seule fourni depuis Fedora et indexé. MFA root activée, aucune clé root, une MFA utilisateur, appartenance actuelle à grp01-admins. Autres identités et budgets conservés.
- Budgets existants cloud-budget-grp01 de 100 USD et gridguard-gross-usage de 20 USD. Absence de ressources AtlasLog ciblées dans le relevé. Le compte est partagé avec d'autres usages, aucune suppression prévue.
- Préparation du paramétrage d'un budget dédié de 1 USD sur tout le compte, hors crédits et remboursements, avec destinataire saisi localement. Collecte des politiques IAM du groupe incluse avant toute modification ultérieure de ses accès.
- Tests locaux avec réponses simulées réussis pour création, réexécution, mauvaise identité, refus de création et adresse invalide. Aucun appel de modification AWS réalisé par ces tests. Exécution réelle du paramétrage et captures console encore à effectuer.

### 2026-12-20 — actualisation après fetch des branches de l'équipe

- Références récupérées par Anouar sur Fedora. La branche PKI distante contient désormais 93e3f3a, export du test de révocation inclus.
- Main distant à 9fd8181, politique et registre de snapshots de Soufiane intégrés via PR 5. Fusion de ces changements dans la branche de travail émettrice.
- Correction des propriétaires dans la politique selon le backlog et les VM d'Anouar, CA racine, CA émettrice et client à Anouar, DC à Soufiane, web et base de données à Zakaria.
- Aucun CSR serveur réel trouvé dans les branches distantes récupérées. Cela ne permet pas de conclure à l'état d'installation des serveurs chez les coéquipiers. Les exemples du registre de snapshots restent des exemples à confirmer sur les hyperviseurs.

### 2026-12-20 — export de la révocation contrôlé sur Fedora

- Détachement du disque de transfert confirmé par Anouar. Import de la CSR de test, du certificat de test et de la nouvelle CRL émettrice après validation des copies temporaires.
- CRL mise à jour, lastUpdate au 20 décembre 2026 à 18:50:04 GMT, nextUpdate au 19 janvier 2027 à 18:50:04 GMT.
- Vérification de signature de CSR et de CRL réussie. Clés publiques CSR et certificat de test identiques. Avec la CRL exportée, test-revoke.cert.pem est rejeté avec error 23 certificate revoked et code de sortie 2 attendu.
- Certificat émettrice contrôlé avec la CRL racine, résultat OK. Rapport texte des commandes et résultats ajouté aux preuves.
- Aucun CSR de serveur réel encore disponible dans le dépôt. AN-02 reste ouvert pour certificats web, VPN et base de données, distribution de confiance et contrôle positif du vrai certificat web. Sauvegarde émettrice à actualiser après ces opérations.

### 2026-12-20 — certificat de test effectivement rejeté après révocation

- Deux captures après révocation enregistrées et indexées. CRL émettrice, signature verify OK. Certificat test-revoke.grp04.atlaslog.local, rejet attendu error 23 at 0 depth lookup, certificate revoked.
- Résultat avant OK et résultat après rejet démontrés. La partie test révoqué est réalisée. Le contrôle positif du vrai certificat web reste requis par le playbook.
- Export dans le dépôt du certificat de test, de sa CSR et de la nouvelle CRL encore à effectuer. La CRL actuellement versionnée précède cette révocation et ne doit pas être présentée comme la dernière version.
- La sauvegarde émettrice du début de séance précède la signature et la révocation du test. Prévoir une nouvelle sauvegarde après les émissions et tests restants.
- Aucune CSR serveur web, VPN ou base de données n'est présente dans le dépôt à cet instant. Les obtenir depuis les serveurs de Zakaria et Louki pour poursuivre AN-02, avec génération des clés privées sur leurs serveurs respectifs.

### 2026-12-20 — certificat de test valide avant révocation

- Montage du CD de configuration de test confirmé par Anouar.
- Capture avant révocation enregistrée et indexée. `openssl verify` avec la racine, l'émettrice en certificat intermédiaire, la CRL émettrice et `-crl_check` retourne `certs/test-revoke.cert.pem: OK`.
- L'émettrice a donc émis un certificat de test et sa base a changé depuis la sauvegarde initiale. Sauvegarde à actualiser après la séquence de tests et d'émissions.
- Étape suivante, révoquer uniquement ce certificat de test avec le motif superseded, renouveler la CRL puis constater certificate revoked. Le contrôle positif du véritable certificat web reste à faire après son émission.

### 2026-12-20 — arborescence émettrice et préparation du test de révocation

- Capture P1-S1-04 de l'émettrice enregistrée et indexée. Arborescence attendue visible sans contenu de clé privée. Arborescence racine à collecter lors de son prochain démarrage, sans imposer de la redémarrer pour cette seule capture.
- Anouar indique avoir suivi l'arrêt et le retrait USB demandés pour la racine. Ne pas lui demander de répéter cette fermeture sans contrôler l'état.
- Préparation de la suite AN-02 par un test de révocation indépendant des CSR serveurs des coéquipiers. Ajout d'une configuration de CSR et d'extensions dédiées au nom de test, pour éviter de donner au certificat de test les SAN du serveur web.
- Ce test démontrera d'abord un certificat valide, puis sa révocation. La vérification du véritable certificat web encore valide prévue par P1-S1-05 reste à effectuer après son émission.
- ISO de configuration de test créée localement, sans secrets, exclue de Git. Génération, signature et révocation du certificat de test encore à effectuer dans l'émettrice hors ligne. Actualiser sa sauvegarde après ces modifications de base CA.

### 2026-12-20 — empreintes des sauvegardes retenues

- Capture SHA-256 de `rca-backup-20261220-v2.tar.gz.enc` enregistrée et indexée, associée au test de déchiffrement réussi déjà fourni.
- Manifeste public `pki/backup-checksums.sha256` créé avec les empreintes finales racine v2 et émettrice, relevées dans les sorties et captures fournies. Le fichier racine sans suffixe v2, dont le test a échoué, n'y figure pas.
- Aucun fichier de sauvegarde ni secret ajouté au dépôt. Arrêt de la racine, démontage et retrait physique du support demandés, confirmation de fin encore à recevoir.
- Éléments de clôture restants, captures d'arborescence P1-S1-04, relevé CPU/RAM/snapshots, relecture Louki et témoin de la cérémonie racine. Suite technique AN-02, certificats serveurs, confiance et révocation testée.

### 2026-12-20 — backup racine actualisé v2 lisible — Anouar

- Nouvelle sauvegarde créée sous `/mnt/usb/rca-backup-20261220-v2.tar.gz.enc`, avec un nouveau mot de passe conservé par Anouar. Aucun ancien fichier remplacé.
- Sortie fournie par Anouar enregistrée sous forme de preuve texte. Déchiffrement et lecture d'archive réussis, code de sortie 0.
- Fichiers actuels présents dans la liste, certificat et CSR émettrice, index, serial et `newcerts/1000.pem`, ainsi que clé privée racine chiffrée et CRL.
- Validation limitée à la lecture d'archive. Le fichier sans suffixe v2 a échoué au test et reste non validé. Empreinte SHA-256 v2 et fermeture propre du support à effectuer.

### 2026-12-20 — échec de lecture du backup racine actualisé

- Deux tentatives de déchiffrement de `rca-backup-20261220.tar.gz.enc` fournies par Anouar échouent avec `bad decrypt`, puis erreurs gzip et tar.
- Ce fichier reste non validé malgré la réussite de la création et le checksum affiché. Cause non établie, mot de passe différent, paramètres ou contenu altéré restent à distinguer sans présumer la cause.
- Reprise prévue depuis les fichiers CA présents dans la VM, vers un nouveau fichier de sauvegarde avec un nouveau mot de passe enregistré. Conserver les sauvegardes précédentes et celle de l'émettrice.

### 2026-12-20 — création du backup racine actualisé — Anouar

- Démontage puis détachement USB de l'émettrice confirmés avec succès. Support ensuite attaché à la racine.
- Sorties et capture racine confirmant le label ZALS-BACKUP, UUID 7838-73F7 et interface lo seule.
- Capture enregistrée et indexée. Sauvegarde chiffrée `/mnt/usb/rca-backup-20261220.tar.gz.enc` créée, code de sortie 0 et SHA-256 affichés.
- Cette capture montre le code de sortie après création, sans déchiffrement ni liste d'archive. Validation de lecture du backup actualisé encore à effectuer. Conserver le backup du 16 décembre.

### 2026-12-20 — sauvegarde chiffrée de l'émettrice lisible — Anouar

- Clé USB ZALS-BACKUP, UUID 7838-73F7, identifiée sur Fedora, démontée et attachée temporairement par USB à l'émettrice. Attachement actif uniquement, sans configuration persistante.
- Capture de test enregistrée et indexée. Déchiffrement de `/mnt/usb/ica-backup-20261220.tar.gz.enc` suivi de lecture de l'archive réussi, code de sortie 0 et empreinte SHA-256 affichés.
- Liste comprenant la clé privée chiffrée de l'émettrice, sa CSR, configuration, fichiers de base CA, certificats et deux CRL. Aucun contenu de clé privée ni mot de passe exposé dans la capture.
- Contrôle limité à la lecture de l'archive déchiffrée. Restauration complète et lecture après reconnexion physique non effectuées à ce stade.
- Prochaine étape, synchroniser, démonter et détacher la clé de l'émettrice avant de l'attacher à la racine pour sauvegarder sa base après émission.

### 2026-12-20 — export public PKI vérifié et versionné — Anouar

- Synchronisation, démontage puis détachement du disque de transfert de l'émettrice confirmés par Anouar. Image rendue lisible sur Fedora, contenant uniquement les huit fichiers publics attendus.
- Extraction par liste explicite de six fichiers dans pki, sans copie des configurations déjà versionnées. Aucun marqueur de clé privée trouvé dans les fichiers extraits.
- Vérifications OpenSSL réussies sur les fichiers exportés, auto-signature racine, signature CSR, chaîne racine vers émettrice, révocation de l'émettrice contrôlée avec la CRL racine et signatures des deux CRL.
- Clé publique de la CSR identique à celle du certificat émettrice. Fichier de chaîne comparé aux deux certificats dans l'ordre émettrice puis racine.
- Rapport texte des contrôles ajouté à evidence/P1 et indexé. Sauvegarde de l'émettrice et nouvelle sauvegarde de la base racine après émission encore à effectuer. La validation de restauration complète reste distincte du test de lecture d'archive.

### 2026-12-20 — émettrice opérationnelle, vérifications initiales — Anouar

- Certificats racine et émettrice ainsi que CRL racine copiés sur le disque de transfert depuis la racine, synchronisation et démontage confirmés dans les sorties terminal. Racine arrêtée après ces copies.
- Cible libvirt de l'image de transfert sur la racine confirmée vdb par domblklist. Anouar a ensuite attaché le disque à l'émettrice, avec succès confirmé par virsh.
- Trois captures enregistrées et indexées. Chaîne importée vérifiée avec résultat OK. Signature de la CRL émettrice vérifiée avec résultat verify OK.
- CRL émettrice valide du 20 décembre 2026 à 17:59:19 GMT au 19 janvier 2027 à 17:59:19 GMT, soit 30 jours. Prévoir son renouvellement avant cette échéance.
- Création de la chaîne et import de la CRL racine demandés dans la procédure précédente, contenu des fichiers à contrôler lors de l'export public.
- Étapes restantes avant clôture technique, exporter les fichiers publics dans le dépôt et sauvegarder l'émettrice sous forme chiffrée. La sauvegarde racine du 16 décembre précède l'émission de l'émettrice, donc une nouvelle sauvegarde de la base racine actualisée reste à effectuer. Relecture Louki et témoin de cérémonie à compléter.

### 2026-12-20 — chaîne racine vers émettrice vérifiée — Anouar

- Capture P1-S1-02 enregistrée et indexée, liée à la capture complémentaire des détails du certificat.
- Sur la racine, `openssl verify -CAfile certs/root.cert.pem certs/issuing.cert.pem` retourne `certs/issuing.cert.pem: OK`.
- Vérification de la chaîne confirmée par l'assistant. Relecture Louki et nom du témoin de la cérémonie racine restent à compléter.
- Prochaine étape, copier les certificats racine et émettrice et la CRL racine sur le disque de transfert, puis les importer dans l'émettrice. La clé privée racine reste dans sa VM.

### 2026-12-20 — certificat de l'émettrice créé sur la racine — Anouar

- CSR copiée sur le disque de transfert et vérification de sa signature confirmée par les sorties fournies. Anouar confirme le détachement de l'émettrice avant attachement à la racine.
- Sorties racine fournies, interface lo seule. Disque de transfert FAT16 UUID 3AA5-8DBD présenté comme vda dans cet invité, disque système présenté comme vdb. Utiliser l'UUID pour monter le support. Le nom cible libvirt et le nom de disque dans l'invité peuvent différer.
- Capture des détails du certificat émettrice enregistrée et indexée. Sujet AtlasLog Issuing CA GRP04, émetteur AtlasLog Root CA GRP04, contraintes critiques CA:TRUE pathlen:0 et usages critiques Certificate Sign, CRL Sign.
- Validité affichée du 20 décembre 2026 à 17:50:03 GMT au 19 décembre 2031 à 17:50:03 GMT, soit 1825 jours.
- La sortie de vérification de chaîne n'est pas visible dans cette capture. P1-S1-02 reste à compléter avant de déclarer la chaîne vérifiée. Retour des certificats vers l'émettrice encore à effectuer.

### 2026-12-20 — CSR de l'émettrice et support de transfert — Anouar

- Anouar confirme par sorties terminal que seule l'interface lo reste et que les dossiers CA sont initialisés sous `/root/pki/issuing` avec serial et crlnumber à 2000.
- Capture de la vérification de CSR enregistrée et indexée. `Certificate request self-signature verify OK`, sujet AtlasLog Issuing CA GRP04, O Université Mundiapolis et OU 3ALI-SEC-2627.
- Préparation d'une image brute FAT16 de 64 Mio, label ZALS-PKI, pour les échanges publics prévus dans la décision du 16 décembre. Image exclue de Git. Contient initialement les deux configurations publiques uniquement. Liste des fichiers et système de fichiers contrôlés avec mtools et fsck.fat en lecture seule.
- Montage prévu directement sur le disque invité vdb, sans partition. Transfert effectif de la CSR et signature par la racine encore à effectuer. La sauvegarde chiffrée demeure sur sa clé USB dédiée.

### 2026-12-20 — émettrice sans réseau — Anouar

- Transfert de la configuration dans `/root/pki/issuing/openssl-issuing.cnf` et lecture du CN GRP04 confirmés par Anouar.
- Accès par console série activé, connexion et login confirmés par Anouar avant suppression du réseau.
- Retrait temporaire d'OpenSSH demandé via la console, puis arrêt. La capture de matériel ne prouve pas à elle seule la désinstallation du paquet.
- Capture P0-07-01 enregistrée et indexée. `atl-ica-GRP04` arrêtée, UUID 94292950-80ad-4d5d-9142-3da44621ec03, sans carte réseau dans la liste complète du matériel.
- Prochaine étape, démarrer via console série, contrôler les interfaces et initialiser les dossiers de l'émettrice avant génération de la clé.

### 2026-12-20 — reprise et préparation de l'émettrice — Anouar

- Après récupération des nouvelles références par Anouar, intégration locale en avance rapide de main jusqu'à ebb9b05. Les anciennes branches PKI et audit client sont intégrées dans main. Suite du travail sur `feat/anouar/p1-s1-ica`.
- L'installation précédente de l'émettrice a été interrompue par l'arrêt du PC. Anouar a supprimé puis recréé la VM via virt-manager.
- Connexion SSH de préparation confirmée sur 192.168.122.5, MAC 52:54:00:ba:66:46. Disque 8 Go avec LVM confirmé par les sorties fournies. CPU et RAM actuels à relever.
- Capture de préparation enregistrée et indexée. Hostname `atl-ica-GRP04`, Ubuntu affiché 24.04.5 LTS après les mises à jour, noyau 6.8.0-155-generic, OpenSSL 3.0.13 et 3,2 Go libres sur /. Changement du Boot ID confirmé après redémarrage.
- OpenSSH utilisé temporairement à la demande d'Anouar. Retrait du service et de la carte réseau prévu avant génération de la clé de l'émettrice.
- Configuration `pki/openssl/openssl-issuing.cnf` extraite du modèle P1 §6.3 pour GRP04. Transfert dans la VM et mise hors réseau à effectuer. Aucune clé d'émettrice générée à ce stade.

### 2026-12-16 — test de lecture de la sauvegarde réussi — Anouar

- Capture enregistrée et indexée. Le déchiffrement de `rca-backup-20261216.tar.gz.enc` suivi de `tar tzf -` affiche les fichiers attendus, dont `root/private/root.key.pem`, le certificat, la CRL, la configuration et les fichiers de base de la CA.
- Code de sortie affiché, 0. `pipefail` avait été activé pendant la préparation de la sauvegarde. Aucun secret ni contenu de clé privée affiché.
- Test de déchiffrement et lecture validé sur cette capture, sans restauration complète ni essai après déconnexion physique du support.
- Prochaines étapes, synchroniser et démonter le support, le détacher de la VM et le conserver séparément. Préparer la VM émettrice et un support distinct pour les échanges publics.

### 2026-12-16 — sauvegarde chiffrée en cours de validation — Anouar

- Anouar a autorisé l'effacement de la clé USB. Ses sorties confirment une partition FAT32 ZALS-BACKUP, UUID 7838-73F7, et il confirme la réussite du test de copie/lecture de 32 Mo proposé. Ce test ne valide pas toute la capacité ni la fiabilité à long terme.
- Support attaché à la VM comme `/dev/sda1`. Capture complémentaire enregistrée, signature de la CRL vérifiée avec résultat `verify OK`.
- Première tentative de sauvegarde échouée avec `Verify failure` et `bad password read`. Seconde tentative sans erreur visible, puis empreinte SHA-256 affichée pour `/mnt/usb/rca-backup-20261216.tar.gz.enc`.
- La capture ne montre pas le test de déchiffrement et de lecture de l'archive. Sauvegarde non encore déclarée validée.
- Travail enregistré sur la branche PKI depuis une copie de travail temporaire, afin de conserver le checkout utilisateur sur sa branche d'audit.

### 2026-12-16 — vérification de la racine et CRL initiale — Anouar

- Capture complémentaire enregistrée et indexée. `openssl verify -CAfile certs/root.cert.pem certs/root.cert.pem` retourne OK.
- Lecture de la CRL réussie. Émetteur AtlasLog Root CA GRP04, lastUpdate au 16 décembre 2026 à 20:32:29 GMT et nextUpdate au 14 juin 2027 à 20:32:29 GMT, soit 180 jours.
- La commande de génération n'apparaît pas dans la capture. La lecture de l'émetteur et des dates ne vérifie pas la signature de la CRL.
- Prochaines étapes, vérifier cette signature puis préparer la sauvegarde chiffrée sur un support dédié. Disponibilité du support à confirmer.

### 2026-12-16 — certificat racine créé — Anouar

- Dossiers initialement créés sous `/root/root/pki/root`, puis déplacés vers `/root/pki/root`. Import de la configuration GRP04 confirmé par Anouar.
- Anouar confirme la génération de la clé chiffrée et la restriction de ses permissions. Aucune clé privée ni phrase de passe collectée.
- Capture `P1-S1-01` enregistrée et indexée. Sujet et émetteur identiques, CN AtlasLog Root CA GRP04, CA:TRUE, usages critiques Certificate Sign et CRL Sign.
- Validité affichée du 16 décembre 2026 à 20:30:29 GMT au 13 décembre 2036 à 20:30:29 GMT, soit les 3650 jours demandés.
- Témoin de la cérémonie non communiqué, à compléter sans présumer sa présence. Relecture Louki en attente.
- Prochaines étapes, vérification cryptographique du certificat, CRL initiale, sauvegarde chiffrée et transfert des fichiers publics.

### 2026-12-16 — préparation de la configuration racine — Anouar

- Anouar confirme la création des dossiers et fichiers initiaux de la CA, sans erreur signalée.
- `pki/openssl/openssl-root.cnf` créé depuis le modèle de P1 §6.2, groupe remplacé par GRP04.
- Pour éviter la saisie longue dans la console, préparation locale de `pki/atlaslog-pki-config.iso`, contenant uniquement cette configuration publique. Contenu de l'ISO contrôlé avec xorriso. ISO exclue de Git par les règles existantes.
- Adaptation du transfert pour KVM, lecture par le CD-ROM virtuel sans ajout de carte réseau. Import dans la VM à confirmer. Aucune clé de CA générée à cette étape.

### 2026-12-16 — contrôle dans la console hors ligne — Anouar

- Capture complémentaire enregistrée et indexée. `hostname` affiche `atl-rca-GRP04`, `ip -br a` montre uniquement `lo`, et `systemctl status ssh` indique que l'unité est introuvable.
- Une première saisie `systemctl ssh` comporte une erreur corrigée dans la même capture. Elle n'affecte pas le résultat de la commande suivante.
- Date affichée, 16 décembre 2026 à 19:45:03 UTC. Exactitude de l'heure à confirmer avant émission des certificats.
- Prochaine étape, préparer les dossiers et la configuration de la racine avec des commandes courtes.

### 2026-12-16 — isolement de la racine — Anouar

- Nom de la VM désormais `atl-rca-GRP04`. Hostname et redémarrage confirmés par les sorties terminal fournies par Anouar.
- Capture `P0-07-01` enregistrée et indexée. Elle montre la VM arrêtée et la liste du matériel sans carte réseau dans virt-manager. Contrôleur USB présent.
- Relecture Louki en attente. La capture ne prouve pas la désinstallation d'OpenSSH.
- Prochaine étape, démarrer via la console, vérifier les interfaces et l'heure avant de préparer la configuration de la racine.

### 2026-12-16 — reprise AN-01 — Anouar

- Capture de préparation de la racine ajoutée dans `evidence/P1/` et indexée.
- Groupe confirmé par Anouar, GRP04. Utiliser GRP04 pour la suite. Conserver les anciennes captures et leurs noms tels quels. Cette capture affiche encore `atl-rca-GRP01`.
- Capture vérifiée par l'assistant. Relecture du livrable AN-01 par Louki à effectuer.
- Ubuntu 24.04.3 LTS, OpenSSL 3.0.13 et 3,1 Go disponibles sur la partition racine visibles. Les mises à jour et le redémarrage ne sont pas confirmés par cette capture.
- Préparation réalisée via SSH temporaire à la demande d'Anouar, écart à l'installation sans SSH du playbook. Retirer SSH et l'interface réseau avant la génération des clés de la CA.
- Prochaine étape, nommer la VM active pour GRP04, terminer la préparation et documenter son isolement réseau.
## 2026-12-21 — Anouar — Préparation du client atl-cli-GRP04

- Client accessible en SSH sur son réseau NAT de préparation, adresse relevée 192.168.122.99. Ubuntu 24.04.5 LTS et renommage en atl-cli-GRP04 confirmés dans les sorties transmises.
- WireGuard installé ; paire de clés générée dans /etc/wireguard, sans contenu de clé privée transmis ni versionné. Configuration du tunnel en attente de la clé publique wg-ext et de la confirmation du peer par Louki. Endpoint annoncé dans la PR #9 : zals-grp04.ddns.net:51823, sans handshake encore démontré.
- Certificat public pki/public/root.cert.pem transféré au client, installé sous /usr/local/share/ca-certificates/atlaslog-root-GRP04.crt. update-ca-certificates indique 1 added ; openssl verify -CApath /etc/ssl/certs ~/root.cert.pem retourne OK.
- Preuve conservée sans modification : [confiance de la racine sur le client](../evidence/P1/AN-08-confiance-ca_atl-cli-GRP04_20261221_anouar.png). La confiance système de la racine est démontrée ; les tests HTTPS du véritable site restent à réaliser après raccordement réseau et émission du certificat serveur.

## 2026-12-21 — Anouar — Relevé intermédiaire des services du client

- Quatre captures du relevé ports TCP/UDP, services actifs et unités activées au démarrage ajoutées sous evidence/P2/P2-S3-02-partiel-*. Images conservées sans modification et indexées comme état intermédiaire.
- 21 services actifs et 49 unités service activées affichés. SSH écoute sur toutes les adresses ; filtrage nftables temporaire depuis l’hôte Fedora vérifié dans les sorties transmises, restriction finale à atl-admin en attente du VPN. SMTP et DNS écoutent sur loopback.
- Désactivation de ModemManager, multipathd.service et multipathd.socket confirmée dans les sorties transmises. Udisks2 actif, Snap et Apport encore activés : décisions restantes à documenter avant clôture P2-S3.
- Le relevé complet des ports avant désactivation n’a pas été collecté. La liste des services antérieure existe dans les échanges ; aucune preuve avant modification n’est recréée. TXT complet du relevé courant encore à transférer depuis le client. Relecture Louki en attente.

## 2026-12-21 — Anouar — Import du relevé complet des services client

- Relevé TXT du 21 décembre à 13:14:02 UTC importé sans modification dans evidence/P2/P2-S3-02-partiel_atl-cli-GRP04_20261221_anouar.txt. Complète les quatre captures du même relevé, avec les détails des processus lisibles.
- Tableau des décisions commencé dans systems/services/atl-cli-GRP04.md. P2-S3 reste ouvert pour les services sans justification finale et le manque de relevé complet avant modification.

## 2026-12-21 — Anouar — Conservation de la configuration client

- Onze fichiers de configuration importés depuis l’archive fournie par Anouar dans systems/hardening/atl-cli-GRP04/etc/. Aucun secret trouvé au contrôle gitleaks. Espaces finaux des commentaires et lignes finales vides de login.defs nettoyés ; dix autres fichiers inchangés. Archive et clés privées hors dépôt.
- Documentation des paramètres, tests transmis et limites dans systems/hardening/atl-cli-GRP04/README.md. Dernier score Lynis transmis : 74, seuil de 75 encore non atteint ; aucune clôture de P2.
- Tableau services actualisé pour les confirmations Snap, Apport et Udisks2 reçues après le relevé intermédiaire. Captures finales et paramètres effectifs à collecter. Bannières exportées contenant encore la version Ubuntu, état conservé explicitement.

## 2026-12-21 — Anouar — Complément de durcissement client préparé

- Comparaison de la configuration exportée avec P2-S1b et P2-S2 ; contrôles restants regroupés dans systems/hardening/finish-client.sh, réservé à Ubuntu 24.04 x86_64 / atl-cli-GRP04. Documentation des mesures et exceptions dans finish-client.md.
- Script avec inspection par défaut, sauvegardes root-only, garde de machine, validation de la politique SSH et restauration du drop-in en cas d’erreur de validation/reload. Pas de modification de pare-feu, routes, montage disque ou clés privées. Application et audit séparés pour permettre le test d’une nouvelle connexion avant le scan.
- Bash syntaxe, refus des modes dangereux sur cet hôte et validation de la configuration candidate par le parseur OpenSSH local vérifiés ; contrôle gitleaks sans secret. L’application et le score restent à vérifier sur la VM, aucun déploiement revendiqué.
- Tableau de remédiations créé dans systems/lynis/remediations-atl-cli-GRP04.md. Dernier score observé transmis toujours 74 ; objectif ≥75 et preuves finales encore ouverts.

## 2026-12-21 — Anouar — Client durci, Lynis 76 et export vérifié

- finish-client.sh --apply exécuté à 13:50:55 UTC sur atl-cli-GRP04, Ubuntu 24.04. Nouvelle connexion par clé avant audit, puis score Lynis réel 76 avec 282 tests. Seuil requis de 75 atteint sur le client ; ne clôture pas les deux CA ni AN-09.
- Capture originale du hostname et du résultat conservée dans evidence/P2/P2-S1-02_atl-cli-GRP04_20261221_anouar.png. Rapport complet importé dans systems/lynis/apres/atl-cli-GRP04_20261221.txt, codes ANSI de présentation et espaces finaux retirés sans modification des résultats.
- Export courant assemblé dans evidence/P2/P2-S1-02-verifications_atl-cli-GRP04_20261221_anouar.txt : identité, SSH/sudo, nftables/iptables, audit, paquets, paramètres et services/timers. Quinze fichiers de configuration mis à jour à partir de l’export réel. Archive et rapport DAT brut conservés hors Git, pas de secret trouvé par gitleaks sur l’export.
- Vérifié : SSH publickey avec AllowGroups zals-admins, groupe sudo vide, sudoers valides, audit actif avec neuf règles et lost=0, paramètres noyau ciblés, sysstat avec timers. Des captures spécifiques P2-S2/P2-S4 et vérifications après redémarrage restent à collecter.
- Deux warnings maintenus : PKGS-7392 nomme krb5-locales, libgssapi-krb5-2, libk5crypto3, libkrb5-3 et libkrb5support0 ; mises à jour encore à traiter. FIRE-4512 reste documenté avec la vue nftables effective, aucun test désactivé. VPN, services optionnels, validation finale depuis atl-admin et relecture encore ouverts.

## 2026-12-21 — Anouar — Paramètres SSH en capture et suivi des paquets

- Capture originale P2-S2-01 ajoutée sans modification, montrant le hostname et les paramètres effectifs sshd -T : publickey seul, root et mots de passe interdits, AllowGroups zals-admins, trois essais, bannière. Tests depuis atl-admin encore en attente du tunnel.
- Sorties transmises : apt-get upgrade indique 0 upgraded / 0 not upgraded. Installed et Candidate correspondent à 1.20.1-6ubuntu2.13 pour les cinq paquets Kerberos précédemment signalés, depuis noble-security. Constats ajoutés au tableau de remédiations ; le rapport Lynis antérieur à 76 reste inchangé.

## 2026-12-21 — Anouar — Preuve sudo P2-S4-01 du client

- Capture originale conservée dans evidence/P2/P2-S4-01_atl-cli-GRP04_20261221_anouar.png. Hostname, politique 10-zals et six paramètres lisibles ; zals-admins contient anouar, groupe sudo vide.
- sudo -l -U nobody indique que ce compte non privilégié n’est pas autorisé. Journal sudo avec deux commandes, hostname, utilisateur et horodatage visible. Complète les tests précédents de nouvelle session, sudo whoami et compte temporaire supprimé. Relecture Louki encore requise.

## 2026-12-21 — Anouar — Contrôles ciblés après redémarrage client

- Redémarrage du seul client puis reconnexion SSH confirmés par Anouar. Deux captures originales ajoutées et indexées sous P2-S1-02-postboot-*.
- Résultats visibles : nftables/auditd actifs, sudo whoami=root, ip_forward=0, kptr_restrict=2 ; SSH PasswordAuthentication no, AuthenticationMethods publickey, AllowGroups zals-admins ; règles nftables inchangées et chargées. Pas d’assertion sur des paramètres non montrés.
- Accès SSH depuis le NAT Fedora et sortie permissive conservés pendant la préparation. Le parcours final depuis atl-admin, les tests métier et la clôture des politiques réseau attendent toujours le VPN.

## 2026-12-21 — Anouar — Audit client après reboot, indice 82

- Archive de vérification du client relue, identité d’export du 21 décembre à 15:15:13 UTC. Rapport Lynis 3.1.8 complet après reboot importé séparément de celui à 76 : 82/100, 282 tests, seul warning FIRE-4512. Images originales du résumé et du hostname/score conservées sans modification, indexées P2-S1-02-postboot.
- PKGS-7392 absent du nouveau rapport. Inventaire confirmant les cinq paquets Kerberos en 1.20.1-6ubuntu2.13 ; résultats antérieurs conservés comme historique. Aucun test Lynis désactivé pour augmenter l’indice.
- Export courant de SSH/sudo, pare-feu, audit, paquets, paramètres et services ajouté en TXT. Neuf règles audit actives avec lost=0, timers sysstat présents, 19 services running et 46 unités service enabled. Quinze configurations inchangées par rapport aux copies déjà versionnées, après le nettoyage de présentation documenté.
- Inventaire du client actualisé : libvirt ubuntu24.04, hostname atl-cli-GRP04, Ubuntu 24.04.5 LTS / noyau 6.8.0-155-generic, IP NAT 192.168.122.99. Allocations hyperviseur conservées avec source du 20 décembre, états CA non réinterprétés.
- Seuil de 75 validé sur le client ; arrêt des itérations de score. VPN et administration finale, preuves métier, décisions de services restantes, CA hors ligne et relecture continuent séparément.

## 2026-12-21 — Anouar — Test fonctionnel de la journalisation audit

- Fichier temporaire vide créé avec mktemp sous /etc/ssh/ puis supprimé ; aucune configuration SSH existante modifiée. ausearch sur le chemin exact montre CREATE/openat et DELETE/unlinkat avec success=yes, key=ssh_config, auid=anouar et uid/euid=root, événements 24363 et 24373 à 15:20:22.
- Résultat relu dans la sortie transmise par Anouar. La journalisation locale de modifications du répertoire SSH est démontrée ; réception SIEM distante non testée. Aucun nouveau scan Lynis requis pour ce test.

## 2026-12-21 — Louki — DDNS et vue WAN F18, preuve partielle LO-01b

- Capture fournie : nslookup zals-grp04.ddns.net 8.8.8.8 résout vers la même IP publique que celle retournée par api.ipify.org. Cette IP est lisible dans l’image ; elle n’est pas masquée.
- Vue WAN OPNsense : règle IPv4 UDP F18 vers WAN adresse et alias de ports P_WG, suivie d’une règle de blocage. Cette vue ne montre ni le contenu de l’alias ni une validation du trafic après application.
- Captures inchangées : [DDNS](../evidence/P0/P0-06-01_atl-vpn-GRP04_20261221_louki.png), [vue F18](../evidence/P1/P1-02-01_atl-vpn-GRP04_20261221_louki.png). Constat et limites dans [la relecture LO-01b](02-Playbook/Preuves-LO-01b-DDNS-F18.md).
- Restent à fournir : réservation DHCP du WAN, redirection UDP 51821–51824 sur la box vers ce WAN, définition de P_WG et test externe. Pas de clôture de LO-01b ou de validation du tunnel.

## 2026-12-21 — Louki — Connectivité LAN admin et SIEM, preuve partielle LO-01c

- Deux captures originales : atl-admin-GRP04 depuis la PR #10, remplacée ensuite par le [relevé du 27 décembre](../evidence/P0/P0-07-02_atl-admin-GRP04_20261227_louki.png), et [atl-siem-GRP04](../evidence/P0/P0-07-02_atl-siem-admin-GRP04_20261221_louki.png) depuis la PR #12.
- Chaque capture montre hostnamectl --static, ip -br a et quatre réponses au ping vers 10.100.0.2 sans perte. Adresses invitées ens33 : admin 10.100.0.4/27, SIEM 10.100.0.3/27.
- Les deux images portaient initialement le même nom de fichier sur des branches différentes. Elles ont été renommées sans modification de leur contenu pour éviter un remplacement lors de l’intégration.
- Les captures prouvent la connectivité invitée observée. Elles ne montrent pas le raccordement VMnet2 dans l’hyperviseur ni la totalité de l’installation ; ces preuves restent à fournir avant clôture de LO-01c. Voir [la relecture](02-Playbook/Preuves-LO-01c-connectivite.md).

## 2026-12-27 — Anouar — Audits des CA hors ligne

- atl-ica-GRP04 atteint 75 après un relevé initial à 65. Auditd, comptabilité système et politique nftables documentés. AIDE vérifie ensuite 3 364 entrées sans différence au premier contrôle.
- atl-rca-GRP04 atteint 76 après des relevés à 59 puis 69. Les index APT et les paquets ont été transférés hors ligne. Le dernier paquet compté par apt-check, libdrm-amdgpu1, est arrivé comme nouvelle dépendance de la mise à jour de fwupd. Le relevé apt-check transmis après installation ne liste plus de mise à jour de sécurité standard. Le rapport Lynis final ne contient plus PKGS-7392 et conserve FIRE-4512.
- Les captures et extraits TXT des deux CA figurent dans l’index des preuves. Les trois VM d’Anouar atteignent le seuil Lynis de 75. Les autres validations AN-09, dont les tests d’administration liés au VPN et la relecture de l’équipe, restent ouvertes.

## Modèle d’entrée

### AAAA-MM-JJ — séance N — prénom

- **Fait :**
- **Décisions :**
- **Incidents :**
- **Temps passé :**
- **Prochaine étape :**
