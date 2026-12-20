# Socle AWS AtlasLog GRP04

La préparation vise les tâches AN-03 et AN-05 à AN-08 du backlog, dans la région eu-west-3. Les modifications sont à cibler sur le compte AtlasLog identifié, en préservant les ressources des autres projets.

## Livrables et état de clôture

Le playbook demande des captures de console et de commandes, ainsi que des fichiers de politiques et de configuration. Les six rapports JSON de evidence/P6 sont des traces complémentaires, pas une exigence de rendu propre à chacun ni des substituts aux captures. cloud/resources.json conserve les noms des ressources pour les reprises. Les fichiers de politiques IAM, S3 et EventBridge explicitement demandés sont des configurations AWS distinctes de ces rapports.

| Tâche | État vérifiable dans cette branche et points ouverts |
|---|---|
| AN-03, compte | MFA root et utilisateur, zéro clé root et utilisateur, budget et contact actif documentés. Groupe actuel grp01-admins, groupe GRP04 et politique de refus sans MFA non finalisés. Réception d'alerte budgétaire non démontrée. |
| AN-05, backup | Bucket et permissions du compte technique vérifiés. Clé d'accès non émise et remise au coffre non réalisée, critère d'acceptation encore ouvert. |
| AN-06, documents | Paramètres, politiques et quatre refus illustrés. Sorties des quatre get exigées au format CloudShell encore à relever si ce format est retenu par le relecteur. |
| AN-07, réseau | Groupes illustrés par trois vues de console, résumé CLI et recherche SSH/RDP vide. Deux sous-réseaux et leurs tables capturés, route Internet uniquement dans la table publique, endpoint privé S3 Gateway Available confirmé. Relecture Louki et IP du hub pour SSH restreint encore attendues. Identifiants conservés dans cloud/resources.json. |
| AN-08, journalisation | Trail existant cloud-trail-grp01 actif, multi-régions, validation des fichiers activée, tous les événements de gestion en lecture/écriture selon les sorties fournies. Vue de console classée. Réutilisation sous son nom existant documentée ci-dessous. Contrôle du bucket, captures CLI, EventBridge/SNS et test avec email reçu encore à compléter. |
| Fichiers de configuration P6 | cloud/cloudtrail/alerte-eventbridge.json correspond au motif de la règle créée et activée dans la console. Les chemins cloud/iam/deny-without-mfa.json, cloud/s3/policy-docs.json, cloud/s3/policy-backup-user.json, cloud/s3/policy-trail.json et cloud/vpc/create-vpc.sh demandés par le playbook restent à produire ou à adapter au trail existant. |

La présence d'images ne clôt pas seule une tâche. Le critère fonctionnel et la relecture par le membre désigné restent nécessaires. Ce tableau concerne P6, pas la clôture des autres tâches d'Anouar.

## Trail existant retenu pour la suite

Le compte contient déjà cloud-trail-grp01 à Paris, avec stockage dans cloud-trail-logs-grp01. Les sorties transmises par Anouar montrent IsLogging true, IsMultiRegionTrail true, LogFileValidationEnabled true, ReadWriteType All et IncludeManagementEvents true, sans données objet sélectionnées. La capture de console confirme le trail actif et les validations. Aucun nouveau trail ni changement de sa configuration n'a été effectué pendant ces contrôles.

Pour la suite GRP04, ce trail existant est réutilisé sous son nom d'origine. Écart à la création de trail-atlaslog-grp04 du playbook, à relire par Louki. Un trail à événements de gestion du compte n'est pas limité aux ressources du groupe désigné dans son nom. Ce choix évite de créer une collecte en double, dont les livraisons supplémentaires peuvent être facturées, selon les [coûts des trails CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html).

Le champ SNS notification delivery du trail concerne les livraisons de fichiers de logs. Son état Disabled ne constitue pas une preuve de l'état de la future alerte EventBridge/SNS. Cette alerte de sécurité reste à configurer et tester séparément, avec une preuve d'email reçu. La protection du bucket de logs reste à contrôler avant de clôturer cette partie.

