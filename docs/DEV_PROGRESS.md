# Checkpoint de desenvolvimento — docs/DEV_PROGRESS.md

Sistema persistente de continuidade do desenvolvimento. Permite retomar o trabalho após interrupções, encerramento de sessão ou reinicialização do computador, sem repetir tarefas concluídas e sem sobrescrever alterações locais.

## Como usar (recuperação de sessão)

1. Ao iniciar uma sessão: ler este arquivo, `git status`, `git branch --show-current`, `git log --oneline -5`, `AGENTS.md`, `docs/ROADMAP.md` e `docs/DECISIONS.md`.
2. Se houver tarefa com estado "em andamento", confirmar que os arquivos envolvidos ainda estão intactos antes de continuar; caso contrário, reportar conflito de escopo e parar.
3. Consultar "Tarefas concluídas" antes de iniciar qualquer trabalho — não repetir o que já está feito.
4. Após concluir cada tarefa: atualizar "Estado atual da sessão" e adicionar uma linha ao "Histórico de checkpoints".
5. Antes de iniciar tarefa longa: registrar o estado parcial neste mesmo arquivo.

## Estado atual da sessão

- Data/Hora: 2026-12-22
- Branch: wp/buffet-completo-producao (mergeado em main)
- Commit HEAD: 9a88051 (main)
- Última tarefa concluída: Integração Mercado Pago Orders API + WhatsApp Webhooks implementada, identidade visual avançada, landing page redesenhada
- Estado da tarefa atual: concluído — backend de pagamentos e webhooks WhatsApp prontos, aguardando credenciais ativas do Mercado Pago no painel
- Arquivos envolvidos nesta sessão:
  - app/database.py (modificado — variáveis MERCADOPAGO_* e WHATSAPP_*)
  - app/main.py (modificado — registros dos routers payments e whatsapp_webhooks)
  - app/models/__init__.py (modificado — importação dos modelos de pagamento)
  - app/models/payment.py (novo — modelos Payment e PaymentTransaction)
  - app/schemas/payment.py (novo — schemas de pagamento)
  - app/services/mercadopago.py (novo — cliente da Orders API)
  - app/services/whatsapp.py (novo — serviço WhatsApp modo simulado + preparação modo real)
  - app/routers/payments.py (novo — 9 endpoints de pagamentos)
  - app/routers/whatsapp_webhooks.py (novo — webhook de mensagem WhatsApp)
  - app/simple_ui/landing.html (redesenhada — identidade visual avançada)
  - app/simple_ui/app.js (modificado — tema no topo, modelo qwen3.5-9b)
  - app/simple_ui/index.html (modificado — chat de conversas lado a lado)
  - app/simple_ui/styles.css (modificado — layout de conversas, tema)
  - migrations/versions/c2aebd959144_add_payments_and_payment_transactions_.py (novo — tabelas payments e payment_transactions)
  - tests/test_payments.py (novo — 8 testes de pagamento)
  - scripts/backup_db.py (reescrito — usa psycopg, sem pg_dump do sistema)
  - scripts/backup-daily.sh (novo — backup diário via cron)
