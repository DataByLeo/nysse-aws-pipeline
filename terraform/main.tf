terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 6.37" }
  }

  backend "s3" {
    key          = "nysse/terraform.tfstate"
    region       = "eu-north-1"
    use_lockfile = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = { Project = var.project_name }
  }
}

# Safety net: email when the month's account spend passes the limit
resource "aws_budgets_budget" "monthly" {
  name         = "${var.project_name}-monthly-budget"
  budget_type  = "COST"
  limit_amount = var.budget_limit
  limit_unit   = "USD"
  time_unit    = "MONTHLY"

  notification {
    comparison_operator        = "GREATER_THAN"
    threshold                  = 100
    threshold_type             = "PERCENTAGE"
    notification_type          = "ACTUAL"
    subscriber_email_addresses = [var.budget_email]
  }
}

# Bucket for the Nysse Data to arrive
resource "aws_s3_bucket" "landing-zone" {
  bucket           = "nysse-aws-pipeline-raw-${data.aws_caller_identity.me.account_id}-eu-north-1-an"
  bucket_namespace = "account-regional"
}
