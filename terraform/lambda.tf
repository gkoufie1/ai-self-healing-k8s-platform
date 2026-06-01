data "archive_file" "self_healer_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../build/self_healer_package"
  output_path = "${path.module}/build/self_healer.zip"
}

resource "aws_lambda_function" "self_healer" {
  function_name = "${local.name_prefix}-self-healer"
  role          = aws_iam_role.lambda_role.arn
  handler       = "app.lambda_handler"
  runtime       = "python3.12"
  timeout       = 60
  memory_size   = 512

  filename         = data.archive_file.self_healer_zip.output_path
  source_code_hash = data.archive_file.self_healer_zip.output_base64sha256

  environment {
    variables = {
      SLACK_WEBHOOK_URL  = var.slack_webhook_url
      OPENAI_API_KEY     = var.openai_api_key
      ENABLE_REMEDIATION = tostring(var.enable_remediation)
      DEFAULT_NAMESPACE  = "demo"
    }
  }

  depends_on = [aws_iam_role_policy_attachment.lambda_basic]
  tags       = local.tags
}
