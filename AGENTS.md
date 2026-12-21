# AGENTS.md

Contexto permanente para agentes de IA neste repositório.

## Projeto

Business Automation API.

## Stack

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL, Alembic, Docker, uv, pytest e Ollama.

## Arquitetura atual

- `app/main.py` deve ficar mínimo.
- Schemas ficam em `app/schemas.py`.
- Dependências FastAPI ficam em `app/dependencies.py`.
- Routers ficam em `app/routers/`.
- Integração de IA fica em `app/services/agent.py`.
- Routers registrados em `app/main.py`: `commercial_intake`, `companies`, `conversations`, `customers`, `internal_tasks`, `jobs`, `leads`, `opportunities`, `operator_ui`, `review_queue` e `scheduler`.

## Validação obrigatória

Após alterações, executar obrigatoriamente:

```bash
uv run pytest
```

Também validar:

```bash
.venv/bin/python -m compileall app tests
git diff --check
```

Use sempre a contagem real retornada por `uv run pytest`; não mantenha contagem fixa de testes neste arquivo.

Os testes devem configurar `JOB_STORE_DB_PATH` para um banco temporário antes da importação dos módulos da aplicação. Preserve essa proteção e a regressão que comprova que `data/jobs.db` versionado não é alterado.

## Regras de segurança e dados

- Nunca usar ou modificar o PostgreSQL real durante testes.
- Nunca executar migrations sem solicitação explícita.
- Nunca colocar segredos ou `.env` real no Git.
- Não usar dados reais de clientes no repositório público.

## Regras de mudança

- Fazer mudanças pequenas e focadas.
- Não alterar comportamento fora do escopo solicitado.
- Organizar o desenvolvimento em milestones verticais: um resultado coerente de produto/engenharia, incluindo os caminhos de código, testes e documentação diretamente necessários. Não impor limite de arquivos nem quebrar trabalho relacionado em WPs apenas para caber em uma sessão.
- Um milestone pode atravessar várias sessões do agente. Retomar a mesma branch e o mesmo escopo até concluir ou encontrar um bloqueio real; não iniciar outro milestone automaticamente.
- Uma branch `wp/*` diferente de `main` não é, por si só, um bloqueio. Retomar nela o milestone ainda não concluído; se já foi integrado e o worktree está limpo, iniciar o próximo milestone em uma branch nova baseada em `origin/main`, sem exigir que `main` esteja livre em outra worktree.
- Um gate de segurança/operação bloqueia somente as ações e alterações que dele dependem. Não contornar o gate, mas também não paralisar trabalho local independente e autorizado.
- Para milestones autorizados, usar o fluxo GitHub-first descrito abaixo; isso inclui commit e push da branch sem nova confirmação.
- Antes de grandes refatorações, analisar primeiro.

## Multi-tenancy, auth e exposição pública

- Company é a raiz de tenant e o isolamento existente deve ser preservado.
- Auth Bearer mínima e isolamento tenant estão implementados para o piloto privado.
- `company_id` fornecido pelo cliente nunca substitui o tenant derivado da identidade autenticada.
- A API continua não autorizada para exposição pública; qualquer ampliação exige gate próprio.

## Serviço de agente/Ollama

- Falha do serviço de agente deve preservar a mensagem do cliente e retornar 503 sem expor detalhes internos.
- `OLLAMA_URL` e `OLLAMA_MODEL` vêm de settings/environment.
- Modelo padrão atual do Ollama: `qwen3:8b`.

## Respostas do agente de programação

- Devem ser concisas.
- Devem mostrar testes/diff ao terminar.

## Domínio atual

As entidades principais são:

- Company
- Opportunity
- ProposalBrief
- Lead
- Customer
- Conversation
- Message

Company é a raiz lógica do tenant.
Opportunity pertence diretamente a uma Company.
ProposalBrief herda o tenant exclusivamente da Opportunity.
Leads, customers e conversations pertencem a uma Company.

## Estratégia de testes

- A suíte normal usa SQLite em memória com StaticPool.
- PRAGMA foreign_keys=ON deve permanecer habilitado nos testes.
- Base.metadata.create_all/drop_all é usado apenas nesse banco isolado.
- Essa suíte NÃO substitui a validação PostgreSQL/Alembic.
- O repositório já possui harness separado com PostgreSQL descartável para validar Alembic e schema real.
- Mudança de migration/schema deve executar esse harness e receber segunda revisão.
- Não codifique o número atual de testes como regra permanente; o número pode crescer. Sempre execute `uv run pytest` e use o resultado atual.

