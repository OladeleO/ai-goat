#!/usr/bin/env bash
set -euo pipefail

echo ""
echo "🛑  Stopping AI Goat lab..."
terraform destroy -auto-approve -input=false
echo ""
echo "✅  All AI Goat services stopped."
echo ""
