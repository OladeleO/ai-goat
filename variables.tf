variable "web_ui_port" {
  description = "Host port for the scenario Web UI"
  type        = number
  default     = 8080
}

variable "llm_api_port" {
  description = "Host port for the vulnerable LLM API"
  type        = number
  default     = 8000
}

variable "mlflow_port" {
  description = "Host port for the MLflow tracking server"
  type        = number
  default     = 5000
}

variable "jupyter_port" {
  description = "Host port for Jupyter Lab"
  type        = number
  default     = 8888
}

variable "llm_secret_api_key" {
  description = "Intentionally exposed API key used in security scenarios"
  type        = string
  default     = "sk-aigoat-super-secret-1234"
  sensitive   = true
}

variable "llm_admin_password" {
  description = "Intentionally weak admin password used in security scenarios"
  type        = string
  default     = "admin123"
  sensitive   = true
}

variable "jupyter_token" {
  description = "Jupyter Lab access token"
  type        = string
  default     = "aigoat"
}