- Testes executados: uv run pytest = 101 passed (incluindo 8 novos de pagamento); compileall OK; git diff --check OK
- API rodando: http://localhost:8000 (PostgreSQL na porta 55432)
- Interface simplificada: http://localhost:8000/simple/
- Landing page: http://localhost:8000/simple/landing.html
- Mercado Pago: backend pronto, aguardando Access Token ativo no painel (testar em https://api.mercadopago.com/v1/users/me)
- WhatsApp: modo simulado funcionando, modo real preparado (placeholder)

## Alterações locais preservadas (não sobrescrever nem descartar)

- `.env.local` — rastreado, modificado (tokens, DATABASE_URL, MERCADOPAGO_*, WHATSAPP_*). Não descartar. NÃO commitar no Git (ignorado pelo .gitignore).
- `data/jobs.db` — rastreado, modificado. Não descartar.
- `.worktrees/` — não rastreado. Não remover.

## Histórico de checkpoints

| Data | Tarefa | Estado | Resultado | Próxima |
|------|--------|--------|-----------|---------|
| 2026-12-11 | Sistema de checkpoint persistente | Concluído | docs/DEV_PROGRESS.md criado | Próxima fatia funcional |
| 2026-12-11 | Corrigir cadeia Alembic para SQLite | Concluído | 4 migrations corrigidas, head único | 6f188f6349e7 |
| 2026-12-11 | Adicionar colunas ausentes via autogenerate | Concluído | 6f188f6349e7 | Sem drift vs Base.metadata |
| 2026-12-11 | Configurar cron de continuidade (Hermes) | Concluído | Job f68e2aafae0e, every 30m | Verificação periódica ativa |
| 2026-12-11 | Validar Alembic em PostgreSQL descartável | Concluído | 6 verificações OK | Fundação técnica sólida |
| 2026-12-21 | Corrigir migrations para SQLite (now() → func.now()) | Concluído | 9 migrations corrigidas | Sem drift |
| 2026-12-21 | Interface simplificada para operador | Concluído | app/simple_ui/ com login, dashboard, leads, conversas, vendas, IA, configurações | Acessível em /simple/ |
| 2026-12-21 | Corrigir assistente IA (llama.cpp provider) | Concluído | API não trava mais, assistente responde | Pronto para uso |
| 2026-12-21 | Configurar buffet Euzébio Lima Churrasqueiro | Concluído | Empresa ID 3, 5 leads, 3 oportunidades, 1 proposta, 6 modelos | Pronto para apresentar |
| 2026-12-21 | Criar GUIA_TAILSCALE.md | Concluído | Acesso remoto pelo celular via Tailscale | Usuário pode testar |
| 2026-12-21 | Botão "Conversar" e toggle de tema | Concluído | Toggle único no cabeçalho, chat abre ao clicar em contato | Interface funcional |
| 2026-12-21 | Modelo IA qwen3.5-9b com Vulkan/GPU | Concluído | Porta 1251, muito mais rápido que CPU | Assistente responsivo |
| 2026-12-22 | Landing page avançada | Concluído | Redesenhada com identidade visual profissional | /simple/landing.html |
| 2026-12-22 | Integração Mercado Pago Orders API | Concluído | Backend completo (9 endpoints), tabelas criadas via Alembic | Aguardando token ativo no painel MP |
| 2026-12-22 | Integração WhatsApp webhooks | Concluído | Modo simulado + preparação modo real | Aguardando decisão do usuário |

## Tarefas concluídas (não repetir)

- Sistema de checkpoint persistente (docs/DEV_PROGRESS.md)
- Corrigir cadeia Alembic para SQLite (batch_alter_table, FKs nomeadas)
- Adicionar colunas ausentes via migration autogenerate (6f188f6349e7)
- Configurar cron de continuidade (Hermes job f68e2aafae0e)
- Validar Alembic em PostgreSQL descartável (WP-004)
- Corrigir migrations para SQLite (now() → func.now())
- Subir API localmente e testar fluxo completo
- Interface simplificada para operador (app/simple_ui/)
- Corrigir assistente IA (llama.cpp + qwen3.5-9b na GPU/Vulkan)
- Configurar buffet Euzébio Lima Churrasqueiro (empresa, leads, oportunidades, modelos)
- Criar GUIA_TAILSCALE.md (acesso remoto pelo celular)
- Botão "Conversar" e toggle de tema único no cabeçalho
- Landing page avançada com identidade visual profissional
- Integração Mercado Pago Orders API (backend completo)
- Integração WhatsApp webhooks (modo simulado + preparação modo real)
- Script de backup automático com cron (retenção 7 dias)

## Backlog observado

### Pendentes que dependem do usuário:

1. **Access Token do Mercado Pago** — criar aplicação no painel (Checkout Transparente + Orders API), gerar token de teste ativo, me enviar para configurar MERCADOPAGO_ACCESS_TOKEN
2. **Decisão sobre WhatsApp** — modo simulado já funciona; modo real requer Puppeteer/Playwright ou provedor de API (Z-api)

### Próximas etapas (escolha uma):

1. **Apresentar o buffet para o cliente** — mostrar a interface no celular via Tailscale, coletar feedback, ajustar
2. **Focar na loja de peças de motos** — segundo cliente em vista, mais complexo (estoque, marketplaces, site de e-commerce)
3. **Preparar etapa final** — VPS, cobrança, fiscal/legal, backup, exposição pública da API

## Mecanismos de recuperação

1. **Retomada após interrupção:** ler `docs/DEV_PROGRESS.md`, verificar `git status` e o branch atual.
2. **Tarefa interrompida:** só retomar se as alterações locais estiverem preservadas.
3. **Não repetir:** consultar "Tarefas concluídas" antes de iniciar qualquer trabalho.
4. **História preservada:** este checkpoint não altera commits, branches nem o histórico Git.
5. **Cron de continuidade:** job `f68e2aafae0e` roda a cada 30m executando `.hermes/scripts/continuity_check.py`.

## Referências

- `AGENTS.md` — contexto permanente, validações obrigatórias, regras de segurança e isolamento de tenant.
- `docs/ROADMAP.md`, `docs/DECISIONS.md`, `docs/PRODUCT.md` — direção do produto.
- `.hermes/cron/` — mecanismos do Hermes para verificação periódica (cron job `continuity-check` ativo, every 30m).
- `GUIA_USO_LOCAL.md` — guia prático com exemplos de curl para testar a API localmente.
- `GUIA_TAILSCALE.md` — guia de acesso remoto pelo celular via Tailscale.
