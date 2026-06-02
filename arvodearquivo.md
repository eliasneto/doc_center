# Árvore de Arquivo — DocControl

**Análise da estrutura do projeto e do modelo de organização de documentos por pastas livres.**

*Atualizado em: 2026-05-30 — refatoração da taxonomia para árvore livre de pastas.*

---

## 1. Estrutura Atual do Projeto (Django)

```
docControl/
├── .codex/agents/                  # Configurações dos agentes Claude Code
├── apps/
│   ├── accounts/                   # Usuários, autenticação e perfis
│   ├── core/                       # Modelos base, mixins e utilitários
│   ├── documents/                  # Gestão de documentos e workflow
│   └── taxonomy/                   # Árvore livre de pastas (DocumentFolder)
├── config/                         # Configurações Django (settings, urls, wsgi, asgi)
├── docker/                         # Dockerfile e entrypoint
├── docs/                           # Documentação do projeto
│   ├── ADR/                        # Architecture Decision Records
│   ├── change-requests/            # Requisições de mudança
│   ├── automation/                 # Documentação de automação
│   └── processes/                  # Processos de desenvolvimento
├── scripts/                        # Scripts utilitários (init, relatório AI)
├── static/
│   ├── css/app/ + css/auth/        # Estilos por módulo
│   └── js/app/ + js/auth/          # Scripts por módulo
├── templates/
│   ├── app/layouts/ + pages/ + components/
│   └── auth/pages/ + components/
├── manage.py
├── docker-compose.yml
└── requirements.txt
```

---

## 2. Modelo de Organização — Árvore Livre de Pastas

### Como funciona agora

O sistema usa um único modelo `DocumentFolder` auto-referencial. Cada pasta pode ter uma pasta pai, permitindo criar uma hierarquia de profundidade livre:

```
Pasta raiz
└── Subpasta nível 1
    └── Subpasta nível 2
        └── Subpasta nível 3 (profundidade ilimitada)
```

Um documento é associado a **uma pasta** (ou nenhuma, ficando na raiz sem classificação).

### Modelo de banco

| Campo | Tipo | Observação |
|-------|------|-----------|
| `id` | bigint PK | — |
| `parent` | FK self (nullable) | Nulo = pasta raiz |
| `name` | varchar 150 | Único dentro do mesmo pai |
| `description` | text | Opcional |
| `sort_order` | int | Ordem de exibição |
| `is_active` | bool | Controla visibilidade na árvore |
| `is_system` | bool | Pastas criadas pelo seed inicial |
| `created_at` / `updated_at` | datetime | Auditoria |

### Restrições de unicidade

- Nome único entre pastas do mesmo pai (pai + nome = par único)
- Nome único entre pastas raiz (sem pai)

### Como criar pastas

- Via **Django Admin** → Pastas de documentos → Adicionar pasta
- Ao criar, selecione a "Pasta pai" para criar subpasta
- Deixe "Pasta pai" em branco para criar pasta raiz

---

## 3. Pontos Fortes da Estrutura Atual

| Aspecto | Avaliação |
|---------|-----------|
| Separação de apps Django por domínio | Boa |
| Documentação rica (ADRs, CRs, manuais) | Muito boa |
| Templates com padrão de componentes | Boa |
| Static organizado por módulo | Boa |
| Agentes Claude especializados por função | Excelente |
| `DocumentFolder` auto-referencial — profundidade livre | **Implementado** |

---

## 4. Estrutura de Apps Atual e Futura

```
apps/
├── accounts/           # ✅ Usuários, autenticação, perfis
├── core/               # ✅ Modelos base e mixins
├── documents/          # ✅ CRUD de documentos, workflow, versionamento
├── taxonomy/           # ✅ Árvore livre de pastas (DocumentFolder)
├── notifications/      # ⬜ Futuro — alertas de vencimento e aprovações
├── search/             # ⬜ Futuro — busca full-text por conteúdo
└── access_control/     # ⬜ Futuro — permissões por pasta ou documento
```

---

## 5. Árvore de Documentos — Estrutura Corporativa Sugerida

Esta é a estrutura de pastas recomendada como ponto de partida. O Administrador pode criar, renomear, reordenar ou excluir pastas a qualquer momento, inclusive adicionando subpastas em qualquer nível.

