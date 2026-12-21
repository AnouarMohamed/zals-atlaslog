# LO-01b — DDNS et règle WAN, constat partiel

| Preuve originale de Louki | Ce qu’elle montre |
|---|---|
| [Résolution DDNS](../../evidence/P0/P0-06-01_atl-vpn-GRP04_20261221_louki.png) | nslookup via 8.8.8.8 et api.ipify.org retournent la même adresse publique pour zals-grp04.ddns.net dans cette capture. |
| [Vue de la règle WAN](../../evidence/P1/P1-02-01_atl-vpn-GRP04_20261221_louki.png) | Interface WAN, règle F18 IPv4 UDP vers WAN adresse et alias P_WG, puis règle de blocage. |

Les images sont conservées sans modification. L’adresse publique est lisible dans la capture DDNS ; aucune identité secrète ou clé privée n’est affichée. La vue de la GUI sur 10.100.0.2 correspond à son adresse LAN, pas à la destination WAN à utiliser pour la redirection sur la box.

## Éléments restant à vérifier

- Réservation DHCP de l’adresse WAN d’OPNsense et correspondance de son interface/MAC.
- Redirection UDP 51821–51824 depuis la box vers cette adresse WAN.
- Contenu exact de l’alias P_WG ; la description tronquée de la règle n’est pas une preuve de ses valeurs.
- État après application et test réel depuis l’extérieur, puis handshake du peer configuré.

Ces captures documentaires peuvent être intégrées sans considérer LO-01b terminé. Ne pas présenter la résolution DNS seule comme une preuve de redirection UDP ou d’accès au VPN. Le port 51823 reste celui du plan pour wg-ext ; sa disponibilité externe reste à tester.
