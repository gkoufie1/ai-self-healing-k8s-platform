# Troubleshooting

## PEP 668 externally-managed-environment

Use a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
```

## Terraform archive error

If Terraform says the Lambda package directory is missing, run:

```bash
cd ~/ai-self-healing-k8s-platform
source venv/bin/activate
./scripts/build-lambda.sh
```

## AlertManager is not calling Lambda

Check that you replaced the placeholder in:

```text
k8s/monitoring/values-alertmanager.yaml
```

Then upgrade Helm:

```bash
helm upgrade monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --values k8s/monitoring/values-alertmanager.yaml
```

## Grafana localhost refused connection

Run port-forward with EC2 binding:

```bash
kubectl port-forward -n monitoring svc/monitoring-grafana 3000:80 --address 0.0.0.0
```

Make sure your EC2 security group allows port 3000 from your IP only.

## Lambda does not send Slack notification

Verify your Slack webhook URL in Terraform:

```bash
cd terraform
terraform output
```

If you used a bad webhook value, update `terraform.tfvars` and run:

```bash
terraform apply -auto-approve
```
