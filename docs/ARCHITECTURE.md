# ARCHITECTURE

## Objetivo

Transformar o escopo funcional do DocControl em uma arquitetura tecnica pequena, coerente com Django e pronta para o MVP de Documentos sem overengineering.

## Resumo executivo

A arquitetura recomendada para o DocControl e um **monolito modular em Django**, com renderizacao server-side para o MVP, uso de **Django Admin como backoffice complementar**, banco relacional unico e uma camada leve de servicos para concentrar regras de permissao, workflow e versionamento.

Essa e a menor arquitetura que atende:

- autenticacao e autorizacao por perfil;
- criacao e consulta de documentos;
- workflow simples de aprovacao e retirada de publicacao;
- versionamento com historico publicado;
- arvore publica de navegacao;
- operacao administrativa paralela via Django Admin.

## Opcoes avaliadas

| Opcao | Vantagens | Desvantagens | Veredito |
| --- | --- | --- | --- |
| Monolito Django simples | Menor custo inicial, rapido para entregar | Pode misturar regra de negocio em views/admin se nao houver disciplina | Quase suficiente, mas precisa modularizacao minima |
| Monolito modular Django | Mantem baixo custo operacional e organiza dominios por app/servicos | Exige padrao tecnico claro desde o inicio | **Escolha recomendada** |
| API-first com SPA | Boa separacao frontend/backend | Maior custo de autenticacao, estados, deploy e QA no MVP | Nao recomendada agora |
| Microsservicos | Escalabilidade futura isolada | Custo operacional e cognitivo muito alto para o problema atual | Rejeitada |
| Monolito + workers/eventos desde o inicio | Bom para cargas assincronas futuras | Complexidade desnecessaria no MVP sem jobs relevantes | Adiar |

## Arquitetura recomendada

### Estilo

- Monolito modular Django.
- Renderizacao server-side como estrategia principal para o MVP.
- JavaScript apenas para melhorias pontuais de UX.
- Django Admin ativo desde o inicio como backoffice complementar.
- DRF mantido como dependencia disponivel, mas **nao como fronteira principal** do MVP.

### Principios

- Regras de negocio centralizadas em servicos Python e nao em templates ou no admin.
- Mesma regra de negocio reutilizada por telas web e Django Admin.
- Modelagem preparada para V2 e V3, mas sem criar apps fantasmas agora.
- Auditoria e rastreabilidade como requisitos de primeira classe para documentos.

## Estrutura recomendada de modulos Django

### `apps/core`

Responsabilidades:

- componentes base do projeto;
- mixins, enums compartilhados, utilitarios e convencoes;
- pagina inicial autenticada e composicao do menu principal;
- helpers de auditoria e padroes reutilizaveis.

### `apps/accounts`

Responsabilidades:

- usuario autenticado do sistema;
- papel principal do usuario no MVP (`usuario_final`, `operador`, `analista`, `administrador`);
- regras de acesso para telas internas;
- integracao com Django Admin para gestao de usuarios.

Recomendacao importante:

- adotar **custom user model antes da primeira migration funcional**, para evitar alto custo futuro de migracao do `auth_user`.

### `apps/taxonomy`

Responsabilidades:

- classificacao de documentos com tipos principais e subcategorias;
- seed inicial recomendada de classificacao, sem sobrescrever configuracoes administrativas posteriores;
- tipos principais administraveis;
- subcategorias administraveis;
- ordenacao e ativacao/inativacao da arvore;
- apoio a construcao da navegacao publica.

### `apps/documents`

Responsabilidades:

- cadastro e edicao de documentos;
- conteudo em rascunho;
- workflow de publicacao e retirada;
- versoes publicadas;
- historico de eventos de workflow;
- consultas do grid administrativo e da arvore publica;
- integracao com Django Admin para operacao interna.

### Recorte tecnico do `Gerenciador Sistema`

Para a `CR-0007`, a recomendacao e manter a tela administrativa de documentos dentro de `apps/documents`, sem criar novo app.

Rotas recomendadas:

- `GET /app/system-manager/documents/`
  - nome sugerido: `system-manager-documents`
  - finalidade: tela administrativa interna com grid, filtros minimos e CTA principal.
