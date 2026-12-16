resource "aws_db_subnet_group" "main" {
  name       = var.project
  subnet_ids = aws_subnet.private[*].id
}

resource "aws_db_instance" "main" {
  identifier     = var.project
  engine         = "mysql"
  engine_version = "8.4"
  instance_class = "db.t4g.micro"

  allocated_storage = 20
  storage_type      = "gp3"
  storage_encrypted = true

  db_name  = var.db_name
  username = var.db_username
  password = var.db_password

  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.db.id]
  publicly_accessible    = false
  multi_az               = false # друга копія в іншій зоні подвоїла б ціну

  backup_retention_period = 1 # вмикає point-in-time recovery за останню добу

  # Щоб terraform destroy прибрав усе без залишку
  skip_final_snapshot      = true
  delete_automated_backups = true
  deletion_protection      = false
}

# Пароль зберігається зашифрованим; ECS підставляє його у змінну середовища DB_PASSWORD
resource "aws_ssm_parameter" "db_password" {
  name  = "/${var.project}/db-password"
  type  = "SecureString"
  value = var.db_password
}
