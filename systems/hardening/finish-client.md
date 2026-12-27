# Complément de durcissement du client

`finish-client.sh` est réservé à **Ubuntu 24.04 x86_64, hostname atl-cli-GRP04**, avec un compte anouar déjà membre de zals-admins et une clé autorisée testée. Il refuse l’hôte Fedora, les CA et les autres VM. Aucun score Lynis n’est promis ; le seuil du projet reste 75.

Ce complément adapte P2-S1 et P2-S2 à l’état déjà configuré du client. Il s’agit de préparation indépendante du réseau de l’équipe, pas d’une validation de P1 ni d’une clôture de P2. Lire les sections commentées du script avant la première exécution. Ne jamais le lancer sur une CA.

## Exécution

Depuis Fedora, à la racine du dépôt :

```bash
scp systems/hardening/finish-client.sh anouar@192.168.122.99:~/finish-client.sh
ssh -t anouar@192.168.122.99 'sudo bash ~/finish-client.sh --apply'
```

Garder une autre session SSH ou la console virt-manager ouverte. Les nouvelles clés ne sont pas générées, les clés existantes ne sont pas remplacées. Après application, tester une nouvelle connexion par clé depuis Fedora. `--apply` n’exécute ni redémarrage ni scan Lynis.

Après réussite de cette nouvelle connexion :

```bash
ssh -t anouar@192.168.122.99 'sudo bash ~/finish-client.sh --audit'
scp anouar@192.168.122.99:/tmp/atlaslog-client-evidence.tar.gz /tmp/
```

`--audit` préserve le précédent rapport Lynis côté root, exécute une seule analyse avec la version déjà installée, puis exporte le rapport et les vérifications. Une capture du résultat réel ≥75 avec hostname reste exigée par le playbook ; un rapport TXT ne la remplace pas. Si le score reste inférieur, examiner les résultats sans désactiver des tests.

Autres modes : `--inspect` (défaut, lecture seule) ; `--collect` (export sans modification de configuration ni audit). Les modes autres qu’inspection créent un répertoire root-only sous /var/lib/atlaslog-hardening. L’export est créé atomiquement dans /tmp avec mode 0600 et propriétaire anouar. Les secrets SSH/WireGuard, authorized_keys, shadow et les bases AIDE ne sont pas exportés.

## Mesures appliquées

| Section | Mesure |
|---|---|
| Paquets | Installer ceux de la baseline : auditd, audispd-plugins, libpam-pwquality, apt-listchanges, needrestart, debsums, acct, sysstat, rkhunter, apt-show-versions. Pas de dist-upgrade, suppression de paquets ni interruption forcée du gestionnaire de paquets. |
| Noyau | Pas de forwarding, refus des redirections/source routing IPv4, rp_filter souple pour le futur WireGuard, protections liens et informations noyau. Ne pas abaisser des valeurs kptr/ptrace déjà plus restrictives. Appliquer uniquement le fichier propre au client, sans recharger tous les autres fichiers sysctl. |
| Comptes | Conserver UMASK 027 et minlen 14, ajouter minclass 3. Définir les valeurs futures de vieillissement du playbook 90/1/14 dans login.defs ; aucun chage ni changement d’expiration sur les comptes existants. |
| Comptabilité | Activer acct et la collecte sysstat, avec ses timers lorsqu’ils existent. Vérifier ensuite leur état dans l’export et la croissance des fichiers lors des tests. |
| Audit | Conserver les six règles existantes, ajouter surveillance du journal sudo et du pare-feu, et commandes privilégiées execve pour les sessions humaines. Ne pas appliquer si les règles sont immuables. |
| Modules | Empêcher le futur chargement de cramfs, freevxfs, hfs, hfsplus, dccp, sctp, rds et tipc. Aucun module chargé n’est retiré de force. Prise d’effet pour un module déjà chargé à vérifier au prochain redémarrage. |
| Bannières | Notice d’accès sans version OS dans issue et issue.net. |
| SSH | AllowGroups zals-admins, AuthenticationMethods publickey, délais et refus des tunnels ; port 22 et chemins réseau inchangés. Tester la syntaxe et la politique effective pour anouar depuis le NAT de préparation avant reload. Restaurer l’ancien drop-in si validation/reload échoue. Une vraie connexion neuve reste à tester par Anouar. |

## Exceptions et limites

- Ne pas modifier nftables, les routes, le port SSH ni les interfaces. La sortie reste permissive pendant la préparation ; l’administration exclusive depuis atl-admin et le tunnel sont à finaliser avec Louki.
- Conserver IPv6. Sa désactivation de la baseline n’est pas appliquée sans justification ni tests du futur chemin réseau.
- Conserver les supports USB et UDF. Les CA et leur transfert hors ligne sont hors périmètre. Le script ne configure pas GRUB et ne demande aucune phrase de passe.
- Ne pas remonter /tmp, repartitionner, changer les droits de tous les homes ou remplacer la configuration PAM. Ces mesures nécessitent une vérification des usages et des applications.
- Ne pas ajouter de paramètres SHA512 pour gagner un point alors que le compte utilise PAM yescrypt. Pas de tentative de cassage ou de mesure de résistance cryptographique.
- Ne pas réinitialiser AIDE/rkhunter, approuver une base de référence automatiquement, arrêter auditd ou désactiver un test Lynis. Le bruit AIDE des journaux doit être traité en conservant les contrôles utiles.
- Les services optionnels restants, la collecte distante, les comptes nominatifs de l’équipe et le parcours final atl-admin restent à examiner. Aucun compte sans clé ni mot de passe connu n’est créé automatiquement.

## Sauvegardes et échecs

Avant les modifications, sauvegarder les fichiers gérés existants dans le répertoire root-only de l’exécution et enregistrer les chemins initialement absents. Les paquets, services et paramètres noyau ne constituent pas une transaction globale : une erreur arrête le script, conserve les modifications déjà faites et indique le répertoire du journal. Ne pas relancer aveuglément après une erreur. La restauration automatique porte seulement sur le fichier SSH pendant sa validation et son reload ; les autres retours arrière doivent être examinés avec le journal, les fichiers sauvegardés et le relevé sysctl antérieur.

Le script a été vérifié localement pour sa syntaxe et ses gardes d’exécution. Les modifications système et le résultat Lynis nécessitent l’exécution réelle sur le client et les sorties d’Anouar. La présence du script dans Git ne constitue pas une preuve de déploiement.

Références : [playbook P2](../../docs/02-Playbook/P2-Systemes-socle.md), [OpenSSH sshd_config](https://man7.org/linux/man-pages/man5/sshd_config.5.html), [paramètres du noyau Linux](https://www.kernel.org/doc/html/latest/admin-guide/sysctl/kernel.html).
