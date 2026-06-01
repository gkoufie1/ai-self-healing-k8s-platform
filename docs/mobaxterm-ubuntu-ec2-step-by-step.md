# MobaXterm + Ubuntu EC2 Step-by-Step Guide

This guide assumes you are using an AWS Ubuntu EC2 instance and SSH into it with MobaXterm.

## Phase 1: Launch the Ubuntu EC2 Workstation

Create an EC2 instance:

```text
AMI: Ubuntu Server 24.04 LTS
Instance type: t3.medium or larger
Storage: 30 GB
Security group: SSH 22 from your IP
Name: ai-self-healing-k8s-workstation
```

Connect using MobaXterm:

```text
Remote host: EC2 public IP
Username: ubuntu
Private key: your .pem key
```

You should land here:

```bash
ubuntu@ip-10-0-1-86:~$
```

## Phase 2: Install Required Tools

Run from the home directory:

```bash
cd ~
sudo apt update && sudo apt upgrade -y
sudo apt install -y unzip curl wget git jq python3 python3-pip python3-venv python3-full ca-certificates gnupg lsb-release
```

Install AWS CLI:

```bash
cd ~
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o awscliv2.zip
unzip awscliv2.zip
sudo ./aws/install
aws --version
```

Install Terraform:

```bash
wget -O- https://apt.releases.hashicorp.com/gpg | sudo gpg --dearmor -o /usr/share/keyrings/hashicorp-archive-keyring.gpg

echo "deb [signed-by=/usr/share/keyrings/hashicorp-archive-keyring.gpg] https://apt.releases.hashicorp.com $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/hashicorp.list

sudo apt update
sudo apt install terraform -y
terraform version
```

Install kubectl:

```bash
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
kubectl version --client
```

Install eksctl:

```bash
ARCH=amd64
PLATFORM=$(uname -s)_$ARCH
curl -sLO "https://github.com/eksctl-io/eksctl/releases/latest/download/eksctl_$PLATFORM.tar.gz"
tar -xzf eksctl_$PLATFORM.tar.gz -C /tmp
sudo mv /tmp/eksctl /usr/local/bin
eksctl version
```

Install Helm:

```bash
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
helm version
```

## Phase 3: Configure AWS CLI

Run:

```bash
aws configure
```

Enter:

```text
AWS Access Key ID
AWS Secret Access Key
Default region: us-east-1
Default output format: json
```

Verify:

```bash
aws sts get-caller-identity
```

## Phase 4: Clone Your GitHub Repository

Replace `YOUR_USERNAME` with your GitHub username:

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/ai-self-healing-k8s-platform.git
cd ai-self-healing-k8s-platform
```

Verify:

```bash
ls
tree -L 2
```

If `tree` is missing:

```bash
sudo apt install tree -y
```

## Phase 5: Create Python Virtual Environment

Ubuntu blocks system-wide pip installs, so use a virtual environment:

```bash
cd ~/ai-self-healing-k8s-platform
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
```

You should see:

```bash
(venv) ubuntu@ip-...:~/ai-self-healing-k8s-platform$
```

## Phase 6: Create the EKS Cluster

For learning and cost control, use `eksctl`:

```bash
eksctl create cluster \
  --name ai-self-healing-platform \
  --region us-east-1 \
  --nodes 2 \
  --node-type t3.medium \
  --managed
```

This can take several minutes.

Verify:

```bash
kubectl get nodes
kubectl get pods -A
```

Expected:

```text
Nodes should show Ready
```

## Phase 7: Deploy AWS Infrastructure with Terraform

Terraform deploys:

- Lambda function
- API Gateway webhook
- IAM role
- CloudWatch logs

Create a Terraform variables file:

```bash
cd ~/ai-self-healing-k8s-platform/terraform
cp terraform.tfvars.example terraform.tfvars
nano terraform.tfvars
```

Update:

```hcl
project_name = "ai-self-healing-platform"
aws_region   = "us-east-1"
slack_webhook_url = "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
openai_api_key = "YOUR_OPENAI_API_KEY"
enable_remediation = false
```

Keep remediation disabled at first.

Save:

```text
CTRL+O
ENTER
CTRL+X
```

Build Lambda package:

```bash
cd ~/ai-self-healing-k8s-platform
chmod +x scripts/build-lambda.sh
./scripts/build-lambda.sh
```

Deploy:

```bash
cd terraform
terraform init
terraform validate
terraform plan
terraform apply -auto-approve
```

Get webhook URL:

```bash
terraform output -raw alert_webhook_url
```

Save this value. You will use it in AlertManager.

## Phase 8: Install Prometheus and Grafana

Add Helm repositories:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
```