- `GET /app/system-manager/documents/create/`
  - nome sugerido: `system-manager-document-create`
  - finalidade: exibir formulario de criacao de documento.
- `POST /app/system-manager/documents/create/`
  - nome sugerido: `system-manager-document-create`
  - finalidade: persistir novo documento em `Rascunho` usando a camada de servicos.

Evolucao da `CR-0008`:

- a mesma rota de criacao deve evoluir para um workspace de autoria visual, sem abrir modulo ou endpoint paralelo so para o editor;
- o fluxo continua pertencendo ao `Gerenciador Sistema`, com o mesmo controle de permissao e a mesma regra de nascimento em `Rascunho`.

Diretriz de menu:

- o item `Gerenciador Sistema` deve apontar para `system-manager-documents`;
- o menu nao deve decidir permissao sozinho; a view precisa negar acesso no backend.

Separacao de responsabilidades recomendada:

- `views.py`
  - orquestrar autenticacao, autorizacao, montagem de contexto e escolha de template;
  - chamar selectors para leitura e services para mutacoes;
  - nao deve conter regra de workflow nem consultas ORM complexas.
- `selectors.py`
  - concentrar consultas de leitura da tela administrativa;
  - expor funcoes como listagem filtrada, contadores e opcoes de filtros;
  - retornar read models simples para o template, evitando logica de apresentacao espalhada.
- `services.py`
  - permanecer como fronteira canonica para criar documento, editar rascunho e executar transicoes de workflow;
  - validar permissao por perfil, integridade do tipo principal e da subcategoria, slug e auditoria;
  - nenhuma criacao de documento deve ser salva direto pela view ou form sem passar por service.
- `forms.py`
  - manter `DocumentAdminForm` focado no Django Admin;
  - manter um formulario proprio da aplicacao para `Criar documento`, desacoplado do admin;
  - evoluir o formulario da aplicacao para separar metadados do documento e payload do editor, com `title`, `document_type`, `subcategory`, `editor_mode` e `content`;
  - permitir tambem um form leve de filtros para o grid, sem colocar logica de query no template.
- `templates/app/pages`
  - concentrar a pagina de listagem administrativa e a pagina de criacao;
  - usar componentes reaproveitaveis para toolbar, tabela, filtros, estado vazio e cabecalho da tela.
- `templates/app/components`
  - conter blocos pequenos e reutilizaveis do grid e do formulario;
  - nao deve decidir regra de permissao nem montar dados derivados complexos.

Reaproveitamento do dominio existente:

- reutilizar `Document`, `DocumentVersion`, `DocumentWorkflowEvent` e a classificacao ja existente;
- nao criar modelo paralelo para "documento administrativo" ou "documento do gerenciador";
- reaproveitar `create_document()` como entrada canonica do CTA `Criar documento`;
- separar o selector da arvore publicada do selector administrativo, porque os objetivos de leitura sao diferentes:
  - arvore publica: apenas `Publicado`;
  - gerenciador interno: todos os status visiveis para perfis internos autorizados.

### Recorte tecnico do editor visual (`CR-0008`)

Para a evolucao da tela de criacao, a recomendacao e manter o editor rico como uma capacidade do fluxo ja existente, e nao como um subsistema novo.

Decisoes arquiteturais deste recorte:

- nenhuma entidade nova de dominio deve ser criada apenas para representar o editor;
- `Document.current_content` continua sendo a fonte canonica do rascunho atual;
- `DocumentVersion.content_snapshot` continua sendo a fonte canonica do conteudo publicado em cada versao;
- o payload salvo pela aplicacao deve ser HTML sanitizado e normalizado, independentemente de o usuario ter editado em `Visual` ou `HTML avancado`;
- `Visual` e `HTML avancado` devem ser tratados como dois modos de manipulacao do mesmo campo canonico, e nao como dois conteudos paralelos.

Contrato recomendado de persistencia:

- `content`
  - continua como campo unico de submissao no form;
  - semanticamente passa a representar o HTML canonico do documento;
  - deve aceitar markup suficiente para paragrafos, titulos, listas, alinhamentos, links, tabelas simples, blocos de destaque e imagens por referencia.
