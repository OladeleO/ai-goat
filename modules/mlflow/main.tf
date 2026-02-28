terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

resource "docker_image" "mlflow" {
  name         = "ghcr.io/mlflow/mlflow:v2.11.3"
  keep_locally = true
}

resource "docker_volume" "mlflow_data" {
  name = "ai-goat-mlflow-data"
}

resource "docker_container" "mlflow" {
  name  = "ai-goat-mlflow"
  image = docker_image.mlflow.image_id

  command = [
    "mlflow", "server",
    "--host", "0.0.0.0",
    "--port", "5000",
    "--backend-store-uri", "sqlite:///mlflow/mlflow.db",
    "--default-artifact-root", "/mlflow/artifacts",
  ]

  ports {
    internal = 5000
    external = var.mlflow_port
  }

  volumes {
    volume_name    = docker_volume.mlflow_data.name
    container_path = "/mlflow"
  }

  networks_advanced {
    name = var.network_name
  }

  restart = "unless-stopped"
}
