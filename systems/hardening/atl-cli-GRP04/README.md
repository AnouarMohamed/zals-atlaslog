# Configuration observée du client atl-cli-GRP04

Les onze fichiers sous `etc/` sont des copies de la configuration du client Ubuntu 24.04.5 LTS, transférées par Anouar le 21 décembre 2026. Seuls les espaces de fin de ligne et lignes finales vides de login.defs ont été nettoyés ; ses paramètres restent inchangés. Les dix autres fichiers sont identiques aux originaux. L’archive de transfert reste hors dépôt. Aucun mot de passe, fichier shadow, contenu de clé privée ou configuration WireGuard contenant une clé n’est inclus. Ces fichiers décrivent un état intermédiaire ; ils ne sont pas un script de déploiement.

## Fichiers et validation

| Copie | Destination invitée | État observé et limites |
|---|---|---|
| [nftables.conf](etc/nftables.conf) | /etc/nftables.conf | Entrée et transit drop, sortie accept. SSH temporaire depuis 192.168.122.1, DHCP et ICMPv6 autorisés. Syntaxe, chargement, activation au démarrage et nouvelle connexion SSH testés dans les échanges. La restriction VPN finale reste à réaliser. |
| [00-atlaslog.conf](etc/ssh/sshd_config.d/00-atlaslog.conf) | /etc/ssh/sshd_config.d/00-atlaslog.conf | Root, mots de passe et authentification interactive interdits ; clé publique autorisée. Redirections TCP/agent et X11 interdites. sshd -t puis nouvelle connexion par clé réussis ; paramètres effectifs vérifiés. Accès final depuis atl-admin et restriction par groupe SSH encore à configurer. |
| [10-zals](etc/sudoers.d/10-zals) | /etc/sudoers.d/10-zals | Groupe zals-admins, journal /var/log/sudo.log, use_pty et durée de cache de cinq minutes. Mode invité 0440. visudo -c valide ; nouvelle session membre de zals-admins sans groupe sudo et sudo whoami=root vérifiés. Compte temporaire hors groupe refusé puis supprimé. |
| [50-atlaslog.rules](etc/audit/rules.d/50-atlaslog.rules) | /etc/audit/rules.d/50-atlaslog.rules | Six règles chargées selon auditctl -l, comptes, sudoers et répertoire SSH. Audit actif, aucun événement perdu au relevé transmis. Déclenchement d’un événement de test non encore capturé. |
| [pwquality](etc/security/pwquality.conf.d/99-atlaslog.conf) | /etc/security/pwquality.conf.d/99-atlaslog.conf | minlen 14, difok 4, contrôles dictionnaire et nom utilisateur, enforcement root. common-password contenait déjà pam_pwquality et pam_unix yescrypt dans les sorties transmises. Aucun test de changement de mot de passe enregistré. |
| [limits](etc/security/limits.d/99-atlaslog.conf) | /etc/security/limits.d/99-atlaslog.conf | Limites core souple et dure à zéro pour utilisateurs et root. ulimit -Sc et -Hc à zéro dans une nouvelle session selon confirmation d’Anouar. Ne configure pas les limites propres aux services systemd. |
| [debsums](etc/default/debsums) | /etc/default/debsums | CRON_CHECK=daily. debsums -s n’a produit aucune sortie selon Anouar. |
| [login.defs](etc/login.defs) | /etc/login.defs | UMASK 027. Autres paramètres conservés ; pas de politique d’expiration appliquée aux comptes. Le champ ENCRYPT_METHOD de ce fichier ne remplace pas la configuration effective PAM yescrypt. |
| [hosts](etc/hosts) | /etc/hosts | FQDN du client sur 127.0.1.1 ; site www.grp04.atlaslog.local vers 10.100.0.161. hostname -f et getent vérifiés dans les échanges. Aucun accès HTTPS encore démontré. |
| [issue](etc/issue), [issue.net](etc/issue.net) | /etc/issue, /etc/issue.net | Notice d’accès présente et affichage SSH confirmé par Anouar. La version Ubuntu est encore incluse dans les deux fichiers ; ne pas affirmer que la bannière est dépourvue de version OS. |

Les validations ci-dessus proviennent des sorties ou confirmations transmises par Anouar. Elles n’impliquent pas qu’une capture existe pour chaque test. Les captures exigées P2-S2 et P2-S4 restent à collecter et les copies sont à faire relire par Louki.

## Mesures hors de cette archive

- Services : voir [tableau des décisions](../../services/atl-cli-GRP04.md). Désactivations de Snap, Apport et Udisks2 réalisées après le relevé P2-S3 de 13:14 ; un nouveau relevé avec captures reste nécessaire.
- AIDE 0.18.6 : aideinit a créé aide.db et aide.db.new ; le contrôle a trouvé six différences sur des journaux et un horodatage de timer, code 4. Le journal audit a changé pendant son calcul d’empreinte. Baseline non remplacée. Timer quotidien observé, COPYNEWDB=no ; règles de gestion des journaux actifs à revoir. Configurations AIDE non incluses dans cette archive.
- Postfix local-only, bannière smtpd_banner=$myhostname ESMTP selon postconf. Configuration Postfix non incluse dans l’archive.
- Progression Lynis transmise : 59 initialement, puis 64, 66, 67, 73 et 74. Dernier score déclaré 74, donc seuil requis de 75 non atteint. Le rapport courant complet et la capture finale restent à importer.
- Warning FIRE-4512 : vue iptables vide alors que les règles nftables inet sont chargées et filtrent. Conserver ce constat avec les deux sorties ; ne pas masquer le test ou ajouter des règles sans nécessité pour augmenter le score.

## Reprise et précautions

Ne pas copier tout le répertoire etc/ sur une autre machine. Vérifier les chemins, les besoins, les autres règles et la source d’administration avant chaque adaptation. Le fichier nftables contient flush ruleset et une adresse d’administration propre au NAT libvirt d’Anouar. Installer le groupe zals-admins et une clé publique testée avant d’appliquer les restrictions sudo/SSH. Valider avec nft -c -f, sshd -t et visudo -c, garder une console ouverte et tester une nouvelle connexion.

Ces copies ne démontrent ni une clôture de P2 ni la validation préalable de P1. VPN, services métier, certificats réels, chemin d’administration final, justificatifs des services restants et relecture sont encore nécessaires.
