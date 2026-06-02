# DATABASE

## Objetivo

Definir a modelagem relacional recomendada para o MVP do DocControl, com foco em documentos, classificacao de documentos, perfis, workflow e versionamento.

## Diretriz geral

- Banco relacional unico.
- PostgreSQL como banco-alvo recomendado.
- SQLite apenas para desenvolvimento inicial local.
- Modelagem orientada a manter coerencia entre tela web e Django Admin.

## Recomendacao critica

Antes da primeira migration funcional do dominio, recomendo adotar um **usuario customizado** via `AUTH_USER_MODEL`. Isso evita o alto custo de trocar o modelo de usuario quando o sistema ja tiver dados, permissoes e relacoes com documentos.

## Entidades recomendadas

### 1. Usuario

Entidade recomendada: `accounts.User`

Campos arquiteturais:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| full_name | varchar | Nome de exibicao |
| email | varchar unico | Pode ser usado no login |
| username | varchar unico | Opcional, conforme estrategia de autenticacao |
| role | varchar | `usuario_final`, `operador`, `analista`, `administrador` |
| is_active | boolean | Ativacao/inativacao logica |
| is_staff | boolean | Necessario para Django Admin |
| is_superuser | boolean | Reservado ao controle tecnico/admin global |
| created_at | datetime | Auditoria |
| updated_at | datetime | Auditoria |

Observacoes:

- no MVP, `role` pode ser um `TextChoices`;
- no futuro, pode conviver com `Group` e permissoes mais granulares.

### 2. Tipo principal de documento

Entidade recomendada: `taxonomy.DocumentType`

Campos:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| code | varchar unico | Ex.: `processos`, `politicas` |
| name | varchar | Nome exibido |
| description | text | Opcional |
| sort_order | int | Ordem da arvore |
| is_active | boolean | Ativo para exibicao |
| is_system | boolean | Indica item originado da carga inicial do sistema |
| created_at | datetime | Auditoria |
| updated_at | datetime | Auditoria |

Observacoes:

- os tipos principais podem nascer com carga inicial por seed/migration de dados;
- no MVP atual, sao administraveis pelo Administrador no Django Admin;
- a carga inicial deve complementar o ambiente sem sobrescrever alteracoes administrativas posteriores.

### 3. Subcategoria de documento

Entidade recomendada: `taxonomy.DocumentSubcategory`

Campos:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| document_type_id | FK | Tipo principal |
| code | varchar | Codigo tecnico |
| name | varchar | Nome exibido |
| description | text | Opcional |
| sort_order | int | Ordem dentro do tipo |
| is_active | boolean | Ativacao/inativacao |
| created_at | datetime | Auditoria |
| updated_at | datetime | Auditoria |

Restricoes:

- `unique(document_type_id, code)`
- `unique(document_type_id, name)`

### 4. Documento

Entidade recomendada: `documents.Document`

Campos:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| title | varchar | Titulo do documento |
| slug | varchar unico | URL amigavel para consulta publica |
| document_type_id | FK | Tipo principal obrigatorio |
| subcategory_id | FK nullable | Subcategoria opcional |
| status | varchar | `rascunho`, `aguardando_aprovacao`, `publicado` |
| current_content | text/HTML | Conteudo em trabalho do documento |
| current_version_major | int nullable | Ultima versao publicada |
| current_version_minor | int nullable | Ultima versao publicada |
| last_published_version_id | FK nullable | Referencia rapida para ultima versao oficial |
| publication_requested_at | datetime nullable | Apoio operacional |
| published_at | datetime nullable | Data da publicacao ativa |
| created_by_id | FK User | Criador |
| updated_by_id | FK User | Ultimo editor |
| created_at | datetime | Auditoria |
| updated_at | datetime | Auditoria |

Observacoes:

- `current_content` representa o conteudo em trabalho;
- as versoes oficiais publicadas ficam em tabela separada;
- se o documento estiver em `Rascunho`, pode conter alteracoes ainda nao publicadas.

### 5. Versao publicada do documento

Entidade recomendada: `documents.DocumentVersion`

Campos:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| document_id | FK | Documento pai |
| version_major | int | Parte maior |
| version_minor | int | Parte menor |
| version_label | varchar | Ex.: `1.0`, `1.1`, `2.0` |
| content_snapshot | text/HTML | Snapshot oficial publicado |
| change_summary | text | Resumo da alteracao |
| is_major_change | boolean | Marca incremento maior |
| published_by_id | FK User | Quem publicou |
| published_at | datetime | Quando publicou |
| created_at | datetime | Auditoria tecnica |

Restricoes:

- `unique(document_id, version_major, version_minor)`
- `unique(document_id, version_label)`

