variable "network_name" {
  description = "Docker network to attach the container to"
  type        = string
}

variable "web_ui_port" {
  description = "Host port to expose the web UI on"
  type        = number
}

variable "src_path" {
  description = "Absolute path to the web UI source directory"
  type        = string
}
