# MANUAL TECNICO

## Objetivo

Registrar a visao tecnica operacional do DocControl no estado atual do repositorio.

## Resumo da solucao

O projeto e um monolito modular em Django com renderizacao server-side, usuario customizado, regras de dominio concentradas em servicos Python e uso complementar do Django Admin como backoffice funcional do MVP.

## Modulos principais

- `apps/accounts`: autenticacao, papeis de usuario, bootstrap de administrador e dashboard autenticado.
- `apps/core`: base compartilhada do projeto.
- `apps/taxonomy`: tipos principais, subcategorias e carga inicial de classificacao.
- `apps/documents`: documentos, workflow editorial, versoes publicadas e eventos de auditoria.

## Rotas implementadas

- `/` via `RootRedirectView`
- `/login/` via `DocControlLoginView`
- `/app/` via `DashboardHomeView`
- `/logout/` via `LogoutView`
- `/admin/` via Django Admin

## Autenticacao e bootstrap

- o projeto usa `AUTH_USER_MODEL = 'accounts.User'`;
- o papel do usuario fica no campo `role`;
- apos `migrate`, o app `accounts` garante a criacao de um administrador quando ainda nao existe nenhum;
- o bootstrap pode ser customizado por variaveis `DOCCONTROL_ADMIN_*`.

## Workflow de documentos

O dominio de documentos trabalha com:

- `Document`
- `DocumentVersion`
- `DocumentWorkflowEvent`

Status disponiveis:

- `rascunho`
- `aguardando_aprovacao`
- `publicado`

Acoes principais implementadas em `apps/documents/services.py`:

- criacao de documento;
- edicao de rascunho;
- solicitacao de publicacao;
- aprovacao de publicacao com versao oficial;
- solicitacao de retirada;
- aprovacao de retirada.

## Classificacao de documentos

- `DocumentType` representa o tipo principal;
- `DocumentSubcategory` representa a subcategoria;
- a carga inicial de classificacao e feita por migration de dados;
- o projeto preserva alteracoes administrativas posteriores e nao reaplica seed por `post_migrate`;
- o formulario administrativo de documentos filtra subcategorias pelo tipo principal selecionado.

## Frontend atual

- o login customizado esta ligado a `templates/auth/pages/login_reference.html`;
- o dashboard autenticado esta ligado a `templates/app/pages/dashboard_home.html`;
- o shell visual e reutilizavel para futuras telas internas;
- a tela `templates/app/pages/documents_tree.html` esta ligada a `DocumentsTreeView` em `/app/documents/`;
- a arvore publicada e montada no backend a partir de `build_published_documents_tree_nodes()`;
- a proxima pendencia funcional e abrir o documento final a partir da arvore.

## Persistencia atual

- banco configurado: SQLite;
- caminho padrao: `BASE_DIR / 'db.sqlite3'`;
- arquitetura alvo documentada: PostgreSQL para ambientes mais proximos de producao.

## Execucao local

Sem Docker:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Com Docker:

```powershell
docker compose up --build -d
```

## Validacao automatizada disponivel

```powershell
python manage.py check
python manage.py test apps.accounts apps.taxonomy apps.documents
```

## Pendencias tecnicas visiveis no estado atual

- ligar a tela do modulo `Documentos` a uma view e rota reais;
- entregar a hierarquia publicada para consumo do frontend de arvore;
- abrir documentos publicados fora do Django Admin;
- evoluir a persistencia para configuracao externa e PostgreSQL quando o projeto sair do bootstrap local.
