output "web_ui_url" {
  description = "AI Goat scenario documentation and lab portal"
  value       = "http://localhost:${var.web_ui_port}"
}

output "llm_api_url" {
  description = "Vulnerable LLM API endpoint"
  value       = "http://localhost:${var.llm_api_port}"
}

output "llm_api_docs_url" {
  description = "Vulnerable LLM API interactive docs"
  value       = "http://localhost:${var.llm_api_port}/docs"
}

output "mlflow_url" {
  description = "MLflow tracking server UI"
  value       = "http://localhost:${var.mlflow_port}"
}

output "jupyter_url" {
  description = "Jupyter Lab (token: aigoat)"
  value       = "http://localhost:${var.jupyter_port}/lab?token=${var.jupyter_token}"
}