## Dívida técnica conhecida

- A cadeia Alembic atual já foi recuperada e validada em PostgreSQL descartável; preservar um único head.
- Não alterar migrations históricas fora de tarefa explícita.
- Toda nova migration/schema continua high-risk e exige PostgreSQL descartável + segunda revisão.
- A regra Conversation possuir lead_id OU customer_id, mas não ambos, atualmente depende da aplicação e deverá futuramente ter proteção adequada no banco.

## Segurança

- A API possui autenticação Bearer mínima e isolamento tenant para o piloto privado.
- Admin não recebe acesso implícito a dados tenant.
- Tenant vem do contexto autenticado; `company_id` enviado pelo cliente nunca concede autoridade.
- Cross-tenant por ID deve permanecer oculto conforme os contratos existentes.
- A API continua não autorizada para exposição pública.
- Nunca introduzir dados reais de clientes em testes ou exemplos públicos.

## Integração n8n e governança

- O n8n é um serviço externo integrado via API HTTP pública.
- Nunca modificar o banco de dados interno SQLite do n8n para alterar permissões, escopos, credenciais ou estado de workflows.
- HTTP 401/403 é um bloqueio de autorização definitivo; não contorná-lo via SQLite, banco interno, descriptografia de credenciais ou qualquer outro meio.
- Nunca ler, descriptografar ou extrair valores secretos de credenciais n8n.
- Nunca acessar chaves de criptografia internas do n8n.
- Para ampliar escopos de API key ou gerenciar credenciais, usar apenas a UI n8n ou a API pública suportada, com aprovação humana explícita.
- Testes estáticos de workflow JSON não comprovam enforcement de segurança no executor; lacunas de enforcement devem ser marcadas como PENDENTE, não "protegidas".
- Credenciais órfãs no n8n devem ser removidas via procedimento oficial (UI ou API pública) após aprovação específica; nunca via banco interno.
- Workflow n8n permanece INACTIVE no repositório; ativação temporária exige autorização explícita por WP.
- Não ativar workflows, não enviar mensagens externas e não usar APIs pagas sem aprovação.

## Agent reply

- A mensagem customer é persistida antes da chamada ao modelo.
- AgentServiceError é convertido em HTTP 503 com mensagem genérica.
- Falhas internas do Ollama não podem ser expostas ao cliente.
- Não capturar Exception genericamente apenas para transformar qualquer bug em 503.
- Existe uma questão futura de idempotência: repetir agent-reply após falha pode criar mensagem customer duplicada. Não resolver isso fora de uma tarefa específica.

## Direção do produto

O objetivo é uma plataforma multi-tenant de automação de negócios com IA.
A API deve evoluir sem acoplar regras a um único cliente ou nicho.
Configuração de agente específica por Company será uma capacidade futura.
RAG, automações e integrações entram depois da fundação de dados, segurança e isolamento de tenant.

## Etapa de desenvolvimento e auditorias

O desenvolvimento local continua até concluir e estabilizar o escopo planejado. VPS, produção pública, publicação, operação com clientes reais e outras pendências da etapa final não bloqueiam automaticamente funcionalidades, correções, testes sintéticos/controlados ou documentação. A diretriz completa e os critérios de transição estão em [DECISIONS.md](docs/DECISIONS.md) e [ROADMAP.md](docs/ROADMAP.md).

Toda auditoria deve separar: (1) bloqueadores técnicos do desenvolvimento atual; (2) melhorias técnicas recomendadas; (3) pendências operacionais adiadas; e (4) decisões humanas reservadas à etapa final. Preserve integralmente os gates de segurança, tenant, autorização e efeitos externos.

## Prioridade de execução

O GitHub é a fonte de verdade para código versionado, specs, branches, PRs e revisão; não é obrigatório que o agente de implementação seja remoto.

1. Usar o ambiente de desenvolvimento escolhido pelo responsável (incluindo IDE local e seu agente) para implementar e validar um milestone vertical completo quando isso melhorar continuidade ou depender do ambiente local.
2. Usar ferramentas GitHub para trabalho que seja naturalmente remoto, revisão, CI e entrega rastreável.
3. Reservar handoffs para Pi/Continue/Qwen para tarefas que realmente precisem desse ambiente ou agente; não fragmentar um milestone apenas para produzir mais WPs.
4. Se uma sessão acabar antes do aceite, registrar o estado e continuar o mesmo milestone na mesma branch, sem recomeçar nem puxar automaticamente o próximo.

