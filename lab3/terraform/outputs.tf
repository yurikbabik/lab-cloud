output "api_url" {
  description = "Публічна адреса"
  value       = aws_apigatewayv2_api.main.api_endpoint
}

output "ingest_url" {
  description = "Куди датчики надсилають дані"
  value       = "${aws_apigatewayv2_api.main.api_endpoint}/measurements"
}

output "api_key" {
  description = "Ключ для заголовка x-api-key"
  value       = random_password.api_key.result
  sensitive   = true
}

output "queue_url" {
  value = aws_sqs_queue.measurements.url
}

output "failed_queue_url" {
  value = aws_sqs_queue.failed.url
}

output "db_endpoint" {
  description = "Приватна адреса бази, доступна лише зсередини мережі"
  value       = aws_db_instance.main.address
}