Le topic SNS alertes-securite-grp04 dispose d'un abonnement EMAIL Confirmed, illustré dans evidence/P6. La règle alerte-sg-bucket-grp04 a été créée et sa vue de console confirme Enabled, bus default et motif conforme à [alerte-eventbridge.json](cloudtrail/alerte-eventbridge.json). Ce fichier est la configuration de filtrage demandée par le playbook, sans identifiant de compte ni adresse email. Le motif reprend cinq opérations de sécurité EC2/S3 et ne filtre pas encore par ressource du projet. La revue avant création montrait le topic attendu, le matched event et un rôle d'exécution par défaut. Cible déployée et permissions de ce rôle restent à relire avant le test de bout en bout. Confirmation d'abonnement et réception d'une alerte de sécurité sont deux preuves distinctes.

La vue Targets reçue après création confirme le topic, le matched event et le rôle Amazon_EventBridge_Invoke_Sns_790120380. La politique attachée affichée dans IAM autorise uniquement sns:Publish sur le topic alertes-securite-grp04. Le fonctionnement de la chaîne reste à établir par le test et son email.

Pour ce test, l'action prévue est une remise en place à l'identique de la politique privée du bucket documents, après lecture de sa politique courante dans CloudShell. PutBucketPolicy fait partie des opérations surveillées. Cette variante remplace l'ouverture temporaire du port 8081 du playbook, l'IP du hub n'étant pas encore connue. Elle conserve les restrictions du bucket. Horodatage, commande, réussite de l'appel, email reçu et événement CloudTrail correspondant doivent encore être collectés avant de déclarer le test réussi.

La capture de test reçue confirme maintenant la lecture puis la remise en place de la politique, date -u affichant le 20 décembre à 23:48:04 UTC et code de retour zéro après PutBucketPolicy. Le navigateur et l'onglet CloudShell affichent Ohio dans cette capture. La région effective de l'événement S3 doit être vérifiée par recherche CloudTrail explicite en eu-west-3. Réception du mail et événement corrélé restent requis avant de déclarer l'alerte fonctionnelle.

L'email SNS du test a ensuite été reçu et capturé dans Gmail. Il contient PutBucketPolicy, bucketName atlaslog-docs-grp04, eventTime 2026-12-20T23:48:05Z, awsRegion eu-west-3 et httpStatusCode 204. L'eventID est a78ffed3-2e9a-4820-95a3-98fe34b29d16. Le payload confirme donc la région Paris de l'action malgré l'onglet Ohio, ainsi que la livraison de l'alerte jusqu'à la messagerie. Identité, compte, identifiant de clé temporaire et IP ont été masqués dans la capture, et le pied contenant le lien de désabonnement a été exclu. Recherche du même événement dans CloudTrail et relecture Louki encore à compléter.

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

Un document fictif archives/doc-test.txt est déposé dans le bucket documents. Quatre essais doivent être refusés, lecture et liste anonymes, ACL publique et politique publique. La politique privée est réappliquée après l'essai de politique. Le rapport réel est enregistré dans evidence/P6, avec un nom distinct en cas d'échec. Une réexécution reprend les mêmes buckets et redépose le document de test, créant une nouvelle version. Le stockage et les requêtes S3 restent soumis à la tarification du compte.

Après validation, Brave ouvre les propriétés et permissions des deux buckets pour relever huit vues réelles, versioning, chiffrement, blocage public et politique. Une connexion et la MFA peuvent être demandées si la session a expiré. Les images restent dans screenshots/aws jusqu'à leur contrôle et leur classement. Pour reprendre uniquement les captures après une configuration réussie, utiliser la commande suivante.

```bash
python3 cloud/capture_console.py --profile atlaslog --section s3
```

Le relevé réel du 20 décembre à 22:07 UTC confirme la création des deux buckets et leurs paramètres de sécurité, ainsi que les permissions de svc-backup-grp04. La reprise de 22:09 UTC confirme quatre essais refusés avec AccessDenied. Six vues de versioning, chiffrement et blocage public ont été acceptées. Anouar a ensuite fourni quatre vues complémentaires montrant les conditions des politiques, ainsi que deux vues CloudShell illustrant les quatre refus. Preuves classées et indexées, relecture Zakaria en attente. Les éventuelles sorties CloudShell exactes de configuration demandées par le playbook, la remise des identifiants backup et le test Restic restent distincts. Voir la [revue détaillée](../evidence/P6/P6-S1-01-revue_PC-ANOUAR_20261220_anouar.md).
