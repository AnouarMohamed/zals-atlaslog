# Configuration observée du client atl-cli-GRP04

Résultat courant après redémarrage : **Lynis 82/100, 282 tests**, export du 21 décembre 2026 à 15:15:13 UTC. Le [rapport complet après reboot](../../lynis/apres/atl-cli-GRP04_20261221-postboot.txt) et les deux captures indexées P2-S1-02-postboot prouvent le dépassement du seuil de 75 sur ce client. Seul warning restant : FIRE-4512 ; règles nftables actives vérifiées. Le score ne clôture pas les tests VPN, les CA ou l’ensemble de P2.

Les quinze fichiers sous `etc/` sont les copies de la configuration exportée après application réelle de finish-client.sh et audit du 21 décembre 2026. Les espaces de fin de ligne et lignes finales vides de login.defs, ainsi que les lignes finales vides de default/sysstat, ont été nettoyés ; leurs paramètres restent inchangés. Les treize autres fichiers sont identiques aux originaux exportés. L’archive de transfert reste hors dépôt. Aucun mot de passe, fichier shadow, contenu de clé privée ou configuration WireGuard contenant une clé n’est inclus. Ces fichiers décrivent l’état courant observé ; leur présence ne signifie pas que P2 est clôturé.

## Fichiers et validation

| Copie | Destination invitée | État observé et limites |
|---|---|---|
| [nftables.conf](etc/nftables.conf) | /etc/nftables.conf | Entrée et transit drop, sortie accept. SSH temporaire depuis 192.168.122.1, DHCP et ICMPv6 autorisés. Syntaxe, chargement, activation au démarrage et nouvelle connexion SSH testés dans les échanges. La restriction VPN finale reste à réaliser. |
| [00-atlaslog.conf](etc/ssh/sshd_config.d/00-atlaslog.conf) | /etc/ssh/sshd_config.d/00-atlaslog.conf | Root, mots de passe et authentification interactive interdits ; AuthenticationMethods publickey et AllowGroups zals-admins vérifiés dans l’export effectif. Redirections TCP/agent, tunnel et X11 interdits. Validation du script et nouvelle connexion par clé avant audit confirmées dans les échanges. Accès final depuis atl-admin encore à valider. |
| [10-zals](etc/sudoers.d/10-zals) | /etc/sudoers.d/10-zals | Groupe zals-admins, journal /var/log/sudo.log, use_pty et durée de cache de cinq minutes. Mode invité 0440. visudo -c valide ; nouvelle session membre de zals-admins sans groupe sudo et sudo whoami=root vérifiés. Compte temporaire hors groupe refusé puis supprimé. |
| [50-atlaslog.rules](etc/audit/rules.d/50-atlaslog.rules) | /etc/audit/rules.d/50-atlaslog.rules | Six règles chargées selon auditctl -l, comptes, sudoers et répertoire SSH. Audit actif, aucun événement perdu au relevé transmis. Déclenchement d’un événement de test non encore capturé. |
| [90-atlaslog-client.rules](etc/audit/rules.d/90-atlaslog-client.rules) | /etc/audit/rules.d/90-atlaslog-client.rules | Surveillance du journal sudo et du pare-feu, execve privilégié des sessions humaines. Présence effective des neuf règles et lost=0 vérifiés dans l’export audit.txt. |
| [pwquality](etc/security/pwquality.conf.d/99-atlaslog.conf) | /etc/security/pwquality.conf.d/99-atlaslog.conf | minlen 14, minclass 3, difok 4, contrôles dictionnaire et nom utilisateur, enforcement root. common-password contenait déjà pam_pwquality et pam_unix yescrypt dans les sorties transmises. Aucun test de changement de mot de passe enregistré. |
| [limits](etc/security/limits.d/99-atlaslog.conf) | /etc/security/limits.d/99-atlaslog.conf | Limites core souple et dure à zéro pour utilisateurs et root. ulimit -Sc et -Hc à zéro dans une nouvelle session selon confirmation d’Anouar. Ne configure pas les limites propres aux services systemd. |
| [debsums](etc/default/debsums) | /etc/default/debsums | CRON_CHECK=daily. debsums -s n’a produit aucune sortie selon Anouar. |
| [login.defs](etc/login.defs) | /etc/login.defs | UMASK 027, valeurs futures PASS_MAX_DAYS 90, PASS_MIN_DAYS 1 et PASS_WARN_AGE 14. Aucun changement de date d’expiration des comptes existants. Le champ ENCRYPT_METHOD de ce fichier ne remplace pas la configuration effective PAM yescrypt. |
| [hosts](etc/hosts) | /etc/hosts | FQDN du client sur 127.0.1.1 ; site www.grp04.atlaslog.local vers 10.100.0.161. hostname -f et getent vérifiés dans les échanges. Aucun accès HTTPS encore démontré. |
| [issue](etc/issue), [issue.net](etc/issue.net) | /etc/issue, /etc/issue.net | Notice d’accès sans version Ubuntu après le complément ; contenu exact vérifié dans l’export. Les premiers fichiers avec version restent dans l’historique Git. |
| [sysctl](etc/sysctl.d/99-atlaslog-client.conf) | /etc/sysctl.d/99-atlaslog-client.conf | Paramètres appliqués dans la sortie du script ; sous-ensemble effectif vérifié dans settings.txt. IPv6 conservé, reverse-path souple pour le futur VPN. Après redémarrage annoncé par Anouar, captures confirmant ip_forward=0 et kptr_restrict=2 ; autres valeurs non toutes revérifiées après boot. |
| [modules](etc/modprobe.d/99-atlaslog-client.conf) | /etc/modprobe.d/99-atlaslog-client.conf | Restrictions de chargement configurées ; aucun module retiré de force. Aucun blocage USB/UDF appliqué. |
| [sysstat](etc/default/sysstat) | /etc/default/sysstat | ENABLED=true ; timers collecte et résumé visibles dans services.txt, collecte déjà datée. Paquet acct installé et service activé ; ne pas confondre service oneshot et unité running. |

