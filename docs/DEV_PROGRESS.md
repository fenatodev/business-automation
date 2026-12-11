# Checkpoint de desenvolvimento — docs/DEV_PROGRESS.md

Sistema persistente de continuidade do desenvolvimento. Permite retomar o trabalho após interrupções, encerramento de sessão ou reinicialização do computador, sem repetir tarefas concluídas e sem sobrescrever alterações locais.

## Como usar (recuperação de sessão)

1. Ao iniciar uma sessão: ler este arquivo, `git status`, `git branch --show-current`, `git log --oneline -5`, `AGENTS.md`, `docs/ROADMAP.md` e `docs/DECISIONS.md`.
2. Se houver tarefa com estado "em andamento", confirmar que os arquivos envolvidos ainda estão intactos antes de continuar; caso contrário, reportar conflito de escopo e parar.
3. Consultar "Tarefas concluídas" antes de iniciar qualquer trabalho — não repetir o que já está feito.
4. Após concluir cada tarefa: atualizar "Estado atual da sessão" e adicionar uma linha ao "Histórico de checkpoints".
5. Antes de iniciar tarefa longa: registrar o estado parcial neste mesmo arquivo.

## Estado atual da sessão

- Data/Hora: 2026-12-11 (sexta-feira)
- Branch: wp/568-clarify-job-queue-docs
- Commit HEAD: 648a0d2 (docs: clarify job queue recovery and access)
- Última tarefa concluída: Estabilização da fundação técnica + sistema de checkpoint persistente + cron de continuidade
- Estado da tarefa atual: concluído
- Arquivos envolvidos:
  - docs/DEV_PROGRESS.md (novo — checkpoint)
  - migrations/versions/4749a8ea474b_add_company_to_leads.py (batch_alter_table + FK nomeada, SQLite)
  - migrations/versions/4b8525ec878a_link_customers_to_leads.py (batch_alter_table + FK nomeada, SQLite)
  - migrations/versions/6db09cfda379_require_company_for_leads.py (batch_alter_table alter_column, SQLite)
  - migrations/versions/f278a1b2c3d4_link_opportunities_to_contacts.py (batch_alter_table, SQLite)
  - migrations/versions/6f188f6349e7_add_missing_columns_to_opportunities_.py (nova — colunas ausentes)
  - .env.example (já existia — template PostgreSQL privado Client 0)
  - .hermes/scripts/continuity_check.py (novo — script de verificação de continuidade)
  - data/jobs.db (limpo: 1383 jobs de teste removidos → 0)
- Testes executados: uv run pytest = 4132 passed, 2 warnings preexistentes; compileall app tests OK; git diff --check OK
- Resultado: cadeia Alembic completa aplicável em SQLite (15 migrations, head único 6f188f6349e7), sem drift vs Base.metadata, jobs de teste limpos, cron de continuidade configurado
- Próxima prioridade: continuar fatia funcional segura do painel do operador / automações, respeitando AGENTS.md (sem migrations históricas sem tarefa explícita, sem auth/tenant sem segunda revisão)

## Alterações locais preservadas (não sobrescrever nem descartar)

- `data/jobs.db` — rastreado, modificado (limpo de jobs de teste). Não descartar.
- `.worktrees/` — não rastreado. Não remover.

## Histórico de checkpoints

| Data | Tarefa | Estado | Resultado | Próxima |
|------|--------|--------|-----------|---------|
| 2026-12-11 | Implementar sistema de checkpoint persistente (docs/DEV_PROGRESS.md) | Concluído | Arquivo criado, estrutura definida, leitura e git status validados | Próxima fatia funcional segura do backlog |
| 2026-12-11 | Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas) | Concluído | 4 migrations corrigidas, upgrade head OK em SQLite | Head único 6f188f6349e7 |
| 2026-12-11 | Adicionar colunas ausentes via migration autogenerate | Concluído | 6f188f6349e7 (opportunities/proposal_briefs) | Sem drift vs Base.metadata |
| 2026-12-11 | Limpar jobs de teste em data/jobs.db | Concluído | 1383 → 0 jobs | Banco pronto para uso real |
| 2026-12-11 | Configurar cron de continuidade (Hermes) | Concluído | Job f68e2aafae0e, every 30m, script continuity_check.py | Verificação periódica ativa |

## Tarefas concluídas (não repetir)

- Sistema de checkpoint persistente (docs/DEV_PROGRESS.md)
- Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas)
- Adicionar colunas ausentes via migration autogenerate (6f188f6349e7)
- Limpar jobs de teste em data/jobs.db
- Configurar cron de continuidade (Hermes job f68e2aafae0e)

## Backlog observado (prioridade a definir na próxima sessão)

- WP-003 / alembic-postgres-harness: validar Alembic em PostgreSQL descartável (não iniciar sem tarefa explícita; AGENTS.md exige PostgreSQL descartável + segunda revisão para migrations).
- WP-002 / client0-commercial-flow: docs/CLIENT0_FLOW.md já existe.
- Backlog funcional: continuar fatia operacional do painel do operador / automações, respeitando AGENTS.md (sem migrations históricas sem tarefa explícita, sem auth/tenant sem segunda revisão).

## Mecanismos de recuperação

1. **Retomada após interrupção:** ler `docs/DEV_PROGRESS.md`, verificar `git status` e o branch atual. Se houver tarefa em estado "em andamento", confirmar integridade dos arquivos envolvidos antes de continuar.
2. **Tarefa interrompida:** só retomar se as alterações locais estiverem preservadas e o branch não tiver sido reescrito remotamente. Caso contrário, reportar conflito de escopo.
3. **Não repetir:** consultar "Tarefas concluídas" antes de iniciar qualquer trabalho.
4. **História preservada:** este checkpoint não altera commits, branches nem o histórico Git.

## Referências

- `AGENTS.md` — contexto permanente, validações obrigatórias, regras de segurança e isolamento de tenant.
- `docs/operations/development-continuity.md` — esteira local contínua (supervisor), `scripts/continuous-dev-loop.sh` e gates de PR.
- `docs/ROADMAP.md`, `docs/DECISIONS.md`, `docs/PRODUCT.md` — direção do produto.
- `.hermes/cron/` e `.hermes/gateway/` — mecanismos do Hermes para verificação periódica (cron job `continuity-check` ativo, job f68e2aafae0e, every 30m).