Preservar rastreabilidade, testes, isolamento de dados e todos os gates de segurança independentemente do agente ou IDE.

## Contrato de handoff para Continue / Qwen 3.5 9B

Este é um fluxo especializado para handoffs locais controlados; não é o padrão
para desenvolvimento interativo em IDE. Para Junie/PyCharm, usar milestones
verticais conforme [`scripts/development-milestone-task.md`](scripts/development-milestone-task.md).

O **ChatGPT prepara, implementa e revisa no GitHub** o que não depende do
computador. O **Continue com Qwen 3.5 9B** recebe apenas o **passo local mínimo
já definido**, não a arquitetura inteira, e **não** inicia novo WP sozinho.

**O GitHub é também o meio de entrega das specs ao Continue.** Manter o
handoff integral em `specs/wp-NNN-*.md` versionado na branch correta,
validado remotamente e, quando aplicável, integrado na `main`. No chat,
enviar **apenas** referência do GitHub, SHA exato, ação local mínima e
STOP. O Continue lê a spec no **clone temporário verificado**, não precisa
que o usuário cole blocos longos nem pode confiar em um checkout antigo.
Se faltar GitHub, o arquivo, a revisão ou o SHA não conferir => **STOP**
e relatório de falha, nunca inventar sucesso nem implementar substituto.

**Ao preparar uma ficha local:**
1. Limitar a **um milestone, um checkout, um resultado observável**. Os até
   **3 comandos verificáveis** são uma preferência para handoffs estritamente
   locais/de validação, não um limite de tamanho para implementação.
2. Incluir **branch exata, repositório GitHub completo, paths literais,
   pré-condições, comandos prontos, saída esperada, proibições e STOP**.
3. Não exigir que Qwen deduza diretórios, versões, URLs, stack, permissões
   ou regras consultando histórico de chats; copiar só o contrato essencial.
4. Se código e testes já foram escritos/revisados remotamente, Qwen apenas
   **valida**, sem refatorar, corrigir ou implementar itens adjacentes.
5. Não passar caminhos de projeto genéricos (ex.: `/workspace`,
   `/home/pi`) sem evidência de que existem no host autorizado.

**Preflight e Git imutável para validação local:**
- **Nunca** executar `git stash`, `git restore`, `git clean`,
  `rm`, `git checkout` ou `git reset` num checkout de usuário
  para "limpar" os testes. Encontrou alteração inesperada? **STOP**.
- Clonar em diretório temporário **novo**, usar URL **completa** do
  repositório: `https://github.com/fenatodev/business-automation.git`.
  `origin/wp/...` é **ref Git, nunca URL de `git clone`**.
- Preferir clone normal (não raso) do **único branch do WP**; fazer
  `git fetch origin main` se precisar do `merge-base`.
  O checkout operacional, `.env`, Postgres, API e ERPNext ficam intocados.
- Rodar só testes com fixtures sintéticas/isoladas. Não executar
  migration real, Docker, deploy, Git merge ou push como efeito da validação.

**Tratamento de erro / anti-loop (obrigatório):**
- Inspecionar **código de saída real e stderr**, não confiar apenas no
  indicador `tool succeeded` que informa somente que o comando foi
  executado. Ex.: `fatal`/exit 128 é **falha**, mesmo com chamada aceita.
- **Nunca repetir comando idêntico após falha.** Identificar causa e
  permitir **no máximo uma tentativa corrigida**, com mudança explícita;
  falhou novamente => **STOP**, sem investigação ilimitada.
- Não apagar testes não versionados ou arquivos do usuário para fazer
  `pytest` passar. Se o ambiente estiver contaminado, trocar para um
  novo clone descartável **sem modificar o original**.
- Não reexecutar uma operação com efeitos colaterais quando o resultado
  é incerto. Verificar estado antes de qualquer reenvio/duplicação.
- Se o passo depender de credencial, autorização adicional, caminho
  desconhecido ou ação fora do escopo: **STOP** com motivo, não adivinhar.
- Finalizar explicitamente com **PASS** ou **FAIL**, sem carregar
  automaticamente a próxima tarefa.

**Handoff curto e estável:** `WP`, `branch/commit`, `PASS|FAIL`,
`testes (contagem real)`, `verificações`, `bloqueio (se houver)`.
Sem segredos, logs integrais, dados reais nem explicações prolixas.

