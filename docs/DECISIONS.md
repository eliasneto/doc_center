# DECISIONS

## D-001 - Arquitetura principal

- Escolha: monolito modular Django.
- Motivo: menor custo operacional com separacao suficiente para crescer sem reescrever.

## D-002 - Estrategia de interface

- Escolha: renderizacao server-side como caminho principal do MVP.
- Motivo: entrega mais rapida, menos complexidade de autenticacao e menor custo de QA.

## D-003 - Backoffice administrativo

- Escolha: Django Admin como canal complementar oficial.
- Motivo: acelerar operacao interna sem substituir as telas de negocio.

## D-004 - Modelagem de dominios

- Escolha: separar `accounts`, `taxonomy` e `documents`, com `core` para base compartilhada.
- Motivo: manter fronteiras claras e evitar um app unico gigante.

## D-005 - Politica de evolucao

- Escolha: nao criar apps reais de Formularios e Academia no MVP.
- Motivo: evitar codigo vazio e complexidade sem valor imediato.

## D-006 - Persistencia

- Escolha: PostgreSQL como banco-alvo; SQLite apenas para bootstrap local.
- Motivo: o sistema exigira consultas, historico e crescimento melhores que o SQLite de referencia.

## D-007 - Versionamento

- Escolha: `Document` guarda estado atual; `DocumentVersion` guarda snapshots oficiais publicados.
- Motivo: respeitar a regra de que rascunho nao gera nova versao publicada.

## D-008 - Workflow

- Escolha: registrar eventos de workflow em entidade propria.
- Motivo: garantir auditoria de solicitacao, aprovacao e retirada de publicacao.

## D-009 - Usuario

- Escolha: custom user model antes da primeira migration funcional.
- Motivo: reduzir risco tecnico futuro na autenticacao e nas relacoes do dominio.

## D-010 - Taxonomia principal no Django Admin

- Escolha: `DocumentType` passa a ser administravel no Django Admin com CRUD controlado e exclusao bloqueada quando houver dependencias.
- Motivo: refletir a decisao de produto do `CR-0003`, reduzindo dependencia de seed tecnico para manutencao operacional da classificacao.

## D-011 - Fonte canonica da versao publicada atual

- Escolha: `Document.last_published_version` e a referencia canonica da versao oficial atual.
- Motivo: evitar duplicidade entre numero de versao no documento e snapshots publicados, mantendo o rotulo da versao derivado da entidade `DocumentVersion`.

## D-012 - Identificacao tecnica da aprovacao pendente

- Escolha: adicionar `pending_action` em `Document` para distinguir aprovacao de publicacao e aprovacao de retirada sem criar novos status de negocio.
- Motivo: eliminar ambiguidade operacional quando o produto usa o mesmo status `Aguardando aprovacao` para dois fluxos diferentes.

## D-013 - Seed inicial de classificacao sem sobrescrita administrativa

- Escolha: manter a carga inicial de tipos principais e subcategorias como bootstrap complementar, sem reaplicar alteracoes a cada `post_migrate`.
- Motivo: preservar configuracoes feitas pelo Administrador apos a criacao inicial do ambiente.

## D-014 - Filtro dependente de subcategoria no Django Admin

- Escolha: o cadastro administrativo de documentos filtra `DocumentSubcategory` pelo `DocumentType` selecionado e inicia sem opcoes enquanto nenhum tipo estiver definido.
- Motivo: prevenir erro operacional antes do salvamento, em vez de depender apenas da validacao final do backend.

## D-015 - Rota do Gerenciador Sistema como entrada da operacao interna

- Escolha: o menu `Gerenciador Sistema` deve apontar para uma rota dedicada da aplicacao em `apps/documents`, recomendada como `/app/system-manager/documents/`.
- Motivo: consolidar a experiencia interna de documentos fora do Django Admin sem criar um dominio paralelo.

## D-016 - Separacao de leitura, mutacao e formulario na tela administrativa

- Escolha: listagem e filtros da tela administrativa devem usar selectors; criacao e transicoes de documento devem usar services; a aplicacao deve ter formularios proprios para a UX de negocio.
- Motivo: evitar que views, templates ou formularios do admin virem a fronteira principal de regra de negocio.

## D-017 - Permissao minima da tela administrativa de documentos

- Escolha: `Usuario final` nao acessa a area; `Operador`, `Analista` e `Administrador` acessam listagem e CTA `Criar documento`; poderes de publicacao continuam restritos aos services ja existentes.
- Motivo: respeitar o produto aprovado em `CR-0007` sem alargar privilegios de workflow por causa da nova tela.

## D-018 - Conteudo canonico do editor rico

- Escolha: o fluxo de criacao e futura edicao deve persistir um unico `content` em HTML canonico, reutilizando `Document.current_content` e `DocumentVersion.content_snapshot`.
- Motivo: evitar duplicidade entre conteudo visual e conteudo HTML, preservando compatibilidade com o workflow e o versionamento ja existentes.

## D-019 - Estrategia de implementacao do editor

- Escolha: manter a tela server-rendered e acoplar um editor rico isolado por JS progressivo apenas ao fluxo de criacao de documentos, sem migrar para SPA.
- Motivo: entregar a UX aprovada na `CR-0008` sem romper a estrategia arquitetural principal do MVP.

## D-020 - Seguranca do modo `HTML avancado`

- Escolha: todo `content` recebido da tela deve passar por sanitizacao backend com allowlist explicita antes de ser salvo ou publicado.
- Motivo: o modo `HTML avancado` amplia flexibilidade de autoria, mas tambem aumenta risco de XSS, markup invalido e divergencia entre o que a UI mostra e o que pode ser publicado.

## D-021 - Politica inicial para imagens no editor

- Escolha: na primeira entrega do editor visual, imagens entram por URL ou referencia controlada; upload binario e biblioteca de midia ficam fora deste recorte.
- Motivo: o projeto ainda nao possui pipeline de armazenamento, validacao e governanca de arquivos para suportar upload interno com seguranca.
