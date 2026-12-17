data "aws_iam_policy_document" "assume" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

# У кожної функції своя роль і лише ті права, які їй потрібні
resource "aws_iam_role" "function" {
  for_each = local.functions

  name               = "${var.project}-${each.key}"
  assume_role_policy = data.aws_iam_policy_document.assume.json
}

resource "aws_iam_role_policy_attachment" "logs" {
  for_each = local.functions

  role       = aws_iam_role.function[each.key].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# Право під'єднатися до приватної мережі
resource "aws_iam_role_policy_attachment" "vpc" {
  for_each = { for name, f in local.functions : name => f if f.uses_db }

  role       = aws_iam_role.function[each.key].name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

data "aws_iam_policy_document" "send_to_queue" {
  statement {
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.measurements.arn]
  }
}

resource "aws_iam_role_policy" "send_to_queue" {
  name   = "send-to-queue"
  role   = aws_iam_role.function["receiver"].id
  policy = data.aws_iam_policy_document.send_to_queue.json
}

data "aws_iam_policy_document" "read_queue" {
  statement {
    actions   = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:GetQueueAttributes"]
    resources = [aws_sqs_queue.measurements.arn]
  }
}

resource "aws_iam_role_policy" "read_queue" {
  name   = "read-queue"
  role   = aws_iam_role.function["processor"].id
  policy = data.aws_iam_policy_document.read_queue.json
}
