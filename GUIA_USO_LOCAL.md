# GUIA DE USO LOCAL — Fenato Business Automation API

Este guia mostra como rodar o projeto localmente, testar os endpoints e entender o que foi desenvolvido. Todos os exemplos abaixo são prontos para copiar e colar no terminal.

---

## 1. Como subir a API localmente

O projeto está rodando em background na porta 8000. Se precisar reiniciar:

```bash
# Na pasta do projeto
cd /home/fenatodev/dev/worktrees/business-automation-next

# Variáveis de ambiente (PostgreSQL do Docker)
export DATABASE_URL="postgresql+psycopg://postgres:c1c99bddfd4ebcc6dce12677b7e4b9719185e076550a80f7f0b9b60d7c5ab647@localhost:55432/business_automation"
export OLLAMA_URL="http://localhost:11434"
export OLLAMA_MODEL="qwen3:8b"
export BA_ACCESS_IDENTITIES_JSON='[{"token_sha256": "cf9d27953e22ee628c494f91c166df8502ca133a2becada43af80ded3920c84e", "role": "admin"}, {"token_sha256": "0eada2a0ff8d8d7e03392e3c01feeb52c5aa95fb4a994694ccb9d7f9aa5dfd31", "role": "operator", "company_id": 1}]'

# Iniciar a API (ouve em 0.0.0.0 para acesso pela rede local)
uv run python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Acesse:
- `http://localhost:8000/` — status da API
- `http://localhost:8000/health` — saúde da API
- `http://localhost:8000/docs` — documentação interativa (Swagger UI)
- `http://localhost:8000/openapi.json` — lista completa de endpoints

---

## 2. Tokens de teste (já configurados)

| Token | Role | Company |
|-------|------|---------|
| `admin-token-teste-123` | admin | — (acesso a todas as companies) |
| `operator-token-teste-123` | operator | 1 (Client 0) |

Use no header: `Authorization: Bearer <token>`

---

## 3. Fluxo completo de teste (copie e cole)

Substitua `<TOKEN>` pelo token desejado.

### 3.1 Criar uma company (apenas admin)

```bash
curl -s -X POST http://localhost:8000/companies \
  -H "Authorization: Bearer admin-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"name":"Minha Empresa","slug":"minha-empresa"}' | python3 -m json.tool
```

### 3.2 Listar companies (admin)

```bash
curl -s -X GET http://localhost:8000/companies \
  -H "Authorization: Bearer admin-token-teste-123" | python3 -m json.tool
```

### 3.3 Criar um lead

```bash
curl -s -X POST http://localhost:8000/leads \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"company_id":1,"name":"João Silva","phone":"11999999999","source":"site","interest":"Automação de WhatsApp","status":"novo"}' | python3 -m json.tool
```

### 3.4 Criar um customer

```bash
curl -s -X POST http://localhost:8000/customers \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"company_id":1,"name":"Maria Souza","phone":"11988887777","email":"maria@email.com"}' | python3 -m json.tool
```

### 3.5 Criar uma conversa

```bash
curl -s -X POST http://localhost:8000/conversations \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"company_id":1,"lead_id":1,"channel":"whatsapp","status":"open"}' | python3 -m json.tool
```

### 3.6 Adicionar mensagem do cliente

```bash
curl -s -X POST http://localhost:8000/conversations/1/messages \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"sender_type":"customer","content":"Olá, quero orçar um serviço"}' | python3 -m json.tool
```

### 3.7 Suggest reply da IA (agent-reply)

```bash
curl -s -X POST http://localhost:8000/conversations/1/agent-reply \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"content":"Olá, quero orçar um serviço"}' | python3 -m json.tool
```

> Se o Ollama não estiver rodando, a API retorna uma mensagem de "agente indisponível" sem quebrar o sistema.

### 3.8 Criar uma oportunidade

```bash
curl -s -X POST http://localhost:8000/opportunities \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"company_id":1,"source":"whatsapp","external_url":"wa://11999999999","title":"Churrasco 50 pessoas","description":"Orçamento de churrasco para evento","budget":"1500","deadline":"2026-12-31","status":"novo"}' | python3 -m json.tool
```

### 3.9 Criar um proposal brief

```bash
curl -s -X POST http://localhost:8000/proposal-briefs \
  -H "Authorization: Bearer operator-token-teste-123" \
  -H "Content-Type: application/json" \
  -d '{"opportunity_id":1,"offer_reference":"OFERTA-001","diagnosis":"Cliente precisa de automação","scope":"Implantação de WhatsApp Business API","deliverables":"Setup, treinamento, 30 dias de suporte","acceptance_criteria":"Sistema funcionando","status":"draft"}' | python3 -m json.tool
```

### 3.10 Listar leads, customers, conversations, opportunities

