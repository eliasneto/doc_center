# ADR-0002 - Django Admin como backoffice complementar

## Status

Aceito

## Contexto

O produto exige que cadastros, consultas e operacoes administrativas do MVP tambem possam ser executados pelo administrador via Django Admin.

## Decisao

Tratar o Django Admin como canal administrativo oficial e complementar, expondo as entidades centrais do MVP sem substituir as telas de negocio.

## Consequencias

### Positivas

- acelera operacao interna e suporte;
- facilita saneamento e consulta de dados;
- reduz dependencia exclusiva das telas customizadas no inicio do projeto.

### Negativas

- aumenta o risco de divergencia se o admin tiver regras implementadas separadamente;
- exige servicos compartilhados para status, versao e auditoria.

## Regra tecnica decorrente

Todas as acoes de workflow e versionamento disparadas pelo Django Admin devem reutilizar a mesma camada de servicos usada pelas telas do sistema.