```
Documentos Corporativos/
│
├── 1. PROCESSOS
│   ├── 1.1 Processos Estratégicos
│   │   ├── Planejamento Estratégico
│   │   ├── Gestão de Riscos
│   │   └── Indicadores e KPIs
│   ├── 1.2 Processos Operacionais
│   │   ├── Produção / Operação
│   │   ├── Logística e Supply Chain
│   │   └── Atendimento ao Cliente
│   ├── 1.3 Processos de Suporte
│   │   ├── Recursos Humanos
│   │   ├── Financeiro e Contábil
│   │   ├── Tecnologia da Informação
│   │   └── Compras e Suprimentos
│   └── 1.4 Mapeamentos e Fluxogramas
│       ├── BPMN / Fluxogramas
│       └── Diagramas de Swimlane
│
├── 2. PROJETOS
│   ├── 2.1 Planejamento
│   │   ├── Termo de Abertura (TAP)
│   │   ├── Cronograma
│   │   └── Plano de Projeto
│   ├── 2.2 Gestão e Controle
│   │   ├── Atas de Reunião
│   │   ├── Relatórios de Status
│   │   └── Registro de Riscos e Issues
│   ├── 2.3 Documentação Técnica
│   │   ├── Especificações
│   │   ├── Arquitetura de Solução
│   │   └── Manuais de Implantação
│   └── 2.4 Encerramento
│       ├── Relatório Final
│       └── Lições Aprendidas
│
├── 3. INSTRUÇÃO DE TRABALHO (IT)
│   ├── 3.1 Operacional
│   │   ├── IT — Produção
│   │   ├── IT — Logística
│   │   └── IT — Atendimento
│   ├── 3.2 Técnico / TI
│   │   ├── IT — Infraestrutura
│   │   ├── IT — Sistemas e Software
│   │   └── IT — Segurança da Informação
│   ├── 3.3 Administrativo
│   │   ├── IT — Financeiro
│   │   ├── IT — RH
│   │   └── IT — Compras
│   └── 3.4 Por Sistema / Ferramenta
│       ├── IT — ERP
│       ├── IT — CRM
│       └── IT — Ferramentas de Colaboração
│
├── 4. POLÍTICAS
│   ├── 4.1 Recursos Humanos
│   │   ├── Política de Contratação
│   │   ├── Política de Benefícios
│   │   ├── Código de Conduta
│   │   └── Política de Férias e Afastamentos
│   ├── 4.2 Tecnologia da Informação
│   │   ├── Política de Segurança da Informação
│   │   ├── Política de Uso Aceitável
│   │   ├── Política de Backup e Recuperação
│   │   └── Política de Acesso e Senhas
│   ├── 4.3 Financeiro e Compliance
│   │   ├── Política Financeira
│   │   ├── Política Anticorrupção
│   │   └── Política de Despesas e Reembolsos
│   ├── 4.4 Segurança e Saúde
│   │   ├── Política de SST
│   │   └── Política de Meio Ambiente
│   └── 4.5 Governança Corporativa
│       ├── Código de Ética
│       └── Política de Privacidade (LGPD)
│
└── 5. JURÍDICO
    ├── 5.1 Contratos
    │   ├── Contratos Comerciais (clientes)
    │   ├── Contratos com Fornecedores
    │   ├── Contratos de Trabalho / CLT
    │   └── Contratos de Prestação de Serviço
    ├── 5.2 Atas e Deliberações
    │   ├── Atas de Assembleia
    │   ├── Atas de Reunião de Diretoria
    │   └── Deliberações Societárias
    ├── 5.3 Procurações e Poderes
    │   ├── Procurações Ad Negotia
    │   └── Procurações Ad Judicia
    ├── 5.4 Normas e Regulamentos
    │   ├── Regulamento Interno
    │   ├── Normas Técnicas Aplicáveis
    │   └── Legislação Referenciada
    └── 5.5 Correspondência Oficial
        ├── Notificações Extrajudiciais
        ├── Ofícios e Comunicados Formais
        └── Certidões e Declarações
```

---

## 6. Estrutura de Templates Recomendada

```
templates/
├── app/
│   ├── layouts/
│   │   └── authenticated_base.html
│   ├── pages/
│   │   ├── dashboard_home.html
│   │   ├── documents_tree.html
│   │   ├── document_detail.html          # visualização de um documento
│   │   ├── document_history.html         # histórico de versões
│   │   └── search_results.html           # resultados de busca
│   └── components/
│       ├── sidebar_navigation.html
│       ├── document_tree_explorer.html
│       ├── document_tree_node.html
│       ├── system_manager_documents_*.html
│       └── dashboard_summary.html
├── shared/
│   └── components/
│       ├── breadcrumbs.html              # navegação de localização
│       ├── modal_confirm.html            # modal de confirmação genérico
│       ├── pagination.html               # paginação reutilizável
│       ├── alert_messages.html           # mensagens de sucesso/erro
│       └── empty_state.html             # estado vazio reutilizável
└── auth/
    ├── pages/
    │   └── login_reference.html
    └── components/
        └── login_split_card.html
```

---

## 7. Estrutura de Static Recomendada

```
static/
├── css/
│   ├── app/
│   │   ├── app-shell.css
│   │   ├── documents-tree.css
│   │   └── system-manager-documents.css
│   ├── auth/
│   │   └── login-screen.css
│   └── shared/
│       ├── variables.css                 # tokens de design (cores, fontes, espaçamentos)
│       └── components.css                # estilos de componentes reutilizáveis
└── js/
    ├── app/
    │   ├── app-shell.js
    │   ├── documents-tree.js
    │   └── system-manager-documents.js
    ├── auth/
    │   └── login-screen.js
    └── shared/
        ├── api-client.js                 # utilitário para requisições AJAX
        └── utils.js                      # funções auxiliares compartilhadas
```

---

## 8. Resumo das Ações Recomendadas

### Prioridade Alta (bloqueiam funcionalidades core)
- [ ] Criar app `versioning/` — versionamento de documentos é essencial para GED
- [ ] Criar app `workflows/` — aprovação de documentos antes de publicação
- [ ] Criar app `audit/` — rastreabilidade exigida por compliance e LGPD

### Prioridade Média (qualidade e usabilidade)
- [ ] Criar app `notifications/` — alertas de vencimento e pendências
- [ ] Criar app `search/` — busca full-text por conteúdo
- [ ] Criar `templates/shared/components/` — evitar duplicação de partials
- [ ] Criar `static/css/shared/variables.css` — tokens de design centralizados

### Prioridade Baixa (limpeza e organização)
- [ ] Definir papel do app `core/` ou removê-lo se não houver uso claro
- [ ] Remover `docs/processes/source/` se não for utilizado
- [ ] Criar `static/js/shared/utils.js` para funções comuns entre módulos

---

*Documento gerado em: 2026-05-30*
*Versão: 1.0*