Create monitoring namespace:

```bash
kubectl create namespace monitoring
```

Install kube-prometheus-stack:

```bash
helm install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --values k8s/monitoring/values-alertmanager.yaml
```

Verify:

```bash
kubectl get pods -n monitoring
```

## Phase 9: Configure AlertManager Webhook

Open the values file:

```bash
cd ~/ai-self-healing-k8s-platform
nano k8s/monitoring/values-alertmanager.yaml
```

Replace this placeholder:

```text
REPLACE_WITH_API_GATEWAY_WEBHOOK_URL
```

with your Terraform output URL.

Upgrade Helm release:

```bash
helm upgrade monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --values k8s/monitoring/values-alertmanager.yaml
```

## Phase 10: Deploy Demo Application

Deploy a normal app:

```bash
kubectl apply -f k8s/apps/demo-app/namespace.yaml
kubectl apply -f k8s/apps/demo-app/deployment.yaml
kubectl apply -f k8s/apps/demo-app/service.yaml
```

Verify:

```bash
kubectl get pods -n demo
```

## Phase 11: Deploy Prometheus Alert Rules

```bash
kubectl apply -f k8s/monitoring/prometheus-rules.yaml
```

Verify rules:

```bash
kubectl get prometheusrules -n monitoring
```

## Phase 12: Create a Failure

Deploy a broken app to trigger CrashLoopBackOff:

```bash
kubectl apply -f k8s/apps/demo-app/broken-deployment.yaml
```

Watch pods:

```bash
kubectl get pods -n demo -w
```

You should eventually see:

```text
CrashLoopBackOff
```

## Phase 13: Watch Lambda Logs

In another terminal or same terminal:

```bash
aws logs tail /aws/lambda/ai-self-healing-platform-dev-self-healer --since 30m --format short --follow
```

You should see the alert payload and AI incident summary.

## Phase 14: Test the Webhook Manually

Get webhook URL:

```bash
cd ~/ai-self-healing-k8s-platform/terraform
WEBHOOK_URL=$(terraform output -raw alert_webhook_url)
echo $WEBHOOK_URL
```

Send sample alert:

```bash
cd ~/ai-self-healing-k8s-platform
curl -X POST "$WEBHOOK_URL" \
  -H "Content-Type: application/json" \
  --data @sample-alerts/crashloop-alert.json
```

## Phase 15: Enable Safe Remediation

Only after confirming alerts work, edit Terraform vars:

```bash
cd ~/ai-self-healing-k8s-platform/terraform
nano terraform.tfvars
```

Change:

```hcl
enable_remediation = true
```

Apply:

```bash
terraform apply -auto-approve
```

## Phase 16: View Grafana

Port forward Grafana:

```bash
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80 --address 0.0.0.0
```

Open browser:

```text
http://EC2_PUBLIC_IP:3000
```

Get admin password:

```bash
kubectl get secret -n monitoring monitoring-grafana -o jsonpath="{.data.admin-password}" | base64 --decode; echo
```

Username:

```text
admin
```

## Phase 17: Clean Up to Avoid AWS Charges

Delete demo app:

```bash
kubectl delete namespace demo
```

Delete monitoring:

```bash
helm uninstall monitoring -n monitoring
kubectl delete namespace monitoring
```

Destroy Terraform resources:

```bash
cd ~/ai-self-healing-k8s-platform/terraform
terraform destroy -auto-approve
```

Delete EKS cluster:

```bash
eksctl delete cluster --name ai-self-healing-platform --region us-east-1
```
