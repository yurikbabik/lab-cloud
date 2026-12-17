output "region" {
  value = var.region
}

output "ecr_url" {
  description = "Адреса реєстру для docker push"
  value       = aws_ecr_repository.app.repository_url
}

output "ecs_name" {
  description = "Назва ECS-кластера і сервісу (однакова)"
  value       = aws_ecs_cluster.main.name
}

output "app_url" {
  description = "Постійна публічна адреса застосунку"
  value       = "http://${aws_lb.main.dns_name}"
}

output "db_endpoint" {
  description = "Приватна адреса бази, доступна лише зсередини VPC"
  value       = aws_db_instance.main.address
}
