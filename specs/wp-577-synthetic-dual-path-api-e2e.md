# WP-577 — Ensaio sintético integrado de recuperação e inbound

**Status:** concluído e validado
**Base:** `origin/main@8cc2a7d`; branch `wp/577-synthetic-dual-path-api-e2e`

## Objetivo

Complementar o simulador offline WP-557 com uma regressão que percorre dois
componentes reais da aplicação usando somente o harness FastAPI/SQLite isolado:
follow-up de oportunidade estagnada e intake inbound na fila de revisão.

## Aceite

- [x] Criar Company e Opportunity sintéticas pela API autenticada; configurar
  follow-up apenas no teste e executar o handler com a sessão SQLite de teste.
- [x] Confirmar que o follow-up cria uma tarefa interna consultável pela API e
  que uma segunda execução não duplica a tarefa.
- [x] Enviar evento inbound sintético pela API, confirmar que fica pendente para
  revisão e que replay do mesmo `event_id` retorna o mesmo item.
- [x] Não executar aprovação, envio de mensagem, chamada de provider ou efeito
  externo; preservar o contrato público que não expõe o payload da tarefa.
- [x] Rodar `uv run pytest`, `compileall` e `git diff --check`.

## Limites

- Apenas teste de integração, spec e continuidade do desenvolvimento; nenhuma
  mudança de comportamento da aplicação, autenticação ou tenant.
- Banco limitado ao SQLite em memória já configurado pelo `tests/conftest.py`;
  não usar PostgreSQL, `data/jobs.db`, migration, serviço externo ou `.env`.
- O resultado valida esses caminhos locais, não enforcement de mensagens,
  operação comercial real nem gates do roadmap.

## Validação inicial

- Antes da adição: `tests/test_commercial_pipeline_e2e.py` e
  `tests/test_wp559_followup_job_handler.py`: 36 passaram.

## Resultado (11/12/2026)

- Teste integrado WP-577: 1 passou.
- `uv run pytest`: 4.144 passaram, 0 falharam.
- `.venv/bin/python -m compileall app tests` e `git diff --check`: PASS.
- Avisos não bloqueantes existentes: depreciação Starlette/httpx e membro ZIP
  duplicado no teste de recuperação.

## Ajuste do CI (11/12/2026)

A primeira execução do workflow parou antes dos testes: `apt-get update` tentou
atualizar todos os repositórios configurados no runner e
`packages.microsoft.com` respondeu HTTP 403. O job agora limita a atualização e
a instalação do Restic ao `ubuntu.sources` assinado do Ubuntu 24.04, exigindo
que esse arquivo inclua `universe`. Erros do repositório Ubuntu ou ausência do
Restic continuam falhando explicitamente; não há fallback inseguro nem
alteração em host/serviço do usuário. A validação desta correção depende do
próximo CI hospedado do PR.
