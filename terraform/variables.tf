variable "region" {
  description = "Регіон AWS"
  type        = string
  default     = "eu-central-1"
}

variable "project" {
  description = "Префікс у назвах ресурсів"
  type        = string
  default     = "netflix-api"
}

variable "image_tag" {
  description = "Тег образу в ECR, який запускає ECS"
  type        = string
  default     = "v1"
}

variable "app_port" {
  description = "Порт, на якому слухає застосунок"
  type        = number
  default     = 8080
}

variable "min_tasks" {
  description = "Мінімальна кількість контейнерів"
  type        = number
  default     = 1
}

variable "max_tasks" {
  description = "Максимальна кількість контейнерів"
  type        = number
  default     = 4

  validation {
    condition     = var.max_tasks <= 4
    error_message = "За умовою лабораторної не більше 4."
  }
}

variable "cpu_target" {
  description = "Цільове середнє завантаження процесора, %"
  type        = number
  default     = 60
}

variable "db_name" {
  type    = string
  default = "netflix"
}

variable "db_username" {
  type    = string
  default = "netflix_app"
}

variable "db_password" {
  description = "Пароль бази. Задається у terraform.tfvars, який не потрапляє в git"
  type        = string
  sensitive   = true

  validation {
    condition     = can(regex("^[A-Za-z0-9_-]{12,41}$", var.db_password))
    error_message = "Пароль: 12-41 символ, лише латинські літери, цифри, _ та -."
  }
}

variable "budget_email" {
  description = "Куди надсилати сповіщення про витрати"
  type        = string
}

variable "budget_limit_usd" {
  type    = string
  default = "10"
}