- `editor_mode`
  - deve existir no form apenas para a UX da tela;
  - nao deve ser persistido em `Document` nem em `DocumentVersion` no MVP;
  - pode ser reaproveitado para reidratar a interface apos erro de validacao no POST.

Responsabilidades recomendadas por camada:

- `frontend_layout`
  - encapsular a toolbar, a alternancia entre abas e a sincronizacao do editor com o campo submetido;
  - manter o editor restrito a esta tela, sem espalhar dependencia global da biblioteca pela aplicacao inteira.
- `backend_django`
  - continuar recebendo um unico `content` no POST;
  - validar permissao, classificacao e integridade do documento;
  - sanitizar o HTML antes de persistir o rascunho e antes de consolidar snapshots publicados.
- `documents/services.py`
  - permanecer como unica fronteira de mutacao;
  - receber HTML ja montado pela interface, aplicar limpeza backend e salvar o resultado canonico.

Politica inicial para recursos ricos:

- links
  - permitidos no HTML canonico, com validacao e endurecimento de atributos na sanitizacao.
- imagens
  - no primeiro recorte arquitetural, devem entrar por URL ou referencia controlada, sem pipeline de upload binario dentro desta entrega;
  - upload e biblioteca de midia ficam para recorte futuro com armazenamento dedicado.
- tabelas e blocos de destaque
  - devem ser representados como fragmentos HTML permitidos pela allowlist do sanitizador;
  - nao exigem modelos, endpoints ou persistencia estrutural propria no MVP.

Comportamento recomendado da tela:

- `Visual` abre por padrao;
- `HTML avancado` atua como visao alternativa do mesmo conteudo;
- a troca de modo deve sincronizar o mesmo documento em memoria e preservar conteudo;
- a tela continua server-rendered, com JS progressivo especializado apenas na experiencia do editor.

Contrato minimo recomendado para o grid administrativo:

- colunas iniciais:
  - titulo;
  - tipo principal;
  - subcategoria;
  - status;
  - versao publicada atual;
  - criador;
  - data de criacao;
  - ultima atualizacao.
- filtros iniciais:
  - status;
  - tipo principal.
- ordenacao padrao recomendada:
  - `updated_at` decrescente para privilegiar operacao recente.

Permissao recomendada por perfil:

- `Usuario final`
  - sem acesso a `Gerenciador Sistema`;
  - deve receber negacao explicita no backend, mesmo que tente acessar a URL diretamente.
- `Operador`
  - pode acessar a listagem interna;
  - pode usar o CTA `Criar documento`;
  - pode criar rascunho e editar fluxo compativel com seu papel, sem ganhar permissao de publicar.
- `Analista`
  - mesmo acesso do `Operador` na tela administrativa;
  - mantem permissao adicional de publicar e aprovar retirada via services.
- `Administrador`
  - mesmo acesso de `Analista` na tela de negocio;
  - continua com acesso ao Django Admin como canal complementar.

## Modulos que nao devem existir agora

Para evitar codigo vazio e manutencao artificial, **nao recomendo criar apps reais de Formularios e Academia no MVP**. O produto deve reservar esses modulos no menu e na documentacao, mas a implementacao fisica pode ficar para quando houver backlog ativo de V2 e V3.

## Camadas tecnicas recomendadas

### Camada de apresentacao

- Django views + templates para telas do sistema.
- Django Admin para backoffice complementar.
- Formularios Django para validacao de entrada.

### Camada de aplicacao

- servicos por dominio, por exemplo:
  - `accounts/services.py`
  - `taxonomy/services.py`
  - `documents/services.py`
- responsavel por:
  - verificacao de permissoes;
  - transicoes de status;
  - publicacao e retirada;
  - geracao de versoes;
  - regras de uso do Django Admin.

### Camada de dominio

- models Django;
- enums para papel, status, tipo de evento e classificacao de versao;
- policies pequenas e explicitas.

### Camada de infraestrutura

- Django ORM;
- banco relacional unico;
- Django Admin;
- autenticacao padrao do Django;
- armazenamento de estaticos com WhiteNoise no deploy.

## Fluxos principais do MVP

### 1. Criacao de documento

