# Socle AWS AtlasLog GRP04

La préparation vise les tâches AN-03 et AN-05 à AN-08 du backlog, dans la région eu-west-3. Les modifications sont à cibler sur le compte AtlasLog identifié, en préservant les ressources des autres projets.

## Livrables et état de clôture

Le playbook demande des captures de console et de commandes, ainsi que des fichiers de politiques et de configuration. Les six rapports JSON de evidence/P6 sont des traces complémentaires, pas une exigence de rendu propre à chacun ni des substituts aux captures. cloud/resources.json conserve les noms des ressources pour les reprises. Les fichiers de politiques IAM, S3 et EventBridge explicitement demandés sont des configurations AWS distinctes de ces rapports.

| Tâche | État vérifiable dans cette branche et points ouverts |
|---|---|
| AN-03, compte | MFA root et utilisateur, zéro clé root et utilisateur, budget et contact actif documentés. Compteurs root illustrés par get-account-summary, 1 MFA et 0 clé. Groupe grp-admins-grp04, deux politiques et membre capturés, simulations false explicitDeny et true allowed, appel IAM réel réussi après ajout. Relecture Soufiane en attente. Réception d'alerte budgétaire non démontrée. |
| AN-05, backup | Bucket et permissions du compte technique vérifiés. Anouar confirme avoir créé la clé et l'avoir enregistrée dans KeePassXC aws/svc-backup-grp04 le 21 décembre. Aucun identifiant de clé ni secret dans le dépôt. Accès à l'entrée par Zakaria encore à confirmer pour clôturer la remise. |
| AN-06, documents | Paramètres et politiques en console, quatre refus et quatre get CloudShell illustrés. Politique complète et conditions lisibles, relecture Zakaria en attente. |
| AN-07, réseau | Groupes illustrés par trois vues de console, résumé CLI et recherche SSH/RDP vide. Deux sous-réseaux et leurs tables capturés, route Internet uniquement dans la table publique, endpoint privé S3 Gateway Available confirmé. Le 27 décembre, le groupe atlaslog-admin-grp04 est sans règle entrante dans la console. Louki indique que le hub n'a pas d'IPv4 publique stable. La règle SSH limitée au /32 prévue par le playbook reste en attente de décision et de relecture. Identifiants conservés dans cloud/resources.json. |
| AN-08, journalisation | Trail actif en console et paramètres CLI capturés. Règle, cible SNS et droits illustrés. Test PutBucketPolicy, email reçu et même EventId retrouvé dans CloudTrail Paris démontrés. Bucket de logs contrôlé selon les sorties et confirmations transmises, chiffrement et versioning capturés. Relecture Louki et validation de la réutilisation du trail GRP01 encore attendues. |
| Fichiers de configuration P6 | Six chemins demandés présents, motif EventBridge, trois politiques S3/IAM, refus sans MFA et commandes réseau. Comptes expurgés dans les copies de revue. Groupe MFA appliqué et testé par simulation, réseau réellement créé dans CloudShell. Le fichier réseau de reproduction est testé localement avec réponses simulées, sans exécution de création réelle par ce fichier. |

La présence d'images ne clôt pas seule une tâche. Le critère fonctionnel et la relecture par le membre désigné restent nécessaires. Ce tableau concerne P6, pas la clôture des autres tâches d'Anouar.

## Commandes de reproduction du réseau

[vpc/create-vpc.sh](vpc/create-vpc.sh) reprend le plan construit dans CloudShell. Sans argument, il inspecte seulement le VPC identifié par le Name vpc-atlaslog-grp04, après contrôle du CIDR. Il affiche les sous-réseaux, DNS hostnames, routes, endpoints et règles entrantes/sortantes pour relecture, sans certifier à lui seul la conformité.

```bash
bash cloud/vpc/create-vpc.sh --inspect
```

