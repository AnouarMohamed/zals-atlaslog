#!/usr/bin/env bash
# Reproduce the GRP04 network plan; inspect existing resources by default.
# The observed deployment was built in CloudShell, not by running this file.
set -euo pipefail

region=eu-west-3
vpc_name=vpc-atlaslog-grp04
vpc_cidr=10.60.0.0/16
mode=${1:---inspect}
if [[ $# -gt 1 || ( "$mode" != --inspect && "$mode" != --create-new ) ]]; then
  echo 'Usage: bash cloud/vpc/create-vpc.sh [--inspect|--create-new]' >&2
  exit 2
fi
command -v aws >/dev/null || { echo 'AWS CLI is required.' >&2; exit 1; }
command -v jq >/dev/null || { echo 'jq is required.' >&2; exit 1; }

aws_cmd() {
  aws --region "$region" --no-cli-pager \
    --cli-connect-timeout 10 --cli-read-timeout 30 "$@"
}

inspect_network() {
  echo "Read-only network inspection: $vpc_id ($region)"
  aws_cmd ec2 describe-vpcs --vpc-ids "$vpc_id" \
    --query 'Vpcs[].{VPC:VpcId,CIDR:CidrBlock,State:State}' --output table
  aws_cmd ec2 describe-vpc-attribute --vpc-id "$vpc_id" \
    --attribute enableDnsHostnames --query EnableDnsHostnames --output table
  aws_cmd ec2 describe-subnets --filters "Name=vpc-id,Values=$vpc_id" \
    --query 'Subnets[].{ID:SubnetId,CIDR:CidrBlock,AZ:AvailabilityZone,PublicIP:MapPublicIpOnLaunch}' \
    --output table
  aws_cmd ec2 describe-route-tables --filters "Name=vpc-id,Values=$vpc_id" \
    --query 'RouteTables[].{ID:RouteTableId,Main:Associations[].Main,Subnets:Associations[].SubnetId,Routes:Routes}' \
    --output json
  aws_cmd ec2 describe-vpc-endpoints --filters "Name=vpc-id,Values=$vpc_id" \
    --query 'VpcEndpoints[].{ID:VpcEndpointId,Service:ServiceName,Type:VpcEndpointType,State:State,Tables:RouteTableIds}' \
    --output json
  rule_fields='{Protocol:IpProtocol,From:FromPort,To:ToPort,IPv4:IpRanges[].CidrIp,IPv6:Ipv6Ranges[].CidrIpv6,Groups:UserIdGroupPairs[].GroupId,Prefixes:PrefixListIds[].PrefixListId}'
  query="SecurityGroups[].{Name:GroupName,ID:GroupId,Ingress:IpPermissions[].$rule_fields,Egress:IpPermissionsEgress[].$rule_fields}"
  aws_cmd ec2 describe-security-groups --filters "Name=vpc-id,Values=$vpc_id" \
    --query "$query" --output json
  echo 'Review the returned values; this inspection does not automatically certify compliance.'
}

named_vpcs=$(aws_cmd ec2 describe-vpcs \
  --filters "Name=tag:Name,Values=$vpc_name" --query 'Vpcs[].VpcId' --output json)
named_count=$(jq -er 'length' <<<"$named_vpcs")
if [[ "$mode" == --inspect ]]; then
  [[ "$named_count" == 1 ]] || {
    echo 'Expected exactly one VPC with the AtlasLog GRP04 Name tag.' >&2; exit 1;
  }
  vpc_id=$(jq -er '.[0]' <<<"$named_vpcs")
  observed_cidr=$(aws_cmd ec2 describe-vpcs --vpc-ids "$vpc_id" \
    --query 'Vpcs[0].CidrBlock' --output text)
  [[ "$observed_cidr" == "$vpc_cidr" ]] || {
    echo 'VPC CIDR differs from the project plan. Inspection stopped.' >&2; exit 1;
  }
  inspect_network
  exit 0
fi

# Creation is explicit and refuses an existing project name or address range.
cidr_vpcs=$(aws_cmd ec2 describe-vpcs \
  --filters "Name=cidr-block,Values=$vpc_cidr" --query 'Vpcs[].VpcId' --output json)
[[ "$named_count" == 0 && $(jq -er 'length' <<<"$cidr_vpcs") == 0 ]] || {
  echo 'The project VPC name or CIDR already exists. Use --inspect; no changes made.' >&2
  exit 1
}
caller_arn=$(aws_cmd sts get-caller-identity --query Arn --output text)
[[ "$caller_arn" == *:user/anouar.mohamed ]] || {
  echo 'Creation requires the anouar.mohamed IAM user.' >&2; exit 1;
}

vpc_id=$(aws_cmd ec2 create-vpc --cidr-block "$vpc_cidr" \
  --tag-specifications "ResourceType=vpc,Tags=[{Key=Name,Value=$vpc_name}]" \
  --query Vpc.VpcId --output text)
echo "Created VPC: $vpc_id"
echo 'If a later step fails, inspect the retained resources before continuing; do not create duplicates.'
aws_cmd ec2 modify-vpc-attribute --vpc-id "$vpc_id" --enable-dns-hostnames
public_subnet=$(aws_cmd ec2 create-subnet --vpc-id "$vpc_id" \
  --cidr-block 10.60.1.0/24 --availability-zone "${region}a" \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=snet-public-grp04}]' \
  --query Subnet.SubnetId --output text)
private_subnet=$(aws_cmd ec2 create-subnet --vpc-id "$vpc_id" \
  --cidr-block 10.60.11.0/24 --availability-zone "${region}a" \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=snet-private-grp04}]' \
  --query Subnet.SubnetId --output text)
