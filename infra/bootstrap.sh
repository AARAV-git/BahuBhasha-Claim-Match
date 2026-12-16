#!/usr/bin/env bash
# One-time AWS setup. Create the two ECS Express roles first (see DEPLOYMENT.md).
set -euo pipefail
: "${AWS_REGION:?}" "${GH_OWNER:?}" "${GH_REPO:?}" "${ARTIFACT_BUCKET:?}"
REPO=bahubhasha; SECRET=bahubhasha/param-api-key; ROLE=github-actions-bahubhasha-deploy
ACC=$(aws sts get-caller-identity --query Account --output text)
EXEC=$(aws iam get-role --role-name ecsTaskExecutionRole --query Role.Arn --output text)
INFRA=$(aws iam get-role --role-name ecsInfrastructureRoleForExpressServices --query Role.Arn --output text)

aws ecr describe-repositories --repository-names $REPO >/dev/null 2>&1 || aws ecr create-repository --repository-name $REPO >/dev/null
aws s3api head-bucket --bucket "$ARTIFACT_BUCKET" 2>/dev/null || aws s3 mb "s3://$ARTIFACT_BUCKET"

if ! SECRET_ARN=$(aws secretsmanager describe-secret --secret-id $SECRET --query ARN --output text 2>/dev/null); then
  read -rsp "Param API key: " KEY; echo
  SECRET_ARN=$(aws secretsmanager create-secret --name $SECRET --secret-string "$KEY" --query ARN --output text)
fi

OIDC="arn:aws:iam::$ACC:oidc-provider/token.actions.githubusercontent.com"
aws iam get-open-id-connect-provider --open-id-connect-provider-arn "$OIDC" >/dev/null 2>&1 ||
  aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com >/dev/null

aws iam get-role --role-name $ROLE >/dev/null 2>&1 || aws iam create-role --role-name $ROLE --assume-role-policy-document "{
 \"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Principal\":{\"Federated\":\"$OIDC\"},\"Action\":\"sts:AssumeRoleWithWebIdentity\",
 \"Condition\":{\"StringEquals\":{\"token.actions.githubusercontent.com:aud\":\"sts.amazonaws.com\",
 \"token.actions.githubusercontent.com:sub\":\"repo:$GH_OWNER/$GH_REPO:ref:refs/heads/main\"}}}]}" >/dev/null

aws iam put-role-policy --role-name $ROLE --policy-name bahubhasha-deploy --policy-document "{
 \"Version\":\"2012-10-17\",\"Statement\":[
 {\"Effect\":\"Allow\",\"Action\":[\"ecr:GetAuthorizationToken\",\"ecs:*\"],\"Resource\":\"*\"},
 {\"Effect\":\"Allow\",\"Action\":\"ecr:*\",\"Resource\":\"arn:aws:ecr:$AWS_REGION:$ACC:repository/$REPO\"},
 {\"Effect\":\"Allow\",\"Action\":[\"s3:ListBucket\",\"s3:GetObject\"],\"Resource\":[\"arn:aws:s3:::$ARTIFACT_BUCKET\",\"arn:aws:s3:::$ARTIFACT_BUCKET/*\"]},
 {\"Effect\":\"Allow\",\"Action\":\"iam:PassRole\",\"Resource\":[\"$EXEC\",\"$INFRA\"]}]}"

aws iam put-role-policy --role-name ecsTaskExecutionRole --policy-name bahubhasha-secret --policy-document "{
 \"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":\"secretsmanager:GetSecretValue\",\"Resource\":\"$SECRET_ARN\"}]}"

cat <<OUT

Add these GitHub repository variables:
AWS_REGION=$AWS_REGION
AWS_ROLE_ARN=arn:aws:iam::$ACC:role/$ROLE
ECR_REPOSITORY=$REPO
ARTIFACT_BUCKET=$ARTIFACT_BUCKET
SECRET_ARN=$SECRET_ARN
EXECUTION_ROLE_ARN=$EXEC
INFRA_ROLE_ARN=$INFRA
APP_MODE=demo
OUT
