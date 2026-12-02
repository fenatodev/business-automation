# ADR 0004 — Recuperação e replay de jobs

Data: 2026-12-02
Status: Accepted para o piloto privado
Escopo: persistência, recuperação após restart e retry de jobs executados pela API.

## Contexto

`JobQueue` mantinha o estado de execução somente em memória, embora o `JobStore`
grave os jobs em SQLite. A fila não era reidratada no startup, o estado `running`
não era persistido antes do handler e o handler de `agent_reply` era uma closure
local, impossível de reconstruir depois de reiniciar o processo.

Jobs `agent_reply` guardam conteúdo de mensagem, histórico e configuração no
payload. A leitura desses campos depende dos controles do ADR 0003; o payload não
deve ser exposto por rotas de status.

## Decisão

1. Persistir `running` antes de iniciar um handler. Falha ao persistir impede a
   execução; falha ao persistir o resultado deixa um registro recuperável como
   interrompido, em vez de autorizar replay silencioso.
2. No startup, reidratar os jobs salvos e despachar somente jobs `pending` para
   tipos com handler explicitamente registrado e política de elegibilidade
   aprovada. Respeitar `next_retry_at` dos retries agendados.
3. Registrar `agent_reply` como handler recuperável somente para jobs com
   `company_id`, payload estruturalmente válido e marcador `_recovery_version`
   criado pelo endpoint autenticado de conversa. A rota genérica
   `/operator/jobs` não pode criar esse tipo. Na recuperação, a Company usada
   para contabilização vem do registro do job, não de um valor de payload.
4. Jobs `running` encontrados após restart viram `failed` com erro genérico e
   não são reexecutados automaticamente: o resultado da execução interrompida
   é desconhecido e replay pode duplicar chamadas ou efeitos. Uma nova tentativa
   exige ação explícita e passa pelos controles de handler/tenant aplicáveis.
5. Tipos sem handler durável permanecem inertes após restart. Retry de um tipo
   não registrado conserva o comportamento de reset para `pending`, sem
   execução automática.
6. Retry automático permanece sujeito a `max_retries` e backoff; não há garantia
   de execução exactly-once. Antes de registrar handlers com efeitos externos,
   devem ser definidos idempotência e reconciliação próprios.
7. O dispatcher é local ao processo e não oferece claim distribuído. Não iniciar
   múltiplos workers compartilhando o mesmo JobStore até existir coordenação
   transacional apropriada.

## Consequências

- Jobs `agent_reply` válidos e ainda `pending` podem continuar após restart;
  jobs interrompidos em `running` ficam falhos para decisão explícita.
- Payloads e erros internos continuam fora das respostas não autorizadas; as
  permissões e o escopo tenant permanecem os do ADR 0003.
- Jobs antigos sem marcador de recuperação e tipos desconhecidos não são
  executados automaticamente.
- A persistência continua em SQLite e não exige migration PostgreSQL.
- Pode haver resultado perdido se o processo encerrar depois da chamada ao
  handler e antes de persistir o resultado; replay automático de `running` é
  deliberadamente evitado.

## Validação

A implementação deve cobrir recuperação de `pending`, backoff, interrupção de
`running`, tipos sem handler, retry, cleanup persistente, isolamento por tenant,
redação de erros e rejeição de criação genérica de `agent_reply`. Testes usam
`JOB_STORE_DB_PATH` temporário; `data/jobs.db` versionado deve permanecer intacto.