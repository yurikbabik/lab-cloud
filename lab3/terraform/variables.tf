variable "region" {
  description = "Регіон AWS"
  type        = string
  default     = "eu-north-1"
}

variable "project" {
  description = "Префікс у назвах ресурсів"
  type        = string
  default     = "iot-sensors"
}

variable "db_name" {
  type    = string
  default = "iot"
}

variable "db_username" {
  type    = string
  default = "iot_app"
}
