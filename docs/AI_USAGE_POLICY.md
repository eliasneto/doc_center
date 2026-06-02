# Política de Uso de IA e Créditos

## Objetivo

Controlar o uso dos agentes Codex no projeto para evitar consumo excessivo, reduzir retrabalho e manter previsibilidade operacional.

## Importante

Este controle é gerencial e estimado.

O agente não sabe automaticamente o crédito real consumido pelo Codex. O consumo real deve ser acompanhado no painel oficial do Codex/OpenAI quando disponível.

## Regras gerais

- Usar modo econômico por padrão.
- Não usar fluxo completo para tarefa pequena.
- Não ler `docs/` inteiro sem necessidade.
- Não ler `apps/` inteiro sem necessidade.
- Não usar `software_architect` para bug simples.
- Não usar `reviewer` em toda correção pequena.
- Não usar `docs_writer` em toda tarefa.
- Preferir agente executor direto para bug dentro do escopo.
- Agrupar correções pequenas do mesmo fluxo em uma única chamada.
- Registrar uso estimado em `docs/AI_USAGE_LOG.md` ao finalizar tarefas médias, altas ou críticas.

## Níveis de custo estimado

| Nível | Uso | Exemplo | Agentes |
|---|---|---|---|
| Baixo | Bug simples, ajuste visual, texto, correção dentro do escopo | Corrigir label, CSS, erro simples em view | `backend_django`, `frontend_layout`, `docs_writer` |
| Médio | Funcionalidade pequena ou ajuste com regra clara | Novo campo simples, ajuste em admin, teste focado | `product_owner_requirements` + executor |
| Alto | Funcionalidade com impacto técnico | Nova tela com backend, regra e testes | `product_owner_requirements`, `software_architect`, executor, `qa_tests` |
| Crítico | Release, banco crítico, deploy, segurança, refatoração | Migration em produção, deploy, autenticação | fluxo completo |

## Limites sugeridos por semana

| Agente | Limite semanal estimado |
|---|---:|
| product_owner_requirements | 10 |
| software_architect | 5 |
| database_architect | 5 |
| backend_django | 20 |
| frontend_layout | 20 |
| qa_tests | 10 |
| reviewer | 5 |
| docs_writer | 8 |
| process_designer | 3 |
| rpa_automation | 5 |
| devops_docker | 5 |
| bi_analytics | 3 |

## Regra de parada por orçamento

Se o agente atingir o limite estimado em `docs/AI_USAGE_BUDGET.md`, ele deve parar e responder:

```txt
Limite estimado do agente [nome] atingido em docs/AI_USAGE_BUDGET.md.
Deseja autorizar execução mesmo assim?
```

## Regra de autorização

O usuário pode autorizar execução acima do limite com uma frase explícita:

```txt
Autorizo continuar mesmo acima do limite estimado.
```

## Observação

Este controle não bloqueia créditos reais de forma técnica. Ele orienta o comportamento dos agentes dentro do projeto.
