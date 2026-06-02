# BACKLOG

## Objetivo

Backlog inicial do DocControl a partir do [`PRODUCT_BRIEF.md`](./PRODUCT_BRIEF.md), do change request [`CR-0001`](./change-requests/CR-0001-mvp-documentos-inicial.md), do change request [`CR-0002`](./change-requests/CR-0002-operacao-administrativa-via-django-admin.md), do change request [`CR-0003`](./change-requests/CR-0003-classificacao-dinamica-e-filtro-de-subcategoria.md), do change request [`CR-0004-tela-de-login-com-referencia-visual-aprovada.md`](./change-requests/CR-0004-tela-de-login-com-referencia-visual-aprovada.md), do change request [`CR-0005-tela-principal-autenticada-com-menu-e-painel-inicial.md`](./change-requests/CR-0005-tela-principal-autenticada-com-menu-e-painel-inicial.md), do change request [`CR-0006-arvore-vertical-interativa-no-modulo-documentos.md`](./change-requests/CR-0006-arvore-vertical-interativa-no-modulo-documentos.md), do change request [`CR-0007-tela-de-documentos-no-gerenciador-sistema-com-criacao.md`](./change-requests/CR-0007-tela-de-documentos-no-gerenciador-sistema-com-criacao.md) e do change request [`CR-0008-editor-visual-na-criacao-de-documentos.md`](./change-requests/CR-0008-editor-visual-na-criacao-de-documentos.md).

## Legenda de status

- `Ready`: item pronto para refinamento tecnico e implementacao.
- `Pending decision`: item depende de decisao de produto ainda nao fechada.
- `Future`: item propositalmente reservado para versoes posteriores.

## Backlog do MVP V1 - Documentos

### BG-001 - Acesso

- Epic: Acesso
- Tarefa: Implementar autenticacao com login e senha
- Criterios de aceite: Usuario autenticado acessa o sistema; usuario nao autenticado nao acessa area interna; login redireciona para tela principal autenticada; a entrada acontece por tela dedicada de login.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-001, BR-005, BR-050, BR-051, BR-055

### BG-002 - Administracao

- Epic: Administracao
- Tarefa: Permitir cadastro, edicao e ativacao/inativacao de usuarios
- Criterios de aceite: Admin consegue criar usuario; editar dados basicos; ativar e inativar conta sem exclusao fisica.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-002, BR-008, BR-037

### BG-003 - Permissoes

- Epic: Permissoes
- Tarefa: Implementar matriz minima de acesso por perfil do MVP
- Criterios de aceite: Usuario final acessa apenas consulta publica; Operador cria, edita, solicita publicacao e solicita retirada; Analista publica e aprova retirada; Administrador possui acesso total ao fluxo e funcoes administrativas.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer
- Status: Ready
- Regras relacionadas: BR-003 a BR-008, BR-022 a BR-025

### BG-004 - Classificacao

- Epic: Classificacao
- Tarefa: Implementar classificacao de documentos administravel
- Criterios de aceite: Administrador cria, edita, ativa, inativa e exclui com bloqueio seguro tipos principais e subcategorias; documento exige tipo principal e aceita subcategoria; navegacao publica usa somente estrutura ativa.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-012 a BR-015, BR-037, BR-048, BR-049

### BG-005 - Navegacao

- Epic: Navegacao
- Tarefa: Exibir menu lateral com modulos previstos no produto
- Criterios de aceite: Sistema mostra Documentos, Formularios, Academia Howbe, Gerenciador Sistema e Administrador Sistema dentro da area autenticada; itens futuros aparecem sem funcionalidade ativa no MVP e com estado visual claro de indisponibilidade quando aplicavel.
- Agente responsavel: frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-034, BR-035, BR-057, BR-058, BR-061

### BG-006 - Documentos

- Epic: Documentos
- Tarefa: Criar fluxo de cadastro de documento dentro do sistema
- Criterios de aceite: Usuario interno autorizado informa titulo, tipo principal, conteudo e metadados basicos; o fluxo pode ser iniciado pelo botao `Criar documento` no `Gerenciador Sistema`; documento nasce em `Rascunho`; nao existe importacao externa.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-009, BR-010, BR-011, BR-016, BR-074

