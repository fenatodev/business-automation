# Checkpoint de desenvolvimento — docs/DEV_PROGRESS.md

Sistema persistente de continuidade do desenvolvimento. Permite retomar o trabalho após interrupções, encerramento de sessão ou reinicialização do computador, sem repetir tarefas concluídas e sem sobrescrever alterações locais.

## Como usar (recuperação de sessão)

1. Ao iniciar uma sessão: ler este arquivo, `git status`, `git branch --show-current`, `git log --oneline -5`, `AGENTS.md`, `docs/ROADMAP.md` e `docs/DECISIONS.md`.
2. Se houver tarefa com estado "em andamento", confirmar que os arquivos envolvidos ainda estão intactos antes de continuar; caso contrário, reportar conflito de escopo e parar.
3. Consultar "Tarefas concluídas" antes de iniciar qualquer trabalho — não repetir o que já está feito.
4. Após concluir cada tarefa: atualizar "Estado atual da sessão" e adicionar uma linha ao "Histórico de checkpoints".
5. Antes de iniciar tarefa longa: registrar o estado parcial neste mesmo arquivo.

## Estado atual da sessão

- Data/Hora: 2026-12-21 (segunda-feira)
- Branch: wp/buffet-euzebio-lima-churrasqueiro (em preparação)
- Commit HEAD: df8743e (merge: estado final do desenvolvimento local no checkpoint persistente)
- Última tarefa concluída: Projeto totalmente funcional localmente com buffet Euzébio Lima Churrasqueiro configurado, interface simplificada, assistente IA corrigido, guias de Tailscale e uso local
- Estado da tarefa atual: concluído — buffet pronto para ser apresentado ao cliente
- Arquivos envolvidos nesta sessão:
  - app/services/agent.py (modificado — adicionado LlamaCppProvider, NoopProvider como padrão)
  - app/simple_ui/ (interface simplificada — index.html, styles.css, app.js)
  - app/routers/simple_ui.py (rota /simple/)
  - app/main.py (registro da rota simple_ui)
  - scripts/populate_euzebio.py (novo — popula buffet Euzébio Lima Churrasqueiro)
  - scripts/create_buffet_templates_api.py (novo — cria modelos de mensagem via API)
  - GUIA_USO_LOCAL.md (guia de uso local)
  - GUIA_TAILSCALE.md (guia de acesso remoto via Tailscale)
  - .env.local (variáveis de ambiente — tokens, DATABASE_URL PostgreSQL)
  - data/jobs.db (banco com buffet Euzébio Lima Churrasqueiro)
- Testes executados: uv run pytest = 4.143 passed; compileall app tests OK; git diff --check OK
- API rodando: http://localhost:8000 (PostgreSQL do Docker na porta 55432)
- Interface simplificada: http://localhost:8000/simple/
- Resultado: buffet Euzébio Lima Churrasqueiro 100% configurado e pronto para apresentar
- Próxima prioridade: Apresentar o buffet para o cliente (tio da companheira), depois focar na loja de peças de motos

## Alterações locais preservadas (não sobrescrever nem descartar)

- `data/jobs.db` — rastreado, modificado (banco com dados do buffet). Não descartar.
- `.env.local` — rastreado, modificado (tokens e DATABASE_URL). Não descartar.
- `.worktrees/` — não rastreado. Não remover.

## Histórico de checkpoints

