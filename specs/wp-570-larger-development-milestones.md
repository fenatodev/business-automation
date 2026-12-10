# WP-570 — Milestones verticais para desenvolvimento contínuo

## Status

Implementação pronta para revisão humana. Alterações em `AGENTS.md` e nos
prompts/supervisor não devem ser mescladas automaticamente.

## Objetivo

Permitir que o desenvolvimento normal use milestones verticais maiores,
retomáveis em várias sessões e computadores na mesma branch, sem alterar gates
de segurança, testes, autorização ou efeitos externos.

## Escopo

- Substituir limites artificiais de arquivos/sessões por resultado coerente e
  aceite verificável.
- Documentar retomar o mesmo milestone/branch e registrar progresso em spec
  versionada.
- Fornecer prompt reutilizável para Junie/PyCharm.
- Manter o supervisor CLI opcional e distinguir seu ciclo/merge automático do
  fluxo interativo no IDE.
- Preservar testes locais isolados; manter VPS, publicação e contato/validação
  com clientes reais adiados à Finalização/Implantação.

## Aceite

- [x] `AGENTS.md`, arquitetura, roadmap e continuidade descrevem milestones
  verticais multi-sessão sem limite artificial de arquivos.
- [x] Prompt do PyCharm orienta implementação completa, retomada e validação.
- [x] Prompt/supervisor CLI identificam execução por milestone e não alegam
  integração com o plugin do PyCharm.
- [x] Gates de segurança, revisão, tenant, migrations e efeitos externos
  permanecem explícitos.
- [x] Validação executada: `uv run pytest` — 4134 passed, 2 warnings;
  `.venv/bin/python -m compileall app tests` — passou;
  `git diff --check` — passou;
  `bash -n scripts/continuous-dev-loop.sh` e `--help` — passaram.

## Limites

Não altera código de aplicação, schema, migrations, autenticação,
autorização, integração externa, implantação ou configuração de produção. O PR
deve receber revisão humana antes do merge.
