resource "aws_cloudwatch_log_group" "self_healer_logs" {
  name              = "/aws/lambda/${local.name_prefix}-self-healer"
  retention_in_days = 14
  tags              = local.tags
}
