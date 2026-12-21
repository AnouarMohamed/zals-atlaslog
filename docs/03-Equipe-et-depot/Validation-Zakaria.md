# Validation des VM web et base de données

Demande aux volontaires disposant de RAM libre. Pouvez-vous héberger les deux VM ou en prendre une chacun, exécuter les contrôles ci-dessous et me transmettre les sorties expurgées avec la date, la VM et la commande en échec ? Zakaria assure les corrections. Confirmer les hôtes avec Louki avant de déplacer un peer. Une seule instance active par adresse.

## P0 et P1 · Louki et Anouar

1. Suivre [P0](../02-Playbook/P0-Preparation.md). Ubuntu Server 24.04, 1 vCPU et 1 Gio par VM. Prévoir 15 Go pour atl-web-GRP04 et 20 Go pour atl-db-GRP04, plus un disque vide de 10 Go pour LUKS et un support distinct pour la sauvegarde. Les captures du PC de Zakaria restent à sa charge.
2. Après LO-02, adapter les modèles de network/wireguard à /etc/wireguard/wg0.conf (root, 0600). Générer les clés sur chaque VM selon [P1 §4](../02-Playbook/P1-Reseau-socle.md), transmettre uniquement les clés publiques. Remplacer le DDNS, la clé publique du hub et ens33 selon le poste. Vérifier le handshake et la sortie Internet via Louki. Masquer les adresses publiques.
3. Pour le test initial, suivre P1 §7 en remplaçant les deux blocs de création de fichiers du §7.1 par web/app/minimal.py sous /opt/atlasapp et web/systemd/atlasapp-p1.service installé sous le nom atlasapp.service. Après AN-02, utiliser web/nginx/atlaslog.conf avec la chaîne serveur et émettrice. Vérifier nginx -t, puis les tests P1-S2 depuis atl-cli après LO-03. La redirection utilise le nom public fixe.
4. Après LO-05, adapter VMNAT_DNS et ens33 dans systems/firewall/nftables-atl-*.conf. Vérifier le DNS de VMnet8 chez l’hébergeur. Depuis la console, sauvegarder la configuration actuelle et suivre P1 §10.2 avec nft -c avant activation. Ces fichiers remplacent la table inet filter. Contrôler LOCK, les refus journalisés et le maintien du tunnel.

## P2 · Anouar

Sur chaque VM, conserver la console ouverte et exécuter bash systems/hardening/check-atl.sh avant puis après [P2](../02-Playbook/P2-Systemes-socle.md). Comparer services, ports et index Lynis (objectif ≥ 75). Consigner les services réellement désactivés. Créer les comptes et le groupe zals-admins avant de poser systems/sudo/10-zals via visudo (0440). Vérifier sudo dans une deuxième session.

Installer la bannière et vérifier les clés depuis atl-admin avant de placer systems/ssh/00-zals.conf dans /etc/ssh/sshd_config.d/. Le préfixe 00 donne priorité aux paramètres du projet sur les valeurs cloud-init. Vérifier sshd -t et sshd -T avant rechargement. Confirmer une nouvelle connexion par clé et le refus du mot de passe avant de fermer la console.

## P3 · Louki, Soufiane et Anouar

1. **ZA-04** — Suivre [P3-S1](../02-Playbook/P3-Donnees-socle.md) après validation P2. Identifier le disque vide par taille et identifiant avant tout formatage. Ne jamais supposer que sdb est libre. Conserver la clé de secours et la sauvegarde d’en-tête hors VM et hors Git. Exécuter bash data/luks/check-pgdata.sh en root après ouverture, puis effectuer le contrôle volume fermé du playbook avant de rouvrir.
2. **ZA-05** — Après AN-02, installer PostgreSQL 16 sur le volume monté avec la dépendance systemd du playbook. Poser les fichiers de db/postgresql selon P3, servir la chaîne complète, vérifier le SAN 10.100.0.67 et l’écoute sur le tunnel. Créer le rôle svc-web avec LOGIN, définir le mot de passe avec la commande interactive de psql, puis créer atlasapp. Exécuter schema.sql une seule fois avec psql en tant que postgres.
3. Copier web/app dans /opt/atlasapp sur le serveur web. Conserver le répertoire venv de P1. Installer les dépendances avec venv/bin/pip install -r requirements.txt. Remplacer les marqueurs de env.example dans /etc/atlasapp/env (root:atlasapp, 0640). Utiliser une clé de session aléatoire d’au moins 32 caractères. Depuis /opt/atlasapp, lancer le chargement avec la commande ci-dessous. Les comptes existants gardent leurs mots de passe. Utiliser une base de démonstration dédiée.

~~~bash
sudo systemd-run --wait --pty --collect --uid=atlasapp --property=EnvironmentFile=/etc/atlasapp/env /opt/atlasapp/venv/bin/python /opt/atlasapp/seed.py
~~~

