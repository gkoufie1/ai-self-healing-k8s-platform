import json
import os
import traceback
import requests
from openai import OpenAI

SLACK_WEBHOOK_URL = os.environ.get("SLACK_WEBHOOK_URL", "")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ENABLE_REMEDIATION = os.environ.get("ENABLE_REMEDIATION", "false").lower() == "true"
DEFAULT_NAMESPACE = os.environ.get("DEFAULT_NAMESPACE", "demo")


def lambda_handler(event, context):
    try:
        body = event.get("body", "{}")
        if event.get("isBase64Encoded"):
            import base64
            body = base64.b64decode(body).decode("utf-8")

        alert_payload = json.loads(body)
        alerts = alert_payload.get("alerts", [])

        incident = build_incident(alert_payload, alerts)
        ai_summary = generate_ai_summary(incident)
        remediation_result = remediate_if_allowed(incident)
        notify_slack(incident, ai_summary, remediation_result)

        print(json.dumps({
            "incident": incident,
            "ai_summary": ai_summary,
            "remediation_result": remediation_result
        }))

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "message": "Alert processed successfully",
                "incident": incident,
                "remediation": remediation_result
            })
        }
    except Exception as exc:
        print("ERROR:", str(exc))
        print(traceback.format_exc())
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Self-healing workflow failed. Check CloudWatch logs."})
        }


def build_incident(payload, alerts):
    first = alerts[0] if alerts else {}
    labels = first.get("labels", {})
    annotations = first.get("annotations", {})

    return {
        "status": payload.get("status", "unknown"),
        "alert_name": labels.get("alertname", "UnknownAlert"),
        "namespace": labels.get("namespace", DEFAULT_NAMESPACE),
        "pod": labels.get("pod", "unknown"),
        "deployment": labels.get("deployment", "unknown"),
        "severity": labels.get("severity", "warning"),
        "summary": annotations.get("summary", "No summary provided"),
        "description": annotations.get("description", "No description provided"),
        "raw_alert_count": len(alerts)
    }


def generate_ai_summary(incident):
    fallback = (
        f"Incident: {incident['alert_name']} in namespace {incident['namespace']}. "
        f"Affected pod: {incident['pod']}. Summary: {incident['summary']}"
    )

    if not OPENAI_API_KEY or OPENAI_API_KEY == "YOUR_OPENAI_API_KEY":
        return fallback + " OpenAI key is not configured, so this fallback summary was used."

    try:
        client = OpenAI(api_key=OPENAI_API_KEY)
        prompt = f"""
You are a senior Kubernetes SRE. Analyze this Kubernetes alert and provide:
1. likely root cause
2. blast radius
3. recommended remediation
4. prevention steps

Incident JSON:
{json.dumps(incident, indent=2)}
"""
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a senior Kubernetes SRE and platform engineer."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=400,
        )
        return response.choices[0].message.content
    except Exception as exc:
        print("OpenAI summary failed:", str(exc))
        return fallback + f" OpenAI call failed: {str(exc)}"


def remediate_if_allowed(incident):
    if not ENABLE_REMEDIATION:
        return {
            "enabled": False,
            "action": "report_only",
            "message": "Remediation is disabled. This is safe report-only mode."
        }

    alert_name = incident.get("alert_name", "")
    namespace = incident.get("namespace", DEFAULT_NAMESPACE)
    pod = incident.get("pod", "")

    if alert_name in ["KubernetesPodCrashLooping", "PodCrashLoopBackOff", "HighPodRestarts"]:
        # In a production implementation, Lambda would authenticate to the Kubernetes API
        # through a secure mechanism such as a private API endpoint, IAM auth, or an in-cluster controller.
        # This portfolio implementation intentionally logs the intended action.
        return {
            "enabled": True,
            "action": "delete_pod",
            "namespace": namespace,
            "pod": pod,
            "message": "Safe remediation selected: delete failed pod so Deployment/ReplicaSet recreates it. Implement Kubernetes API auth before production use."
        }

    return {
        "enabled": True,
        "action": "none",
        "message": "No safe automated action matched this alert. Human review recommended."
    }


def notify_slack(incident, ai_summary, remediation_result):
    if not SLACK_WEBHOOK_URL or "hooks.slack.com" not in SLACK_WEBHOOK_URL:
        print("Slack webhook not configured. Skipping Slack notification.")
        return

    text = f"""
:rotating_light: *AI Self-Healing Kubernetes Incident*

*Alert:* {incident['alert_name']}
*Severity:* {incident['severity']}
*Namespace:* {incident['namespace']}
*Pod:* {incident['pod']}
*Status:* {incident['status']}

*AI Summary:*
{ai_summary}

*Remediation:*
{json.dumps(remediation_result, indent=2)}
"""
    response = requests.post(SLACK_WEBHOOK_URL, json={"text": text}, timeout=10)
    print("Slack response:", response.status_code, response.text)
