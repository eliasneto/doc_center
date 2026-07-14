# Checklist — DocCenter
_Última atualização: 2026-07-14_

## Features

### FEAT-001 — Substituir servidor de desenvolvimento por Gunicorn
- **Descrição:** trocar `manage.py runserver` por `gunicorn` em `docker/entrypoint.sh`.
- **Tipo:** devops
- **Status:** ⬜ Pendente
- **Prioridade:** Alta
- **Critérios de aceite:** container sobe via `gunicorn`; healthcheck responde; sem uso de `runserver` na imagem final.
- **Regras relacionadas:** RISCO-001 (architecture.md)
- **Dependências:** nenhuma
- **Tipo de validação:** técnica (critérios da própria tarefa)
- **Pendência atual:** não iniciada.

### FEAT-002 — Remover senha padrão hardcoded do administrador
- **Descrição:** eliminar o fallback `Admin@123456` em `apps/accounts/bootstrap.py`; exigir `DOCCONTROL_ADMIN_PASSWORD` explícita (falhar ou gerar senha aleatória caso ausente).
- **Tipo:** backend-only
- **Status:** 🔍 Aguardando QA
- **Prioridade:** Alta
- **Critérios de aceite:** subida sem a variável não cria admin com senha conhecida; comportamento documentado no `.env.example`.
- **Regras relacionadas:** RISCO-002 (architecture.md), CLAUDE.md seção 6
- **Dependências:** nenhuma
- **Tipo de validação:** QA obrigatório
- **Entrega do Dev:**
  - Removido o fallback fixo; sem `DOCCONTROL_ADMIN_PASSWORD` definida, o administrador padrão não é mais criado (apenas log de aviso, sem senha no log).
  - `.env.example` atualizado para deixar explícito que a variável é obrigatória.
  - Testes de verificação criados e executados isoladamente (arquivo temporário, removido após validar): comportamento com e sem a variável confirmado.
  - **Pendência:** nenhuma.

### QA-002 — Validar remoção da senha padrão
- **Feature relacionada:** FEAT-002
- **Status:** ⬜ Pendente

### FEAT-003 — Corrigir `fields = "__all__"` em `DocumentAdminForm`
- **Descrição:** substituir por lista explícita de campos em `apps/documents/forms.py`.
- **Tipo:** backend-only
- **Status:** 🔍 Aguardando QA
- **Prioridade:** Alta
- **Critérios de aceite:** formulário expõe apenas os campos previstos do model `Document`; sem regressão no fluxo de administração de documentos.
- **Regras relacionadas:** RISCO-003 (architecture.md), CLAUDE.md seção 6
- **Dependências:** nenhuma
- **Tipo de validação:** QA obrigatório
- **Entrega do Dev:**
  - `fields = "__all__"` substituído pela lista explícita de campos já usados nos `fieldsets`/`add_fieldsets` do admin.
  - Campo `last_published_version` (não previsto em nenhum fieldset) deixou de ser exposto pelo formulário.
  - Validado via `manage.py check` e teste isolado que o formulário carrega os campos esperados sem erro.
  - **Pendência:** nenhuma.

### QA-003 — Validar campos do `DocumentAdminForm`
- **Feature relacionada:** FEAT-003
- **Status:** ⬜ Pendente

### FEAT-004 — Provisionar PostgreSQL em produção
- **Descrição:** adicionar serviço de banco PostgreSQL no `docker-compose.yml` (ou infraestrutura equivalente) e variáveis de conexão.
- **Tipo:** devops
- **Status:** ⬜ Pendente
- **Prioridade:** Alta
- **Critérios de aceite:** serviço de banco saudável; variáveis de conexão documentadas no `.env.example`.
- **Regras relacionadas:** RISCO-004 (architecture.md)
- **Dependências:** nenhuma
- **Tipo de validação:** técnica (critérios da própria tarefa)
- **Pendência atual:** não iniciada.

### FEAT-005 — Migrar `DATABASES` do Django para PostgreSQL
- **Descrição:** apontar `config/settings.py` para o backend `postgresql` usando `psycopg`, com credenciais via variáveis de ambiente.
- **Tipo:** backend-only
- **Status:** ⬜ Pendente
- **Prioridade:** Alta
- **Critérios de aceite:** migrações aplicam sem erro no PostgreSQL; dados existentes migrados quando aplicável.
- **Regras relacionadas:** RISCO-004 (architecture.md)
- **Dependências:** FEAT-004
- **Tipo de validação:** QA obrigatório
- **Pendência atual:** não iniciada; bloqueada até FEAT-004.

