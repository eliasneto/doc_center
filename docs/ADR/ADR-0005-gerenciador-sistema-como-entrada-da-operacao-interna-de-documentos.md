# ADR-0005 - Gerenciador Sistema como entrada da operacao interna de documentos

## Status

Aceito

## Contexto

O `CR-0007` aprovou que o item `Gerenciador Sistema` deixe de ser apenas placeholder e passe a abrir a experiencia interna principal de documentos do MVP, com listagem administrativa e CTA de `Criar documento`.

O dominio de documentos ja existe em `apps/documents`, com models, services, selectors e integracao complementar com Django Admin. A decisao arquitetural agora precisa evitar duplicidade de dominio, rotas confusas e regras de permissao divergentes.

## Decisao

A tela administrativa de documentos do `Gerenciador Sistema` deve ser implementada dentro de `apps/documents`, reaproveitando o dominio existente.

Diretrizes aceitas:

- o item de menu `Gerenciador Sistema` deve apontar para uma rota dedicada de listagem administrativa de documentos;
- a criacao interna deve usar uma rota propria da aplicacao, acionada pelo CTA `Criar documento`;
- `views` ficam responsaveis por orquestracao de request, contexto, autenticacao e template;
- `selectors` ficam responsaveis pela leitura do grid administrativo e dos filtros;
- `services` permanecem como unica fronteira de mutacao e workflow;
- `forms` da aplicacao nao devem reaproveitar automaticamente o formulario do Django Admin quando isso acoplar UX de negocio ao backoffice tecnico;
- `Usuario final` nao acessa essa area; `Operador`, `Analista` e `Administrador` podem acessar a listagem e iniciar criacao; publicacao continua restrita aos papeis ja definidos nos services;
- nenhuma nova entidade de dominio deve ser criada so para representar a tela do gerenciador.

Rotas recomendadas:

- `/app/system-manager/documents/`
- `/app/system-manager/documents/create/`

## Consequencias

### Positivas

- preserva `apps/documents` como fronteira unica do dominio;
- reduz risco de regra duplicada entre app interna e Django Admin;
- deixa `backend_django` e `frontend_layout` com contrato tecnico claro;
- permite evoluir a tela administrativa sem reescrever workflow, versoes e auditoria.

### Negativas

- exige disciplina para nao mover regra de negocio para view ou template;
- cria a necessidade de um formulario proprio da aplicacao, separado do admin;
- aumenta a importancia de testes de permissao por rota e por papel interno.

## Relacao com ADRs anteriores

- complementa `ADR-0001`, detalhando a aplicacao pratica do monolito modular no modulo de documentos;
- mantem a linha de `ADR-0004`, em que o Django Admin continua relevante, mas como canal complementar e nao como unica experiencia interna.
