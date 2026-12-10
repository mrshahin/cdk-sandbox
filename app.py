from aws_cdk import (
    App,
    Stack,
    Environment,
    RemovalPolicy,
    aws_ec2 as ec2,
    aws_iam as iam,
    aws_s3 as s3,
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as codepipeline_actions,
    aws_codebuild as codebuild,
)

from stack.ec2_stack import SandboxEc2Stack
from stack.cicd_stack import SandboxCiCdStack


# --------------------------------------------------
# Sandbox configuratie
# --------------------------------------------------

SANDBOX_ACCOUNT = "730335447309"
AWS_REGION = "eu-central-1"

GITHUB_OWNER = "mrshahin"
GITHUB_REPO = "cdk-sandbox"
GITHUB_BRANCH = "main"

GITHUB_CONNECTION_ARN = (
    "arn:aws:codeconnections:eu-central-1:730335447309:"
    "connection/612ba655-7a13-41a0-a669-31e2a6caddda"
)

env = Environment(
    account=SANDBOX_ACCOUNT,
    region=AWS_REGION,
)

# --------------------------------------------------
# CDK Application
# --------------------------------------------------

app = App()

SandboxEc2Stack(
    app,
    "SandboxEc2Stack",
    env=env,
)

SandboxCiCdStack(
    app,
    "SandboxCiCdStack",
    sandbox_account=SANDBOX_ACCOUNT,
    github_owner=GITHUB_OWNER,
    github_repo=GITHUB_REPO,
    github_branch=GITHUB_BRANCH,
    github_connection_arn=GITHUB_CONNECTION_ARN,
    env=env,
)

app.synth()