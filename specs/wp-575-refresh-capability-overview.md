# WP-575 — Atualizar o resumo de capacidades do README

**Status:** concluído e validado
**Base:** `main@8c7d788`; branch `wp/575-refresh-capability-overview`

## Objetivo

Atualizar o resumo público de capacidades para refletir recursos atuais que
foram adicionados após o último item listado no README, sem apresentar simulação
sintética como evidência de operação comercial real.

## Aceite

- [x] Documentar analytics já implementados para leads, oportunidades e conversas.
- [x] Documentar a integração de follow-up agendado com tarefas internas
  deduplicadas para oportunidades estagnadas.
- [x] Declarar que o ensaio sintético não contata serviços externos nem valida
  resultados com clientes reais.
- [x] Manter a contagem de testes dinâmica, sem inserir valor fixo.
- [x] Alterar somente README, spec e continuidade do desenvolvimento.

## Limites

- Somente documentação; nenhuma alteração de API, segurança, persistência,
  integrações ou operação externa.
- A descrição de capacidades é baseada no código atual e não conclui fases
  operacionais do roadmap.

## Validação

```bash
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
```

## Resultado (11/12/2026)

- `uv run pytest`: 4.143 testes passaram.
- `.venv/bin/python -m compileall app tests`: PASS.
- `git diff --check` e `scripts/preflight.sh`: PASS.
- Avisos não bloqueantes: depreciação Starlette/httpx e membro ZIP duplicado
  intencional em teste de recuperação.