### BG-007 - Documentos

- Epic: Documentos
- Tarefa: Implementar versionamento `Maior.Menor` vinculado a publicacao
- Criterios de aceite: Primeira publicacao gera `1.0`; edicoes em rascunho nao geram nova versao publicada; nova publicacao incrementa menor automaticamente; Analista ou Administrador podem promover versao maior manualmente em alteracoes relevantes.
- Agente responsavel: software_architect -> backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-026 a BR-033

### BG-008 - Fluxo editorial

- Epic: Fluxo editorial
- Tarefa: Implementar transicao de status entre `Rascunho`, `Aguardando aprovacao` e `Publicado`
- Criterios de aceite: Operador envia rascunho para aprovacao; Analista ou Administrador publicam; Operador solicita retirada de publicacao; Analista ou Administrador aprovam retorno para `Rascunho`; data de publicacao e registrada ao publicar.
- Agente responsavel: software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-017 a BR-025

### BG-009 - Consulta publica

- Epic: Consulta publica
- Tarefa: Exibir arvore de documentos para usuario final
- Criterios de aceite: Ao entrar em `Documentos`, o sistema exibe uma arvore vertical interativa baseada na classificacao oficial; somente documentos `Publicado` aparecem; documentos em outros status ficam ocultos; a navegacao permite expandir tipo principal, subcategoria e documentos.
- Agente responsavel: frontend_engineer + backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-015, BR-018, BR-019, BR-020, BR-063 a BR-071

### BG-010 - Gerenciador Sistema

- Epic: Gerenciador Sistema
- Tarefa: Exibir tela administrativa de documentos com grid e filtros minimos
- Criterios de aceite: O clique em `Gerenciador Sistema` abre a tela interna de documentos; grid mostra titulo, tipo, status, versao, criador, data de criacao e ultima atualizacao; filtros por status e tipo funcionam.
- Agente responsavel: frontend_engineer + backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-021, BR-072, BR-073, BR-075

### BG-011 - Base futura

- Epic: Base futura
- Tarefa: Reservar estrutura nao funcional para Formularios e Academia Howbe
- Criterios de aceite: Itens futuros existem no menu e/ou estrutura; nenhum comportamento funcional fora do escopo e entregue como pronto no MVP.
- Agente responsavel: software_architect -> frontend_engineer
- Agentes revisores: reviewer
- Status: Ready
- Regras relacionadas: BR-035, BR-038, BR-039, BR-040, BR-041

### BG-012 - Validacao

- Epic: Validacao
- Tarefa: Preparar plano de testes do MVP orientado a regras de negocio
- Criterios de aceite: Casos cobrem login, permissoes por perfil, criacao de documento, status, versionamento, grid administrativo, arvore publica e operacao complementar via Django Admin.
- Agente responsavel: qa_engineer
- Agentes revisores: reviewer
- Status: Concluido
- Regras relacionadas: BR-001 a BR-045

### BG-015 - Backoffice administrativo

- Epic: Backoffice administrativo
- Tarefa: Disponibilizar as entidades do MVP no Django Admin para o Administrador
- Criterios de aceite: Administrador autenticado acessa o Django Admin; entidades centrais do MVP ficam registradas no admin; e possivel consultar, cadastrar, editar, excluir de forma controlada e executar operacoes administrativas compativeis com o fluxo do produto; nomenclatura da interface usa linguagem de negocio; filtros e buscas minimas atendem operacao interna.
- Agente responsavel: software_architect -> backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-042, BR-043, BR-044, BR-045, BR-049

### BG-017 - Cadastro de documentos

- Epic: Cadastro de documentos
- Tarefa: Filtrar subcategorias de acordo com o tipo principal selecionado
- Criterios de aceite: Ao escolher um tipo principal, o sistema exibe apenas subcategorias compativeis; ao trocar o tipo principal, a subcategoria invalida e limpa ou bloqueada; a mesma regra vale para telas da aplicacao e Django Admin.
- Agente responsavel: backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-046, BR-047

### BG-016 - DevOps local

