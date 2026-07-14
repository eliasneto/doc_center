# Arquitetura Técnica — DocCenter
_Última atualização: 2026-07-14_

## Resumo da Decisão Arquitetural
Monolito Django com apps internos por domínio (core, accounts, taxonomy, documents, forms, training). Persistência hoje em SQLite; dependências já preveem PostgreSQL e Gunicorn/Whitenoise para produção, mas essa configuração ainda não foi ativada.

## Stack
| Tecnologia | Versão | Papel | Justificativa |
|---|---|---|---|
| Django | >=5.2.8,<6.0 | Framework principal | Já adotado no projeto |
| Django REST Framework | >=3.16,<4.0 | APIs | Já adotado no projeto |
| psycopg[binary] | >=3.2,<4.0 | Driver PostgreSQL | Presente no requirements.txt, ainda não usado em `settings.py` |
| python-decouple | >=3.8,<4.0 | Configuração via variáveis de ambiente | Já em uso em `config/settings.py` |
| gunicorn | >=23.0,<24.0 | Servidor WSGI de produção | Presente no requirements.txt, ainda não usado em `docker/entrypoint.sh` |
| whitenoise | >=6.8,<7.0 | Servir estáticos em produção | Presente no requirements.txt, ainda não registrado em `MIDDLEWARE` |

## Módulos e Responsabilidades
- `apps.core` — funcionalidades transversais.
- `apps.accounts` — usuários, papéis e bootstrap de administrador padrão.
- `apps.taxonomy` — categorização (setores, pastas).
- `apps.documents` — cadastro e edição de documentos.
- `apps.forms` — formulários vinculáveis a documentos.
- `apps.training` — módulo de treinamento.

## Segurança
Gaps identificados em 2026-07-14 (ver Riscos Técnicos): validação de senha fraca, ausência de cookies/HSTS seguros, `fields = "__all__"` em `DocumentAdminForm`, senha padrão de administrador com fallback hardcoded.

## Infraestrutura
- Container único (`Dockerfile` + `docker-compose.yml`), sem separação de serviço de banco de dados.
- `docker/entrypoint.sh` hoje roda `manage.py runserver` (servidor de desenvolvimento) como processo de produção.

## Riscos Técnicos

### RISCO-001 — Servidor de desenvolvimento em produção
**Descrição:** `docker/entrypoint.sh` executa `python manage.py runserver`, embora `gunicorn` já esteja no requirements.txt.
**Impacto:** servidor não é seguro nem apto para carga real; bloqueia produção.
**Feature relacionada:** FEAT-001

### RISCO-002 — Senha padrão de administrador hardcoded
**Descrição:** `apps/accounts/bootstrap.py` cria superusuário com fallback `Admin@123456` se `DOCCONTROL_ADMIN_PASSWORD` não for definida; valor documentado em `.env.example`.
**Impacto:** deploy que esqueça a variável sobe com credencial de admin pública e conhecida.
**Feature relacionada:** FEAT-002

### RISCO-003 — `fields = "__all__"` em ModelForm
**Descrição:** `apps/documents/forms.py:23` (`DocumentAdminForm`) usa `fields = "__all__"`, violação direta da regra de segurança do `CLAUDE.md` (seção 6).
**Impacto:** exposição de campos não previstos do model `Document` via formulário administrativo.
**Feature relacionada:** FEAT-003

### RISCO-004 — Banco de dados SQLite em produção
**Descrição:** `config/settings.py` usa `sqlite3` fixo, apesar de `psycopg` (driver PostgreSQL) estar no requirements.txt.
**Impacto:** sem suporte adequado a concorrência de escrita e alta disponibilidade para uso multiusuário.
**Features relacionadas:** FEAT-004, FEAT-005

### RISCO-005 — Validação de senha fraca
**Descrição:** único validador ativo é `MinimumLengthValidator` com `min_length=4`; faltam `CommonPasswordValidator`, `NumericPasswordValidator`, `UserAttributeSimilarityValidator`.
**Impacto:** contas com senhas fracas ou triviais.
**Feature relacionada:** FEAT-006

### RISCO-006 — Estáticos sem configuração de produção
**Descrição:** ausência de `STATIC_ROOT` e de `whitenoise` no `MIDDLEWARE`; `collectstatic` não é executado no deploy.
**Impacto:** assets estáticos podem não ser servidos corretamente atrás do Gunicorn.
**Feature relacionada:** FEAT-007

### RISCO-007 — Configurações de segurança de produção ausentes
**Descrição:** faltam `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS`.
**Impacto:** cookies e tráfego sem reforço adicional de segurança em produção.
**Feature relacionada:** FEAT-008

### RISCO-008 — Ausência de configuração de logging
**Descrição:** projeto não define `LOGGING` em `settings.py`.
**Impacto:** baixa observabilidade em produção.
**Feature relacionada:** FEAT-009

## Decisões Pendentes
- Confirmar migração definitiva de SQLite para PostgreSQL em produção (RISCO-004).

## Histórico de Alterações
| Data | Alteração | Motivo |
|---|---|---|
| 2026-07-14 | Criação do documento com levantamento inicial de riscos técnicos de prontidão para produção | Avaliação solicitada pelo usuário |