Les validations ci-dessus proviennent de l’export réel et des sorties transmises par Anouar. Le [rapport de vérifications](../../../evidence/P2/P2-S1-02-verifications_atl-cli-GRP04_20261221_anouar.txt) assemble les fichiers de cet export avec leur nom source. La capture P2-S2-01 des paramètres SSH effectifs est indexée. La capture P2-S4-01 montre la politique sudo, les groupes, le refus pour nobody et les commandes journalisées. Les tests depuis atl-admin (P2-S2-02) restent à réaliser ; une sortie TXT ne les remplace pas. Relecture Louki en attente.

## Mesures hors de cette archive

- Services : voir [tableau des décisions](../../services/atl-cli-GRP04.md). Un export courant des ports, unités actives, unités enabled et timers complète celui de 13:14 ; nouvelles captures P2-S3 et décisions sur les services optionnels encore nécessaires.
- AIDE 0.18.6 : aideinit a créé aide.db et aide.db.new ; le contrôle a trouvé six différences sur des journaux et un horodatage de timer, code 4. Le journal audit a changé pendant son calcul d’empreinte. Baseline non remplacée. Timer quotidien observé, COPYNEWDB=no ; règles de gestion des journaux actifs à revoir. Configurations AIDE non incluses dans cette archive.
- Postfix local-only, bannière smtpd_banner=$myhostname ESMTP selon postconf. Configuration Postfix non incluse dans l’archive.
- Progression Lynis : 59 initialement, puis 64, 66, 67, 73, 74 et **76** après le complément réellement appliqué. Rapport courant et capture importés, seuil atteint sur le client. PKGS-7392 signale krb5-locales, libgssapi-krb5-2, libk5crypto3, libkrb5-3 et libkrb5support0 ; contrôle ultérieur apt-cache policy transmis avec les cinq paquets à la version candidate noble-security 1.20.1-6ubuntu2.13. Aucun nouvel audit après ce contrôle, rapport historique conservé.
- Warning FIRE-4512 : vue iptables vide alors que les règles nftables inet sont chargées et filtrent. Conserver ce constat avec les deux sorties ; ne pas masquer le test ou ajouter des règles sans nécessité pour augmenter le score.
- Contrôle courant après redémarrage : score 82, PKGS-7392 absent du rapport. Les cinq paquets Kerberos sont en 1.20.1-6ubuntu2.13 selon l’inventaire du nouvel export. Ne pas présenter cette vérification comme une garantie d’absence de toute vulnérabilité.

## Reprise et précautions

Ne pas copier tout le répertoire etc/ sur une autre machine. Vérifier les chemins, les besoins, les autres règles et la source d’administration avant chaque adaptation. Le fichier nftables contient flush ruleset et une adresse d’administration propre au NAT libvirt d’Anouar. Installer le groupe zals-admins et une clé publique testée avant d’appliquer les restrictions sudo/SSH. Valider avec nft -c -f, sshd -t et visudo -c, garder une console ouverte et tester une nouvelle connexion.

## Contrôle après redémarrage

Anouar confirme le redémarrage puis une reconnexion SSH. Deux captures indexées montrent nftables et auditd actifs, sudo fonctionnel, ip_forward=0, kptr_restrict=2, SSH par publickey limité au groupe zals-admins et règles nftables toujours chargées. Les vérifications portent sur ces paramètres précis ; elles ne remplacent pas un contrôle de tous les services et modules.

L’export d’audit ultérieur confirme neuf règles audit chargées avec lost=0, les paramètres SSH effectifs, les timers sysstat et les quinze fichiers de configuration identiques aux copies du dépôt après normalisation de présentation déjà documentée. Le relevé montre 19 services running et 46 unités service enabled ; la revue des besoins de chaque service reste dans le tableau dédié.

## Test fonctionnel audit du 21 décembre

Sortie transmise par Anouar après création d’un fichier vide temporaire sous /etc/ssh/ puis suppression immédiate : événements 24363 (openat, PATH CREATE, success=yes) et 24373 (unlinkat, PATH DELETE, success=yes) à 15:20:22, key=ssh_config, auid=anouar, uid/euid=root. La création et la suppression sont donc effectivement journalisées par la règle du répertoire ; il ne s’agit pas seulement d’un service actif. Aucun fichier SSH de configuration existant n’a été modifié. Ce résultat est conservé comme constat d’une sortie transmise, sans prétendre qu’une capture de ce test a été collectée. Il ne démontre pas encore la réception par le SIEM distant.

Ces copies ne démontrent ni une clôture de P2 ni la validation préalable de P1. VPN, services métier, certificats réels, chemin d’administration final, justificatifs des services restants et relecture sont encore nécessaires.
