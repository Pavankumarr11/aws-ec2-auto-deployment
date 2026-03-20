"""
instance_manager.py
Manage existing EC2 instances: list, stop, start, terminate.

Usage:
    python instance_manager.py list
    python instance_manager.py stop   <instance-id>
    python instance_manager.py start  <instance-id>
    python instance_manager.py terminate <instance-id>
    python instance_manager.py status <instance-id>
"""

import sys
import logging
import boto3
from botocore.exceptions import ClientError, NoCredentialsError
from config import EC2Config

logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")
logger = logging.getLogger(__name__)


class InstanceManager:
    def __init__(self):
        self.config = EC2Config()
        try:
            self.client = boto3.client("ec2", region_name=self.config.REGION)
        except NoCredentialsError:
            logger.error("AWS credentials not configured.")
            sys.exit(1)

    # ── List ───────────────────────────────────────────────────────────────────

    def list_instances(self, states=None):
        states = states or ["pending", "running", "stopping", "stopped"]
        print(f"\n{'─'*75}")
        print(f"  {'Instance ID':<22} {'Type':<13} {'State':<12} {'Public IP':<18} Name")
        print(f"{'─'*75}")
        try:
            response = self.client.describe_instances(
                Filters=[{"Name": "instance-state-name", "Values": states}]
            )
            total = 0
            for res in response["Reservations"]:
                for inst in res["Instances"]:
                    name = next(
                        (t["Value"] for t in inst.get("Tags", []) if t["Key"] == "Name"), "—"
                    )
                    ip = inst.get("PublicIpAddress", "—")
                    print(
                        f"  {inst['InstanceId']:<22} {inst['InstanceType']:<13} "
                        f"{inst['State']['Name']:<12} {ip:<18} {name}"
                    )
                    total += 1
            print(f"{'─'*75}")
            print(f"  Total: {total} instance(s)\n")
        except ClientError as exc:
            logger.error("List failed: %s", exc)

    # ── Stop ───────────────────────────────────────────────────────────────────

    def stop_instance(self, instance_id: str):
        try:
            self.client.stop_instances(InstanceIds=[instance_id])
            logger.info("Stop signal sent to %s", instance_id)
        except ClientError as exc:
            logger.error("Stop failed: %s", exc)

    # ── Start ──────────────────────────────────────────────────────────────────

    def start_instance(self, instance_id: str):
        try:
            self.client.start_instances(InstanceIds=[instance_id])
            logger.info("Start signal sent to %s", instance_id)
        except ClientError as exc:
            logger.error("Start failed: %s", exc)

    # ── Terminate ──────────────────────────────────────────────────────────────

    def terminate_instance(self, instance_id: str):
        confirm = input(f"  ⚠️  Terminate {instance_id}? This cannot be undone. [yes/no]: ")
        if confirm.strip().lower() != "yes":
            print("  Aborted.")
            return
        try:
            self.client.terminate_instances(InstanceIds=[instance_id])
            logger.info("Termination request sent for %s", instance_id)
        except ClientError as exc:
            logger.error("Termination failed: %s", exc)

    # ── Status ─────────────────────────────────────────────────────────────────

    def get_status(self, instance_id: str):
        try:
            r = self.client.describe_instances(InstanceIds=[instance_id])
            inst = r["Reservations"][0]["Instances"][0]
            print(f"\n  Instance : {instance_id}")
            print(f"  State    : {inst['State']['Name']}")
            print(f"  Type     : {inst['InstanceType']}")
            print(f"  Public IP: {inst.get('PublicIpAddress', 'N/A')}")
            print(f"  AZ       : {inst['Placement']['AvailabilityZone']}\n")
        except (ClientError, IndexError, KeyError) as exc:
            logger.error("Status check failed: %s", exc)


# ── CLI ────────────────────────────────────────────────────────────────────────

def main():
    mgr = InstanceManager()
    args = sys.argv[1:]

    if not args or args[0] == "list":
        mgr.list_instances()

    elif args[0] == "stop" and len(args) == 2:
        mgr.stop_instance(args[1])

    elif args[0] == "start" and len(args) == 2:
        mgr.start_instance(args[1])

    elif args[0] == "terminate" and len(args) == 2:
        mgr.terminate_instance(args[1])

    elif args[0] == "status" and len(args) == 2:
        mgr.get_status(args[1])

    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
