# FRONTEND GUIDE

## Tela de login reutilizavel

O projeto ja possui uma tela de login reutilizavel ligada ao backend Django.

### Arquivos principais

- `templates/auth/components/login_split_card.html`
- `templates/auth/pages/login_reference.html`
- `static/css/auth/login-screen.css`
- `static/js/auth/login-screen.js`

### Como reutilizar em outro projeto

1. Copiar os arquivos de `templates/auth/`.
2. Copiar os arquivos de `static/css/auth/` e `static/js/auth/`.
3. Ajustar os textos do include ou passar variaveis de contexto.
4. Ligar a rota de login do projeto para usar `auth/pages/login_reference.html`.

### Estrategia adotada

- componente central reutilizavel em template separado;
- pagina wrapper independente do backend especifico;
- CSS isolado com prefixo `dc-auth-` para reduzir conflito;
- JS leve e opcional, sem dependencia de framework;
- integracao real com `DocControlLoginView` e `DocControlAuthenticationForm`.

### Integracao atual no projeto

- rota: `/login/`
- view: `apps.accounts.views.DocControlLoginView`
- redirecionamento apos sucesso: `/app/`

### Observacao importante

No estado atual, o fluxo de login ja esta ligado ao backend e pode ser usado como referencia para futuras telas autenticadas.

## Layout interno autenticado reutilizavel

O projeto tambem possui um shell autenticado reutilizavel ja conectado ao dashboard principal.

### Arquivos principais

- `templates/app/layouts/authenticated_base.html`
- `templates/app/components/sidebar_navigation.html`
- `templates/app/components/dashboard_summary.html`
- `templates/app/pages/dashboard_home.html`
- `static/css/app/app-shell.css`
- `static/js/app/app-shell.js`
- `templates/app/components/document_tree_explorer.html`
- `templates/app/components/document_tree_node.html`
- `templates/app/pages/documents_tree.html`
- `static/css/app/documents-tree.css`
- `static/js/app/documents-tree.js`
- `templates/app/components/system_manager_documents_workspace.html`
- `templates/app/components/system_manager_documents_tree_summary.html`
- `templates/app/components/system_manager_document_create.html`
- `templates/app/components/system_manager_document_form_field.html`
- `static/css/app/system-manager-documents.css`
- `static/js/app/system-manager-documents.js`

### Estrategia adotada

- layout-base autenticado com sidebar, topbar, area de conteudo e rodape;
- pagina inicial separada do layout para facilitar heranca e extensao futura;
- componente de menu lateral isolado para receber contexto dinamico do backend;
- dashboard inicial com cards e paineis ligados a dados reais do backend;
- componente de arvore vertical reutilizavel para o modulo `Documentos`;
- experiencia administrativa do `Gerenciador Sistema` separada em listagem e criacao, reaproveitando o shell autenticado;
- CSS isolado com prefixo `dc-app-` para reduzir conflitos;
- CSS e JS especificos do gerenciador com prefixo `dc-sm-` para filtros, grid administrativo, editor visual e formulario;
- JS leve apenas para toggle da sidebar, navegacao da arvore publicada, atualizacao assincrona de subcategorias e experiencia do editor rico no formulario interno.

### Integracao atual no projeto

- rota autenticada principal: `/app/`
- view: `apps.accounts.views.DashboardHomeView`
- redirecionamento da raiz: `apps.accounts.views.RootRedirectView`
- logout: `/logout/`

### Como reutilizar em outro projeto

1. Copiar `templates/app/`.
2. Copiar `static/css/app/` e `static/js/app/`.
3. Criar uma view autenticada que renderize `app/pages/dashboard_home.html` ou outra pagina que estenda `app/layouts/authenticated_base.html`.
4. Passar o contexto minimo do usuario, status do sistema e menu lateral.
5. Substituir os cards estaticos por dados reais conforme o modulo do projeto.
6. Para o modulo `Documentos`, renderizar `app/pages/documents_tree.html` e alimentar `document_tree`.

### Contexto minimo esperado do backend

- `current_user_name`
- `current_user_role`
- `logout_url`
- `system_status_label`
- `navigation_sections`
- `active_route`
- `dashboard_cards`
- `document_tree`
- `selected_tree_key`
- `system_manager_documents`
- `system_manager_filter_status_options`
- `system_manager_filter_type_options`
- `system_manager_selected_status`
- `system_manager_selected_document_type`
- `system_manager_list_url`
- `system_manager_create_url`
- `system_manager_document_create_form`

### Observacao importante

No estado atual desta rodada, o shell autenticado, o menu principal por perfil e os cards do dashboard ja estao ligados ao backend.

### Integracao atual do modulo `Documentos`

- rota autenticada: `/app/documents/`
- view: `apps.documents.views.DocumentsTreeView`
- fonte de dados: `apps.documents.selectors.build_published_documents_tree_nodes()`
- regra atual: somente documentos publicados entram na arvore

### Integracao atual do `Gerenciador Sistema`

- rota de listagem: `/app/system-manager/documents/`
- rota de criacao: `/app/system-manager/documents/create/`
- rota de leitura interna: `/app/system-manager/documents/<id>/`
- views: `apps.documents.views.SystemManagerDocumentsListView`, `apps.documents.views.SystemManagerDocumentCreateView` e `apps.documents.views.SystemManagerDocumentDetailView`
- experiencia visual: grid administrativo com filtros, CTA `Criar documento`, estado vazio e formulario interno com recarga controlada de subcategorias
- editor atual: modo `Visual` por padrao, alternancia para `HTML avancado`, toolbar com titulos, listas, alinhamentos, modal de link com opcoes `Externo` e `Interno`, imagens por URL, modal de anexo com seletor de arquivo, tabelas e blocos de destaque
- seguranca atual: o HTML submetido pela tela passa por higienizacao backend antes de virar rascunho persistido
- anexo atual: o modal envia o arquivo para a area interna de `media/` e insere no documento um link clicavel para o arquivo salvo
- link interno atual: o modal carrega apenas documentos com status `Publicado` e usa a rota autenticada de leitura interna publicada como destino do hyperlink

### Pendencia conhecida no formulario interno

- o formulario ja atualiza `Subcategoria` sem apagar o conteudo do editor; imagens continuam por URL e anexos binarios passam por upload interno simples para `media/`.
