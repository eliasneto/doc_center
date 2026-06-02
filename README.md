# DocControl

Sistema interno em Django para gestao de documentos corporativos, com autenticacao, backoffice administrativo no Django Admin, classificacao por tipo principal e subcategoria, workflow editorial e base visual da area autenticada.

## Estado atual

O projeto ja entrega:

- login customizado em `/login/`;
- redirecionamento da raiz para login ou dashboard;
- dashboard autenticado em `/app/` com cards reais do modulo de documentos;
- usuario customizado com papeis de negocio;
- bootstrap automatico de administrador na primeira migracao;
- classificacao de documentos administravel no Django Admin;
- fluxo de documento com `Rascunho`, `Aguardando aprovacao` e `Publicado`;
- versionamento publicado com historico e eventos de workflow;
- ambiente local com Docker Compose usando SQLite.

Neste momento, a operacao funcional do MVP acontece principalmente pelo Django Admin. A area autenticada ja possui a rota `/app/documents/` com a arvore de documentos publicados ligada ao backend.

## Tecnologias

- Python 3.12
- Django 5.2
- SQLite no ambiente atual
- Docker Compose para execucao local
- WhiteNoise, Gunicorn e Django REST Framework ja presentes nas dependencias

## Estrutura principal

```text
docControl/
|- apps/
|  |- accounts/
|  |- core/
|  |- documents/
|  `- taxonomy/
|- config/
|- docs/
|- static/
`- templates/
```

## Como executar

### Opcao 1 - Docker

```powershell
cd c:\Projetos\DocControl\docControl
docker compose up --build -d
```

Acesse:

- aplicacao: `http://localhost:8092/login/`
- dashboard apos login: `http://localhost:8092/app/`
- Django Admin: `http://localhost:8092/admin/`

### Opcao 2 - Ambiente Python local

```powershell
cd c:\Projetos\DocControl\docControl
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## Credenciais bootstrap do administrador

Quando ainda nao existe nenhum administrador, o projeto cria um usuario automaticamente apos `migrate`.

- usuario padrao: `admin`
- senha padrao: `Admin@123456`

Esses valores podem ser sobrescritos por variaveis de ambiente antes da migracao:

- `DOCCONTROL_ADMIN_USERNAME`
- `DOCCONTROL_ADMIN_EMAIL`
- `DOCCONTROL_ADMIN_PASSWORD`
- `DOCCONTROL_ADMIN_FULL_NAME`

## Rotas principais

- `/` redireciona para login ou dashboard
- `/login/` login customizado
- `/app/` painel principal autenticado
- `/logout/` encerramento de sessao
- `/admin/` backoffice administrativo

## Testes uteis

```powershell
python manage.py check
python manage.py test apps.accounts apps.taxonomy apps.documents
```

## Documentacao

- [docs/CURRENT_STATUS.md](./docs/CURRENT_STATUS.md)
- [docs/INSTALLATION.md](./docs/INSTALLATION.md)
- [docs/MANUAL_USUARIO.md](./docs/MANUAL_USUARIO.md)
- [docs/MANUAL_TECNICO.md](./docs/MANUAL_TECNICO.md)
- [docs/ARCHITECTURE.md](./docs/ARCHITECTURE.md)
- [docs/DATABASE.md](./docs/DATABASE.md)
- [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md)
- [docs/FRONTEND_GUIDE.md](./docs/FRONTEND_GUIDE.md)
- [docs/BACKLOG.md](./docs/BACKLOG.md)
- [docs/ROADMAP.md](./docs/ROADMAP.md)
