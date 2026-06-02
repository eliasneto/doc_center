# CR-0003 - Classificacao dinamica e filtro de subcategoria

## Contexto

Durante o uso do Django Admin do MVP de Documentos, ficou claro que o fluxo atual permite erro operacional no cadastro de documento quando o usuario escolhe um tipo principal e depois seleciona uma subcategoria pertencente a outro tipo.

Tambem foi identificado desalinhamento entre a necessidade operacional do produto e a restricao atual do sistema:

- o Administrador consegue manter subcategorias, mas nao consegue criar, atualizar e excluir tipos principais;
- a nomenclatura tecnica `Taxonomy` nao e a mais adequada para usuarios de negocio e administradores operacionais.

## Decisao de produto

Para o MVP de Documentos, ficam aprovadas as seguintes alteracoes:

1. O campo de subcategoria deve funcionar como selecao dependente do tipo principal.
2. O Administrador Sistema deve poder criar, editar, ativar, inativar e excluir tipos principais de documento, com regras de integridade.
3. A nomenclatura de interface deve trocar `Taxonomy` por `Classificacao de documentos`.

## Regras aprovadas

### 1. Filtro dependente de subcategoria

- Ao selecionar um tipo principal, o sistema deve listar apenas subcategorias vinculadas a esse tipo.
- Se o tipo principal for alterado e a subcategoria escolhida deixar de ser valida, o sistema deve limpar ou bloquear essa selecao antes do salvamento.
- Essa regra vale para telas do sistema e para o Django Admin.

### 2. CRUD de tipos principais

- O Administrador Sistema pode criar tipos principais.
- O Administrador Sistema pode editar tipos principais.
- O Administrador Sistema pode ativar e inativar tipos principais.
- O Administrador Sistema pode excluir tipos principais apenas quando nao houver subcategorias ou documentos dependentes.
- Quando houver dependencias, o sistema deve bloquear a exclusao e orientar uso de inativacao ou reclassificacao.

### 3. Nomenclatura orientada ao usuario

- O agrupamento de tipos principais e subcategorias deve aparecer para o usuario com o nome `Classificacao de documentos`.
- O termo tecnico `Taxonomy` pode permanecer apenas como referencia interna de implementacao, se a equipe tecnica considerar necessario, mas nao deve ser a nomenclatura principal da interface.

## Impacto esperado

- Reduzir erro operacional no cadastro e edicao de documentos.
- Dar autonomia real ao Administrador Sistema para evoluir a classificacao.
- Tornar a interface mais clara para quem usa o produto no dia a dia.

## Itens impactados

- `BUSINESS_RULES.md`
- `BACKLOG.md`
- `ROADMAP.md`

## Agente recomendado para execucao

`backend_django`

Motivo: a mudanca imediata esta concentrada no comportamento do Django Admin, na validacao de formularios e na disponibilidade operacional de CRUD para tipos principais.
