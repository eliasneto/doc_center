# ADR-0001 - Monolito modular Django para o MVP

## Status

Aceito

## Contexto

O DocControl precisa entregar autenticacao, documentos, workflow simples, versionamento, arvore publica e backoffice administrativo com baixo custo operacional.

## Decisao

Adotar um monolito modular Django com renderizacao server-side como caminho principal do MVP.

## Consequencias

### Positivas

- menor tempo de entrega;
- menos complexidade de deploy;
- melhor reaproveitamento do Django Admin;
- menor custo de testes integrados.

### Negativas

- exige disciplina para nao concentrar regra demais em views e admin;
- pode exigir extracao futura de APIs mais claras, caso o produto cresca em interatividade.

## Alternativas rejeitadas

- SPA com API-first;
- microsservicos;
- monolito com filas e workers obrigatorios desde o inicio.
