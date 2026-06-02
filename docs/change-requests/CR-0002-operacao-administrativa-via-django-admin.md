# CR-0002 - Operacao administrativa complementar via Django Admin

## Status

Proposto

## Origem

Solicitacao complementar de produto para que as operacoes administrativas do MVP tambem possam ser executadas pelo Django Admin.

## Objetivo da mudanca

Garantir que o Administrador do sistema consiga operar o backoffice essencial do MVP tanto pelas telas previstas da aplicacao quanto pelo Django Admin.

## Escopo aprovado para detalhamento tecnico

- Disponibilizar no Django Admin as entidades centrais do MVP de Documentos.
- Permitir consulta, cadastro, edicao e operacoes administrativas compativeis com o fluxo do produto.
- Atender, no minimo, usuarios, taxonomia, documentos, status e historico de versoes.
- Manter o Django Admin como canal complementar de operacao administrativa.

## Regras de negocio impactadas

- BR-042, BR-043, BR-044 e BR-045 em [`BUSINESS_RULES.md`](../BUSINESS_RULES.md).

## Impacto esperado

- Reduz dependencia exclusiva das telas da aplicacao para operacoes internas e suporte administrativo.
- Facilita manutencao, saneamento e consulta operacional durante o MVP.
- Exige coerencia entre as regras de negocio das telas e do Django Admin.

## Fora do escopo desta mudanca

- Substituir as telas do produto pelo Django Admin como interface principal de negocio.
- Liberar acesso ao Django Admin para Usuario Final, Operador ou publico geral.
- Criar permissao administrativa sem governanca ou sem aderencia as regras de negocio definidas.

## Documentos derivados desta CR

- [`BUSINESS_RULES.md`](../BUSINESS_RULES.md)
- [`ROADMAP.md`](../ROADMAP.md)
- [`BACKLOG.md`](../BACKLOG.md)

## Proximo agente recomendado

`software_architect`
