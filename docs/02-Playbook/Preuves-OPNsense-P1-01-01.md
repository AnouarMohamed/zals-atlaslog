# Preuves OPNsense du 20 décembre 2026

Ces deux captures documentent un état observé de `atl-vpn-GRP04`. Elles ne clôturent pas seules LO-01.

| Capture | Résultat observable |
|---|---|
| [Tableau de bord](../../evidence/P1/P1-01-01-dashboard_atl-vpn-GRP04_20261220_louki.png) | GUI affichée à l'adresse LAN 10.100.0.2, hostname atl-vpn-GRP04.grp04.atlaslog.local, OPNsense 26.7.11p3-amd64 |
| [Interfaces](../../evidence/P1/P1-01-01-interfaces_atl-vpn-GRP04_20261220_louki.png) | WAN em0 à 10.0.0.23/27, passerelle 10.0.0.1, LAN em1 à 10.100.0.2/27. em2 et em3 non attribuées. Interfaces WireGuard distinctes visibles |

- Contexte, GUI OPNsense affichée dans un navigateur, captures fournies par Louki. Le hostname du poste client n'est pas visible et reste à confirmer.
- Commande ou opération, consultation du tableau de bord puis de la vue d'ensemble des interfaces.
- Résultat attendu pour cette preuve partielle, observer l'accès à l'adresse LAN et relever la version et les adresses affichées.
- Résultat obtenu, les éléments listés dans le tableau sont visibles et l'inventaire est actualisé en conséquence.
- Interprétation, ces images établissent l'affichage de la GUI à son adresse LAN. Elles ne suffisent pas à prouver l'absence d'accès WAN, la restriction à atl-admin, une configuration HTTPS valide ou l'absence de mises à jour disponibles.

Compléter LO-01 par la configuration d'écoute et d'accès au service d'administration, les tests depuis les zones autorisées et refusées, et le résultat du contrôle de mises à jour. La barre d'adresse affiche « Non sécurisé », sans permettre de conclure ici au protocole exact ou à l'état de la chaîne de confiance.

Les captures montrent WG_MGMT à 10.100.10.1/27, WG_PROD à 10.100.0.33/27, WG_DMZ à 10.100.0.65/27 et WG_EXT à 10.100.0.161/27. Les adresses observées de WG_PROD et WG_DMZ diffèrent du tableau des réseaux tunnel dans les valeurs de référence. Faire confirmer les adresses retenues par le responsable réseau avant de configurer les peers. Cette preuve ne modifie pas silencieusement le plan de référence.

La mémoire du tableau de bord est affichée sur un total de 1997 Mo et le widget disque sur un système de fichiers de 12,0 Go. Ces affichages ne remplacent pas le relevé de la RAM allouée et de la capacité totale des disques virtuels dans l'hyperviseur.
