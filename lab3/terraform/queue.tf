resource "aws_sqs_queue" "measurements" {
  name = "${var.project}-measurements"

  # Поки функція працює з повідомленням, інші його не бачать.
  # Має бути довшим за timeout функції, інакше повідомлення візьмуть удруге
  visibility_timeout_seconds = 60

  # Після 3 невдалих спроб повідомлення переходить в окрему чергу і не заважає решті
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.failed.arn
    maxReceiveCount     = 3
  })
}

resource "aws_sqs_queue" "failed" {
  name                      = "${var.project}-failed"
  message_retention_seconds = 1209600 # 14 днів, щоб було час розібратися
}
