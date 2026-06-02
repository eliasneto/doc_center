# ADR-0004 - DocumentType editavel com exclusao controlada no Django Admin

## Status

Aceito

## Contexto

O `CR-0003` redefiniu a classificacao de documentos do MVP para dar autonomia real ao Administrador Sistema. A politica anterior de `DocumentType` somente leitura no Django Admin deixou de refletir o produto e o backend implementado.

## Decisao

No MVP atual, `DocumentType` permanece persistido em tabela, com carga inicial recomendada, mas passa a ser editavel no Django Admin para o Administrador. Criacao, edicao, ativacao, inativacao e exclusao ficam disponiveis com regras de integridade.

A exclusao continua controlada por dependencias:

- nao pode remover tipo principal com subcategorias vinculadas;
- nao pode remover tipo principal com documentos vinculados.

## Consequencias

### Positivas

- reduz dependencia de ajuste tecnico para manutencao da classificacao;
- aproxima o admin da operacao real do produto;
- mantem a classificacao inicial como ponto de partida, sem impedir evolucao.

### Negativas

- aumenta a necessidade de validacao de integridade e cobertura de QA;
- exige manter documentacao tecnica sincronizada para nao sugerir politica antiga de somente leitura.

## Relacao com ADR anterior

Este ADR substitui a politica descrita em `ADR-0003`.
