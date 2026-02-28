variable "network_name" {
  description = "Docker network to attach the container to"
  type        = string
}

variable "mlflow_port" {
  description = "Host port to expose MLflow on"
  type        = number
}