- Epic: DevOps local
- Tarefa: Containerizar e subir o sistema localmente com Docker Compose
- Criterios de aceite: Build local da imagem funciona; container sobe com migrations automaticas; sistema responde em `localhost:8092`; Django Admin fica acessivel em `localhost:8092/admin/`; documentacao operacional local fica registrada.
- Agente responsavel: devops_docker
- Agentes revisores: reviewer
- Status: Concluido
- Regras relacionadas: BR-001, BR-042 a BR-045

### BG-018 - Login

- Epic: Login
- Tarefa: Criar tela de login com referencia visual aprovada
- Criterios de aceite: Tela de login segue a referencia aprovada de produto; layout usa card central com identidade institucional e formulario de autenticacao; campos e CTA tem hierarquia clara; pagina funciona bem em desktop e mobile; a linguagem visual final respeita a identidade do DocControl sem copiar literalmente marcas externas.
- Agente responsavel: frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-050, BR-051, BR-052, BR-053, BR-054

### BG-019 - Layout interno

- Epic: Layout interno
- Tarefa: Criar tela principal autenticada com menu lateral reutilizavel
- Criterios de aceite: Layout interno apresenta menu lateral persistente, area principal de conteudo, identificacao do usuario e acao de logout; a composicao visual segue a referencia aprovada sem copia literal; a estrutura pode ser reaproveitada nas demais paginas internas.
- Agente responsavel: frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-055, BR-056, BR-057, BR-059, BR-062

### BG-020 - Painel inicial

- Epic: Painel inicial
- Tarefa: Entregar dashboard inicial do modulo Documentos na tela principal
- Criterios de aceite: A primeira tela apos login exibe boas-vindas e cards de resumo do modulo de Documentos; o backend fornece dados minimos compativeis com o perfil ou estado vazio coerente; modulos futuros nao quebram a navegacao.
- Agente responsavel: frontend_engineer + backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-055, BR-058, BR-060, BR-061

### BG-021 - Tela de documentos

- Epic: Tela de documentos
- Tarefa: Criar a tela do modulo `Documentos` com arvore vertical moderna e interativa
- Criterios de aceite: O clique no menu `Documentos` abre a tela do modulo; a arvore e vertical, responsiva, expansivel e recolhivel; estados visuais de item ativo, item expansivel e ramo vazio ficam claros; a linguagem visual e coerente com o layout interno do sistema.
- Agente responsavel: frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-063, BR-064, BR-065, BR-066, BR-068, BR-071

### BG-022 - Hierarquia publicada

- Epic: Hierarquia publicada
- Tarefa: Entregar a estrutura hierarquica publicada para a tela de Documentos
- Criterios de aceite: O backend fornece a arvore de tipos principais, subcategorias e documentos publicados; a navegacao suporta tipos sem subcategoria; o frontend consegue abrir um documento ou ramo da arvore sem ambiguidade.
- Agente responsavel: backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Ready
- Regras relacionadas: BR-067, BR-069, BR-070

### BG-023 - Gerenciador Sistema

- Epic: Gerenciador Sistema
- Tarefa: Destacar o botao `Criar documento` na tela administrativa interna
- Criterios de aceite: A tela de documentos do `Gerenciador Sistema` apresenta CTA principal de `Criar documento`; o botao fica visivel em desktop e mobile; a acao leva ao fluxo de cadastro interno sem depender do Django Admin como entrada principal.
- Agente responsavel: frontend_engineer + backend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-006, BR-074

### BG-024 - Editor de documentos

- Epic: Editor de documentos
- Tarefa: Evoluir a tela de criacao para um editor visual rico inspirado na referencia aprovada
- Criterios de aceite: Usuario interno abre `Criar documento` e encontra modo `Visual` ativo por padrao; existe alternancia para `HTML avancado`; a toolbar oferece formatacao basica, titulos, listas, alinhamentos, links, imagens, tabelas e blocos de destaque; a area principal da tela prioriza a autoria do conteudo; a experiencia permanece coerente com o layout autenticado do DocControl.
- Agente responsavel: product_owner_requirements -> software_architect -> backend_engineer + frontend_engineer
- Agentes revisores: reviewer, qa_engineer
- Status: Concluido
- Regras relacionadas: BR-076 a BR-082

