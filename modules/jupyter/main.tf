terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

resource "docker_image" "jupyter" {
  name = "ai-goat-jupyter:latest"

  build {
    context    = "${path.module}/../../services/jupyter"
    dockerfile = "Dockerfile"
  }

  triggers = {
    dockerfile_hash = filemd5("${path.module}/../../services/jupyter/Dockerfile")
  }
}

resource "docker_container" "jupyter" {
  name  = "ai-goat-jupyter"
  image = docker_image.jupyter.image_id

  ports {
    internal = 8888
    external = var.jupyter_port
  }

  env = [
    "JUPYTER_ENABLE_LAB=yes",
    "JUPYTER_TOKEN=${var.jupyter_token}",
  ]

  volumes {
    host_path      = var.notebooks_path
    container_path = "/home/jovyan/work"
  }

  networks_advanced {
    name = var.network_name
  }

  restart = "unless-stopped"
}
