#!/bin/bash
# Script para iniciar a API do Business Automation localmente
# Uso: ./scripts/start-api.sh

set -e

cd "$(dirname "$0")/.."

echo "=== Iniciando Fenato Business Automation API ==="

# Verifica se já está rodando
if pgrep -f "uvicorn app.main:app" > /dev/null 2>&1; then
    echo "API já está rodando. Acesse: http://localhost:8000"
    echo "Documentação: http://localhost:8000/docs"
    exit 0
fi

# Exporta variáveis de ambiente
export DATABASE_URL="postgresql+psycopg://postgres:c1c99bddfd4ebcc6dce12677b7e4b9719185e076550a80f7f0b9b60d7c5ab647@localhost:55432/business_automation"
export OLLAMA_URL="http://localhost:11434"
export OLLAMA_MODEL="qwen3:8b"
export BA_ACCESS_IDENTITIES_JSON='[{"token_sha256": "cf9d27953e22ee628c494f91c166df8502ca133a2becada43af80ded3920c84e", "role": "admin"}, {"token_sha256": "0eada2a0ff8d8d7e03392e3c01feeb52c5aa95fb4a994694ccb9d7f9aa5dfd31", "role": "operator", "company_id": 1}]'

echo "Variáveis de ambiente configuradas."
echo "Iniciando API em http://0.0.0.0:8000"
echo "Documentação: http://localhost:8000/docs"
echo ""
echo "Para parar: Ctrl+C ou ./scripts/stop-api.sh"
echo ""

uv run python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
