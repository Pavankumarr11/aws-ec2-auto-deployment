"""
config.py
Centralised configuration for the EC2 deployment script.
Edit the values below before running deploy_ec2.py.
"""

import os


class EC2Config:
    """
    All tuneable parameters for an EC2 deployment.

    Values can be overridden via environment variables so the script works
    cleanly inside CI/CD pipelines without touching this file.
    """

    # ── Region ─────────────────────────────────────────────────────────────────
    REGION: str = os.getenv("AWS_REGION", "ap-south-1")          # Mumbai

    # ── Instance ───────────────────────────────────────────────────────────────
    # Ubuntu 22.04 LTS (HVM) – ap-south-1 (free-tier eligible)
    AMI_ID: str = os.getenv("AMI_ID", "ami-0f58b397bc5c1f2e8")

    INSTANCE_TYPE: str = os.getenv("INSTANCE_TYPE", "t2.micro")  # free tier
    INSTANCE_COUNT: int = int(os.getenv("INSTANCE_COUNT", "1"))
    INSTANCE_NAME: str = os.getenv("INSTANCE_NAME", "AutoDeployed-EC2")
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")

    # ── Credentials / key pair ─────────────────────────────────────────────────
    # Leave KEY_PAIR_NAME empty to launch without a key pair
    KEY_PAIR_NAME: str = os.getenv("KEY_PAIR_NAME", "")

    # ── Security group ─────────────────────────────────────────────────────────
    # Leave empty → script creates / reuses "ec2-auto-deploy-sg" automatically
    SECURITY_GROUP_ID: str = os.getenv("SECURITY_GROUP_ID", "")

    # ── Storage ────────────────────────────────────────────────────────────────
    VOLUME_SIZE_GB: int = int(os.getenv("VOLUME_SIZE_GB", "8"))

    # ── Timeouts ───────────────────────────────────────────────────────────────
    WAIT_TIMEOUT: int = int(os.getenv("WAIT_TIMEOUT", "300"))     # seconds

    # ── User-data bootstrap script (optional) ──────────────────────────────────
    # This script runs automatically on first boot of the instance.
    USER_DATA_SCRIPT: str = os.getenv(
        "USER_DATA_SCRIPT",
        """#!/bin/bash
# Bootstrap script – runs as root on first boot
apt-get update -y
apt-get install -y python3 python3-pip curl git htop
echo "Bootstrap complete – $(date)" >> /var/log/bootstrap.log
""",
    )

    # ── Quick-print for debugging ───────────────────────────────────────────────
    def display(self):
        print("\n  Deployment Configuration")
        print(f"  {'Region':<20}: {self.REGION}")
        print(f"  {'AMI ID':<20}: {self.AMI_ID}")
        print(f"  {'Instance Type':<20}: {self.INSTANCE_TYPE}")
        print(f"  {'Instance Name':<20}: {self.INSTANCE_NAME}")
        print(f"  {'Environment':<20}: {self.ENVIRONMENT}")
        print(f"  {'Key Pair':<20}: {self.KEY_PAIR_NAME or '(none)'}")
        print(f"  {'Security Group':<20}: {self.SECURITY_GROUP_ID or '(auto-create)'}")
        print(f"  {'Volume Size':<20}: {self.VOLUME_SIZE_GB} GB")
        print()
