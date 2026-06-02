# DEPLOYMENT

## Objetivo

Documentar a execucao local do DocControl via Docker Compose, respeitando o estado atual da aplicacao.

## Escopo desta entrega

Esta entrega sobe o sistema **localmente** em Docker com:

- container `web` para a aplicacao Django;
- execucao automatica de `migrate` na subida;
- exposicao padrao da aplicacao em `http://localhost:8092`;
- uso do banco **SQLite atual do projeto**, sem alterar a aplicacao.

## Arquivos de infraestrutura

- `Dockerfile`
- `docker-compose.yml`
- `.env.example`
- `docker/entrypoint.sh`

## Como subir localmente

1. Acesse a pasta do projeto:

```powershell
cd c:\Projetos\DocControl\docControl
```

2. Se a porta `8092` estiver ocupada, escolha outra antes de subir:

```powershell
$env:APP_PORT=8093
```

3. Suba o ambiente:

```powershell
docker compose up --build -d
```

4. Acompanhe os logs se quiser validar a inicializacao:

```powershell
docker compose logs -f web
```

## Como acessar

- Aplicacao: `http://localhost:8092`
- Django Admin: `http://localhost:8092/admin/`

Se voce tiver definido `APP_PORT`, substitua `8092` pela porta escolhida.

Credenciais bootstrap atuais do admin:

- usuario: `admin`
- senha: `Admin@123456`

## Comandos uteis

Parar os containers:

```powershell
docker compose down
```

Rebuild completo:

```powershell
docker compose up --build -d
```

Executar comando Django no container:

```powershell
docker compose exec web python manage.py check
docker compose exec web python manage.py test apps.accounts apps.taxonomy apps.documents
```

## Impacto operacional

- O container sobe com `runserver`, adequado para ambiente local.
- As migrations rodam automaticamente a cada subida do container.
- Como a aplicacao ainda esta fixa em SQLite nas settings, o ambiente Docker local usa o mesmo banco do workspace montado.
- O admin bootstrap e os seeds de taxonomia continuam sendo executados pelo ciclo normal de migrations.

## Riscos e limitacoes

- Este setup local **nao representa producao**.
- A arquitetura recomenda PostgreSQL como alvo final, mas isso ainda nao foi conectado nas settings da aplicacao.
- O bind mount do projeto inteiro para `/app` privilegia desenvolvimento local e simplicidade, nao isolamento.
- Se o Docker Desktop estiver parado ou sem permissao de rede para baixar a imagem base, a subida vai falhar.
- Se a porta `8092` ja estiver em uso no host, defina `APP_PORT` com outro valor antes de subir.

## Recomendacao arquitetural

Quando quisermos aproximar homologacao/producao do alvo de arquitetura, o proximo passo recomendado e envolver `software_architect` e `backend_django` para externalizar settings, banco e modo de execucao por ambiente.
