# Politique de snapshots — AtlasLog ZALS (GRP04)

> Référence : [Dossier d'architecture — §26. Politique de snapshots](../docs/01-Architecture/Dossier-architecture.md)
> et [Playbook P4 — P4-S3](../docs/02-Playbook/P4-Virtualisation-socle.md).
> Exigence : **P4-S3** · Rédacteur : Soufiane · Relecteur : Louki · Preuve : `P4-S3-01`.

Cette politique s'applique aux **4 PC** du groupe et à **toutes les VM** du labo
(`atl-vpn-GRP04`, `atl-siem-GRP04`, `atl-admin-GRP04`, `atl-dc-GRP04`, `atl-rca-GRP04`,
`atl-ica-GRP04`, `atl-web-GRP04`, `atl-db-GRP04`, `atl-cli-GRP04`).

## 1. Pourquoi les snapshots sont sensibles

Un snapshot de VM contient **tout le disque** de la machine et, lorsqu'il est pris
avec la mémoire, **l'intégralité de sa RAM** : clés privées, mots de passe en clair
ou en mémoire, clé LUKS déverrouillée, tickets Kerberos, secrets applicatifs.
**Le voler revient à voler la machine elle-même.** Un snapshot n'est donc pas une
sauvegarde : c'est une copie complète et figée d'un système, à manipuler comme un
secret.

## 2. Règles

| Règle | Contenu |
|---|---|
| **Qui peut créer / restaurer** | Le **responsable de la VM uniquement** (voir tableau ci-dessous). Toute restauration est annoncée au groupe dans `docs/journal-de-bord.md` (qui, quelle VM, quel snapshot, pourquoi). |
| **Nommage** | `AAAAMMJJ-<jalon>-<motif>` en minuscules, sans espace, par exemple `20261215-J1-avant-wireguard`, `20261220-J6-avant-gpo`, `20261220-J7-forensique`. Un snapshot sans nom conforme est renommé ou supprimé. |
| **Rétention** | **2 snapshots maximum par VM** : le dernier jalon validé et l'état « avant une modification risquée ». Suppression dès que l'étape suivante est validée. |
| **Mémoire** | Snapshots **sans mémoire** (« Snapshot the virtual machine's memory » décoché), **sauf besoin forensique explicite** (challenge C12 / Volatility). |
| **Contrôleur de domaine** | **Aucune restauration** de snapshot sur `atl-dc-GRP04` : risque de corruption de l'AD par *USN rollback*. En cas de problème : réparation ou réinstallation. |
| **PKI** | Les snapshots de `atl-rca-GRP04` et `atl-ica-GRP04` sont **chiffrés** et conservés **sur le PC d'Anouar uniquement**. |
| **Stockage** | Les snapshots ne sont **jamais** copiés dans le dépôt Git, sur un drive partagé ou sur une clé non chiffrée. Les fichiers `.vmem`, `.vmsn`, `.vmss`, `.vmdk`, `.zip` sont bloqués par `.gitignore`. |
| **Traçabilité** | Chaque snapshot créé, supprimé ou restauré est inscrit dans `virtualization/registre-snapshots.md`. |

### Responsables par VM

| VM | Responsable | Remarque |
|---|---|---|
| `atl-vpn-GRP04`, `atl-siem-GRP04`, `atl-admin-GRP04` | Louki | — |
| `atl-dc-GRP04` | Soufiane | DC, restauration interdite |
| `atl-rca-GRP04`, `atl-ica-GRP04`, `atl-cli-GRP04` | Anouar | CA, snapshots chiffrés sur le PC d'Anouar |
| `atl-web-GRP04`, `atl-db-GRP04` | Zakaria | `atl-db` contient la clé LUKS, snapshot sensible |
| VM d'analyse BloodHound / Volatility (PC-ANOUAR) | Anouar | hors VM du labo |

## 3. Exception forensique (C12 — Volatility)

Le dump mémoire du DC nécessite un snapshot **avec mémoire** :

1. Poser l'artefact avec `identity/ad/14-artefact-forensic.ps1` sur `atl-dc-GRP04`.
2. Sur le PC hôte de Soufiane : `atl-dc-GRP04 → VM → Snapshot → Take Snapshot`,
   nom `AAAAMMJJ-J7-forensique`, **cocher « Snapshot the virtual machine's memory »**.
3. Copier `*.vmem` **et** `*.vmsn` du snapshot, calculer
   `Get-FileHash .\*.vmem -Algorithm SHA256`, noter l'empreinte dans la chaîne de preuve.
4. Transférer vers le PC d'Anouar par **clé USB chiffrée** (le dump contient des secrets réels).
5. **Ne jamais restaurer** ce snapshot. Le supprimer après l'analyse (et inscrire la
   suppression dans le registre et dans `virtualization/forensics/rapport-volatility.md`).

## 4. Application et preuve (P4-S3)

Chaque membre, sur son PC :

1. `VM → Snapshot → Snapshot Manager` : supprimer les snapshots non conformes
   (plus de 2, sans nom conforme, avec mémoire sans justification), renommer les
   autres selon `AAAAMMJJ-<jalon>-<motif>`.
2. Mettre à jour `virtualization/registre-snapshots.md` et `inventory/vms.md`
   (colonne « Snapshot courant »).
3. Prendre la capture **`P4-S3-01`** : Snapshot Manager d'une VM par PC, noms conformes,
   2 snapshots au maximum →
   `evidence/P4/P4-S3-01_<vm>_AAAAMMJJ_<prenom>.png`.
4. Commit : branche `docs/soufiane/p4-s3-snapshots`,
   message `docs(p4-s3): politique de snapshots et registre`.

## 5. Rappels

- Un snapshot **n'est pas une sauvegarde** : la sauvegarde de référence est celle de
  P3 (restic chiffré, 3-2-1). Ne jamais compter sur un snapshot pour restaurer une
  donnée.
- Un snapshot avec mémoire fige aussi les **sessions et tickets** : ne pas le laisser
  traîner, ne pas le copier, ne pas le partager.
- Un snapshot trop ancien (mois) consomme de l'espace disque et ralentit la VM :
  le supprimer dès que l'étape est validée.
