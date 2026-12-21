# Remédiations du client atl-cli-GRP04

Dernier résultat vérifié après reboot : **82**, 282 tests, Lynis 3.1.8 ; [rapport courant](apres/atl-cli-GRP04_20261221-postboot.txt). Le warning paquets PKGS-7392 est absent ; seul FIRE-4512 subsiste avec les règles nftables effectives conservées dans l’export. Rapports et capture antérieurs à 76 conservés comme historique. Cette étape dépasse le seuil client ; AN-09 reste ouvert pour les CA, le parcours VPN et les validations restantes.

État au 21 décembre 2026, après exécution du complément finish-client.sh sur la VM. Le score initial de 59 est illustré par la capture historique du 9 décembre. Le score de 76 est illustré par la nouvelle capture et le [rapport complet](apres/atl-cli-GRP04_20261221.txt). Les scores intermédiaires proviennent des sorties transmises par Anouar.

| Contrôle | Mesure et résultat transmis | État / preuve |
|---|---|---|
| PKGS-7390, PKGS-7392 | Attente de la fin réelle d’unattended-upgrades ; apt-get check et dpkg --audit sans anomalie, puis treize mises à jour installées. | Score transmis après correctifs : 64. Pas de suppression du verrou dpkg ni arrêt forcé du processus. |
| FIRE-4512 | nftables inet filter chargé, entrée/transit drop, sortie accept. Nouvelle session SSH depuis Fedora réussie. Vue iptables vide. | Warning conservé et documenté ; pas de faux correctif iptables, ni désactivation du test. Restriction VPN finale en attente. |
| AUTH-9262 | libpam-pwquality installé, PAM actif ; minlen 14 et contrôles dictionnaire/utilisateur. | Fichiers dans systems/hardening/atl-cli-GRP04. Changement réel de mot de passe sous cette politique non testé. |
| ACCT-9628, ACCT-9630 | Auditd actif ; six règles initiales puis trois compléments chargés. | Neuf règles et lost=0 dans l’export après reboot. Test du 21 décembre transmis : CREATE et DELETE d’un fichier temporaire sous /etc/ssh/, success=yes, key=ssh_config, identité anouar et privilèges root, événements 24363/24373. Collecte distante encore à valider. |
| NAME-4404, AUTH-9328 | FQDN corrigé dans hosts et UMASK 027 dans login.defs. | hostname -f et valeur UMASK transmis. |
| PKGS-7370 | Debsums installé, CRON_CHECK=daily, contrôle debsums -s sans sortie selon Anouar. | Aucun écart signalé par ce contrôle ; exécution quotidienne future non encore observée. |
| SSH-7408 / P2-S2 | Connexion par clé testée, mots de passe/root interdits, réduction des essais/sessions et des redirections. | Paramètres effectifs transmis et nouvelle session réussie. Score transmis : 73. Tests depuis atl-admin et restrictions finales en attente. |
| P2-S4 | zals-admins seul groupe d’élévation utilisé par Anouar, journal sudo actif, test du compte hors groupe refusé puis compte supprimé. | Vérifié dans les sorties et la capture P2-S4-01 indexée, incluant un refus pour nobody et les commandes journalisées. Le groupe lxd reste présent et son besoin/risque doit être revu séparément. |
| KRNL-5820, BANN-7126, BANN-7130 | Limites core de session à zéro et notice locale/SSH affichée. | Test ulimit confirmé par Anouar. Copies initiales contiennent encore une ligne Ubuntu ; le complément la retirera. |
| FINT-4350 | AIDE installé, baseline créée ; six fichiers de journaux/timer changés détectés, code 4. | Timer quotidien et COPYNEWDB=no observés. Aucun remplacement aveugle de la baseline ; gestion des fichiers volatils à revoir. |
| MAIL-8818 | Postfix limité à loopback ; bannière sans logiciel ni OS vérifiée par postconf. | Dernier score transmis : 74, warning SMTP absent du résultat suivant. |
| P2-S3 | ModemManager/multipathd arrêtés et désactivés, puis Snap masqué, Apport/Udisks2 désactivés selon sorties ou confirmations. | Captures et TXT de 13:14 intermédiaires, antérieurs aux trois dernières désactivations. Relevé complet avant modifications manquant. Revue des services restants encore ouverte. |

## Complément appliqué sur le client

Voir [finish-client.md](../hardening/finish-client.md) et [le script](../hardening/finish-client.sh). Application du 21 décembre à 13:50:55 UTC, puis nouvelle connexion par clé et audit. Export vérifié : paquets/comptabilité, paramètres noyau, valeurs futures login.defs, minclass, neuf règles audit et directives SSH restantes. Score réel **76**, 282 tests. Les restrictions de modules sont configurées, pas une preuve de leur absence après redémarrage. Le rapport conserve deux warnings : PKGS-7392 (cinq paquets Kerberos) et FIRE-4512 (vue iptables vide, filtrage nftables actif). Le score requis est atteint, la clôture complète reste conditionnelle aux points ci-dessous.

## Vérification ultérieure des cinq paquets signalés

Anouar transmet apt-get update et apt-get upgrade : 0 upgraded, 0 not upgraded. apt-cache policy indique Installed = Candidate = 1.20.1-6ubuntu2.13 pour krb5-locales, libgssapi-krb5-2, libk5crypto3, libkrb5-3 et libkrb5support0, depuis noble-security. Le nouvel inventaire après reboot confirme ces versions et le nouveau rapport Lynis ne contient plus PKGS-7392. Les cinq paquets sont au niveau candidat des dépôts configurés au moment du contrôle ; cela ne prouve pas l’absence de toute vulnérabilité et le rapport historique n’est pas réécrit.

## Points à ne pas modifier pour obtenir un score artificiel

- Conserver le warning iptables avec preuve du filtrage nftables effectif.
- Ne pas remplacer PAM yescrypt par un schéma différent pour satisfaire une détection générique de paramètres SHA512.
- Pas de rotation forcée ou d’expiration des comptes existants sans politique validée ; defaults futurs du playbook documentés séparément.
- Pas de repartitionnement automatique, modification de GRUB, blocage des supports des CA, remontage noexec de /tmp ni suppression de services sans examen des usages.
- Les outils du client de test, dont nmap, sont intentionnels. Toute alerte associée doit être justifiée.

## Conditions de clôture

Lynis réel ≥75 avec capture et rapport, remédiations et exceptions relues ; tests SSH positifs et négatifs avec les bonnes sources ; preuve sudo et audit ; services/ports avec décisions complètes ; règles réseau finales ; durcissement séparé des deux CA hors ligne ; relecture Louki. La préparation du client seule ne ferme pas AN-09, et le prérequis de validation P1 reste à régulariser avant clôture P2.
