terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

resource "docker_image" "web_ui" {
  name = "ai-goat-web-ui:latest"

  build {
    context    = "${path.module}/../../services/web-ui"
    dockerfile = "Dockerfile"
  }

  triggers = {
    dockerfile_hash = filemd5("${path.module}/../../services/web-ui/Dockerfile")
    nginx_conf_hash = filemd5("${path.module}/../../services/web-ui/nginx.conf")
  }
}

resource "docker_container" "web_ui" {
  name  = "ai-goat-ui"
  image = docker_image.web_ui.image_id

  ports {
    internal = 80
    external = var.web_ui_port
  }

  volumes {
    host_path      = var.src_path
    container_path = "/usr/share/nginx/html"
    read_only      = true
  }

  networks_advanced {
    name = var.network_name
  }

  restart = "unless-stopped"
}
