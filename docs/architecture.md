# Architecture

## Components

1. **AWS EKS** hosts application workloads.
2. **Prometheus** scrapes Kubernetes metrics.
3. **AlertManager** routes alerts to an API Gateway webhook.
4. **API Gateway** exposes a public webhook endpoint.
5. **AWS Lambda** receives alerts and runs the remediation logic.
6. **OpenAI API** generates a plain-English incident summary.
7. **Kubernetes API** receives safe remediation actions.
8. **Slack** receives incident notifications.
9. **CloudWatch** stores Lambda execution logs.

## Security model

For a portfolio project, the Lambda can run in report-only mode first. Remediation can be enabled after testing by setting:

```bash
ENABLE_REMEDIATION=true
```

In production, you would restrict remediation to specific namespaces and deployments.
