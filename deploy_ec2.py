"""
deploy_ec2.py
Automated AWS EC2 Infrastructure Launcher
Provisions EC2 instances programmatically using Boto3.
"""

import boto3
import time
import sys
import logging
from botocore.exceptions import ClientError, NoCredentialsError
from config import EC2Config

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Helper utilities ───────────────────────────────────────────────────────────

def print_banner():
    banner = """
╔══════════════════════════════════════════════════════════╗
║       AWS EC2 Automated Infrastructure Launcher          ║
║          Python + Boto3  |  Cloud Automation             ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_section(title: str):
    print(f"\n{'─' * 55}")
    print(f"  {title}")
    print(f"{'─' * 55}")


def print_instance_details(instance):
    """Pretty-print instance metadata after launch."""
    print_section("✅  Instance Deployed Successfully!")
    details = {
        "Instance ID"    : instance.get("InstanceId", "N/A"),
        "Instance State" : instance.get("State", {}).get("Name", "N/A"),
        "Instance Type"  : instance.get("InstanceType", "N/A"),
        "AMI ID"         : instance.get("ImageId", "N/A"),
        "Public IP"      : instance.get("PublicIpAddress", "Pending…"),
        "Private IP"     : instance.get("PrivateIpAddress", "N/A"),
        "Key Pair"       : instance.get("KeyName", "N/A"),
        "Availability Zone": instance.get("Placement", {}).get("AvailabilityZone", "N/A"),
        "Launch Time"    : str(instance.get("LaunchTime", "N/A")),
    }
    for key, value in details.items():
        print(f"  {key:<22} : {value}")
    print()


# ── Core EC2 operations ────────────────────────────────────────────────────────

class EC2Launcher:
    """Handles all EC2 provisioning operations."""

    def __init__(self, config: EC2Config):
        self.config = config
        self.ec2_client = None
        self.ec2_resource = None

    # ── Connection ─────────────────────────────────────────────────────────────

    def connect(self) -> bool:
        """Establish connection to AWS EC2."""
        print_section("🔗  Connecting to AWS")
        try:
            self.ec2_client = boto3.client("ec2", region_name=self.config.REGION)
            self.ec2_resource = boto3.resource("ec2", region_name=self.config.REGION)

            # Verify credentials by describing regions (lightweight call)
            self.ec2_client.describe_regions(RegionNames=[self.config.REGION])
            logger.info("Connected to AWS EC2  |  Region: %s", self.config.REGION)
            return True

        except NoCredentialsError:
            logger.error(
                "AWS credentials not found.\n"
                "Run:  aws configure  OR  set environment variables.\n"
                "See  setup_aws_credentials.md  for full instructions."
            )
            return False

        except ClientError as exc:
            logger.error("AWS connection failed: %s", exc)
            return False

    # ── Security group helpers ──────────────────────────────────────────────────

    def _get_or_create_security_group(self) -> str:
        """Return the configured security group ID, or create a default one."""
        if self.config.SECURITY_GROUP_ID:
            logger.info("Using existing security group: %s", self.config.SECURITY_GROUP_ID)
            return self.config.SECURITY_GROUP_ID

        sg_name = "ec2-auto-deploy-sg"
        logger.info("No security group specified – creating '%s'…", sg_name)

        try:
            # Check whether group already exists
            response = self.ec2_client.describe_security_groups(
                Filters=[{"Name": "group-name", "Values": [sg_name]}]
            )
            if response["SecurityGroups"]:
                sg_id = response["SecurityGroups"][0]["GroupId"]
                logger.info("Reusing existing security group: %s", sg_id)
                return sg_id

            # Create new group
            sg = self.ec2_client.create_security_group(
                GroupName=sg_name,
                Description="Auto-created by EC2 deployment script",
            )
            sg_id = sg["GroupId"]

            # Allow SSH (port 22) from anywhere
            self.ec2_client.authorize_security_group_ingress(
                GroupId=sg_id,
                IpPermissions=[
                    {
                        "IpProtocol": "tcp",
                        "FromPort": 22,
                        "ToPort": 22,
                        "IpRanges": [{"CidrIp": "0.0.0.0/0", "Description": "SSH access"}],
                    }
                ],
            )
            logger.info("Security group created: %s (SSH port 22 open)", sg_id)
            return sg_id

        except ClientError as exc:
            logger.warning("Could not create security group: %s", exc)
            return ""  # Let AWS use the default VPC security group

    # ── Launch ─────────────────────────────────────────────────────────────────

    def launch_instance(self) -> dict | None:
        """Launch a single EC2 instance and return its metadata dict."""
        print_section("🚀  Launching EC2 Instance")
        logger.info(
            "Configuration  →  Type: %s | AMI: %s | Region: %s",
            self.config.INSTANCE_TYPE,
            self.config.AMI_ID,
            self.config.REGION,
        )

        sg_id = self._get_or_create_security_group()

        # Build launch parameters
        launch_params: dict = {
            "ImageId"      : self.config.AMI_ID,
            "InstanceType" : self.config.INSTANCE_TYPE,
            "MinCount"     : 1,
            "MaxCount"     : self.config.INSTANCE_COUNT,
            "TagSpecifications": [
                {
                    "ResourceType": "instance",
                    "Tags": [
                        {"Key": "Name",        "Value": self.config.INSTANCE_NAME},
                        {"Key": "Environment", "Value": self.config.ENVIRONMENT},
                        {"Key": "Project",     "Value": "ec2-auto-deployment"},
                        {"Key": "ManagedBy",   "Value": "boto3-automation"},
                    ],
                }
            ],
        }

        if self.config.KEY_PAIR_NAME:
            launch_params["KeyName"] = self.config.KEY_PAIR_NAME

        if sg_id:
            launch_params["SecurityGroupIds"] = [sg_id]

        if self.config.USER_DATA_SCRIPT:
            import base64
            launch_params["UserData"] = base64.b64encode(
                self.config.USER_DATA_SCRIPT.encode()
            ).decode()

        try:
            response = self.ec2_client.run_instances(**launch_params)
            instance_data = response["Instances"][0]
            instance_id = instance_data["InstanceId"]
            logger.info("Instance created: %s  |  waiting for it to run…", instance_id)
            return instance_data

        except ClientError as exc:
            error_code = exc.response["Error"]["Code"]
            if error_code == "InvalidKeyPair.NotFound":
                logger.error("Key pair '%s' not found in region %s.", self.config.KEY_PAIR_NAME, self.config.REGION)
            elif error_code == "InvalidAMIID.NotFound":
                logger.error("AMI '%s' not found in region %s.", self.config.AMI_ID, self.config.REGION)
            else:
                logger.error("EC2 launch error [%s]: %s", error_code, exc)
            return None

    # ── Wait / poll ────────────────────────────────────────────────────────────

    def wait_for_running(self, instance_id: str, timeout: int = 300) -> dict | None:
        """Poll until the instance reaches 'running' state or timeout."""
        print_section("⏳  Waiting for Instance Initialisation")
        logger.info("Polling instance %s (timeout %ss)…", instance_id, timeout)

        start = time.time()
        dots = 0

        while time.time() - start < timeout:
            try:
                response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
                instance = response["Reservations"][0]["Instances"][0]
                state = instance["State"]["Name"]

                # Progress dots
                dots += 1
                print(f"\r  State: {state:<12}  {'.' * dots}", end="", flush=True)

                if state == "running":
                    print()  # newline after dots
                    elapsed = round(time.time() - start, 1)
                    logger.info("Instance running after %.1fs", elapsed)
                    return instance

                if state in ("terminated", "shutting-down"):
                    print()
                    logger.error("Instance entered terminal state: %s", state)
                    return None

                time.sleep(5)

            except ClientError as exc:
                logger.warning("Polling error (will retry): %s", exc)
                time.sleep(5)

        print()
        logger.error("Timeout reached (%ss). Instance may still be initialising.", timeout)
        return None

    # ── Public IP refresh ──────────────────────────────────────────────────────

    def refresh_public_ip(self, instance_id: str) -> dict:
        """Fetch the latest instance data (public IP is assigned after running state)."""
        try:
            response = self.ec2_client.describe_instances(InstanceIds=[instance_id])
            return response["Reservations"][0]["Instances"][0]
        except ClientError:
            return {}

    # ── Termination ────────────────────────────────────────────────────────────

    def terminate_instance(self, instance_id: str) -> bool:
        """Terminate a running instance."""
        try:
            self.ec2_client.terminate_instances(InstanceIds=[instance_id])
            logger.info("Termination request sent for %s", instance_id)
            return True
        except ClientError as exc:
            logger.error("Termination failed: %s", exc)
            return False

    # ── List instances ──────────────────────────────────────────────────────────

    def list_running_instances(self):
        """Print all currently running instances in the configured region."""
        print_section("📋  Running Instances in " + self.config.REGION)
        try:
            response = self.ec2_client.describe_instances(
                Filters=[{"Name": "instance-state-name", "Values": ["running"]}]
            )
            reservations = response.get("Reservations", [])
            if not reservations:
                print("  No running instances found.")
                return

            for res in reservations:
                for inst in res["Instances"]:
                    name = next(
                        (t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"),
                        "unnamed",
                    )
                    print(
                        f"  {inst['InstanceId']:<22} {inst['InstanceType']:<12} "
                        f"{inst.get('PublicIpAddress','no-public-ip'):<18} {name}"
                    )
        except ClientError as exc:
            logger.error("Could not list instances: %s", exc)


# ── Orchestrator ───────────────────────────────────────────────────────────────

def run_deployment():
    """End-to-end deployment flow."""
    print_banner()

    config = EC2Config()
    launcher = EC2Launcher(config)

    # 1 – Connect
    if not launcher.connect():
        sys.exit(1)

    # 2 – Launch
    instance_data = launcher.launch_instance()
    if not instance_data:
        sys.exit(1)

    instance_id = instance_data["InstanceId"]

    # 3 – Wait for running
    running_instance = launcher.wait_for_running(instance_id, timeout=config.WAIT_TIMEOUT)
    if not running_instance:
        sys.exit(1)

    # 4 – Refresh to get public IP (sometimes assigned a few seconds after running)
    time.sleep(3)
    final_instance = launcher.refresh_public_ip(instance_id)
    if not final_instance:
        final_instance = running_instance

    # 5 – Display details
    print_instance_details(final_instance)

    # 6 – Show all running instances
    launcher.list_running_instances()

    print("\n✅  Deployment complete!\n")
    return instance_id


# ── Entry point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    run_deployment()
