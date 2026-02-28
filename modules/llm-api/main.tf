terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

resource "docker_image" "llm_api" {
  name = "ai-goat-llm-api:latest"

  build {
    context    = "${path.module}/../../services/llm-api"
    dockerfile = "Dockerfile"
  }

  triggers = {
    dockerfile_hash = filemd5("${path.module}/../../services/llm-api/Dockerfile")
    app_hash        = filemd5("${path.module}/../../services/llm-api/app.py")
  }
}

resource "docker_container" "llm_api" {
  name  = "ai-goat-llm-api"
  image = docker_image.llm_api.image_id

  ports {
    internal = 8000
    external = var.llm_api_port
  }

  env = [
    "SECRET_API_KEY=${var.secret_api_key}",
    "ADMIN_PASSWORD=${var.admin_password}",
    "DEBUG=true",
  ]

  networks_advanced {
    name = var.network_name
  }

  restart = "unless-stopped"
}
