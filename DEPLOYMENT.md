# Deployment: GitHub Actions to AWS (ECS Express Mode)

Why ECS Express Mode and not App Runner: AWS closed App Runner to new customers on 30 April 2026
and recommends ECS Express Mode for containers. Express Mode creates the Fargate service, load
balancer, scaling and an AWS-provided HTTPS URL from one container image.

Status of these files: written from AWS documentation and the official
`aws-actions/amazon-ecs-deploy-express-service` README. The workflow and bootstrap script have NOT been run against a real
AWS account. Expect to fix small things on the first run.

## Flow

```
git push main
   -> GitHub Actions: test (pytest)
   -> OIDC login to AWS (no stored keys)
   -> pull data/store from S3 -> docker build -> push to ECR (tag = commit SHA)
   -> deploy to ECS Express Mode (secret injected from Secrets Manager)
   -> smoke test GET /api/health
```

Pull requests run the test job only.

## One-time setup

1. **Check the region.** ECS Express Mode must be available in the region you pick. I did not
   verify Mumbai (ap-south-1). Open ECS in the console and look for "Express mode" in the left
   menu. If it is missing, use a region where it exists (for example us-east-1).
2. **Create the two Express roles** (`ecsTaskExecutionRole` and
   `ecsInfrastructureRoleForExpressServices`) using the ECS Express Mode "create IAM roles"
   steps in the AWS docs, or by creating a first Express service from the console.
3. **Run the bootstrap script** from a terminal with AWS CLI v2 and admin access:
   ```bash
   export AWS_REGION=<region>
   export GH_OWNER=<github user or org>
   export GH_REPO=<repo name>
   export ARTIFACT_BUCKET=bahubhasha-artifacts-<something-unique>
   bash infra/bootstrap.sh
   ```
   It creates the ECR repo, a private S3 bucket, the Secrets Manager secret (key typed hidden),
   the GitHub OIDC provider, the deploy role (restricted to `main` of your repo) and grants the
   execution role read access to the secret. 
4. **Add GitHub repository variables** printed by the script (Settings > Secrets and variables >
   Actions > Variables). There are no GitHub secrets.
5. **Upload the built database** after running the offline pipeline:
   ```bash
   aws s3 sync data/store/ s3://$ARTIFACT_BUCKET/store/
   ```
   `data/store` stays out of git (add it to `.gitignore`): with a large vector size the database
   can pass GitHub's 100 MB file limit.
6. **Push to `main`.** The first run creates the service.
7. The workflow smoke-tests the new URL and pins the service to one task.

## App requirements the pipeline assumes

- `GET /ping` returns 200. Express Mode's load balancer checks `/ping` by default. Keep
  `/api/health` as well, since the smoke test uses it.
- The app listens on port 8080 and reads `PARAM_API_KEY`, `APP_MODE`, `MAX_INPUT_CHARS` and
  `DAILY_LIVE_CALL_CAP` from the environment.
- Paths match the planned layout: `backend/app/main.py`, `frontend/`, `requirements.txt`,
  `data/store/bahubhasha.db`, `results/`, `tests/` with a `live` pytest marker for tests that
  hit the real API.
- The frontend is a static `frontend/index.html`; there is no Node build.

## Things to watch

- **API key expiry.** The Param key stops working at 6 pm IST on 17 Dec. After that the live
  site can only serve cached vectors and saved results, so run all demo queries before then and
  keep the UI in demo mode.
- **Cost.** Express Mode runs Fargate tasks and an Application Load Balancer, billed by the hour.
  Check current pricing, and delete the service after judging.
- **Public repo.** Never commit `.env`, the database or any key. The deploy role only trusts the
  `main` branch of your repo.
- **Rollback.** Re-run an earlier successful workflow run in the Actions tab. Images are tagged
  with the commit SHA and never overwritten.

## Teardown

```bash
aws ecs delete-express-gateway-service --service-arn <service-arn>
aws ecr delete-repository --repository-name $ECR_REPOSITORY --force
aws s3 rb s3://$ARTIFACT_BUCKET --force
aws secretsmanager delete-secret --secret-id bahubhasha/param-api-key --force-delete-without-recovery
aws iam delete-role-policy --role-name github-actions-bahubhasha-deploy --policy-name bahubhasha-deploy
aws iam delete-role --role-name github-actions-bahubhasha-deploy
```

The setup also adds an inline policy to the execution role; remove it at teardown:
`aws iam delete-role-policy --role-name ecsTaskExecutionRole --policy-name bahubhasha-secret`
