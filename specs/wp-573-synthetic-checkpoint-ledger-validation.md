# WP-573 — Consistência do ledger em checkpoints sintéticos

**Status:** concluído e validado
**Base:** `main@344b22b`; branch `wp/573-synthetic-checkpoint-ledger-validation`

## Objetivo

Impedir que um checkpoint sintético manipulado faça o simulador considerar um
evento futuro como já processado ou avance o relógio deixando eventos elegíveis
para trás.

## Aceite

- [x] `restore_checkpoint()` confere a posição do cursor com o relógio do cenário
  e rejeita eventos consumidos que não correspondam ao prefixo do fixture.
- [x] Listas de eventos processados e falhados devem corresponder ao ledger
  esperado para o prefixo restaurado.
- [x] O checkpoint inicial válido (`clock_hour=0`, `event_cursor=0`) continua
  restaurável antes do processamento de eventos da hora zero.
- [x] Regressões cobrem chave de evento futuro, cursor atrasado em relação ao
  relógio e restauração do estado inicial.

## Limites

- Somente o simulador sintético offline WP-557, testes e documentação.
- Sem alterações na API, autorização, tenant, banco, schema, integrações ou
  efeitos externos.
- Não representa validação operacional nem conclui gates do roadmap.

## Validação

```bash
uv run pytest tests/test_wp557_synthetic_dual_path.py
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
scripts/preflight.sh
```

## Resultado

Em 10/12/2026, os 24 testes focados e os 4.139 testes da suíte passaram.
`.venv/bin/python -m compileall app tests`, `git diff --check` e
`scripts/preflight.sh` também passaram.