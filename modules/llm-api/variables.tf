variable "network_name" {
  description = "Docker network to attach the container to"
  type        = string
}

variable "llm_api_port" {
  description = "Host port to expose the LLM API on"
  type        = number
}

variable "secret_api_key" {
  description = "Intentionally exposed API key for security scenarios"
  type        = string
  sensitive   = true
}

variable "admin_password" {
  description = "Intentionally weak admin password for security scenarios"
  type        = string
  sensitive   = true
}