```bash
# Leads
curl -s -X GET http://localhost:8000/companies/1/leads -H "Authorization: Bearer operator-token-teste-123" | python3 -m json.tool

# Customers
curl -s -X GET http://localhost:8000/companies/1/customers -H "Authorization: Bearer operator-token-teste-123" | python3 -m json.tool

# Conversas
curl -s -X GET http://localhost:8000/companies/1/conversations -H "Authorization: Bearer operator-token-teste-123" | python3 -m json.tool

# Oportunidades
curl -s -X GET http://localhost:8000/opportunities -H "Authorization: Bearer operator-token-teste-123" | python3 -m json.tool
```

---

## 4. O que foi desenvolvido (inventário)

O projeto é uma **API de automação de negócios multi-tenant**. Aqui está o que existe:

| Módulo | O que faz | Endpoints principais |
|--------|-----------|---------------------|
| **Companies** | Cadastro de empresas (tenants) | `POST/GET /companies` |
| **Leads** | Captura e qualificação de leads | `POST/GET /leads`, `GET /companies/{id}/leads` |
| **Customers** | Cadastro de clientes | `POST/GET /customers`, `GET /companies/{id}/customers` |
| **Conversations** | Histórico de conversas por canal | `POST/GET /conversations`, `POST /conversations/{id}/messages` |
| **Messages** | Mensagens dentro de conversas | `GET /conversations/{id}/messages` |
| **Opportunities** | Pipeline comercial (oportunidades de venda) | `POST/GET /opportunities`, `PATCH /opportunities/{id}/triage` |
| **Proposal Briefs** | Orçamentos/propostas detalhadas | `POST/GET /proposal-briefs`, `PATCH /proposal-briefs/{id}/decision` |
| **Review Queue** | Fila de revisão humana de sugestões da IA | `GET/POST /review-queue/` |
| **Internal Tasks** | Fila de tarefas internas com retry e lease | `GET/POST /internal-tasks/` |
| **Scheduler** | Agendamento de tarefas | `GET/POST /scheduler/` |
| **Agent Reply** | Respostas da IA (Ollama) com fallback gracioso | `POST /conversations/{id}/agent-reply` |
| **Agent Config** | Configuração de IA por empresa | `GET/PUT /companies/{id}/agent-config` |
| **Commercial Intake** | Pré-qualificação de leads via IA | `POST /internal/commercial-intake/evaluate` |
| **Operator UI** | Painel visual para o operador | `/operator` (interface web) |
| **Jobs** | Fila de jobs assíncronos | `GET /jobs` |

### Arquitetura

```
Cliente (navegador/curl)
      ↓ HTTP
FastAPI (app/main.py)
      ↓ roteia para
app/routers/  (cada módulo acima)
      ↓ usa
app/models.py  (tabelas do banco)
app/database.py  (conexão PostgreSQL/SQLite)
app/services/agent.py  (integ com Ollama)
```

**Regra de segurança:** `Company` é a raiz do tenant. Cada empresa só acessa seus próprios dados. O `company_id` enviado pelo cliente nunca substitui o tenant derivado da identidade autenticada.

---

## 5. Como acessar pela outra máquina (servidor na rede)

A API está configurada para ouvir em `0.0.0.0` (todas as interfaces de rede). Na outra máquina da mesma rede, acesse:

```
http://<IP-DA-MAQUINA-PRINCIPAL>:8000/
http://<IP-DA-MAQUINA-PRINCIPAL>:8000/docs
```

Para descobrir o IP da máquina principal:
```bash
hostname -I
```

> Isso funciona na rede local (Wi-Fi/ethernet). Para expor na internet pública, você precisaria de domínio, SSL e configuração de firewall — e isso só deve ser feito após você estar confiante no projeto.

---

## 6. Como rodar os testes

```bash
uv run pytest
```

Resultado esperado: algo como `4143 passed`. Isso valida que todo o sistema está funcionando.

---

## 7. Próximos passos para você

1. **Explore a API** usando os exemplos acima no terminal
2. **Acesse `http://localhost:8000/docs`** no navegador para ver todos os endpoints interativos
3. **Teste na outra máquina** usando o IP da máquina principal
4. **Quando estiver confiante**, podemos preparar o deploy na outra máquina como servidor local
5. **Depois**, você decide sobre VPS, cliente real, cobrança, etc.

O site `fenato.dev` pode ser atualizado depois, quando o projeto estiver pronto para apresentar a clientes.

---

## 8. Produtos verticais para nichos (sua ideia)

Você mencionou querer criar produtos verticais pré-configurados para negócios da região. Com esta API, você pode:

1. Criar uma "company" para cada nicho (ex: buffets, clínicas, lojas)
2. Configurar o agente de IA com prompts específicos por nicho (`agent-config`)
3. Usar templates de resposta (`reply-templates`) para cada tipo de negócio
4. Configurar follow-ups e agendamentos por nicho

Isso permite que você venda o mesmo software para diferentes tipos de clientes, com configurações específicas para cada um.

---

**Desenvolvido com:** FastAPI, SQLAlchemy, PostgreSQL, Alembic, Ollama (qwen3:8b), Pydantic v2, Python 3.12
