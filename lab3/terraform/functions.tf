data "archive_file" "functions" {
  type        = "zip"
  source_dir  = "${path.module}/../functions"
  output_path = "${path.module}/build/functions.zip"
  excludes    = ["requirements.txt", "**/__pycache__/**"]
}

# Ключ, яким датчики підтверджують право надсилати дані. У код не потрапляє
resource "random_password" "api_key" {
  length  = 32
  special = false
}

locals {
  db_environment = {
    DB_HOST     = aws_db_instance.main.address
    DB_PORT     = tostring(aws_db_instance.main.port)
    DB_NAME     = aws_db_instance.main.db_name
    DB_USER     = aws_db_instance.main.username
    DB_PASSWORD = random_password.db.result
  }

  functions = {
    receiver = {
      description = "Validates measurements and puts them into the queue"
      uses_db     = false
    }
    processor = {
      description = "Processes measurements from the queue and saves them"
      uses_db     = true
    }
    history = {
      description = "Returns the history of a sensor"
      uses_db     = true
    }
  }

  environment = {
    receiver = {
      QUEUE_URL = aws_sqs_queue.measurements.url
      API_KEY   = random_password.api_key.result
    }
    processor = local.db_environment
    history   = local.db_environment
  }
}

resource "aws_cloudwatch_log_group" "function" {
  for_each = local.functions

  name              = "/aws/lambda/${var.project}-${each.key}"
  retention_in_days = 7
}

resource "aws_lambda_function" "function" {
  for_each = local.functions

  function_name    = "${var.project}-${each.key}"
  description      = each.value.description
  role             = aws_iam_role.function[each.key].arn
  filename         = data.archive_file.functions.output_path
  source_code_hash = data.archive_file.functions.output_base64sha256
  handler          = "${each.key}.handler"
  runtime          = "python3.13"
  architectures    = ["arm64"]
  memory_size      = 256
  timeout          = 10

  environment {
    variables = local.environment[each.key]
  }

  # Приватна мережа потрібна лише тим, хто ходить у базу
  dynamic "vpc_config" {
    for_each = each.value.uses_db ? [1] : []

    content {
      subnet_ids         = aws_subnet.private[*].id
      security_group_ids = [aws_security_group.lambda.id]
    }
  }

  depends_on = [
    aws_cloudwatch_log_group.function,
    aws_iam_role_policy_attachment.logs,
    aws_iam_role_policy_attachment.vpc,
  ]
}

# Тригер: нові повідомлення в черзі запускають обробник
resource "aws_lambda_event_source_mapping" "processor" {
  event_source_arn = aws_sqs_queue.measurements.arn
  function_name    = aws_lambda_function.function["processor"].arn

  # До 50 повідомлень за виклик, чекати на них не довше секунди
  batch_size                         = 50
  maximum_batching_window_in_seconds = 1

  # У чергу повертаються лише невдалі повідомлення, а не весь пакет
  function_response_types = ["ReportBatchItemFailures"]

  # Не більше двох обробників одночасно, тобто не більше двох підключень до бази
  scaling_config {
    maximum_concurrency = 2
  }

  depends_on = [aws_iam_role_policy.read_queue]
}
