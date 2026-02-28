#!/usr/bin/env bash
set -euo pipefail

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo ""
echo -e "${CYAN}"
echo "  ╔═══════════════════════════════════════╗"
echo "  ║         🐐  AI Goat Lab               ║"
echo "  ║   AIsecOps & MLOps Training Lab       ║"
echo "  ╚═══════════════════════════════════════╝"
echo -e "${NC}"
echo -e "${YELLOW}⚠️  This lab is intentionally vulnerable. For training use only.${NC}"
echo ""

# Check dependencies
for cmd in terraform docker; do
  if ! command -v "$cmd" &> /dev/null; then
    echo "❌  $cmd is not installed. Please install it first."
    exit 1
  fi
done

if ! docker info &> /dev/null; then
  echo "❌  Docker daemon is not running. Please start Docker Desktop."
  exit 1
fi

echo "✅  Dependencies OK"
echo ""
echo "🔧  Initializing Terraform..."
terraform init -upgrade -input=false > /dev/null

echo "🚀  Starting AI Goat lab services..."
terraform apply -auto-approve -input=false

echo ""
echo -e "${GREEN}✅  AI Goat is running!${NC}"
echo ""
echo "  🌐  Lab Portal    →  http://localhost:8080"
echo "  🤖  LLM API       →  http://localhost:8000/docs"
echo "  📊  MLflow        →  http://localhost:5000"
echo "  📓  Jupyter Lab   →  http://localhost:8888/lab?token=aigoat"
echo ""
echo "  To stop the lab:  ./stop.sh"
echo ""

# Open the portal in the default browser
if command -v open &> /dev/null; then
  open http://localhost:8080
elif command -v xdg-open &> /dev/null; then
  xdg-open http://localhost:8080
fi
