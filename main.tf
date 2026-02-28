terraform {
  required_version = ">= 1.3.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

# Shared network for all AI Goat services
resource "docker_network" "ai_goat" {
  name = "ai-goat-network"
}

module "web_ui" {
  source       = "./modules/web-ui"
  network_name = docker_network.ai_goat.name
  web_ui_port  = var.web_ui_port
  src_path     = abspath("${path.module}/services/web-ui/src")
}

module "llm_api" {
  source         = "./modules/llm-api"
  network_name   = docker_network.ai_goat.name
  llm_api_port   = var.llm_api_port
  secret_api_key = var.llm_secret_api_key
  admin_password = var.llm_admin_password
}

module "mlflow" {
  source       = "./modules/mlflow"
  network_name = docker_network.ai_goat.name
  mlflow_port  = var.mlflow_port
}

module "jupyter" {
  source         = "./modules/jupyter"
  network_name   = docker_network.ai_goat.name
  jupyter_port   = var.jupyter_port
  jupyter_token  = var.jupyter_token
  notebooks_path = abspath("${path.module}/services/jupyter/notebooks")
}