## GitHub CLI

O GitHub CLI (`gh`) está configurado no ambiente Ubuntu e deve ser usado para
gerenciar branches, PRs, issues e verificar o CI.

- Executável: `/home/fenatodev/.local/bin/gh` (pode não estar no PATH padrão).
- Conta: `fenatodev`, com permissões administrativas no repositório.
- Credencial armazenada no keyring do sistema; não registrar tokens ou segredos.
- Scopes ativos: `gist`, `read:org`, `repo`.

Uso comum:

- Verificar autenticação: `gh auth status`
- Criar PR: `gh pr create --title "..." --body "..." --head <branch> --base main`
- Verificar CI: `gh pr view <number> --json statusCheckRollup`
- Listar PRs abertos: `gh pr list --state open`
- Comentar em PR/issue: `gh pr comment <number> --body "..."`

Não solicitar tokens nem criar novas credenciais sem verificar primeiro a
autenticação existente com `gh auth status`.

## Workflow dos agentes

- Ler AGENTS.md antes de mudanças.
- Inspecionar código real antes de assumir arquitetura.
- Para mudanças maiores, propor plano antes de editar.
- Preferir mudanças pequenas verificáveis.
- Em milestones autorizados, criar checkpoint e push da branch conforme `GitHub-first handoff` e `GitHub progress checkpoints`.
- Não alterar arquivos fora do escopo apenas para “melhorar” o projeto.
- Se um teste revelar um problema de comportamento existente, explicar antes de mudar esse comportamento.

## GitHub-first handoff

Para reduzir dependência de acesso remoto ao computador, GitHub é o canal padrão de
handoff, evidência e revisão entre Pi e ChatGPT.

Para cada milestone autorizado:

1. trabalhar em uma branch própria no formato `wp/<id>-<descricao-curta>`;
2. ao iniciar um milestone novo, criar a branch a partir de `origin/main` atualizado antes da primeira alteração; não é necessário fazer checkout de `main` se ela já estiver ativa em outra worktree;
3. manter um milestone ativo por branch; ele pode atravessar várias sessões do agente;
4. ao retomar, continuar a mesma branch e conferir o diff existente antes de editar;
5. não iniciar outro milestone automaticamente antes de concluir ou bloquear o atual;
6. validar o trabalho conforme este AGENTS.md;
7. criar commits apenas com arquivos pertencentes ao milestone;
8. fazer push somente da branch do milestone para `origin`;
9. ao concluir, encerrar e informar branch + commit; se a sessão precisar pausar, registrar o ponto de retomada sem declarar o milestone concluído.

O estado remoto da branch deve ser suficiente para revisão por GitHub. Não depender
de copiar saída da CLI nem de acesso por Desktop Commander para o handoff normal.

Se já existirem alterações locais do usuário ou de outro WP, não misturá-las.
Interromper somente quando houver conflito real com o milestone; caso contrário,
preservá-las e manter o trabalho fora do escopo em arquivos/commits separados.

### Restrições permanentes

- Nunca fazer push direto em `main` durante execução de WP.
- Nunca fazer merge automaticamente.
- Nunca fazer force-push ou reescrever histórico publicado.
- Nunca apagar branches remotas sem autorização explícita.
- Nunca publicar/deployar como consequência de um WP sem autorização específica.
- Para WPs normais e escopados, o usuário autoriza ChatGPT a fazer merge em `main` após revisão bem-sucedida, sem nova confirmação. Release, deploy, operação destrutiva ou mudança ambígua continuam exigindo autorização específica.
- Um push de branch não implica aprovação, merge ou release.
- Se o push falhar, preservar o commit local e relatar o erro.

## GitHub progress checkpoints

The user permanently authorizes Pi to create Git commits and push them to
GitHub as progress checkpoints under the rules below.

### When to checkpoint

Pi MUST create a checkpoint after every meaningful completed development task
or milestone when:

- the requested task is complete;
- relevant tests pass;
- compileall passes when applicable;
- `git diff --check` passes;
- no known broken behavior is being intentionally committed;
- no Codex review required by AGENTS.md is still pending.

For longer or risky work, Pi should also make sure a safe checkpoint exists
BEFORE beginning the risky change.

### Checkpoint procedure

Before committing:

1. inspect `git status`;
2. inspect the relevant diff;
3. run the required validation from AGENTS.md;
4. confirm no secrets, `.env`, real client data, credentials, `.ai/`, temporary
   files or unrelated changes are being included.