Le mode --create-new est réservé à un environnement où le VPC du projet n'existe pas. Il refuse un nom ou CIDR déjà présents avant toute création, exige l'utilisateur IAM anouar.mohamed et crée le réseau public/privé, une passerelle Internet, un endpoint S3 Gateway et les groupes observés. Administration fermée jusqu'à confirmation de l'IP du hub. Aucun NAT Gateway, instance EC2, IP élastique ou clé KMS n'est créé. Le fichier exige Bash, AWS CLI, jq et une session disposant des permissions nécessaires. Il utilise la session CloudShell ou le profil AWS configuré dans l'environnement, sans enregistrer de credentials.

Le déploiement existant a été construit manuellement dans CloudShell. Ce fichier a passé des contrôles de syntaxe et des scénarios locaux simulés, inspection sans écriture, refus des doublons et mauvais comptes, séparation public/privé, règles attendues et arrêt après échec partiel. Il n'a pas été exécuté en création contre AWS. Les ressources partiellement créées sont conservées en cas d'échec, sans suppression automatique.

Le groupe grp-admins-grp04 associe AdministratorAccess et [deny-without-mfa.json](iam/deny-without-mfa.json), confirmés par sa vue Permissions. La simulation de ec2:DescribeVpcs rend explicitDeny pour MFA false et allowed pour true. Anouar a ensuite ajouté anouar.mohamed et la commande réelle list-groups-for-user a réussi, affichant grp01-admins et grp-admins-grp04. Ce contrôle ne constitue pas un essai de connexion réelle sans MFA. Le document est un refus conditionnel et conserve les exceptions d'enrôlement du playbook. La présence d'un dispositif et l'authentification MFA de la session sont distinctes. Voir l'[exemple officiel IAM](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_my-sec-creds-self-manage.html). Les autres groupes sont conservés et svc-backup reste hors de ce groupe administrateur.

## Trail existant retenu pour la suite

Le compte contient déjà cloud-trail-grp01 à Paris, avec stockage dans cloud-trail-logs-grp01. Les sorties transmises par Anouar montrent IsLogging true, IsMultiRegionTrail true, LogFileValidationEnabled true, ReadWriteType All et IncludeManagementEvents true, sans données objet sélectionnées. La capture de console confirme le trail actif et les validations. Aucun nouveau trail ni changement de sa configuration n'a été effectué pendant ces contrôles.

Pour la suite GRP04, ce trail existant est réutilisé sous son nom d'origine. Écart à la création de trail-atlaslog-grp04 du playbook, à relire par Louki. Un trail à événements de gestion du compte n'est pas limité aux ressources du groupe désigné dans son nom. Ce choix évite de créer une collecte en double, dont les livraisons supplémentaires peuvent être facturées, selon les [coûts des trails CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html).

Le champ SNS notification delivery du trail concerne les livraisons de fichiers de logs. Son état Disabled ne constitue pas une preuve de l'état de la future alerte EventBridge/SNS. Cette alerte de sécurité reste à configurer et tester séparément, avec une preuve d'email reçu. La protection du bucket de logs reste à contrôler avant de clôturer cette partie.

Le contrôle du bucket de logs transmis le 21 décembre confirme SSE-S3 AES256 et les quatre protections publiques activées. Son versioning était absent, puis a été activé et relu Enabled. La politique existante autorise cloudtrail.amazonaws.com à vérifier l'ACL et à écrire sous AWSLogs du compte, avec SourceArn du trail et bucket-owner-full-control pour les écritures. Elle refuse le HTTP aux requêtes dont le principal n'est pas un service AWS. Aucune modification de politique n'a été nécessaire. Anouar a confirmé BucketOwnerEnforced après la commande de contrôle, sans transmettre la sortie détaillée de cette dernière. Deux captures de console identifiables documentent le versioning et le chiffrement.

[policy-trail.json](s3/policy-trail.json) est la copie de revue de cette politique existante. Les trois occurrences du numéro de compte ont été remplacées par <ACCOUNT_ID>. Ce fichier expurgé ne doit pas être appliqué tel quel, les identifiants réels doivent être fournis localement avant utilisation. Il ne constitue pas une nouvelle politique déployée pendant ce contrôle.

