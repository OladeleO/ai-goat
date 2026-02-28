variable "network_name" {
  description = "Docker network to attach the container to"
  type        = string
}

variable "jupyter_port" {
  description = "Host port to expose Jupyter Lab on"
  type        = number
}

variable "jupyter_token" {
  description = "Access token for Jupyter Lab"
  type        = string
}

variable "notebooks_path" {
  description = "Absolute path to the notebooks directory"
  type        = string
}
