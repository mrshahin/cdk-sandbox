from aws_cdk import (
    App, Stack, Environment, RemovalPolicy,
    aws_ec2 as ec2,
    aws_iam as iam,
    aws_s3 as s3,
    aws_secretsmanager as secretsmanager,
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as codepipeline_actions,
    aws_codebuild as codebuild,
)
from constructs import Construct

SANDBOX_ACCOUNT = "730335447309"
GITHUB_OWNER = "mrshahin"

env = Environment(account=SANDBOX_ACCOUNT, region="eu-central-1")

class SandboxEc2Stack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)
        vpc = ec2.Vpc.from_lookup(self, "DefaultVpc", is_default=True)
        ec2.Instance(
            self, "TestEc2Instance",
            instance_type=ec2.InstanceType("t3.micro"),
            machine_image=ec2.MachineImage.latest_amazon_linux2023(),
            vpc=vpc,
        )

class SandboxCiCdStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)
        github_secret = secretsmanager.Secret.from_secret_name_v2(
            self, "GitHubSecret", "sandbox_github_secret"
        )
        artifact_bucket = s3.Bucket(
            self, "PipelineArtifacts",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True
        )
        source_output = codepipeline.Artifact()
        build_project = codebuild.PipelineProject(
            self, "SandboxCdkBuild",
            environment=codebuild.BuildEnvironment(
                build_image=codebuild.LinuxBuildImage.STANDARD_7_0
            ),
            build_spec=codebuild.BuildSpec.from_object({
                "version": "0.2",
                "phases": {
                    "install": {
                        "runtime-versions": {"python": 3.12, "nodejs": 20},
                        "commands": ["npm install -g aws-cdk", "pip install -r requirements.txt"]
                    },
                    "build": {
                        "commands": ["cdk deploy SandboxEc2Stack --require-approval never"]
                    }
                }
            })
        )
        build_project.add_to_role_policy(iam.PolicyStatement(
            actions=["*"], effect=iam.Effect.ALLOW, resources=["*"]
        ))
        pipeline = codepipeline.Pipeline(
            self, "SandboxPipeline",
            pipeline_name="SandboxCdkPipeline",
            artifact_bucket=artifact_bucket
        )
        pipeline.add_stage(
            stage_name="GitHub",
            actions=[codepipeline_actions.GitHubSourceAction(
                action_name="GitHub_Source",
                owner=GITHUB_OWNER,
                repo="cdk-sandbox",
                branch="main",
                oauth_token=github_secret.secret_value_from_json("github_token"),
                output=source_output
            )]
        )
        pipeline.add_stage(
            stage_name="Deploy",
            actions=[codepipeline_actions.CodeBuildAction(
                action_name="CDK_Deploy",
                project=build_project,
                input=source_output
            )]
        )

app = App()
SandboxEc2Stack(app, "SandboxEc2Stack", env=env)
SandboxCiCdStack(app, "SandboxCiCdStack", env=env)
app.synth()
