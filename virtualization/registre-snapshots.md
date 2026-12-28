# Registre des snapshots — AtlasLog ZALS (GRP04)

> Tenu par chaque membre pour ses VM, relu par le responsable de la VM.
> Règles : `virtualization/politique-snapshots.md` (P4-S3).
> Nommage : `AAAAMMJJ-<jalon>-<motif>` · **2 snapshots maximum par VM** ·
> sans mémoire sauf exception forensique · **aucune restauration de snapshot du DC**.

## Snapshots actifs

| Date | VM | Nom du snapshot | Avec mémoire ? | Auteur | Motif | Supprimé le |
|---|---|---|---|---|---|---|
| 2026-12-21 | atl-dc-GRP04 | 20261221-J1-dc-avant-promotion | non | soufiane | état avant promotion AD, à ne jamais restaurer depuis la promotion | |
| 2026-12-28 | atl-dc-GRP04 | 20261228-J6-dc-apres-durcissement | non | soufiane | dernier jalon validé (AD, GPO, pare-feu, PingCastle « après »), DC — ne jamais restaurer | |
| 2026-12-20 | atl-vpn-GRP04 | 20261220-J1-valide | non | louki | jalon P1 validé (à confirmer par Louki) | |
| 2026-12-20 | atl-siem-GRP04 | 20261220-J1-valide | non | louki | jalon P1 validé (à confirmer par Louki) | |
| 2026-12-20 | atl-admin-GRP04 | 20261220-J1-valide | non | louki | jalon P1 validé (à confirmer par Louki) | |

> Les lignes de `atl-vpn`, `atl-siem` et `atl-admin` sont des **exemples à ajuster** par chaque responsable lors de
> la mise en conformité (P4-S3) : ne conserver que les snapshots réellement présents
> dans le Snapshot Manager, puis mettre à jour la colonne « Supprimé le ».

## Snapshots supprimés (historique)

| Date | VM | Nom du snapshot | Avec mémoire ? | Auteur | Motif | Supprimé le |
|---|---|---|---|---|---|---|
| | | | | | | |

## Exception forensique — C12 (Volatility)

| Date | VM | Nom du snapshot | Avec mémoire ? | Auteur | Motif | Supprimé le |
|---|---|---|---|---|---|---|
| AAAA-MM-JJ | atl-dc-GRP04 | AAAAMMJJ-J7-forensique | **oui** | soufiane | dump mémoire C12 (jamais restauré) | |

> Règles de saisie :
> - une ligne par snapshot ; « Supprimé le » ne se remplit qu'après suppression
>   effective dans `VM → Snapshot → Snapshot Manager` ;
> - pour l'exception forensique, préciser dans le rapport Volatility l'empreinte
>   SHA-256 du `.vmem`, la date de transfert par clé USB chiffrée et la date de
>   suppression ;
> - ne jamais inscrire ici de mot de passe, de clé ou de chemin de secret.