1. Operador, Analista ou Administrador cria o documento.
2. Documento nasce em `Rascunho`.
3. Conteudo atual fica salvo na entidade principal do documento.

### 2. Solicitacao de publicacao

1. Operador envia documento para `Aguardando aprovacao`.
2. Evento de workflow e registrado.
3. Documento ainda nao aparece na arvore publica.

### 3. Publicacao

1. Analista ou Administrador aprova.
2. Documento vai para `Publicado`.
3. Sistema cria uma versao oficial (`1.0`, `1.1`, `2.0`, etc.).
4. Snapshot publicado e persistido no historico.

### 4. Retirada de publicacao

1. Operador solicita retirada.
2. Documento entra em `Aguardando aprovacao`.
3. Analista ou Administrador aprova retirada.
4. Documento volta para `Rascunho`.
5. Documento deixa de aparecer na navegacao publica.

## Estrategia de frontend recomendada

- Django templates como base.
- Layout administrativo com menu lateral unico.
- Paginas do MVP:
  - login;
  - home autenticada;
  - arvore publica de documentos;
  - grid administrativo de documentos;
  - formulario de criacao/edicao de documento;
  - gestao de usuarios;
  - gestao de subcategorias;
  - placeholders visuais de Formularios e Academia.

Recomendacao:

- evitar SPA no MVP;
- usar HTMX ou JS progressivo apenas se realmente simplificar filtros, arvore e acoes de tela;
- manter identidade visual e navegacao consistentes com o admin, sem tentar unificar interfaces a forca.

Para a tela do `Gerenciador Sistema`, a recomendacao e seguir server-side render com JS progressivo apenas para:

- limpar e reaplicar filtros sem recarregar experiencia inteira, se isso for implementado depois;
- confirmar a navegacao do CTA e estados vazios;
- sustentar a experiencia do editor visual sem transformar a pagina em SPA;
- sincronizar toolbar, modo `Visual`, modo `HTML avancado` e o campo HTML submetido ao backend.

## Estrategia de Django Admin

O Django Admin deve ser tratado como **canal administrativo complementar**, nunca como lugar para recriar regra isolada.

Entidades minimas no Admin:

- usuarios;
- tipos principais;
- subcategorias;
- documentos;
- versoes publicadas;
- eventos de workflow.

Regra arquitetural:

- as acoes do admin que mudam status ou publicam documento devem chamar a mesma camada de servicos usada pelas telas do sistema.
- `DocumentType` e `DocumentSubcategory` devem ficar disponiveis ao Administrador com CRUD controlado e bloqueios naturais de integridade.
- a interface administrativa deve usar nomenclatura de negocio, apresentando esse agrupamento como `Classificacao de documentos`.
- o cadastro administrativo de documento deve filtrar subcategorias conforme o tipo principal selecionado para reduzir erro operacional.

## Estrategia de API

O projeto ja possui `djangorestframework` nas dependencias, mas a recomendacao para o MVP e:

- nao abrir uma API publica completa agora;
- usar DRF apenas se surgir necessidade real de endpoints internos para filtros, arvore ou futuras integracoes;
- manter a fronteira principal do sistema nas views server-side.

## Banco e persistencia

Diretriz geral:

- banco relacional unico;
- PostgreSQL como alvo recomendado de arquitetura;
- SQLite aceitavel apenas para bootstrap local, nunca como referencia de producao.

Detalhamento de entidades e relacionamentos em [`DATABASE.md`](./DATABASE.md).

## Seguranca e autorizacao

- autenticacao pelo Django auth;
- autorizacao por papel no MVP;
- papel principal persistido no usuario;
- acesso ao Django Admin restrito a Administrador;
- regras de fluxo validadas no backend, nunca apenas por interface.

Diretriz complementar para `Gerenciador Sistema`:

- esconder o menu para `Usuario final` e negar a rota no backend;
- encapsular a regra de acesso a telas internas de documentos em mixin, policy ou helper unico para evitar drift entre views;
- manter a criacao de documento autorizada apenas para perfis internos, sem bypass por POST manual.

Diretriz complementar para conteudo rico:

