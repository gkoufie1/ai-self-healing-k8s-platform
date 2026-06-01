variable "project_name" {
  description = "Project name prefix"
  type        = string
  default     = "ai-self-healing-platform"
}

variable "environment" {
  description = "Environment name"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "slack_webhook_url" {
  description = "Slack incoming webhook URL"
  type        = string
  sensitive   = true
}

variable "openai_api_key" {
  description = "OpenAI API key"
  type        = string
  sensitive   = true
}

variable "enable_remediation" {
  description = "Enable Kubernetes remediation actions"
  type        = bool
  default     = false
}
