from aws_cdk import (
    Stack,
    RemovalPolicy,
    aws_iam as iam,
    aws_s3 as s3,
    aws_codepipeline as codepipeline,
    aws_codepipeline_actions as codepipeline_actions,
    aws_codebuild as codebuild,
)

from constructs import Construct


class SandboxCiCdStack(Stack):


    def __init__(
    self,
    scope: Construct,
    id: str,
    sandbox_account: str,
    github_owner: str,
    github_repo: str,
    github_branch: str,
    github_connection_arn: str,
    **kwargs
) -> None:

        super().__init__(scope, id, **kwargs)

        # S3 bucket voor pipeline artifacts
        artifact_bucket = s3.Bucket(
            self,
            "PipelineArtifacts",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        # Output van GitHub source
        source_output = codepipeline.Artifact()

        # ------------------------------------------
        # CodeBuild project
        # ------------------------------------------

        build_project = codebuild.PipelineProject(
            self,
            "SandboxCdkBuild",
            environment=codebuild.BuildEnvironment(
                build_image=codebuild.LinuxBuildImage.STANDARD_7_0,
            ),
            build_spec=codebuild.BuildSpec.from_object({
                "version": "0.2",
                "phases": {
                    "install": {
                        "runtime-versions": {
                            "python": 3.12,
                            "nodejs": 24,
                        },
                        "commands": [
                            "npm install -g aws-cdk",
                            "pip install -r requirements.txt",
                        ],
                    },
                    "build": {
                        "commands": [
                            "cdk deploy SandboxEc2Stack "
                            "--require-approval never",
                        ],
                    },
                },
            }),
        )
                # ------------------------------------------
        # IAM rechten voor CDK deployment
        # ------------------------------------------

        # CloudFormation deployment via CDK bootstrap
        build_project.add_to_role_policy(
            iam.PolicyStatement(
                actions=[
                    "cloudformation:CreateChangeSet",
                    "cloudformation:DescribeChangeSet",
                    "cloudformation:ExecuteChangeSet",
                    "cloudformation:DeleteChangeSet",
                    "cloudformation:DescribeStacks",
                    "cloudformation:GetTemplate",
                ],
                resources=["*"],
            )
        )

        # CDK bootstrap rollen gebruiken
        build_project.add_to_role_policy(
            iam.PolicyStatement(
                actions=[
                    "sts:AssumeRole",
                ],
                resources=[
                    f"arn:aws:iam::{sandbox_account}:role/"
                    f"cdk-hnb659fds-deploy-role-{sandbox_account}-eu-central-1",                    
                    f"arn:aws:iam::{sandbox_account}:role/"
                    f"cdk-hnb659fds-file-publishing-role-{sandbox_account}-eu-central-1",                    
                    f"arn:aws:iam::{sandbox_account}:role/"
                    f"cdk-hnb659fds-lookup-role-{sandbox_account}-eu-central-1",
                    
                ],
            )
        )

        # ------------------------------------------
        # CodePipeline
        # ------------------------------------------

        pipeline = codepipeline.Pipeline(
            self,
            "SandboxPipeline",
            pipeline_name="SandboxCdkPipeline",
            artifact_bucket=artifact_bucket,
            pipeline_type=codepipeline.PipelineType.V2,
        )

        # ------------------------------------------
        # Stage 1: GitHub via CodeConnections
        # ------------------------------------------

        pipeline.add_stage(
            stage_name="GitHub",
            actions=[
                codepipeline_actions.CodeStarConnectionsSourceAction(
                    action_name="GitHub_Source",
                    owner=github_owner,
                    repo=github_repo,
                    branch=github_branch,
                    connection_arn=github_connection_arn,
                    output=source_output,
                )
            ],
        )

        # ------------------------------------------
        # Stage 2: CDK deployment
        # ------------------------------------------

        pipeline.add_stage(
            stage_name="Approval",
            actions=[
                codepipeline_actions.ManualApprovalAction(
                    action_name="Approve_Deployment",                    
                    
                )
            ],
        )

# ------------------------------------------
# Stage 3: CDK deployment
# ------------------------------------------

        pipeline.add_stage(
        stage_name="Deploy",
        actions=[
            codepipeline_actions.CodeBuildAction(
                 action_name="CDK_Deploy",
                 project=build_project,
                input=source_output,
        )
    ],
)