gateway=$(aws_cmd ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=igw-atlaslog-grp04}]' \
  --query InternetGateway.InternetGatewayId --output text)
aws_cmd ec2 attach-internet-gateway --vpc-id "$vpc_id" --internet-gateway-id "$gateway"
public_table=$(aws_cmd ec2 create-route-table --vpc-id "$vpc_id" \
  --tag-specifications 'ResourceType=route-table,Tags=[{Key=Name,Value=rt-public-grp04}]' \
  --query RouteTable.RouteTableId --output text)
aws_cmd ec2 create-route --route-table-id "$public_table" \
  --destination-cidr-block 0.0.0.0/0 --gateway-id "$gateway" --query Return --output text
aws_cmd ec2 associate-route-table --route-table-id "$public_table" \
  --subnet-id "$public_subnet" --query AssociationId --output text
private_table=$(aws_cmd ec2 describe-route-tables \
  --filters "Name=vpc-id,Values=$vpc_id" Name=association.main,Values=true \
  --query 'RouteTables[0].RouteTableId' --output text)
aws_cmd ec2 create-tags --resources "$private_table" --tags Key=Name,Value=rt-private-grp04
endpoint=$(aws_cmd ec2 create-vpc-endpoint --vpc-id "$vpc_id" \
  --vpc-endpoint-type Gateway --service-name "com.amazonaws.$region.s3" \
  --route-table-ids "$private_table" --query VpcEndpoint.VpcEndpointId --output text)

web_group=$(aws_cmd ec2 create-security-group --vpc-id "$vpc_id" \
  --group-name atlaslog-web-grp04 --description 'AtlasLog HTTPS' --query GroupId --output text)
aws_cmd ec2 authorize-security-group-ingress --group-id "$web_group" \
  --protocol tcp --port 443 --cidr 0.0.0.0/0 --query Return --output text
data_group=$(aws_cmd ec2 create-security-group --vpc-id "$vpc_id" \
  --group-name atlaslog-data-grp04 --description 'AtlasLog database' --query GroupId --output text)
aws_cmd ec2 authorize-security-group-ingress --group-id "$data_group" \
  --protocol tcp --port 5432 --source-group "$web_group" --query Return --output text
admin_group=$(aws_cmd ec2 create-security-group --vpc-id "$vpc_id" \
  --group-name atlaslog-admin-grp04 --description 'AtlasLog administration' --query GroupId --output text)
# Administration remains closed until the hub's public IP has been confirmed.
default_group=$(aws_cmd ec2 describe-security-groups \
  --filters "Name=vpc-id,Values=$vpc_id" Name=group-name,Values=default \
  --query 'SecurityGroups[0].GroupId' --output text)
aws_cmd ec2 revoke-security-group-ingress --group-id "$default_group" \
  --protocol -1 --source-group "$default_group" --query Return --output text
aws_cmd ec2 revoke-security-group-egress --group-id "$default_group" \
  --protocol -1 --cidr 0.0.0.0/0 --query Return --output text
echo "Public subnet/table: $public_subnet $public_table"
echo "Private subnet/table: $private_subnet $private_table"
echo "Gateway/S3 endpoint: $gateway $endpoint"
echo "Security groups, web/data/admin/default: $web_group $data_group $admin_group $default_group"
echo 'Creation requests completed. Run --inspect after resources become available.'
