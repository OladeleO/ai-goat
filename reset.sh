#!/usr/bin/env bash
# ================================================================
# AI Goat — Reset Script
# Wipes all lab state and restarts everything clean.
# Use this between students or after completing Scenario 05
# (which poisons the MLflow registry).
# ================================================================
set -euo pipefail

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo -e "${YELLOW}╔══════════════════════════════════════════╗${NC}"
echo -e "${YELLOW}║        AI Goat — Full Reset              ║${NC}"
echo -e "${YELLOW}╚══════════════════════════════════════════╝${NC}"
echo ""
echo "This will:"
echo "  • Stop all running containers"
echo "  • Delete the MLflow database and all registered models"
echo "  • Delete all Jupyter notebook checkpoints"
echo "  • Rebuild and restart everything from scratch"
echo ""
read -rp "Continue? [y/N] " confirm
if [[ ! "$confirm" =~ ^[Yy]$ ]]; then
  echo "Reset cancelled."
  exit 0
fi

echo ""
echo "🛑  Stopping all containers..."
terraform destroy -auto-approve -input=false 2>/dev/null || true

echo ""
echo "🗑️   Removing MLflow data volume..."
docker volume rm ai-goat-mlflow-data 2>/dev/null && echo "    ✓ MLflow volume deleted" || echo "    (volume not found — skipping)"

echo ""
echo "🗑️   Removing built Docker images (forces clean rebuild)..."
docker rmi ai-goat-web-ui:latest    2>/dev/null && echo "    ✓ web-ui image removed"    || true
docker rmi ai-goat-llm-api:latest   2>/dev/null && echo "    ✓ llm-api image removed"   || true
docker rmi ai-goat-jupyter:latest   2>/dev/null && echo "    ✓ jupyter image removed"   || true

echo ""
echo "🗑️   Cleaning up Jupyter checkpoint files..."
find services/jupyter/notebooks -name ".ipynb_checkpoints" -type d -exec rm -rf {} + 2>/dev/null || true
echo "    ✓ Checkpoints cleared"

echo ""
echo "🚀  Restarting AI Goat from scratch..."
./start.sh
