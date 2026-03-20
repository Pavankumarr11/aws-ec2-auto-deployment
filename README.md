# 🚀 Automated AWS EC2 Infrastructure Launcher

> Cloud infrastructure automation using **Python** and the **AWS Boto3 SDK** — provision EC2 instances programmatically without touching the AWS console.

---

## 📌 Project Overview

Modern cloud engineers use automation scripts instead of manually clicking through the AWS console. This project demonstrates that mindset by building a Python-based tool that:

- Connects to AWS using configured credentials
- Launches EC2 instances with full parameter control
- Creates security groups automatically when none are provided
- Monitors deployment status in real time
- Outputs instance details (ID, Public IP, state) on completion
- Supports **multi-instance parallel deployment**
- Includes an **instance manager** CLI for day-2 operations

---

## 🏗️ Architecture

```
Developer
    │
    │  python deploy_ec2.py
    ▼
EC2Launcher (Boto3)
    │
    │  AWS EC2 API Call (run_instances)
    ▼
AWS EC2 Service  ──────────────────────────────┐
    │                                          │
    ▼                                          ▼
EC2 Instance Created              Security Group (auto-created)
    │
    │  poll describe_instances
    ▼
Instance Running
    │
    ▼
Print: Instance ID | Public IP | State
```

---

## 📂 Repository Structure

```
aws-ec2-auto-deployment/
│
├── deploy_ec2.py            # Main launcher – single instance
├── multi_deploy.py          # Parallel multi-instance deployment
├── instance_manager.py      # List / stop / start / terminate instances
├── config.py                # All configuration (editable / env-var driven)
├── requirements.txt         # Python dependencies
├── setup_aws_credentials.md # Step-by-step AWS credentials guide
└── README.md
```

---

## ⚙️ Tech Stack

| Technology | Purpose |
|---|---|
| Python 3.8+ | Automation scripting |
| Boto3 | AWS SDK for Python |
| AWS EC2 | Cloud compute infrastructure |
| AWS IAM | Secure authentication |
| Ubuntu 22.04 | Instance operating system |

---

## 🚦 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/aws-ec2-auto-deployment.git
cd aws-ec2-auto-deployment
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure AWS credentials

Follow **[setup_aws_credentials.md](setup_aws_credentials.md)** for full instructions.

Quick method using AWS CLI:

```bash
aws configure
```

### 4. Edit configuration (optional)

Open `config.py` and set your preferred region, AMI, instance type, key pair, etc.  
All values can also be overridden with environment variables:

```bash
export AWS_REGION=ap-south-1
export INSTANCE_TYPE=t2.micro
export KEY_PAIR_NAME=my-key-pair
```

### 5. Launch an instance

```bash
python deploy_ec2.py
```

---

## 📋 Example Output

```
╔══════════════════════════════════════════════════════════╗
║       AWS EC2 Automated Infrastructure Launcher          ║
║          Python + Boto3  |  Cloud Automation             ║
╚══════════════════════════════════════════════════════════╝

───────────────────────────────────────────────────────
  🔗  Connecting to AWS
───────────────────────────────────────────────────────
2024-01-15 10:32:01  INFO      Connected to AWS EC2  |  Region: ap-south-1

───────────────────────────────────────────────────────
  🚀  Launching EC2 Instance
───────────────────────────────────────────────────────
2024-01-15 10:32:03  INFO      Instance created: i-0abc123def456  |  waiting for it to run…

───────────────────────────────────────────────────────
  ⏳  Waiting for Instance Initialisation
───────────────────────────────────────────────────────
  State: running        ..................

───────────────────────────────────────────────────────
  ✅  Instance Deployed Successfully!
───────────────────────────────────────────────────────
  Instance ID           : i-0abc123def456
  Instance State        : running
  Instance Type         : t2.micro
  AMI ID                : ami-0f58b397bc5c1f2e8
  Public IP             : 13.232.xxx.xxx
  Private IP            : 172.31.xx.xx
  Key Pair              : my-key-pair
  Availability Zone     : ap-south-1a
  Launch Time           : 2024-01-15 10:32:03+00:00

✅  Deployment complete!
```

---

## 🔧 Additional Scripts

### Deploy multiple instances in parallel

```bash
python multi_deploy.py 3   # launches 3 instances concurrently
```

### Manage existing instances

```bash
# List all running instances
python instance_manager.py list

# Check status of a specific instance
python instance_manager.py status i-0abc123def456

# Stop an instance
python instance_manager.py stop i-0abc123def456

# Start a stopped instance
python instance_manager.py start i-0abc123def456

# Terminate (delete) an instance
python instance_manager.py terminate i-0abc123def456
```

---

## 🏭 Real-World Use Cases

| Use Case | How This Helps |
|---|---|
| DevOps pipelines | Automatically spin up test servers for each build |
| Auto-scaling | Launch instances programmatically when demand spikes |
| Disaster recovery | Instantly re-provision infrastructure from code |
| CI/CD systems | Create ephemeral environments, destroy after testing |

---

## 🔮 Future Improvements

- [ ] Multi-region deployment support
- [ ] CloudWatch monitoring integration
- [ ] Automated software installation via Ansible
- [ ] Deployment log storage in S3
- [ ] Infrastructure templates (JSON/YAML)
- [ ] Slack/email notifications on deployment events

---

## 🛡️ Security Notes

- **Never commit AWS credentials** to this repository
- Use IAM roles with minimum required permissions
- Rotate access keys regularly
- See [setup_aws_credentials.md](setup_aws_credentials.md) for best practices

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 👤 Author

Built as a cloud infrastructure automation project demonstrating:
- AWS SDK (Boto3) usage
- Infrastructure-as-Code mindset
- Python scripting for DevOps
- Cloud automation best practices