### 6. Evento de workflow

Entidade recomendada: `documents.DocumentWorkflowEvent`

Campos:

| Campo | Tipo sugerido | Observacao |
| --- | --- | --- |
| id | bigint | PK |
| document_id | FK | Documento relacionado |
| action | varchar | Ex.: `create`, `request_publication`, `approve_publication`, `request_unpublish`, `approve_unpublish`, `edit_draft` |
| from_status | varchar nullable | Status anterior |
| to_status | varchar | Status resultante |
| requested_by_id | FK User | Quem iniciou a acao |
| decided_by_id | FK User nullable | Quem aprovou, quando houver |
| note | text | Observacao opcional |
| created_at | datetime | Momento do evento |

Observacoes:

- esta entidade e importante para nao perder a trilha de solicitacao/aprovacao;
- tambem sustenta auditoria no Django Admin.

## Relacionamentos principais

```text
User 1---N Document(created_by)
User 1---N Document(updated_by)
User 1---N DocumentVersion(published_by)
User 1---N DocumentWorkflowEvent(requested_by)
User 1---N DocumentWorkflowEvent(decided_by)

DocumentType 1---N DocumentSubcategory
DocumentType 1---N Document
DocumentSubcategory 1---N Document

Document 1---N DocumentVersion
Document 1---N DocumentWorkflowEvent
Document 1---1 Document.last_published_version (opcional)
```

## Regras de persistencia importantes

### Tipos principais

- persistidos em tabela;
- tratados como classificacao principal do sistema;
- podem ser criados, editados, ativados, inativados e excluidos de forma controlada no admin;
- exclusao deve respeitar integridade de documentos e subcategorias vinculadas.

### Subcategorias

- administraveis pelo Administrador;
- podem ser ativadas/inativadas;
- documentos novos nao devem usar subcategoria inativa.

### Documento x versao

- `Document` guarda o estado atual de trabalho;
- `DocumentVersion` guarda apenas snapshots oficiais publicados;
- nova versao so nasce em publicacao.

### Workflow

- toda mudanca relevante de status deve registrar evento;
- publicar e retirar publicacao devem ser acoes rastreaveis;
- o historico precisa funcionar igualmente para telas e admin.

## Indices recomendados

| Entidade | Indice | Motivo |
| --- | --- | --- |
| User | `(email)` | Login/consulta |
| User | `(role, is_active)` | Listagens administrativas |
| DocumentType | `(code)` unico | Identificacao tecnica |
| DocumentSubcategory | `(document_type_id, is_active, sort_order)` | Montagem da arvore |
| Document | `(status)` | Grid e publicacao |
| Document | `(document_type_id, status)` | Filtro administrativo |
| Document | `(subcategory_id, status)` | Navegacao e filtros |
| Document | `(slug)` unico | Consulta publica |
| Document | `(published_at)` | Ordenacao/listagens |
| DocumentVersion | `(document_id, published_at desc)` | Historico por documento |
| DocumentWorkflowEvent | `(document_id, created_at desc)` | Auditoria |

## Seeds recomendados

O MVP deve nascer com seed de `DocumentType` para os tipos principais oficiais:

1. Processos
2. Politicas
3. Instrucoes de Trabalho
4. Manuais e Sistemas
5. Orientacoes
6. Informacoes Diarias
7. Base de Conhecimento

Tambem recomendo seed inicial das subcategorias previstas no produto, com possibilidade de manutencao posterior via Administrador, sem sobrescrita automatica de configuracoes operacionais ja alteradas.

## Django Admin e banco

Entidades a expor no admin:

- `User`
- `DocumentType`
- `DocumentSubcategory`
- `Document`
- `DocumentVersion`
- `DocumentWorkflowEvent`

Diretriz:

- admin actions nao devem manipular banco diretamente fora das regras do dominio;
- mudancas de status e versao devem passar por servicos compartilhados.
- `DocumentType` e `DocumentSubcategory` devem seguir regras de integridade e permissao do dominio, com bloqueio de exclusao quando houver dependencias;
- o formulario administrativo de `Document` deve filtrar `DocumentSubcategory` pelo `DocumentType` selecionado.

## Decisoes que precisam de validacao tecnica posterior

1. estrategia exata de login: email puro ou username/email;
2. formato do campo de conteudo: texto simples, HTML sanitizado ou editor rich text controlado;
3. estrategia de slug: global unico ou unico por tipo;
4. comportamento ao inativar subcategoria ja vinculada a documentos existentes.

## Proximo agente recomendado

`database_architect`, para validar constraints, indices, seeds, naming e implicacoes de migration antes da implementacao.