- nunca confiar no HTML apenas porque ele veio do modo `Visual`;
- sanitizar no backend todo `content` recebido da tela de criacao ou edicao;
- renderizar o conteudo publicado usando apenas HTML previamente higienizado e testado contra XSS.

## Riscos tecnicos principais

| ID | Risco | Mitigacao |
| --- | --- | --- |
| ARC-RSK-001 | Divergencia entre operacoes das telas e do Django Admin | Centralizar transicoes em servicos compartilhados |
| ARC-RSK-002 | Adotar usuario padrao do Django e depois precisar customizar | Criar custom user antes da primeira modelagem funcional |
| ARC-RSK-003 | Misturar conteudo em rascunho e conteudo publicado sem historico confiavel | Separar documento atual de versoes publicadas e eventos |
| ARC-RSK-004 | Criar apps futuros vazios agora | Adiar Formularios e Academia para quando houver backlog real |
| ARC-RSK-005 | Tentar usar DRF e templates ao mesmo tempo sem necessidade | Definir server-side como caminho principal do MVP |
| ARC-RSK-006 | Duplicar regra de criacao entre tela interna e Django Admin | Reutilizar `documents/services.py` como unica fronteira de mutacao |
| ARC-RSK-007 | Expor o `Gerenciador Sistema` apenas por controle visual do menu | Validar papel na view e nos services, com resposta de acesso negado |
| ARC-RSK-008 | Grid administrativo gerar N+1 e ficar caro ao crescer | Usar selectors com `select_related`, filtros controlados e ordenacao previsivel |
| ARC-RSK-009 | Misturar selector da arvore publicada com listagem administrativa | Manter queries separadas por caso de uso e contrato de leitura |
| ARC-RSK-010 | Perder conteudo ao alternar entre `Visual` e `HTML avancado` | Tratar `content` como HTML canonico unico e sincronizar editor e textarea antes de cada troca |
| ARC-RSK-011 | Permitir XSS ou markup inseguro no modo `HTML avancado` | Aplicar sanitizacao backend com allowlist explicita e testes de seguranca sobre o HTML persistido |
| ARC-RSK-012 | Introduzir upload de imagem sem pipeline de armazenamento e validacao | Restringir a primeira entrega a imagens por URL ou referencia controlada e adiar upload binario |

## Impactos por area

### Backend

- criacao de apps `core`, `accounts`, `taxonomy` e `documents`;
- implementacao de servicos de workflow, permissao e versionamento;
- custom user model desde o inicio;
- sanitizacao do HTML canonico antes de salvar rascunho e antes de publicar snapshots.

### Frontend

- telas server-rendered;
- grid administrativo, arvore publica e formularios internos;
- placeholders visuais para modulos futuros;
- workspace de editor visual com toolbar rica e aba de `HTML avancado`, isolado ao fluxo de criacao e futura edicao.

### Banco

- modelagem relacional para usuarios, classificacao de documentos, documentos, versoes e workflow;
- indices para status, tipo, subcategoria, slug e datas;
- recomendacao de validacao por `database_architect`.

### Deploy

- uma unica aplicacao Django;
- PostgreSQL como banco-alvo;
- WhiteNoise para estaticos;
- sem fila/worker obrigatorios no MVP.

### Testes

- testes de permissao por perfil;
- testes de transicao de status;
- testes de versionamento;
- testes especificos para operacoes via Django Admin.

### Documentacao

- manter arquitetura, banco e ADRs sincronizados;
- atualizar manuais apenas apos implementacao concreta.

### Automacao

- nenhuma automacao externa obrigatoria no MVP;
- jobs, RPA e integracoes devem ficar fora da primeira entrega.

### Processos

- o fluxo editorial do produto precisa ser espelhado em telas e admin;
- UX deve deixar claro quando uma acao e solicitacao e quando e aprovacao.

## Ordem recomendada dos proximos agentes

1. `backend_django`
2. `frontend_layout`
3. `qa_tests`
4. `reviewer`
5. `docs_writer`

## Observacao final

O DocControl nao precisa de microsservicos, mensageria ou uma API-first agora. O ganho real do MVP virá de um monolito modular bem disciplinado, com regras centralizadas no backend e Django Admin tratado como ferramenta administrativa oficial, mas complementar.
