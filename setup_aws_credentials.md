# AWS Credentials Setup Guide

This guide explains how to configure AWS credentials so the deployment scripts can authenticate with AWS.

---

## Option 1 — AWS CLI (Recommended)

### Step 1: Install AWS CLI

**Windows:**
```
https://aws.amazon.com/cli/  →  Download and run the MSI installer
```

**Linux / macOS:**
```bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install
```

### Step 2: Create an IAM User in AWS Console

1. Log in to [AWS Console](https://console.aws.amazon.com/)
2. Go to **IAM → Users → Create User**
3. Username: `ec2-automation-user`
4. Select **Programmatic access**
5. Attach policy: `AmazonEC2FullAccess`
6. Download the **Access Key ID** and **Secret Access Key** (CSV)

### Step 3: Configure the CLI

```bash
aws configure
```

Enter when prompted:

```
AWS Access Key ID     : AKIAIOSFODNN7EXAMPLE
AWS Secret Access Key : wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
Default region name   : ap-south-1
Default output format : json
```

Credentials are stored at `~/.aws/credentials`.

---

## Option 2 — Environment Variables

Set these before running the script:

**Linux / macOS:**
```bash
export AWS_ACCESS_KEY_ID="AKIAIOSFODNN7EXAMPLE"
export AWS_SECRET_ACCESS_KEY="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
export AWS_DEFAULT_REGION="ap-south-1"
```

**Windows (PowerShell):**
```powershell
$env:AWS_ACCESS_KEY_ID     = "AKIAIOSFODNN7EXAMPLE"
$env:AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
$env:AWS_DEFAULT_REGION    = "ap-south-1"
```

---

## Option 3 — IAM Role (for EC2 / CI/CD environments)

If running the script from inside an EC2 instance or a CI/CD pipeline (GitHub Actions, Jenkins):

1. Attach an IAM Role with `AmazonEC2FullAccess` to the EC2 instance or pipeline runner.
2. No credentials file needed — Boto3 picks them up automatically from the instance metadata service.

---

## Verify Credentials

```bash
aws sts get-caller-identity
```

Expected output:
```json
{
    "UserId": "AIDAIOSFODNN7EXAMPLE",
    "Account": "123456789012",
    "Arn": "arn:aws:iam::123456789012:user/ec2-automation-user"
}
```

---

## Required IAM Permissions

The IAM user/role needs the following minimum permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:RunInstances",
        "ec2:DescribeInstances",
        "ec2:DescribeRegions",
        "ec2:TerminateInstances",
        "ec2:StopInstances",
        "ec2:StartInstances",
        "ec2:CreateSecurityGroup",
        "ec2:DescribeSecurityGroups",
        "ec2:AuthorizeSecurityGroupIngress",
        "ec2:CreateTags"
      ],
      "Resource": "*"
    }
  ]
}
```

---

## Security Best Practices

- **Never commit credentials** to GitHub — add `.aws/` to `.gitignore`
- Use **IAM roles** instead of long-term keys whenever possible
- Enable **MFA** on your AWS root account
- Rotate access keys every 90 days
- Use the **principle of least privilege** — grant only the permissions needed