## Itens futuros ja identificados

### BG-013 - Formularios

- Epic: Formularios
- Tarefa: Permitir criacao e publicacao de formularios internos
- Criterios de aceite: Formularios sao criados dentro do sistema, publicados e respondidos por usuarios finais.
- Agente responsavel: product_owner_requirements -> software_architect
- Agentes revisores: reviewer, qa_engineer
- Status: Future
- Regras relacionadas: BR-038, BR-039

### BG-014 - Academia

- Epic: Academia
- Tarefa: Permitir cadastro de treinamentos com videos e slides
- Criterios de aceite: Sistema aceita videos em formatos controlados e slides preferencialmente em PDF na primeira fase.
- Agente responsavel: product_owner_requirements -> software_architect
- Agentes revisores: reviewer, qa_engineer
- Status: Future
- Regras relacionadas: BR-040, BR-041

## Pendencias de produto

No momento, nao ha pendencias abertas de produto para o MVP de Documentos. Novas duvidas devem ser registradas como backlog adicional ou change request.

## Execucao de tarefa

### BG-012 - Validacao

- Status atualizado: `Concluido`
- Resultado da execucao: testes automatizados ampliados e reexecutados para validar o fluxo aprovado no `CR-0003`, cobrindo CRUD de tipos principais no Django Admin, bloqueio de exclusao com dependencias, nomenclatura de negocio visivel como `Classificacao de documentos`, filtro dependente de subcategoria por tipo principal, estado inicial do formulario sem tipo selecionado, endpoint de opcoes de subcategoria e preservacao de configuracoes administrativas frente ao seed padrao.
- Arquivos alterados: `apps/taxonomy/tests.py`, `apps/documents/tests.py`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts apps.taxonomy apps.documents`
- Pendencias: nenhum bug funcional encontrado no escopo validado do `CR-0003`; seguem fora desta rodada os testes de telas da aplicacao fora do Django Admin, publicacao com versao maior manual e filtros reais da interface final quando existirem.

### BG-015 - Backoffice administrativo

- Status atualizado: `Concluido`
- Resultado da execucao: Django Admin ajustado para o escopo do `CR-0003`, permitindo CRUD controlado de tipos principais, preservando bloqueio de exclusao com dependencias e adotando nomenclatura de negocio como `Classificacao de documentos`.
- Arquivos alterados: `apps/accounts/*`, `apps/taxonomy/*`, `apps/documents/*`, `config/settings.py`, `docs/DECISIONS.md`, `docs/BACKLOG.md`
- Comandos executados: `manage.py makemigrations accounts taxonomy documents`, `manage.py check`, `manage.py test apps.accounts apps.taxonomy apps.documents`, `manage.py migrate --noinput`
- Pendencias: manter revisao futura das telas da aplicacao fora do Django Admin e garantir nova sincronizacao documental sempre que houver mudanca estrutural relevante.

### BG-017 - Cadastro de documentos

- Status atualizado: `Concluido`
- Resultado da execucao: o cadastro administrativo de documentos passou a filtrar subcategorias conforme o tipo principal selecionado, incluindo estado inicial sem opcoes antes da selecao e endpoint dedicado para carregar apenas opcoes compativeis.
- Arquivos alterados: `apps/documents/forms.py`, `apps/documents/admin.py`, `apps/documents/static/documents/admin/document_admin.js`, `apps/documents/tests.py`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts apps.taxonomy apps.documents`
- Pendencias: replicar a mesma experiencia nas futuras telas da aplicacao fora do Django Admin.

### BG-016 - DevOps local

- Status atualizado: `Concluido`
- Resultado da execucao: ambiente local em Docker Compose padronizado na porta `8092`, com build de imagem Python, startup automatico do Django, execucao de migrations na inicializacao e exposicao do admin em `localhost:8092/admin/`.
- Arquivos alterados: `Dockerfile`, `docker-compose.yml`, `.env.example`, `docker/entrypoint.sh`, `docs/DEPLOYMENT.md`, `docs/BACKLOG.md`
- Comandos executados: `docker compose down`, `docker compose up --build -d`, `docker compose ps`, `docker compose logs --tail=100 web`
- Pendencias: ambiente ainda usa SQLite por limitacao atual das settings; para homologacao/producao alinhadas com a arquitetura, sera necessario externalizar configuracoes e ligar PostgreSQL. Em hosts com a porta `8092` ocupada, a subida local deve usar `APP_PORT` com outro valor.

### BG-018 - Login

- Status atualizado: `Concluido`
- Resultado da execucao: a tela de login reutilizavel foi refinada para manter a divisao visual mais equilibrada entre os paineis, ampliar a area branca do formulario, aliviar o espacamento dos campos, reduzir a escala do bloco `Gestao de Documentos`, estabilizar a mensagem de erro de login e simplificar o CTA para `Entrar`.
- Arquivos alterados: `templates/auth/components/login_split_card.html`, `templates/auth/pages/login_reference.html`, `static/css/auth/login-screen.css`, `static/js/auth/login-screen.js`, `docs/FRONTEND_GUIDE.md`, `apps/accounts/forms.py`, `apps/accounts/views.py`, `apps/accounts/tests.py`, `config/settings.py`, `config/urls.py`, `docs/BACKLOG.md`
- Comandos executados: nenhum nesta rodada de refinamento visual
- Pendencias: manter futura validacao visual por `reviewer` e `qa_tests` quando houver navegacao completa das telas internas.

### BG-019 - Layout interno

- Status atualizado: `Concluido`
- Resultado da execucao: foi criado um shell autenticado reutilizavel para a aplicacao, com sidebar escura persistente, topbar clara, bloco de usuario autenticado, CTA de logout, estados para modulos futuros e uma pagina principal inspirada na referencia aprovada, reinterpretada para a identidade do DocControl.
- Arquivos alterados: `templates/app/layouts/authenticated_base.html`, `templates/app/components/sidebar_navigation.html`, `templates/app/components/dashboard_summary.html`, `templates/app/pages/dashboard_home.html`, `static/css/app/app-shell.css`, `static/js/app/app-shell.js`, `docs/FRONTEND_GUIDE.md`, `docs/BACKLOG.md`
- Comandos executados: nenhum nesta rodada de implementacao visual
- Pendencias: `backend_django` ainda precisa ligar a rota principal autenticada, montar o menu por perfil e substituir os placeholders pelos dados reais do sistema.

### BG-020 - Painel inicial

- Status atualizado: `Concluido`
- Resultado da execucao: o dashboard inicial passou a ser renderizado por uma rota autenticada real do backend, com redirecionamento pos-login para `/app/`, contexto do usuario autenticado, menu principal por perfil, acao de logout e cards preenchidos com contagens reais do modulo de Documentos e da classificacao quando aplicavel.
- Arquivos alterados: `apps/accounts/views.py`, `apps/accounts/tests.py`, `config/settings.py`, `config/urls.py`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts`
- Pendencias: seguem para rodadas futuras a ligacao de links internos reais do menu alem do dashboard inicial, o refinamento de permissao por tela fora do admin e a ampliacao dos indicadores conforme novos modulos entrarem em desenvolvimento.

### BG-021 - Tela de documentos

- Status atualizado: `Concluido`
- Resultado da execucao: foi criada a tela do modulo `Documentos` como extensao do layout autenticado, com arvore vertical interativa, estados de expandir e recolher, destaque de item selecionado, painel complementar de detalhe e estrutura pronta para receber a hierarquia publicada real do backend.
- Arquivos alterados: `templates/app/components/sidebar_navigation.html`, `templates/app/components/document_tree_explorer.html`, `templates/app/components/document_tree_node.html`, `templates/app/pages/documents_tree.html`, `static/css/app/documents-tree.css`, `static/js/app/documents-tree.js`, `docs/FRONTEND_GUIDE.md`, `docs/BACKLOG.md`
- Comandos executados: nenhum nesta rodada de implementacao visual
- Pendencias: `backend_django` ainda precisa criar a rota do modulo `Documentos`, alimentar `document_tree` com dados reais publicados e ligar o menu para abrir a tela de forma funcional.

### BG-006 - Documentos

- Status atualizado: `Concluido`
- Resultado da execucao: o fluxo de cadastro de documento dentro da aplicacao foi implementado com formulario proprio do `Gerenciador Sistema`, validacao de tipo principal e subcategoria, criacao via `documents/services.py` e persistencia inicial em `Rascunho`.
- Arquivos alterados: `apps/documents/forms.py`, `apps/documents/views.py`, `apps/documents/tests.py`, `config/urls.py`, `templates/app/components/system_manager_document_create.html`, `templates/app/components/system_manager_document_form_field.html`, `static/css/app/system-manager-documents.css`, `static/js/app/system-manager-documents.js`, `docs/FRONTEND_GUIDE.md`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts apps.documents apps.taxonomy`
- Pendencias: a troca de tipo principal ainda recarrega a pagina para atualizar subcategorias compativeis; se quisermos UX sem reload, sera necessario endpoint dedicado ou estrategia frontend equivalente.

### BG-010 - Gerenciador Sistema

- Status atualizado: `Concluido`
- Resultado da execucao: o menu `Gerenciador Sistema` passou a abrir uma tela administrativa interna de documentos em `/app/system-manager/documents/`, com filtros minimos por status e tipo principal, grid com campos essenciais do backlog e bloqueio de acesso para `Usuario final`.
- Arquivos alterados: `apps/accounts/views.py`, `apps/accounts/tests.py`, `apps/documents/selectors.py`, `apps/documents/views.py`, `apps/documents/tests.py`, `config/urls.py`, `templates/app/pages/documents_tree.html`, `templates/app/components/system_manager_documents_workspace.html`, `templates/app/components/system_manager_documents_tree_summary.html`, `static/css/app/system-manager-documents.css`, `docs/ARCHITECTURE.md`, `docs/DECISIONS.md`, `docs/ADR/ADR-0005-gerenciador-sistema-como-entrada-da-operacao-interna-de-documentos.md`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts apps.documents apps.taxonomy`
- Pendencias: a listagem ainda nao inclui acoes por linha como editar, visualizar ou disparar etapas de workflow; isso depende de novo recorte funcional.

### BG-023 - Gerenciador Sistema

- Status atualizado: `Concluido`
- Resultado da execucao: a tela administrativa interna ganhou CTA principal de `Criar documento`, com acesso visivel em desktop e mobile, atalho preservando o filtro de tipo principal quando aplicavel e fluxo direcionado para a criacao interna sem depender do Django Admin como entrada principal.
- Arquivos alterados: `apps/documents/views.py`, `templates/app/components/system_manager_documents_workspace.html`, `templates/app/components/system_manager_document_create.html`, `static/css/app/system-manager-documents.css`, `docs/FRONTEND_GUIDE.md`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.accounts apps.documents apps.taxonomy`
- Pendencias: nenhuma pendencia funcional bloqueante dentro do escopo aprovado da CR-0007.

### BG-024 - Editor de documentos

- Status atualizado: `Concluido`
- Resultado da execucao: a tela de criacao do `Gerenciador Sistema` evoluiu para um editor visual rico com modo `Visual` por padrao, alternancia para `HTML avancado`, toolbar de formatacao, insercao de links, imagens por URL, tabelas, blocos de destaque e persistencia de HTML canonico higienizado no backend.
- Arquivos alterados: `apps/documents/forms.py`, `apps/documents/rich_text.py`, `apps/documents/services.py`, `apps/documents/tests.py`, `templates/app/components/system_manager_document_create.html`, `static/css/app/system-manager-documents.css`, `static/js/app/system-manager-documents.js`, `docs/FRONTEND_GUIDE.md`, `docs/BACKLOG.md`
- Comandos executados: `manage.py check`, `manage.py test apps.documents apps.accounts`
- Pendencias: a troca de `Tipo principal` para recarregar subcategorias ainda depende de reload controlado; upload binario de imagem continua fora deste recorte e hoje o editor aceita imagem por URL ou referencia controlada.

## Proximo agente recomendado

`qa_tests`, para validacao funcional e visual do novo editor de documentos. Na sequencia, `reviewer` pode fazer a revisao final da rodada.
