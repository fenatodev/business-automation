# WP-569 — Resumo de saúde das tarefas internas no operador

## Objetivo

Completar a visibilidade do WP-064 mostrando no `/operator` o resumo já
disponível em `GET /internal-tasks/summary`.

## Escopo

- Exibir contagens queued, running, succeeded e failed, além de queued com mais
  de 24 horas e leases running expirados.
- Buscar o resumo ao conectar, ao atualizar manualmente e depois de retries;
  mantê-lo independente do carregamento da lista.
- Validar que as seis contagens são inteiros não negativos; falha ou resposta
  inválida apresenta aviso genérico e retry explícito.
- Limpar valores ao desconectar; não renderizar payload, mensagens ou detalhes
  de falha.

## Limites

- Somente UI, testes e documentação; reutiliza endpoint tenant-scoped existente.
- Não altera API, autenticação, schema, worker, retry automático ou integrações.
- Usa fixtures sintéticas; não representa operação ou validação comercial real.

## Validação

```bash
uv run pytest tests/test_task_summary_ui.py
uv run pytest
.venv/bin/python -m compileall app tests
node --check app/operator_ui/app.js
git diff --check
scripts/preflight.sh
```