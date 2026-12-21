#!/bin/bash
# Script para parar a API do Business Automation
# Uso: ./scripts/stop-api.sh

set -e

echo "Parando Fenato Business Automation API..."

if pgrep -f "uvicorn app.main:app" > /dev/null 2>&1; then
    pkill -f "uvicorn app.main:app"
    echo "API parada."
else
    echo "API não está rodando."
fi
