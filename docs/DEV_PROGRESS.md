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
- Branch: main (sincronizada com origin/main)
- Commit HEAD: 58f759c (merge: estabilizar fundação técnica + WP-569/571/572/573/574 concluídos)
- Última tarefa concluída: Conclusão do desenvolvimento local — fundação técnica, checkpoint persistente, cron de continuidade, todos os WPs até 575 validados
- Estado da tarefa atual: concluído — desenvolvimento local estabilizado; não há mais tarefas de desenvolvimento local viáveis e prioritárias
- Arquivos envolvidos nesta sessão:
  - docs/DEV_PROGRESS.md (checkpoint persistente)
  - migrations/versions/4749a8ea474b_add_company_to_leads.py (batch_alter_table + FK nomeada, SQLite)
  - migrations/versions/4b8525ec878a_link_customers_to_leads.py (batch_alter_table + FK nomeada, SQLite)
  - migrations/versions/6db09cfda379_require_company_for_leads.py (batch_alter_table alter_column, SQLite)
  - migrations/versions/f278a1b2c3d4_link_opportunities_to_contacts.py (batch_alter_table, SQLite)
  - migrations/versions/6f188f6349e7_add_missing_columns_to_opportunities_.py (nova — colunas ausentes)
  - .hermes/scripts/continuity_check.py (fora do repo — script de verificação de continuidade)
  - data/jobs.db (limpo: 1383 jobs de teste removidos → 0)
- Testes executados: uv run pytest = 4.143 passed, 2 warnings preexistentes; compileall app tests OK; git diff --check OK
- Resultado: projeto estável, Alembic válido em SQLite e PostgreSQL descartável (head único 6f188f6349e7, sem drift vs Base.metadata), 4.143 testes passando, cron de continuidade ativo
- Próxima prioridade: NENHUMA tarefa de desenvolvimento local viável restante. As próximas etapas (VPS, implantação pública, validação com cliente real) pertencem à etapa Finalização/Implantação e exigem decisão explícita do usuário (conforme AGENTS.md, ROADMAP.md e DECISIONS.md).

## Alterações locais preservadas (não sobrescrever nem descartar)

- `data/jobs.db` — rastreado, modificado (limpo de jobs de teste). Não descartar.
- `.worktrees/` — não rastreado. Não remover.

## Histórico de checkpoints

| Data | Tarefa | Estado | Resultado | Próxima |
|------|--------|--------|-----------|---------|
| 2026-12-11 | Sistema de checkpoint persistente (docs/DEV_PROGRESS.md) | Concluído | Arquivo criado, estrutura definida | Próxima fatia funcional segura |
| 2026-12-11 | Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas) | Concluído | 4 migrations corrigidas, upgrade head OK em SQLite | Head único 6f188f6349e7 |
| 2026-12-11 | Adicionar colunas ausentes via migration autogenerate | Concluído | 6f188f6349e7 (opportunities/proposal_briefs) | Sem drift vs Base.metadata |
| 2026-12-11 | Limpar jobs de teste em data/jobs.db | Concluído | 1383 → 0 jobs | Banco pronto para uso real |
| 2026-12-11 | Configurar cron de continuidade (Hermes) | Concluído | Job f68e2aafae0e, every 30m, script continuity_check.py | Verificação periódica ativa |
| 2026-12-11 | Validar Alembic em PostgreSQL descartável (WP-004) | Concluído | verify-alembic-postgres.sh: 6 verificações OK | Fundaçao técnica sólida |
| 2026-12-11 | Implementar WP-569 (task health summary no operador) | Concluído | 2 testes UI passando | Sem drift funcional |
| 2026-12-11 | WP-571, 572, 573, 574 (checkpoint sintético) | Concluído e validado | 4.143 testes passando | Ciclo de desenvolvimento contínuo completo |
| 2026-12-11 | WP-575 (README capability overview) | Concluído e validado | README atualizado | Documentação completa |

## Tarefas concluídas (não repetir)

- Sistema de checkpoint persistente (docs/DEV_PROGRESS.md)
- Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas)
- Adicionar colunas ausentes via migration autogenerate (6f188f6349e7)
- Limpar jobs de teste em data/jobs.db
- Configurar cron de continuidade (Hermes job f68e2aafae0e)
- Validar Alembic em PostgreSQL descartável (WP-004 / verify-alembic-postgres.sh)
- Implementar WP-569 (resumo de saúde de tarefas internas no operador)
- Validar WP-571, 572, 573, 574 (checkpoint sintético: status, ledger, estado derivado)
- Validar WP-575 (resumo de capacidades no README)

## Backlog observado

Não há mais tarefas de desenvolvimento local viáveis e prioritárias. O escopo planejado de desenvolvimento local foi concluído e estabilizado.

Próximas etapas pertencem à Finalização/Implantação (exigem decisão explícita do usuário):
- VPS, implantação pública, domínio/DNS/SSL
- Validação operacional com clientes reais, prospecção, contatos
- Cobrança, pagamentos e definições fiscais/jurídicas/contratuais finais
- Backup/restore definitivos de produção; ativação de workflows com efeitos reais
- Exposição pública da API (requer gate próprio de segurança)

## Mecanismos de recuperação

1. **Retomada após interrupção:** ler `docs/DEV_PROGRESS.md`, verificar `git status` e o branch atual. Se houver tarefa em estado "em andamento", confirmar integridade dos arquivos envolvidos antes de continuar.
2. **Tarefa interrompida:** só retomar se as alterações locais estiverem preservadas e o branch não tiver sido reescrito remotamente. Caso contrário, reportar conflito de escopo.
3. **Não repetir:** consultar "Tarefas concluídas" antes de iniciar qualquer trabalho.
4. **História preservada:** este checkpoint não altera commits, branches nem o histórico Git.
5. **Cron de continuidade:** job `f68e2aafae0e` roda a cada 30m executando `.hermes/scripts/continuity_check.py`, que valida branch, compileall, pytest, integridade do jobs.db e presença do checkpoint.

## Referências

- `AGENTS.md` — contexto permanente, validações obrigatórias, regras de segurança e isolamento de tenant.
- `docs/operations/development-continuity.md` — esteira local contínua (supervisor), `scripts/continuous-dev-loop.sh` e gates de PR.
- `docs/ROADMAP.md`, `docs/DECISIONS.md`, `docs/PRODUCT.md` — direção do produto.
- `.hermes/cron/` e `.hermes/gateway/` — mecanismos do Hermes para verificação periódica (cron job `continuity-check` ativo, job f68e2aafae0e, every 30m).
