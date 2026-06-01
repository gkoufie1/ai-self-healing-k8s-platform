# AI-Powered Self-Healing Kubernetes Platform on AWS

This project demonstrates a production-style AIOps/SRE platform on AWS that monitors Kubernetes workloads, detects failures, generates AI incident summaries, and performs safe remediation actions.

## What this project proves

- AWS EKS operations
- Kubernetes troubleshooting
- SRE automation
- Prometheus and AlertManager alerting
- Python Lambda remediation
- OpenAI-powered incident analysis
- Slack incident notifications
- Terraform infrastructure as code
- GitHub Actions CI/CD

## Architecture

```text
Developer / GitHub
      |
      v
Terraform deploys AWS foundation
      |
      v
EKS Cluster + IAM + Lambda + API Gateway
      |
      v
Prometheus monitors pods/nodes
      |
      v
AlertManager sends webhook alert
      |
      v
API Gateway invokes Lambda
      |
      v
Lambda analyzes alert with OpenAI
      |
      v
Lambda remediates safe failures using Kubernetes API
      |
      v
Slack receives incident report
```

## Main capabilities

- Detect CrashLoopBackOff pods
- Detect pod restart spikes
- Detect high memory usage
- Generate AI root cause summaries
- Restart failed deployments safely
- Send Slack alerts
- Store logs in CloudWatch

## Folder structure

```text
terraform/                 AWS infrastructure
k8s/                       Kubernetes manifests and monitoring configuration
src/lambda/self_healer/    Python Lambda self-healing logic
scripts/                   Build, deployment, and testing scripts
docs/                      Step-by-step documentation
.github/workflows/         GitHub Actions CI/CD
sample-alerts/             Test AlertManager payloads
```

## Start here

Follow:

```text
docs/mobaxterm-ubuntu-ec2-step-by-step.md
```

## Resume bullet

Built an AI-powered self-healing Kubernetes platform on AWS using EKS, Prometheus, AlertManager, AWS Lambda, OpenAI API, Terraform, and Slack to detect workload failures, generate incident summaries, and automatically remediate safe Kubernetes issues.
