# WP-568 — Precisão da documentação da fila de jobs

## Objetivo

Alinhar o resumo técnico do README aos controles e à recuperação de jobs
implementados nos WPs #564 e #565.

## Escopo

- Documentar a persistência SQLite e recuperação seletiva no startup.
- Explicitar que recuperação de `agent_reply` exige payload versionado e
  validado, e que jobs interrompidos em execução são marcados como falhos.
- Diferenciar consultas autenticadas e tenant-scoped das mutações globais
  restritas a admin no router `/jobs`.
- Registrar o ajuste na continuidade do desenvolvimento.

## Limites

- Somente documentação (`README.md`, esta spec e continuidade).
- Não altera código, comportamento, autorização, banco, integrações ou operação
  externa.
- Não declara a API autorizada para exposição pública nem recuperação universal
  de todos os tipos de job.

## Evidências

- `app/routers/jobs.py` e `tests/test_jobs_router.py` definem autenticação,
  escopo tenant das consultas e mutações admin-only.
- `app/lifecycle.py`, `app/services/job_queue.py` e
  `tests/test_job_recovery.py` definem recuperação seletiva no startup.

## Validação

```bash
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
```