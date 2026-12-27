# nysse-aws-pipeline
Starter for new AWS projects with Terraform: a budget alert, a makefile and a dev container.

## Use it
1. Click **Use this template** and create your repo.
2. Set your alert address (never commit it):
```
export TF_VAR_budget_email="you@example.com"
```
3. Run:
```
make setup          # installs Terraform if missing (Linux x86_64)
aws login --remote  # connect to AWS so terraform can interact with it.
make plan           # preview
make play           # deploy


Cloudshell:
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
BUCKET="s3-nysse-aws-pipeline-${ACCOUNT_ID}-eu-north-1-an"
aws s3api create-bucket --bucket $BUCKET --region eu-north-1 --bucket-namespace account-regional --create-bucket-configuration LocationConstraint=eu-north-1
aws s3api put-bucket-versioning --bucket "$BUCKET" --versioning-configuration Status=Enabled
aws s3api get-bucket-versioning --bucket "$BUCKET"
# should return "Status": "Enabled"

Codespace:
BUCKET="s3-nysse-aws-pipeline-$(aws sts get-caller-identity --query Account --output text)-eu-north-1-an"
terraform -chdir=terraform init -backend-config="bucket=$BUCKET"
=> yes

Repo Secrets add in Git Settings → Secrets and variables → Actions:
AWS_ROLE_ARN	output of aws iam get-role --role-name nysse-aws-pipeline-gha-plan --query Role.Arn --output text
TF_STATE_BUCKET	output of echo $BUCKET
BUDGET_EMAIL	your email

make quit           # destroy, including the budget
```
The folder name becomes the prefix for resource names. State is stored locally; set up an S3 backend before deploying from CI.

## Example
`examples/lambda-demo` is a small Lambda with a **public** URL:
`make play DIR=examples/lambda-demo`, then `make quit DIR=examples/lambda-demo`.
Open `examples/lambda-demo/index.html` and paste the URL to try it.
Every pull request runs a terraform plan.