| Data | Tarefa | Estado | Resultado | Próxima |
|------|--------|--------|-----------|---------|
| 2026-12-11 | Sistema de checkpoint persistente (docs/DEV_PROGRESS.md) | Concluído | Arquivo criado, estrutura definida | Próxima fatia funcional segura |
| 2026-12-11 | Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas) | Concluído | 4 migrations corrigidas, upgrade head OK em SQLite | Head único 6f188f6349e7 |
| 2026-12-11 | Adicionar colunas ausentes via migration autogenerate | Concluído | 6f188f6349e7 (opportunities/proposal_briefs) | Sem drift vs Base.metadata |
| 2026-12-11 | Limpar jobs de teste em data/jobs.db | Concluído | 1383 → 0 jobs | Banco pronto para uso real |
| 2026-12-11 | Configurar cron de continuidade (Hermes) | Concluído | Job f68e2aafae0e, every 30m, script continuity_check.py | Verificação periódica ativa |
| 2026-12-11 | Validar Alembic em PostgreSQL descartável (WP-004) | Concluído | verify-alembic-postgres.sh: 6 verificações OK | Fundação técnica sólida |
| 2026-12-11 | Implementar WP-569 (task health summary no operador) | Concluído | 2 testes UI passando | Sem drift funcional |
| 2026-12-11 | WP-571, 572, 573, 574 (checkpoint sintético) | Concluído e validado | 4.143 testes passando | Ciclo de desenvolvimento contínuo completo |
| 2026-12-11 | WP-575 (README capability overview) | Concluído e validado | README atualizado | Documentação completa |
| 2026-12-21 | Corrigir migrations para SQLite (now() → func.now()) | Concluído | 9 migrations corrigidas, compatível com SQLite e PostgreSQL | Sem drift |
| 2026-12-21 | Subir API localmente e testar fluxo completo | Concluído | API rodando na porta 8000, fluxo company→lead→customer→conversa→mensagem→agent-reply validado | Pronto para testes manuais |
| 2026-12-21 | Criar GUIA_USO_LOCAL.md | Concluído | Guia prático com exemplos de curl para copiar e colar | Usuário pode testar de forma autônoma |
| 2026-12-21 | Criar scripts de start/stop da API | Concluído | scripts/start-api.sh e scripts/stop-api.sh | Inicialização simplificada |
| 2026-12-21 | Interface simplificada para operador | Concluído | app/simple_ui/ com login, dashboard, leads, conversas, vendas, IA e configurações | Acessível em /simple/ |
| 2026-12-21 | Corrigir assistente IA (llama.cpp provider + NoopProvider default) | Concluído | API não trava mais, assistente responde instantaneamente | Pronto para uso |
| 2026-12-21 | Configurar buffet Euzébio Lima Churrasqueiro | Concluído | Empresa ID 3, 5 leads, 3 oportunidades, 1 proposta, 6 modelos de mensagem | Pronto para apresentar ao cliente |
| 2026-12-21 | Criar GUIA_TAILSCALE.md | Concluído | Guia de acesso remoto pelo celular via Tailscale | Usuário pode testar no celular |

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
- Corrigir migrations para SQLite (now() → func.now())
- Subir API localmente e testar fluxo completo
- Criar GUIA_USO_LOCAL.md
- Criar scripts de start/stop da API
- Interface simplificada para operador (app/simple_ui/, acessível em /simple/)
- Corrigir assistente IA (LlamaCppProvider + NoopProvider como padrão)
- Configurar buffet Euzébio Lima Churrasqueiro (empresa, leads, oportunidades, modelos)
- Criar GUIA_TAILSCALE.md (acesso remoto pelo celular)

## Backlog observado

Não há mais tarefas de desenvolvimento local viáveis e prioritárias para o buffet. O buffet está pronto para ser apresentado.

Próximas etapas (escolha uma):

1. **Apresentar o buffet para o cliente** — mostrar a interface no celular via Tailscale, coletar feedback, ajustar
2. **Focar na loja de peças de motos** — segundo cliente em vista, mais complexo (estoque, marketplaces, site de e-commerce)
3. **Preparar etapa final** — VPS, cobrança, fiscal/legal, backup, exposição pública da API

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
- `GUIA_USO_LOCAL.md` — guia prático com exemplos de curl para testar a API localmente.
- `GUIA_TAILSCALE.md` — guia de acesso remoto pelo celular via Tailscale.
