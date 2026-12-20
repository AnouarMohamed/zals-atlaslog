# Socle AWS AtlasLog GRP04

La préparation vise les tâches AN-03 et AN-05 à AN-08 du backlog, dans la région eu-west-3. Les modifications sont à cibler sur le compte AtlasLog identifié, en préservant les ressources des autres projets.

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

Les trois vues IAM et budget du 20 décembre ont été contrôlées et classées sous evidence/P6. Le budget est sain et son seuil de 1 USD est dépassé. Le contact email est encore inactive au relevé, la notification n'est donc pas déclarée opérationnelle.

Pour demander l'email de vérification du destinataire déjà configuré, exécuter la commande suivante.

```bash
python3 cloud/verify_budget_email.py --profile atlaslog
```

Le destinataire doit ouvrir le message AWS, suivre son lien et se connecter au même compte pour confirmer. Le statut peut ensuite être relu sans renvoi de message.

```bash
python3 cloud/verify_budget_email.py --profile atlaslog --check
```
