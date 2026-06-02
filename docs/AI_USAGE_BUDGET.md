# Orçamento de Uso dos Agentes

## Período

Semana atual: AAAA-MM-DD a AAAA-MM-DD

## Limites por agente

| Agente | Limite semanal | Usado estimado | Restante | Status |
|---|---:|---:|---:|---|
| product_owner_requirements | 10 | 0 | 10 | Disponível |
| software_architect | 5 | 0 | 5 | Disponível |
| database_architect | 5 | 0 | 5 | Disponível |
| backend_django | 20 | 0 | 20 | Disponível |
| frontend_layout | 20 | 0 | 20 | Disponível |
| qa_tests | 10 | 0 | 10 | Disponível |
| reviewer | 5 | 0 | 5 | Disponível |
| docs_writer | 8 | 0 | 8 | Disponível |
| process_designer | 3 | 0 | 3 | Disponível |
| rpa_automation | 5 | 0 | 5 | Disponível |
| devops_docker | 5 | 0 | 5 | Disponível |
| bi_analytics | 3 | 0 | 3 | Disponível |

## Status permitidos

- Disponível
- Atenção
- Limite atingido
- Execução autorizada pelo usuário

## Regra

- Se `Usado estimado` for igual ou maior que `Limite semanal`, o agente deve parar antes de executar.
- Se o usuário autorizar, registrar em `AI_USAGE_LOG.md` que houve execução acima do limite.
- Atualizar este arquivo somente quando a tarefa solicitar controle de orçamento ou quando o agente finalizar tarefa média, alta ou crítica.

