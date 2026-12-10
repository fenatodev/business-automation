# WP-572 — Validação do status em checkpoints sintéticos

**Status:** concluído e validado
**Base:** `main@4070d33`; branch `wp/572-synthetic-checkpoint-status-validation`

## Objetivo

Garantir que um checkpoint sintético corrompido com `status` não textual seja
rejeitado pelo contrato de validação, sem deixar escapar uma exceção de tipo.

## Aceite

- [x] `restore_checkpoint()` verifica que `status` é texto antes de conferir os
  estados permitidos.
- [x] Lista e objeto como status inválido levantam `SimulationInputError` com
  `checkpoint_subject_invalid`.
- [x] Regressão reproduzida antes da correção e coberta por dois casos de teste.
- [x] `uv run pytest` e `scripts/preflight.sh` passaram com 4.136 testes;
  compilação e diff também foram aprovados.

## Limites

- Somente o validador do ensaio offline, testes sintéticos e documentação.
- Não altera API, autenticação, autorização, tenant, banco, schema, integrações
  ou efeitos externos.
- O resultado não demonstra enforcement em produção nem muda gates operacionais.

## Validação

```bash
uv run pytest tests/test_wp557_synthetic_dual_path.py
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
scripts/preflight.sh
```

## Resultado (10/12/2026)

- Suíte completa: 4.136 testes passaram; `scripts/preflight.sh`: PASS.
- `compileall` e `git diff --check`: PASS.
- Avisos não bloqueantes: depreciação Starlette/httpx e membro ZIP duplicado
  intencional no teste de recuperação.