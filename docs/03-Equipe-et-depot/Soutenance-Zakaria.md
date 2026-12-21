# Soutenance · Zakaria · Web et données

## Introduction · 30 secondes

« Je vais suivre le trajet d’une demande de consultation de clients, du navigateur à PostgreSQL. Je montrerai ensuite comment vérifier que les données restent récupérables après une panne. »

Dessiner le trajet prévu avant de lancer la démonstration.

~~~text
atl-cli → OPNsense 443 → atl-web 8443 (nginx)
                              ↓ 127.0.0.1:5000
                         Gunicorn / Flask
                              ↓ TLS sur WireGuard
                       atl-db 10.100.0.67:5432
                              ↓
                        pgdata sur LUKS2
~~~

## Démonstration · trois minutes

1. **Accès web.** Depuis atl-cli, ouvrir le nom public en HTTP. Montrer la redirection HTTPS et le certificat. Sur atl-web, montrer avec `ss -lnt` que Gunicorn écoute sur la boucle locale. Expliquer pourquoi le navigateur ne voit pas le port 8443.
2. **Accès aux données.** Ouvrir /clients dans une fenêtre privée sans session. Attendre un refus 401. Se connecter avec le compte de démonstration préparé, montrer les quatre derniers caractères des champs masqués puis se déconnecter. Actualiser /clients pour vérifier le refus.
3. **Restauration.** Présenter la preuve datée de restauration S3 dans une base séparée. Montrer les noms des deux bases, les effectifs, l’empreinte ordonnée des clients et la durée mesurée. Préciser si les deux copies locales dépendent du même disque physique.

Si une étape reste à valider, le dire explicitement. Préparer une capture ou une vidéo de secours après chaque démonstration réussie. Ne jamais projeter le coffre, le fichier d’environnement ou des clés privées.

## Questions probables du jury

**Pourquoi conserver TLS dans le tunnel WireGuard ?** Le tunnel relie les pairs réseau. PostgreSQL vérifie aussi l’identité du serveur auprès de la PKI via verify-full. Avec l’adresse IP configurée, le certificat doit inclure 10.100.0.67 dans ses SAN.

**Pourquoi bcrypt et LUKS ensemble ?** bcrypt permet de vérifier les mots de passe sans les enregistrer en clair. LUKS chiffre le volume fermé. Une fois le volume ouvert, les permissions du système et de PostgreSQL restent essentielles.

**Que garantit le masquage ?** Flask tronque les valeurs avant de générer le HTML. Les valeurs complètes existent encore dans PostgreSQL. Un accès direct à la base contourne ce contrôle d’affichage.

**Comment prouver la restauration ?** Vérifier le SHA-256 de l’export puis restaurer dans une base distincte. Comparer les effectifs et les données ordonnées à état constant. Le MD5 du projet sert à la comparaison des clients. Il ne prouve ni l’authenticité de la sauvegarde ni la restauration de tous les privilèges.

**Que faire si le poste manque de mémoire ?** Distinguer l’auteur des configurations, l’hôte réel des VM et l’opérateur des essais. Montrer l’inventaire actualisé et expliquer les adaptations du réseau NAT.

## À compléter avant le passage

Relever les deux scores Lynis avant et après, la date de la dernière restauration, sa durée et une limite encore ouverte. Pour chaque chiffre, préparer le lien vers la preuve et le nom du relecteur. Voir la [procédure de validation](Validation-Zakaria.md).