Le topic SNS alertes-securite-grp04 dispose d'un abonnement EMAIL Confirmed. La règle alerte-sg-bucket-grp04 est Enabled sur default, avec motif conforme à [alerte-eventbridge.json](cloudtrail/alerte-eventbridge.json). Ce fichier de configuration demandé par le playbook ne contient ni identifiant de compte ni email. Le motif reprend cinq opérations EC2/S3 et s'applique au compte sans filtre de ressource GRP04. La vue Targets confirme le topic et le matched event.

Le rôle Amazon_EventBridge_Invoke_Sns_790120380 possède une politique affichée dans IAM autorisant uniquement sns:Publish sur ce topic. La livraison de l'événement de test jusqu'à Gmail a été démontrée.

Le test réalisé réapplique à l'identique la politique privée du bucket documents après sa lecture dans CloudShell. PutBucketPolicy est une opération surveillée. Cette variante remplace l'ouverture temporaire du port 8081 du playbook, l'IP du hub n'étant pas encore connue, et conserve les restrictions du bucket.

La capture de l'action montre date -u au 20 décembre à 23:48:04 UTC et retour zéro après PutBucketPolicy. L'email reçu contient eventTime 23:48:05Z, awsRegion eu-west-3 et httpStatusCode 204. La recherche CloudTrail explicite en eu-west-3 retrouve exactement a78ffed3-2e9a-4820-95a3-98fe34b29d16, PutBucketPolicy et anouar.mohamed. L'onglet CloudShell affichait Ohio, mais l'email et la recherche établissent la région Paris de l'événement.

Les captures de l'action, de l'email et de la corrélation sont indexées. Identité, compte, identifiant de clé temporaire et IP masqués dans le mail, lien de désabonnement exclu par recadrage. Le test d'alerte est démontré, relecture Louki en attente. Les captures CLI des paramètres du trail et le contrôle du bucket restent des points de clôture distincts.

## Relevé initial en lecture seule

Depuis Fedora, utiliser le profil atlaslog connecté avec l'utilisateur IAM du projet.

```bash
python3 cloud/audit_account.py --profile atlaslog
```

Le profil est un argument explicite. Le relevé interroge l'identité courante, les métadonnées IAM de sécurité, les buckets AtlasLog, le VPC et le trail nommés selon GRP04 et les limites budgétaires. Une erreur d'accès est conservée comme indisponibilité, sans être interprétée comme une configuration absente. Aucune ressource ni identité n'est créée ou modifiée.

Les identifiants de compte à douze chiffres, identifiants de clés d'accès reconnus et adresses électroniques sont masqués dans le rapport JSON écrit sous evidence/P6. Le script ne demande ni mot de passe, ni code MFA, ni accès aux clés secrètes. Le rapport complète les captures réelles de console demandées par le playbook.

L'inventaire doit précéder les modifications pour identifier les ressources existantes et éviter les doublons. Les opérations de configuration, tests et preuves restent à effectuer. L'enrôlement MFA, la connexion et la confirmation des abonnements aux alertes requièrent la participation du titulaire du compte.

