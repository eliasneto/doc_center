# ADR-0006 - Editor visual com HTML canonico na criacao de documentos

## Status

Aceito

## Contexto

O `CR-0008` aprovou a evolucao da tela de `Criar documento` para um editor visual rico, com modos `Visual` e `HTML avancado`.

O dominio atual ja possui `Document.current_content` e `DocumentVersion.content_snapshot` como `TextField`, o que permite armazenar conteudo rico sem introduzir nova modelagem obrigatoria. Ao mesmo tempo, o projeto continua orientado por renderizacao server-side e nao deve migrar para SPA por causa desse requisito.

Era necessario decidir:

- se o editor criaria novos modelos ou estruturas paralelas de conteudo;
- qual seria a representacao canonica persistida;
- como tratar a alternancia entre `Visual` e `HTML avancado`;
- como limitar riscos de seguranca e de escopo, especialmente para imagens.

## Decisao

O fluxo de criacao de documentos deve manter um unico conteudo canonico em HTML sanitizado.

Diretrizes aceitas:

- a tela continua pertencendo a `apps/documents` e reaproveita a mesma rota de criacao do `Gerenciador Sistema`;
- `Document.current_content` continua sendo a fonte canonica do rascunho atual;
- `DocumentVersion.content_snapshot` continua sendo a fonte canonica do conteudo publicado;
- o campo `content` submetido pela aplicacao passa a ser interpretado como HTML canonico;
- `Visual` e `HTML avancado` sao apenas modos de manipulacao do mesmo conteudo, sem persistencia separada;
- `editor_mode` pode existir no form para reidratar a UX, mas nao deve virar atributo de dominio no MVP;
- a interface deve usar JS progressivo especializado para toolbar e alternancia de modo, sem transformar a tela em SPA;
- a persistencia deve aplicar sanitizacao backend com allowlist explicita;
- na primeira entrega, imagens entram por URL ou referencia controlada, sem upload binario ou biblioteca de midia.

## Consequencias

### Positivas

- evita criar novos modelos ou duplicar conteudo bruto e formatado;
- preserva compatibilidade com o workflow e o versionamento ja existentes;
- reduz acoplamento entre escolha visual do editor e o dominio persistido;
- mantem a estrategia principal do projeto em Django server-rendered.

### Negativas

- exige cuidado na conversao entre modo `Visual` e `HTML avancado`;
- torna a sanitizacao backend obrigatoria para evitar XSS e markup invalido;
- adia a experiencia de upload de imagem ate existir pipeline de midia apropriado.

## Relacao com ADRs anteriores

- complementa `ADR-0001`, mantendo o monolito modular e a estrategia server-side;
- complementa `ADR-0005`, aprofundando a arquitetura da rota de criacao do `Gerenciador Sistema` sem criar dominio paralelo.
