# Socle AWS AtlasLog GRP04

La préparation vise les tâches AN-03 et AN-05 à AN-08 du backlog, dans la région eu-west-3. Les modifications sont à cibler sur le compte AtlasLog identifié, en préservant les ressources des autres projets.

## Relevé initial en lecture seule

Depuis Fedora, exécuter la commande suivante si cloud est bien le profil à examiner pour AtlasLog.

```bash
python3 cloud/audit_account.py --profile cloud
```

Le profil est un argument explicite. Le relevé interroge l'identité courante, les métadonnées IAM de sécurité, les buckets AtlasLog, le VPC et le trail nommés selon GRP04 et les limites budgétaires. Une erreur d'accès est conservée comme indisponibilité, sans être interprétée comme une configuration absente. Aucune ressource ni identité n'est créée ou modifiée.

Les identifiants de compte à douze chiffres, identifiants de clés d'accès reconnus et adresses électroniques sont masqués dans le rapport JSON écrit sous evidence/P6. Le script ne demande ni mot de passe, ni code MFA, ni accès aux clés secrètes. Le rapport complète les captures réelles de console demandées par le playbook.

L'inventaire doit précéder les modifications pour identifier les ressources existantes et éviter les doublons. Les opérations de configuration, tests et preuves restent à effectuer. L'enrôlement MFA, la connexion et la confirmation des abonnements aux alertes requièrent la participation du titulaire du compte.

Le périmètre exclut NAT Gateway, EC2, adresses IP élastiques et clés KMS gérées par le client. Les crédits éventuels et les coûts S3 et de journalisation sont à contrôler. Un trail supplémentaire peut être facturé si des événements sont déjà collectés par un autre trail. Voir les [coûts CloudTrail](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-trail-manage-costs.html) et la [tarification CloudTrail et S3](https://aws.amazon.com/cloudtrail/pricing/).

Pour le contrôle de MFA root et des clés root, utiliser les champs fournis par [GetAccountSummary](https://docs.aws.amazon.com/IAM/latest/APIReference/API_GetAccountSummary.html). La politique de refus sans MFA doit tenir compte de la connexion initiale et du changement de mot de passe avant d'être appliquée, conformément à l'[exemple IAM officiel](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_examples_aws_my-sec-creds-self-manage.html).
