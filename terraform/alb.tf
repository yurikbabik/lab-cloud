resource "aws_lb" "main" {
  name               = var.project
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = aws_subnet.public[*].id
}

# Список живих контейнерів, між якими ділиться трафік
resource "aws_lb_target_group" "app" {
  name        = var.project
  vpc_id      = aws_vpc.main.id
  port        = var.app_port
  protocol    = "HTTP"
  target_type = "ip" # у Fargate кожен контейнер має власну IP-адресу

  # Скільки часу контейнеру, який вилучають, дають на завершення почати запити
  deregistration_delay = 30

  health_check {
    path                = "/health"
    matcher             = "200"
    interval            = 15
    timeout             = 10 # під навантаженням відповідь повільніша, але контейнер живий
    healthy_threshold   = 2
    unhealthy_threshold = 5
  }
}

resource "aws_lb_listener" "http" {
  load_balancer_arn = aws_lb.main.arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.app.arn
  }
}
