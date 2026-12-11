# WP-574 — Validar estado derivado em checkpoints sintéticos

**Status:** concluído e validado
**Base:** `main@f6d6bf4`; branch `wp/574-checkpoint-derived-state-validation`

## Objetivo

Impedir que a restauração aceite contadores, estados, auditorias ou ações
simuladas que não possam ser reproduzidos pelos eventos sintéticos já
consumidos.

## Aceite

- [x] Quatro regressões demonstram rejeição de métricas, auditoria, ações e
  estado de subject adulterados.
- [x] O estado esperado é reconstruído reaplicando apenas os eventos até o
  relógio restaurado e comparado com o checkpoint completo.
- [x] Checkpoint inicial e retomada válida continuam funcionando.
- [x] A suíte obrigatória, compilação e diff passam.

## Limites

- Alteração restrita ao simulador offline WP-557, testes e documentação.
- Não altera API, autenticação, autorização, tenant, banco, schema, integrações
  ou efeitos externos.
- Replay determinístico verifica coerência interna do simulador; não autentica
  checkpoints, não prova enforcement em produção e não altera gates do roadmap.

## Validação

```bash
uv run pytest tests/test_wp557_synthetic_dual_path.py
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
scripts/preflight.sh
```

## Resultado (11/12/2026)

- Antes da correção, os quatro casos focados falharam como esperado; depois,
  `uv run pytest tests/test_wp557_synthetic_dual_path.py`: 28 passaram.
- `uv run pytest`: 4.143 passaram.
- Compilação, `git diff --check` e `scripts/preflight.sh`: PASS.