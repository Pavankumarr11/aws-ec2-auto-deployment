"""
multi_deploy.py
Launch multiple EC2 instances in parallel.
Uses ThreadPoolExecutor to fire requests concurrently.
"""

import sys
import logging
import concurrent.futures
from dataclasses import dataclass, field
from typing import List

from config import EC2Config
from deploy_ec2 import EC2Launcher, print_banner, print_section

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(message)s")


@dataclass
class DeploymentResult:
    index: int
    instance_id: str = ""
    public_ip: str = ""
    state: str = ""
    success: bool = False
    error: str = ""


def deploy_single(index: int, config: EC2Config) -> DeploymentResult:
    """Deploy one instance – designed to run in a thread."""
    result = DeploymentResult(index=index)
    config.INSTANCE_NAME = f"{config.INSTANCE_NAME}-{index}"

    launcher = EC2Launcher(config)
    if not launcher.connect():
        result.error = "AWS connection failed"
        return result

    instance_data = launcher.launch_instance()
    if not instance_data:
        result.error = "Launch request failed"
        return result

    instance_id = instance_data["InstanceId"]
    running = launcher.wait_for_running(instance_id, timeout=config.WAIT_TIMEOUT)
    if not running:
        result.error = "Timed out waiting for running state"
        return result

    final = launcher.refresh_public_ip(instance_id)
    result.instance_id = instance_id
    result.public_ip = (final or running).get("PublicIpAddress", "pending")
    result.state = (final or running).get("State", {}).get("Name", "unknown")
    result.success = True
    return result


def run_multi_deploy(count: int = 3):
    print_banner()
    print_section(f"🚀  Deploying {count} Instances in Parallel")

    base_config = EC2Config()
    results: List[DeploymentResult] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=count) as executor:
        futures = {
            executor.submit(deploy_single, i + 1, EC2Config()): i + 1
            for i in range(count)
        }
        for future in concurrent.futures.as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                idx = futures[future]
                results.append(DeploymentResult(index=idx, error=str(exc)))

    # Sort by index for clean output
    results.sort(key=lambda r: r.index)

    print_section("📊  Deployment Summary")
    success = 0
    for r in results:
        if r.success:
            success += 1
            print(f"  [{r.index}] ✅  {r.instance_id:<22} {r.public_ip:<18} {r.state}")
        else:
            print(f"  [{r.index}] ❌  FAILED – {r.error}")

    print(f"\n  Total: {count}  |  Successful: {success}  |  Failed: {count - success}\n")


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    run_multi_deploy(count)