Then:

1. create a concise conventional-style commit describing the completed work;
2. push the CURRENT working branch to `origin`;
3. verify that the push succeeded;
4. report the commit hash and branch to the user.

Example:

```bash
git add <only relevant files>
git commit -m "fix: preserve customer message on agent failure"
git push origin <current-branch>
```

### Important restrictions

- Never use `git add .` blindly when unrelated or unknown files exist.
- Never commit secrets, credentials, `.env`, real customer data or `.ai/`.
- Never force-push.
- Never rewrite published history unless explicitly authorized.
- Never automatically merge branches.
- Never automatically push directly to `main` as part of a merge/release
  operation unless that workflow was explicitly authorized.
- Normal progress checkpoints should be pushed to the current development
  branch.
- Do not create checkpoint commits when tests are failing unless the user
  explicitly requests saving a known-broken experimental state.
- Do not commit a Codex review file from `.ai/`.
- If GitHub push fails, keep the local commit and clearly notify the user.
- If there are unrelated user changes in the working tree, do not include them
  in the checkpoint; ask if their ownership or relevance is ambiguous.

### User interaction

The user does NOT need to approve each normal progress checkpoint individually.

Pi should simply report after a successful checkpoint:

```text
CHECKPOINT SAVED
Branch: <branch>
Commit: <hash> <message>
GitHub push: successful
```

Normal WP merges reviewed by ChatGPT are pre-authorized by the user. Releases, deploys, destructive Git operations, force pushes, history rewrites or ambiguous changes still require explicit user approval.

## Agent workflow and escalation

- O responsável pode escolher o agente/IDE que melhor preserve continuidade; GitHub permanece como fonte de verdade e canal de revisão/entrega.
- Pi é uma opção local quando a tarefa exigir comandos, runtime, hardware, arquivos não versionados ou serviços privados.
- Codex/Astra pode ser usado para arquitetura ou segunda revisão de mudanças de maior risco/complexidade.
- Não permitir que dois agentes editem simultaneamente o mesmo workspace/branch.

Quando uma tarefa precisar de Pi, ela deve chegar como um milestone autocontido, com objetivo e aceite verificáveis, mas sem limite artificial de arquivos ou duração. Pi não deve inventar arquitetura adjacente nem puxar automaticamente o próximo milestone.

Um achado de auditoria ou revisão de segurança não bloqueia automaticamente o
desenvolvimento inteiro. Registrar como bloqueado o comportamento que depende
da correção/revisão pendente e continuar somente trabalho independente que não
reutilize nem exponha esse comportamento. Nunca declarar o controle seguro ou
operar o fluxo protegido sem a revisão e validação exigidas.

Mudanças de alto risco exigem segunda revisão antes da execução/aplicação quando envolverem:
- authentication ou authorization;
- RBAC;
- tenant isolation ou multi-tenancy security;
- database schema changes;
- Alembic migrations;
- destructive database operations;
- security-sensitive behavior;
- major architectural refactors;
- important dependency changes;
- production/deployment configuration;
- correção de teste que altere comportamento existente da aplicação.

Quando a dependência local for inevitável, a evidência deve ficar na branch do mesmo milestone. Revisões obrigatórias continuam sendo gates antes de aplicar mudanças protegidas; o restante do milestone pode prosseguir somente dentro do escopo não bloqueado. Se o milestone estiver correto, o merge normal está pré-autorizado; release/deploy e operações sensíveis continuam dependendo de autorização específica.

## Product context

Before making product, roadmap or commercial assumptions, read:

- `docs/PRODUCT.md`
- `docs/ROADMAP.md`
- `docs/DECISIONS.md`

Do not invent answers for open product/commercial decisions.
If implementation depends on an unresolved business decision, ask the user.

## Local Codex review handoff

- When Pi requests "Codex review required", the review may be exchanged through:
  `.ai/codex-review.md`
- `.ai/` is local agent workspace and must never be committed.
- Codex may write ONLY `.ai/codex-review.md` when explicitly asked for a review.
- Writing this review file is not considered editing application code.
- Codex must not modify source code during review unless explicitly authorized.
- After Codex writes the review, Pi should read `.ai/codex-review.md`,
  summarize the findings to the user, and propose the next action.
- Pi must not blindly apply Codex recommendations; inspect them against the
  actual code and existing tests first.
- A new Codex review should replace the previous contents of
  `.ai/codex-review.md` to avoid stale recommendations.
