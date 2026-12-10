# WP-571 — Atualização e frescor do resumo de tarefas internas

**Status:** concluído e validado
**Base:** `main@a3e184e`; branch `wp/571-task-summary-freshness`

## Objetivo

Permitir que a pessoa operadora veja quando o resumo de saúde das tarefas foi
obtido com sucesso e distinguir esse último snapshot de uma atualização que
falhou.

## Aceite

- [x] Uma atualização bem-sucedida mostra data/hora local e timestamp ISO do
  snapshot, em elemento semântico `time`.
- [x] Falha de rede ou resposta inválida preserva o último horário e os valores
  do resumo, com aviso genérico já existente.
- [x] Desconectar limpa horário e valores; resposta atrasada de uma sessão
  anterior não restaura conteúdo após uma nova sessão atualizar o resumo.
- [x] Testes sintéticos cobrem sucesso, falhas, reset e respostas fora de ordem
  (`tests/test_task_summary_ui.py`: 2 passaram).

## Limites

- Somente UI do operador, testes e documentação; reutiliza o endpoint existente.
- Não altera API, autenticação, autorização, tenant, banco, workers ou integrações.
- Sem chamadas externas, dados de clientes ou efeitos operacionais.

## Validação

```bash
uv run pytest tests/test_task_summary_ui.py
uv run pytest
.venv/bin/python -m compileall app tests
node --check app/operator_ui/app.js
git diff --check
scripts/preflight.sh
```

## Resultado (10/12/2026)

- Testes focados: 2 passaram; suíte completa: 4.134 passaram.
- `compileall`, `node --check`, `git diff --check` e `scripts/preflight.sh`:
  PASS.