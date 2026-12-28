# nysse-aws-pipeline

A data engineering project on AWS, built with Terraform: collect live bus positions from Tampere (Nysse), store them, query them and show them on a dashboard.

**Status:** the foundation is in place (remote state, budget alert, `terraform plan` on every pull request). No bus data is collected yet.

## Planned architecture
```
EventBridge Scheduler -> Lambda -> S3 (raw) -> Parquet -> Athena -> dashboard
```

| Stage | Done when | Status |
|---|---|---|
| 0. Foundation | A pull request shows a `terraform plan` | Done |
| 1. Ingest | A raw vehicle-position file lands in S3 | Next |
| 2. Schedule | Files arrive regularly, with an alert when they stop | |
| 3. Logging | A failed run can be explained from the logs alone | |
| 4. Query | Athena answers "which line runs latest?" | |
| 5. Dashboard | Results are visible and documented | |

## Repository layout
| Path | Content |
|---|---|
| `terraform/` | AWS resources: budget alert and the read-only role for CI |
| `.github/workflows/plan.yml` | Runs `terraform plan` on pull requests, logging in via OIDC (no stored AWS keys) |
| `.devcontainer/` | Codespaces setup with Terraform and the AWS CLI |
| `makefile` | Shortcuts for plan, deploy and destroy |
| `examples/lambda-demo/` | Small Lambda demo from the project template |

## Setup
Commands run in a GitHub Codespace unless stated otherwise.

### 1. Connect to AWS
```bash
aws login --remote
```

### 2. Create the state bucket (once per account)
In AWS CloudShell:
```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET="s3-nysse-aws-pipeline-${ACCOUNT_ID}-eu-north-1-an"
aws s3api create-bucket --bucket "$BUCKET" --region eu-north-1 --bucket-namespace account-regional --create-bucket-configuration LocationConstraint=eu-north-1
aws s3api put-bucket-versioning --bucket "$BUCKET" --versioning-configuration Status=Enabled
aws s3api get-bucket-versioning --bucket "$BUCKET"   # should return "Status": "Enabled"
```

### 3. Check the GitHub OIDC provider (once per account)
Terraform expects it to exist already.
```bash
aws iam list-open-id-connect-providers
```
If `token.actions.githubusercontent.com` is not listed:
```bash
aws iam create-open-id-connect-provider --url https://token.actions.githubusercontent.com --client-id-list sts.amazonaws.com
```

### 4. Initialize and deploy
First time while Shell is still connected, otherwise step 7. Never commit your email address.
```bash
export TF_VAR_budget_email="you@example.com"
BUCKET="s3-nysse-aws-pipeline-$(aws sts get-caller-identity --query Account --output text)-eu-north-1-an"
terraform -chdir=terraform init -backend-config="bucket=$BUCKET"   # answer "yes" if asked to copy existing state
make plan   # preview
make play   # deploy (applies without asking for confirmation)
```

### 5. Add the repository secrets (once)
Under **Settings → Secrets and variables → Actions**. Paste the resulting values, not the commands.
# If Using codespaces, also add them to Codespaces, not just Actions

| Secret | Value |
|---|---|
| `AWS_ROLE_ARN` | Output of `aws iam get-role --role-name nysse-aws-pipeline-gha-plan --query Role.Arn --output text` |
| `TF_STATE_BUCKET` | Output of `echo $BUCKET` |
| `BUDGET_EMAIL` | The address used in step 4 |

### 6. Clean up
Remove everything, so nothing keeps running when wanting to stop for the day.
```bash
make quit           # destroy, including the budget alert and the CI role, so pull request checks fail until the next `make play`. The state bucket and the OIDC provider stay.
aws logout
gh codespace delete #Stop/delete codespaces https://github.com/codespaces
```

### 7. redeploy new codespace
Whenever using a new codespace environment and need to connect everything.
```bash
aws login --remote
BUCKET="s3-nysse-aws-pipeline-$(aws sts get-caller-identity --query Account --output text)-eu-north-1-an"
terraform -chdir=terraform init -backend-config="bucket=$BUCKET"
make plan
make play
```

## Cost
A budget sends an email once the account's actual monthly spend exceeds 5 USD. It is an alert, not a spending limit.

## Reusing this repository
The trust policy in `terraform/github.tf` only accepts pull requests from this repository. Change the `sub` value, and the bucket names, before using it elsewhere.

## Example
`examples/lambda-demo` is a small Lambda with a **public** URL (no authentication):
`make play DIR=examples/lambda-demo`, then `make quit DIR=examples/lambda-demo`.
Open `examples/lambda-demo/index.html` and paste the URL to try it.

## Data source
Nysse / City of Tampere open data. The timetable dataset is licensed under CC BY 4.0.