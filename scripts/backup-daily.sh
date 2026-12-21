#!/bin/bash
# Script de backup automático do banco de dados Business Automation
# Executado diariamente via cron

set -e

cd /home/fenatodev/dev/worktrees/business-automation-next

# Carrega variáveis de ambiente do .env.local se existir
if [ -f .env.local ]; then
  export $(grep -v '^#' .env.local | grep -v '^$' | xargs)
fi

# Verifica se DATABASE_URL está definida
if [ -z "$DATABASE_URL" ]; then
  echo "ERRO: DATABASE_URL não definida" >&2
  exit 1
fi

# Executa o backup
uv run python scripts/backup_db.py --retention 7

echo "Backup concluído em $(date)" >> /var/log/business-automation-backup.log 2>&1 || true
