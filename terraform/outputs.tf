output "alert_webhook_url" {
  description = "AlertManager webhook URL"
  value       = "${aws_apigatewayv2_api.webhook_api.api_endpoint}/alert"
}

output "lambda_function_name" {
  value = aws_lambda_function.self_healer.function_name
}
