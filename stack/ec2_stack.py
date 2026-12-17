from aws_cdk import Stack
from aws_cdk import aws_ec2 as ec2
from constructs import Construct


class SandboxEc2Stack(Stack):

    def __init__(
        self,
        scope: Construct,
        id: str,
        **kwargs
    ) -> None:

        super().__init__(scope, id, **kwargs)

        # Gebruik de bestaande Default VPC
        vpc = ec2.Vpc.from_lookup(
            self,
            "DefaultVpc",
            is_default=True
        )

        # Kleine testinstance
        ec2.Instance(
            self,
            "TestEc2Instance",
            instance_type=ec2.InstanceType("t3.micro"),
            machine_image=ec2.MachineImage.latest_amazon_linux2023(),
            vpc=vpc,
            associate_public_ip_address=False,
        )
