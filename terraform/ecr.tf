resource "aws_ecr_repository" "app" {
  name                 = var.project
  image_tag_mutability = "IMMUTABLE" # тег v1 завжди вказує на той самий образ
  force_delete         = true        # дозволяє destroy, коли в реєстрі є образи

  image_scanning_configuration {
    scan_on_push = true
  }
}
