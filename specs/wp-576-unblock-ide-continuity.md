# WP-576 — Destravar continuidade do Junie no IDE

## Status

Implementação pronta para revisão humana. Mudanças em instruções de agentes
exigem revisão antes do merge.

## Problema observado

WP-575 já foi integrado em `main`, mas o PyCharm ainda estava em sua branch
`wp/575-refresh-capability-overview`. As instruções do supervisor CLI exigem
`main` limpa; esse preflight não se aplica ao fluxo interativo do IDE. A
distinção entre milestone aberto, branch já integrada e novo milestone não
estava explícita o suficiente, então uma sessão de “continue” podia parar sem
necessidade.

## Objetivo e aceite

- [x] Explicitar que a sessão Junie/PyCharm não exige estar em `main`.
- [x] Retomar milestone não integrado na branch existente.
- [x] Se o milestone já foi integrado e o worktree está limpo, iniciar nova
  branch diretamente de `origin/main`, sem exigir checkout de `main` em outra
  worktree.
- [x] Distinguir o prompt interativo do IDE do supervisor CLI e esclarecer que
  `JUNIE_API_KEY` do wrapper não é requisito do plugin IDE.
- [x] Esclarecer que review de segurança/questões operacionais bloqueia apenas
  o comportamento dependente, não todo o desenvolvimento local.
- [x] Preservar alterações locais inesperadas e todos os gates de revisão,
  segurança, tenant, migrations e efeitos externos.

## Arquivos

- `AGENTS.md`
- `README.md`
- `docs/operations/development-continuity.md`
- `scripts/development-milestone-task.md`

## Validação

- `uv run pytest` — PASS (4143 passed, 4 warnings).
- `.venv/bin/python -m compileall app tests` — PASS.
- `git diff --check` — PASS.
- Sem runtime, banco PostgreSQL real, Docker, n8n ou serviço externo iniciado.
