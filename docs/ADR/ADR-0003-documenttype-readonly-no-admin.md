# ADR-0003 - DocumentType somente leitura no Django Admin do MVP

## Status

Substituido por `ADR-0004`

## Contexto

O produto define que os tipos principais de documentos sao fixos, mas o sistema tambem precisa expor a taxonomia no Django Admin para operacao administrativa complementar.

## Decisao

No momento em que este ADR foi escrito, `DocumentType` seria exposto no Django Admin apenas para consulta tecnica e administracao controlada, sem CRUD livre de negocio. A edicao operacional da taxonomia ficaria concentrada em `DocumentSubcategory`.

## Consequencias

### Positivas

- preservou a padronizacao da estrutura principal da arvore naquele momento do projeto;
- reduziu risco inicial de categorias principais duplicadas ou incoerentes;
- manteve o Django Admin aderente ao escopo antigo do produto.

### Negativas

- qualquer mudanca em tipo principal exigiria ajuste controlado por seed/migration ou decisao arquitetural;
- o admin nao serviria como ponto de configuracao livre para o primeiro nivel da taxonomia.

## Regra tecnica decorrente

Esta regra foi superada pela decisao posterior documentada em `ADR-0004`.
