# INSTALLATION

## Objetivo

Consolidar o passo a passo minimo para subir o DocControl no ambiente atual do projeto.

## Requisitos

- Python 3.12 ou compativel
- Docker Desktop, quando a execucao for via containers
- PowerShell no Windows

## Instalacao local sem Docker

1. Entre na pasta do projeto:

```powershell
cd c:\Projetos\DocControl\docControl
```

2. Crie e ative o ambiente virtual:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Instale as dependencias:

```powershell
python -m pip install -r requirements.txt
```

4. Aplique as migrations:

```powershell
python manage.py migrate
```

5. Suba a aplicacao:

```powershell
python manage.py runserver
```

## Instalacao local com Docker Compose

1. Entre na pasta do projeto:

```powershell
cd c:\Projetos\DocControl\docControl
```

2. Suba o ambiente:

```powershell
docker compose up --build -d
```

3. Se a porta `8092` estiver ocupada, ajuste antes:

```powershell
$env:APP_PORT=8093
docker compose up --build -d
```

## Primeiro acesso

Rotas principais do ambiente local:

- `http://localhost:8092/login/`
- `http://localhost:8092/app/`
- `http://localhost:8092/admin/`

Na primeira migracao de um banco sem administradores, o projeto cria um usuario bootstrap automaticamente.

- usuario padrao: `admin`
- senha padrao: `Admin@123456`

Variaveis opcionais para personalizar o bootstrap:

- `DOCCONTROL_ADMIN_USERNAME`
- `DOCCONTROL_ADMIN_EMAIL`
- `DOCCONTROL_ADMIN_PASSWORD`
- `DOCCONTROL_ADMIN_FULL_NAME`

## Validacao basica apos instalar

```powershell
python manage.py check
python manage.py test apps.accounts apps.taxonomy apps.documents
```

## Observacoes importantes

- O ambiente atual usa SQLite nas settings.
- O container executa `migrate` automaticamente antes do `runserver`.
- O setup atual atende desenvolvimento local e nao deve ser tratado como configuracao de producao.
