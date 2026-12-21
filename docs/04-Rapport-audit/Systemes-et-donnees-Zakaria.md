# Systèmes et données · contribution de Zakaria

Brouillon pour Soufiane. Les choix ci-dessous décrivent la configuration proposée. Compléter les résultats à partir des preuves datées après déploiement.

## Périmètre et flux

Les deux serveurs Ubuntu 24.04 consomment chacun 1 Gio de mémoire allouée et un vCPU. Les adresses WireGuard sont 10.100.0.66 pour le web et 10.100.0.67 pour PostgreSQL. Le poste initial dispose de 7,70 Gio utilisables. Confirmer les hôtes effectifs dans l’inventaire avant les tests. En cas de transfert, adapter le DNS VMware et l’interface NAT sur chaque VM.

OPNsense publie HTTP et HTTPS sur 8080 et 8443. nginx redirige vers le nom public, termine TLS et transmet les requêtes à Gunicorn sur la boucle locale. Le pare-feu de la base limite PostgreSQL au serveur web via wg0. L’administration SSH est réservée à atl-admin. La vérification combine les flux autorisés, les refus journalisés et un essai de sortie directe par la carte NAT.

## Durcissement et exploitation

L’audit initial et l’audit final utilisent Lynis sur chaque VM. Comparer les services et ports actifs, la configuration SSH effective et les droits sudo. Documenter les écarts et l’impact des corrections. Le seuil du projet est de 75 par VM. Après validation du socle, contrôler le confinement de nginx avec une lecture interdite et son événement noyau.

| VM | Score initial | Score final | Services retirés et motifs | Risques résiduels | Preuves |
|---|---|---|---|---|---|
| atl-web-GRP04 | À mesurer | À mesurer | À relever | À évaluer | En attente |
| atl-db-GRP04 | À mesurer | À mesurer | À relever | À évaluer | En attente |

## Données et continuité

Le montage pgdata sur LUKS2 protège les données à l’arrêt. Une machine déverrouillée reste exposée aux accès privilégiés. La clé de secours et l’en-tête doivent rester hors VM. Le client PostgreSQL impose verify-full. Les comptes applicatifs utilisent bcrypt de coût 12. La contrainte SQL contrôle le format des empreintes. Les champs carte et identifiant sont masqués dans la réponse HTML par défaut, les valeurs complètes restent dans la base de démonstration.

La stratégie 3-2-1 prévoit la base, un dépôt restic local sur support distinct et un dépôt S3. Vérifier la séparation physique du support avant de conclure à la conformité. La restauration doit réussir dans une base isolée. Comparer SHA-256 du fichier, effectifs des deux tables et MD5 ordonné des clients sans écriture concurrente. Cette comparaison ne vérifie pas tous les rôles du serveur ni le contenu intégral des comptes.

À renseigner après exercice avec la date du dernier export restaurable, la durée de restauration, toute perte constatée, les écarts et les mesures correctives. Rattacher les résultats au [registre des preuves](../../evidence/INDEX.md) et suivre la [procédure de validation](../03-Equipe-et-depot/Validation-Zakaria.md).
