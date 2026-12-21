# ZA-12 · Dépôt supplémentaire de sauvegarde

Préparation uniquement. Après validation des challenges, faire examiner le modèle CloudFormation immutable-grp04.json et les droits existants par Anouar. Créer un jeu de modifications dans eu-west-3 avec CAPABILITY_NAMED_IAM, vérifier le compte, le nom disponible, l’utilisateur existant et les coûts avant exécution. Ce modèle crée un bucket distinct, sa politique TLS et une politique IAM. Il conserve le bucket et sa politique en cas de suppression de la pile. Les versions retenues et les marqueurs peuvent accroître les coûts.

Vérifier le blocage public, le chiffrement, le versioning et la règle GOVERNANCE de sept jours. Le compte de sauvegarde peut retirer les verrous temporaires de restic via des marqueurs de suppression sous restic/locks/. La suppression de versions et le contournement de la rétention sont explicitement refusés. Faire vérifier les autres politiques du compte.

Sur atl-db, adapter et activer REPO_IMMUTABLE dans /etc/restic/env. Initialiser une seule fois ce dépôt vide selon P3-S3. Lancer deux sauvegardes successives et vérifier les snapshots et la libération des verrous. Si le client S3 échoue sur les sommes de contrôle, suspendre le test et vérifier la compatibilité de la version de restic. Ne pas désactiver la rétention. Le script ne lance ni forget ni prune sur cette destination.

Pour P3-B1-01, utiliser une sonde jetable indépendante des sauvegardes. Depuis une session Bash dédiée avec les identifiants de svc-backup-grp04, adapter le nom du bucket puis exécuter le bloc suivant.

~~~bash
set -euo pipefail
bucket=atlaslog-immutable-grp04
key="restic/probe-$(date +%s)-$$"
aws s3api get-object-lock-configuration --bucket "$bucket"
probe=$(mktemp)
trap 'rm -f -- "$probe"' EXIT
printf "%s" "AtlasLog GRP04" > "$probe"
version=$(aws s3api put-object --bucket "$bucket" --key "$key" --body "$probe" --checksum-algorithm SHA256 --query VersionId --output text)
[[ -n "$version" && "$version" != None && "$version" != null ]]
aws s3api get-object-retention --bucket "$bucket" --key "$key" --version-id "$version"
if result=$(aws s3api delete-object --bucket "$bucket" --key "$key" --version-id "$version" 2>&1); then
    echo "ÉCHEC — suppression autorisée"
    exit 1
fi
[[ "$result" == *AccessDenied* ]]
echo "AccessDenied sur la version de test"
~~~

Relever la date de fin de rétention et le mode de la version. Le refus seul peut provenir d’IAM. Masquer les identifiants dans les captures. Planifier le nettoyage administratif après expiration.