### QA-005 — Validar migração para PostgreSQL
- **Feature relacionada:** FEAT-005
- **Status:** ⬜ Pendente

### FEAT-006 — Fortalecer validadores de senha
- **Descrição:** adicionar `UserAttributeSimilarityValidator`, `CommonPasswordValidator`, `NumericPasswordValidator` e revisar `min_length` em `AUTH_PASSWORD_VALIDATORS`.
- **Tipo:** backend-only
- **Status:** 🔍 Aguardando QA
- **Prioridade:** Alta
- **Critérios de aceite:** senhas triviais/comuns são rejeitadas no cadastro/troca de senha.
- **Regras relacionadas:** RISCO-005 (architecture.md)
- **Dependências:** nenhuma
- **Tipo de validação:** QA obrigatório
- **Entrega do Dev:**
  - Adicionados `UserAttributeSimilarityValidator`, `CommonPasswordValidator`, `NumericPasswordValidator`; `min_length` elevado de 4 para 8.
  - Texto de ajuda da senha em `UserCreateForm` atualizado para refletir a nova regra.
  - Confirmado que `validate_password` já é chamado em `UserCreateForm`/`UserEditForm` (cadastro e edição de usuário), sem necessidade de alteração adicional.
  - Testes isolados confirmam rejeição de senha curta, numérica e comum, e aceite de senha forte.
  - **Pendência:** nenhuma.

### QA-006 — Validar novos validadores de senha
- **Feature relacionada:** FEAT-006
- **Status:** ⬜ Pendente

### FEAT-007 — Configurar estáticos de produção (STATIC_ROOT + Whitenoise)
- **Descrição:** definir `STATIC_ROOT`, registrar `whitenoise` no `MIDDLEWARE` e executar `collectstatic` no processo de deploy/entrypoint.
- **Tipo:** devops
- **Status:** ⬜ Pendente
- **Prioridade:** Alta
- **Critérios de aceite:** `collectstatic` executado no build/deploy; assets servidos corretamente atrás do Gunicorn.
- **Regras relacionadas:** RISCO-006 (architecture.md)
- **Dependências:** FEAT-001
- **Tipo de validação:** técnica (critérios da própria tarefa)
- **Pendência atual:** não iniciada.

### FEAT-008 — Adicionar configurações de segurança de produção
- **Descrição:** configurar `SECURE_SSL_REDIRECT`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`, `SECURE_HSTS_SECONDS` via variáveis de ambiente em `config/settings.py`.
- **Tipo:** backend-only
- **Status:** 🔍 Aguardando QA
- **Prioridade:** Média
- **Critérios de aceite:** headers e cookies seguros presentes quando `DEBUG=False`; ambiente de desenvolvimento não é afetado.
- **Regras relacionadas:** RISCO-007 (architecture.md)
- **Dependências:** nenhuma
- **Tipo de validação:** QA obrigatório
- **Entrega do Dev:**
  - As 4 configurações adicionadas via `decouple.config`, com padrão `False`/`0` para não afetar o desenvolvimento local.
  - `.env.example` documentado com as novas variáveis.
  - Validado manualmente: valores padrão desativados em dev e ativados corretamente ao definir as variáveis (simulação de produção).
  - **Pendência:** nenhuma.

### QA-008 — Validar configurações de segurança
- **Feature relacionada:** FEAT-008
- **Status:** ⬜ Pendente

### FEAT-009 — Configurar logging de produção
- **Descrição:** adicionar configuração `LOGGING` em `config/settings.py` (handlers, formatters, nível por ambiente).
- **Tipo:** devops
- **Status:** ⬜ Pendente
- **Prioridade:** Média
- **Critérios de aceite:** logs de aplicação e erro visíveis em stdout/arquivo conforme ambiente.
- **Regras relacionadas:** RISCO-008 (architecture.md)
- **Dependências:** nenhuma
- **Tipo de validação:** técnica (critérios da própria tarefa)
- **Pendência atual:** não iniciada.

## Histórico de Alterações
| Data | Alteração |
|---|---|
| 2026-07-14 | Criação do checklist com FEAT-001 a FEAT-009, a partir do levantamento de prontidão para produção |
| 2026-07-14 | FEAT-002, FEAT-003, FEAT-006 e FEAT-008 implementadas pelo Dev e movidas para 🔍 Aguardando QA. FEAT-005 permanece ⬜ Pendente, bloqueada por FEAT-004 (DevOps) |
