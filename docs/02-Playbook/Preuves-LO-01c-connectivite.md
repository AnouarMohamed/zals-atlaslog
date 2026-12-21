# LO-01c — Connectivité invitée admin et SIEM

| Capture originale de Louki | Constat vérifié |
|---|---|
| [Admin](../../evidence/P0/P0-07-02_atl-admin-GRP04_20261221_louki.png) | hostname atl-admin-GRP04 ; ens33 10.100.0.4/27 ; ping vers 10.100.0.2, quatre paquets reçus sur quatre. |
| [SIEM](../../evidence/P0/P0-07-02_atl-siem-GRP04_20261221_louki.png) | hostname atl-siem-GRP04 ; ens33 10.100.0.3/27 ; ping vers 10.100.0.2, quatre paquets reçus sur quatre. |

Les images ont été renommées pour distinguer les deux VM ; leurs octets sont identiques aux originaux des PR #10 et #12. La capture SIEM ajoutée via #12 est conservée dans cette consolidation, sans reprendre ses marqueurs de conflit ni son tableau corrompu.

## Portée et limites

La connectivité IP invitée vers la passerelle LAN est démontrée. Une adresse invitée et un ping ne prouvent pas le choix de VMnet2 dans les paramètres de l’hyperviseur. Ajouter ces captures pour chaque VM avant de clôturer cette partie de LO-01c. La version OS complète, les allocations, la configuration SSH finale et l’installation des services métier ne sont pas démontrées par ces deux images.

Aucune capture manquante n’est recréée, aucune tâche d’installation complète n’est déclarée terminée. La consolidation préserve les autres lignes de l’index et le journal de main.