Le périmètre exclut NAT Gateway, EC2, adresses IP élastiques et clés KMS gérées par le client. Les crédits éventuels et les coûts S3 et de journalisation sont à contrôler. Un trail supplémentaire peut être facturé si des événements sont déjà collectés par un autre trail. Voir les [coûts CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html) et la [tarification CloudTrail et S3](https://aws.amazon.com/cloudtrail/pricing/).

Pour le contrôle de MFA root et des clés root, utiliser les champs fournis par [GetAccountSummary](https://docs.aws.amazon.com/IAM/latest/APIReference/API_GetAccountSummary.html). La politique de refus sans MFA doit tenir compte de la connexion initiale et du changement de mot de passe avant d'être appliquée, conformément à l'[exemple IAM officiel](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_my-sec-creds-self-manage.html).

## État observé le 20 décembre 2026

Le rapport initial confirme MFA root activé, aucune clé root et une MFA pour anouar.mohamed. Cet utilisateur appartient encore au groupe grp01-admins. Les buckets, VPC et trail AtlasLog n'existent pas dans les résultats de ce relevé. Deux budgets préexistants, de 100 USD et 20 USD, restent hors du périmètre des modifications AtlasLog.

Le budget atlaslog-budget-grp04 a ensuite été créé et vérifié à 1 USD mensuel, avec une notification de coût réel à 100 % et un destinataire email. Au relevé, les coûts du compte avant crédits s'élèvent à 1,712 USD, autres projets inclus. La réception du message d'alerte et les captures de console restent à confirmer. La politique MFA du groupe n'a pas été modifiée, seule la présence des dispositifs MFA a été contrôlée.

## Alerte budgétaire de 1 USD

Depuis Fedora, exécuter la commande suivante.

```bash
python3 cloud/configure_budget.py --profile atlaslog
```

Le programme vérifie l'identité attendue et les MFA déjà présentes, lit les politiques des groupes du compte utilisateur, puis crée ou complète uniquement atlaslog-budget-grp04. L'adresse de notification est saisie localement sans écho et masquée dans le résultat versionnable.

Ce budget suit 1 USD de coûts mensuels sur tout le compte, avant crédits et remboursements. Les autres projets du compte contribuent donc à ce seuil. Les budgets existants sont conservés. Une notification de coût réel est configurée lorsque le coût dépasse 100 % du montant. Le contrôle final relit le budget et son destinataire avant d'enregistrer un résultat vérifié.

Une alerte ne bloque pas la facturation et sa réception peut être différée. Voir les [limites des notifications AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html). Le résultat CLI complète les captures de la véritable console, encore à collecter.

## Captures de console avec Brave

Une fois le budget vérifié, exécuter depuis Fedora la commande suivante avec Brave et Playwright installés.

```bash
python3 cloud/capture_console.py --profile atlaslog
```

Une fenêtre Brave distincte s'ouvre. Se connecter au compte attendu, terminer la MFA puis appuyer une fois sur Entrée dans le terminal. Les pages du tableau de bord IAM, des informations d'identification de l'utilisateur et des budgets sont ensuite ouvertes et capturées.

Les images proviennent des pages AWS affichées. Les identifiants de compte et adresses électroniques détectés sont masqués dans la vue destinée à la capture, sans modification des paramètres du compte. Aucune configuration AWS n'est modifiée par cette commande. Un profil Brave distinct est conservé hors dépôt sous ~/.local/state/atlaslog/brave-console, avec accès limité au propriétaire, pour les prochaines connexions.

Les résultats restent sous screenshots/aws, répertoire exclu de Git, avec un manifeste indiquant la nécessité d'une revue. Contrôler chaque image pour vérifier la lisibilité, les résultats attendus et l'absence de donnée sensible avant de la déplacer dans evidence/P6 et de l'indexer. Une capture de page ne vaut pas validation automatique des paramètres qu'elle doit montrer.

La présence de MFA root est visible dans le tableau de bord. Le nombre nul de clés root est établi séparément par le rapport API, la recommandation sur les anciennes clés inutilisées du tableau de bord concerne l'utilisateur courant. La page de l'utilisateur montre sa MFA et ses propres clés, sans justifier à elle seule l'absence de clés root.

Les nouveaux destinataires de budgets doivent vérifier leur adresse pour recevoir les alertes. Le manifeste relève l'état du contact lorsqu'il est accessible, sans assimiler l'existence d'un abonnement à la réception d'un email. Voir les [étapes de vérification des destinataires](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-email-recipients.html).

Les trois vues IAM et budget du 20 décembre ont été contrôlées et classées sous evidence/P6. Le budget est sain et son seuil de 1 USD est dépassé. Le contact email était inactive au premier relevé. Le contrôle du 20 décembre à 20:40 UTC confirme maintenant active. La réception d'une alerte de dépassement reste à confirmer séparément.

Pour demander l'email de vérification du destinataire déjà configuré, exécuter la commande suivante.

```bash
python3 cloud/verify_budget_email.py --profile atlaslog
```

Le destinataire doit ouvrir le message AWS, suivre son lien et se connecter au même compte pour confirmer. Le statut peut ensuite être relu sans renvoi de message.

```bash
python3 cloud/verify_budget_email.py --profile atlaslog --check
```

## Buckets documents et sauvegardes

Depuis la racine du dépôt sur Fedora, avec le profil atlaslog connecté comme anouar.mohamed, exécuter la commande suivante.

```bash
python3 cloud/setup_buckets.py --profile atlaslog --capture
```

Deux buckets sont préparés à Paris, atlaslog-docs-grp04 et atlaslog-backup-grp04. Un suffixe aléatoire est retenu si le nom global appartient déjà à un autre compte. Les noms effectivement retenus sont conservés dans cloud/resources.json pour les reprises. Un bucket d'une autre région ou identifié par des tags d'un autre projet n'est pas reconfiguré.

Chaque bucket reçoit le chiffrement SSE-S3 AES256, le versioning, les quatre protections contre l'accès public, BucketOwnerEnforced et une politique refusant les requêtes sans TLS ou provenant d'un autre compte. Les paramètres sont ensuite relus. Ces buckets sont distincts du futur bucket CloudTrail, qui nécessitera sa propre politique de service.

L'utilisateur svc-backup-grp04 reçoit une politique de lecture de la localisation et de liste du bucket backup, puis GetObject, PutObject et DeleteObject sur le seul préfixe restic/*. Aucune clé d'accès n'est créée à cette étape. La remise d'identifiants au coffre et le test réel Restic restent à réaliser.

Le 21 décembre, Anouar a ensuite confirmé la création manuelle d'une clé et son enregistrement dans KeePassXC, entrée aws/svc-backup-grp04. Cette confirmation est consignée sans copier l'identifiant ou le secret dans le dépôt. La remise à Zakaria doit être confirmée par le destinataire via l'accès au coffre mis à jour. Le test Restic relève de l'intégration avec sa VM de sauvegarde, pas de cette seule confirmation de stockage. Une reprise de setup_buckets conserve désormais les informations de coffre et de remise déjà enregistrées.

Les fichiers [policy-backup-user.json](s3/policy-backup-user.json) et [policy-docs.json](s3/policy-docs.json) reprennent les politiques relues dans le rapport vérifié du 20 décembre. La première limite les opérations objets au préfixe restic du bucket backup. La seconde contient <ACCOUNT_ID> à la place du compte réel, comme policy-trail.json, et nécessite donc un rendu local avant toute application. Ces fichiers sont les configurations demandées au rendu, pas de nouveaux rapports de diagnostic.

Un document fictif archives/doc-test.txt est déposé dans le bucket documents. Quatre essais doivent être refusés, lecture et liste anonymes, ACL publique et politique publique. La politique privée est réappliquée après l'essai de politique. Le rapport réel est enregistré dans evidence/P6, avec un nom distinct en cas d'échec. Une réexécution reprend les mêmes buckets et redépose le document de test, créant une nouvelle version. Le stockage et les requêtes S3 restent soumis à la tarification du compte.

Après validation, Brave ouvre les propriétés et permissions des deux buckets pour relever huit vues réelles, versioning, chiffrement, blocage public et politique. Une connexion et la MFA peuvent être demandées si la session a expiré. Les images restent dans screenshots/aws jusqu'à leur contrôle et leur classement. Pour reprendre uniquement les captures après une configuration réussie, utiliser la commande suivante.

```bash
python3 cloud/capture_console.py --profile atlaslog --section s3
```

Le relevé réel du 20 décembre à 22:07 UTC confirme la création des deux buckets et leurs paramètres de sécurité, ainsi que les permissions de svc-backup-grp04. La reprise de 22:09 UTC confirme quatre essais refusés avec AccessDenied. Six vues de versioning, chiffrement et blocage public ont été acceptées. Anouar a ensuite fourni quatre vues complémentaires montrant les conditions des politiques, ainsi que deux vues CloudShell illustrant les quatre refus. Preuves classées et indexées, relecture Zakaria en attente. Les éventuelles sorties CloudShell exactes de configuration demandées par le playbook, la remise des identifiants backup et le test Restic restent distincts. Voir la [revue détaillée](../evidence/P6/P6-S1-01-revue_PC-ANOUAR_20261220_anouar.md).
