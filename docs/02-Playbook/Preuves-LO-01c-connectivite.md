# LO-01c — Connectivité invitée admin et SIEM

| Capture de Louki | Constat vérifié |
|---|---|
| [Admin — 27/12/2026](../../evidence/P0/P0-07-02_atl-admin-GRP04_20261227_louki.png) | hostname atl-admin-GRP04 ; ens33 10.100.0.4/27 ; `ping -c 4 10.100.0.2`, quatre paquets reçus sur quatre, 0 % de perte. |
| [SIEM — 21/12/2026 (nom historique)](../../evidence/P0/P0-07-02_atl-siem-admin-GRP04_20261221_louki.png) | hostname atl-siem-GRP04 ; ens33 10.100.0.3/27 ; `ping -c 4 10.100.0.2`, quatre paquets reçus sur quatre, 0 % de perte. |

La capture admin du 27 décembre 2026 confirme la connectivité d'`atl-admin-GRP04` vers la passerelle OPNsense. La capture SIEM conservée sous le nom historique `P0-07-02_atl-siem-admin-GRP04_20261221_louki.png` affiche bien `atl-siem-GRP04`. Les anciennes copies renommées du 21 décembre ont été retirées du dépôt ; seuls les fichiers actuels sont référencés ici.

## Portée et limites

La connectivité IP invitée vers la passerelle LAN est démontrée pour les deux VM. Une adresse invitée et un ping ne prouvent pas le choix de VMnet2 dans les paramètres de l’hyperviseur. Le raccordement VMnet2, la version OS complète, les allocations, la configuration SSH finale et l’installation des services métier ne sont pas démontrés par ces images.

Aucune capture manquante n’est recréée, aucune tâche d’installation complète n’est déclarée terminée. La consolidation préserve les autres lignes de l’index et le journal de main.