4. Remplacer l’unité P1 par web/systemd/atlasapp.service, recharger systemd et redémarrer atlasapp. Tester connexion, déconnexion et refus anonyme sur /clients. Vérifier les 200 clients fictifs, les deux comptes, le rejet du texte clair, zéro hachage non conforme et la connexion TLS dans pg_stat_ssl pendant une requête.
5. **ZA-06** — Après AN-05, vérifier avec Anouar la région et le nom réel du bucket. Suivre P3-S3 pour les deux dépôts dédiés. Remplir /etc/restic/env depuis data/backup/env.example (syntaxe Bash, root 0600). Conserver le mot de passe restic au coffre. Vérifier que /srv/backup est un montage distinct. Installer zals-backup.sh dans /usr/local/sbin (0700), le service et le timer dans /etc/systemd/system. La rétention supprime les anciennes sauvegardes au-delà de 7 quotidiennes et 4 hebdomadaires. Vérifier la politique et les droits avant activation.
6. Lancer le service puis, sans écriture applicative entre les deux opérations, exécuter bash data/backup/restore-test.sh en root. Contrôler SHA-256, effectifs et MD5 des clients. La base séparée et le répertoire temporaire restent sur le volume pour inspection. Les retirer après revue. Vérifier le timer quotidien.

## Retour des preuves

Suivre les [conventions](../02-Playbook/Conventions-captures-commits.md) et le [backlog](Taches-par-membre.md). Joindre P1-S3-01, P1-S2-01 à 04, P1-S5-02, les preuves P2 des deux VM et celles de P3-S1 à S3. Ne transmettre aucun secret. Indiquer le véritable opérateur et faire valider chaque exigence par son relecteur avant clôture.

## Challenges · après validation du socle

- **ZA-07** — Appliquer le [profil nginx et la procédure de test](../../systems/apparmor/README.md). Louki vérifie le fonctionnement normal et le refus journalisé.
- **ZA-08** — Chaque responsable exécute en root `bash systems/cis/check.sh > relevé.txt 2>&1` sur ses VM Ubuntu. Examiner et expurger les sorties, puis nommer le fichier selon C4. Renseigner le [classeur de suivi](../../systems/cis/controles.xlsx). Les 24 numéros sont internes. Inscrire la version du référentiel et la référence CIS exacte avant revue. Renseigner au moins 20 contrôles applicables par VM, justifier les N/A et joindre les résultats SCA des agents disponibles. Les AC restent isolées. K3s attend son déploiement. Un code de commande ne suffit pas pour conclure à la conformité.
- **ZA-09** — Sur les seules données fictives, suivre [C5](../02-Playbook/C-Challenges.md) avec Soufiane. Capturer les mêmes clients avant et après, puis laisser MASKING=on même si la démonstration échoue. Contrôler le statut HTTP 200 et la présence de lignes clients avant de vérifier l’absence des numéros complets dans la réponse.
- **ZA-10** — Suivre le [compte rendu de reprise](../../data/luks/exercice-perte-cle.md) sur une copie isolée. Aucune suppression de slot sur la VM de référence.
- **ZA-11** — Après AN-13, chiffrer db_password selon C10. Supprimer DB_PASSWORD de /etc/atlasapp/env, installer web/systemd/creds.conf sous /etc/systemd/system/atlasapp.service.d/ puis recharger systemd et redémarrer atlasapp. La clé de session reste fournie par le fichier protégé. Pour réexécuter seed.py, ajouter à systemd-run l’option `--property=LoadCredentialEncrypted=db_password:/etc/atlasapp/db_password.cred`. Vérifier P6-C1-01 avec Louki en root, sans afficher les valeurs.

~~~bash
systemctl is-active atlasapp
systemctl show atlasapp -p LoadCredentialEncrypted
pid=$(systemctl show atlasapp -p MainPID --value)
test "$pid" -gt 0 && test -r "/proc/$pid/environ" && grep -zc '^DB_PASSWORD=' "/proc/$pid/environ"
~~~

Le dernier grep doit afficher 0 et retourner 1. Un fichier inaccessible ne permet pas de conclure. Vérifier ensuite la connexion et la page clients.

## Bonus · après validation des challenges

- **ZA-12** — Examiner avec Anouar le [modèle Object Lock et la sonde dédiée](../../cloud/s3/immutable-grp04.md). Ne jamais tester la suppression sur une sauvegarde.
- **ZA-13** — Sur le poste Docker, placer temporairement le certificat public racine vérifié dans web/app/root.cert.pem. Construire avec `docker build -t atlasapp:1.0 web/app`. Contrôler `docker run --rm --entrypoint id atlasapp:1.0` (UID et GID 10001). Aucun secret dans le contexte. Suivre B7 pour l’import.
- Pour AN-20, ajouter `fsGroup: 10001` au securityContext du pod et utiliser `defaultMode: 0440` pour atlasapp-cred afin de permettre la lecture par le groupe applicatif. Monter db_password sous /run/credentials, conserver /tmp inscriptible et ne pas injecter DB_PASSWORD dans envFrom. Vérifier `kubectl -n atlasapp exec deploy/atlasapp -- test -r /run/credentials/db_password` puis tester l’accès aux clients et la validation TLS. Le modèle B7 initial en 0400 nécessite une adaptation.

## Rapport

Soufiane relit la [contribution systèmes et données](../04-Rapport-audit/Systemes-et-donnees-Zakaria.md) une fois les mesures et preuves disponibles.
