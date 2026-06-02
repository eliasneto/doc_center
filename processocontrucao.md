# Processo de Construção — DocControl

Rastreamento regra a regra do que precisa ser construído, em qual fase, e quando foi concluído.

**Legenda de status:**
- `[ ]` — A Fazer
- `[x] — YYYY-MM-DD` — Concluído na data indicada

> Itens marcados com `[x] — anterior` foram concluídos antes da criação deste arquivo. Registre a data real ao revisar se souber.

---

## ⚡ FASE 0 — Estrutura de Módulos e Menu de Navegação *(prioridade — fazer primeiro)*

> Define a estrutura definitiva de módulos do sistema, as regras de acesso por perfil e o conceito de grupos de acesso ao conteúdo.

### Estrutura de módulos definida

| Módulo | Quem vê no menu | Finalidade |
|--------|----------------|-----------|
| **Documentos** | Todos os usuários autenticados | Consultar documentos publicados do seu grupo |
| **Formulário** | Todos os usuários autenticados | Consultar e responder formulários do seu grupo |
| **Treinamento** | Todos os usuários autenticados | Acessar treinamentos disponíveis do seu grupo |
| **Gestão** | Operador, Analista, Administrador | Criar e gerenciar documentos, formulários e treinamentos |
| **Administrador** | Somente Administrador | Usuários, grupos, pastas e configurações do sistema |

### Regra de acesso ao conteúdo por grupos

> Todo conteúdo (documento, formulário, treinamento) pode ser associado a um ou mais grupos.
> Todo usuário pode pertencer a um ou mais grupos.
>
> - **Sem grupo associado** → visível para todos os usuários autenticados
> - **Com grupo(s) associado(s)** → visível apenas para usuários que pertencem a pelo menos um dos grupos

---

### Parte A — Renomear e reorganizar o menu *(concluído)*

- [x] — 2026-05-30 — Renomear "Gerenciador Sistema" → "Gestão" no menu e nos labels internos das views
- [x] — 2026-05-30 — Renomear "Administrador Sistema" → "Administrador" no menu
- [x] — 2026-05-30 — Renomear "Formulários" → "Formulário" e "Academia Howbe" → "Treinamento" no menu

---

### Parte B — Visibilidade por perfil

- [x] — 2026-05-30 — Gestão visível apenas para Operador, Analista e Administrador
- [x] — 2026-05-30 — Administrador visível apenas para Administrador
- [x] — 2026-05-30 — Formulário e Treinamento movidos para seção principal — visível a todos os usuários autenticados
- [x] — 2026-05-30 — Usuário final vê: Documentos + Formulário + Treinamento (filtrados pelo grupo)
- [x] — 2026-05-30 — Operador/Analista veem: Documentos + Formulário + Treinamento + Gestão
- [x] — 2026-05-30 — Administrador vê: Documentos + Formulário + Treinamento + Gestão + Administrador

---

### Parte C — Estrutura interna do módulo Gestão

- [x] — 2026-05-30 — Componente `gestao_subnav.html` com sub-navegação: Documentos | Formulário | Treinamento (todos funcionais)
- [x] — 2026-05-30 — Sub-nav incluída nos templates do Gestão
- [x] — 2026-05-30 — `active_route = "gestao"` destaca o item correto no menu lateral
- [x] — 2026-05-31 — **Landing page `GestaoHomeView`** criada em `/app/gestao/` com 3 cards de criação:
  - **Criar Documento** → `/app/gestao/documentos/criar/` (ícone azul, contador de docs)
  - **Criar Formulário** → `/app/gestao/formularios/criar/` (ícone verde, contador de forms)
  - **Criar Treinamento** → `/app/gestao/treinamentos/criar/` (ícone amarelo, contador de trainings)
- [x] — 2026-05-31 — Atalhos rápidos de listagem (Ver todos: Documentos | Formulários | Treinamentos)
- [x] — 2026-05-31 — Sidebar "Gestão" agora aponta para `/app/gestao/` (landing page)

---

### Parte D — Módulo Administrador (tela própria no sistema)

- [x] — 2026-05-30 — Rota `/app/administrador/` criada com tela de cards (Usuários, Grupos, Pastas, Config. Avançadas)
- [x] — 2026-05-30 — Sub-área **Usuários**: listar (`/app/administrador/usuarios/`), criar e editar com grupos e senha
- [x] — 2026-05-30 — Sub-área **Grupos**: listar (`/app/administrador/grupos/`), criar e editar com membros
- [x] — 2026-05-30 — Sub-área **Configurações avançadas**: link funcional para `/admin/` do Django
- [x] — 2026-05-30 — Acesso bloqueado no backend via `AdminRequiredMixin` — qualquer não-Administrador recebe PermissionDenied
- [ ] — Sub-área **Pastas**: tela de gestão da árvore de pastas de documentos (a fazer — Parte G5)

---

### Parte E — Rotas e placeholders de Formulário e Treinamento

- [x] — 2026-05-30 — Criar rota `/app/formularios/` com tela placeholder para o módulo Formulário
- [x] — 2026-05-30 — Criar rota `/app/treinamentos/` com tela placeholder para o módulo Treinamento
- [x] — 2026-05-30 — Telas exibem estado vazio com mensagem e funcionalidades previstas
- [x] — 2026-05-30 — Estado ativo do menu destaca "Formulário" ou "Treinamento" corretamente

---

### Resumo de prioridade desta fase

| Parte | Status | Esforço | Dependência |
|-------|--------|---------|-------------|
| A — Renomear labels | ✅ Concluído | — | — |
| B — Visibilidade por perfil | ✅ Concluído | — | — |
| C — Sub-navegação do Gestão | ✅ Concluído | — | — |
| D — Módulo Administrador próprio | ✅ Concluído | — | — |
| E — Rotas Formulário/Treinamento | ✅ Concluído | — | — |
| G — Sistema de Grupos | ✅ Concluído | — | — |

---

## ⚡ FASE 0-G — Sistema de Grupos de Acesso *(prioridade — base para tudo)*

> Sem grupos, não é possível controlar o que cada usuário vê em Documentos, Formulário e Treinamento.
> Esta fase deve ser feita antes de implementar os módulos de conteúdo.

### Conceito

- Cada **usuário** pode pertencer a **um ou mais grupos**
- Cada **documento**, **formulário** ou **treinamento** pode ser associado a **zero ou mais grupos**
- Se o conteúdo tem **0 grupos** → visível para todos os usuários autenticados
- Se o conteúdo tem **1 ou mais grupos** → visível apenas para usuários membros de pelo menos um dos grupos
- Grupos são criados e gerenciados pelo **Administrador** no módulo Administrador

### Parte G1 — Modelo de banco: `accounts.ContentGroup`

- [x] — 2026-05-30 — Criar model `ContentGroup` no app `accounts`
- [x] — 2026-05-30 — Campos: `id`, `name` (único), `description`, `is_active`, `created_at`, `updated_at`
- [x] — 2026-05-30 — Campo `name` único no sistema — sem grupos duplicados
- [x] — 2026-05-30 — Índice em `ContentGroup(is_active, name)` para listagens
- [x] — 2026-05-30 — Migration `accounts/0002_contentgroup_user_content_groups.py` criada e aplicada

### Parte G2 — Vínculo usuário ↔ grupo

- [x] — 2026-05-30 — Campo `content_groups` (M2M) adicionado em `accounts.User`
- [x] — 2026-05-30 — Tabela intermediária criada automaticamente pelo Django
- [x] — 2026-05-30 — Migration de alteração criada e aplicada
- [x] — 2026-05-30 — `UserAdmin` exibe e gerencia grupos com `filter_horizontal` e coluna `group_list`

### Parte G3 — Vínculo conteúdo ↔ grupo

- [x] — 2026-05-30 — Campo `access_groups` (M2M) adicionado em `documents.Document`
- [x] — 2026-05-30 — Migration `documents/0002_document_access_groups.py` criada e aplicada
- [x] — 2026-05-31 — Campo `access_groups` adicionado em `forms.Form` ✅
- [x] — 2026-05-31 — Campo `access_groups` adicionado em `training.Training` ✅
- [x] — 2026-05-31 — Campo `sector` (FK nullable) adicionado em `forms.Form` e `training.Training`

### Parte G4 — Lógica de filtro de acesso

- [x] — 2026-05-30 — `filter_by_access_groups(queryset, user)` criado em `accounts/selectors.py`
- [x] — 2026-06-01 — **Regra alterada:** sem grupos = **invisível para todos** (exceto Administrador); com grupos = só membros
- [x] — 2026-06-01 — Administrador: bypass total (vê tudo); Operador/Analista/UsuarioFinal: filtrado por grupos
- [x] — 2026-05-30 — Filtro aplicado no selector `build_published_documents_tree_nodes`
- [x] — 2026-05-31 — Filtro aplicado na listagem de formulários (`build_published_forms_tree_nodes`)
- [x] — 2026-05-31 — Filtro aplicado na listagem de treinamentos (`build_published_trainings_tree_nodes`)

### Parte G5 — Interface de gestão de grupos (módulo Administrador)

- [x] — 2026-05-30 — `ContentGroupAdmin` registrado no Django Admin com contagem de membros
- [x] — 2026-05-30 — Rota `/app/administrador/` criada com tela de cards do módulo Administrador
- [x] — 2026-05-31 — Tela de listagem de grupos em `/app/administrador/grupos/` criada
- [x] — 2026-05-31 — Tela de criação/edição de grupo com: nome, descrição, membros criada
- [x] — 2026-05-31 — Tela de listagem de usuários em `/app/administrador/usuarios/` criada
- [x] — 2026-05-31 — Na tela de usuário: campos grupos (`content_groups`) e setores (`sectors`) visíveis e editáveis

### Parte G6 — Interface de associação de conteúdo a grupos (módulo Gestão)

- [x] — 2026-05-30 — Campo `access_groups` (checkbox múltiplo) adicionado ao `SystemManagerDocumentForm`
- [x] — 2026-05-30 — `create_document` e `update_document_draft` salvam grupos via `.set()`
- [x] — 2026-05-30 — `DocumentAdmin` exibe e gerencia grupos com `filter_horizontal`
- [x] — 2026-05-31 — Campo de grupos adicionado no formulário de criação de formulário
- [x] — 2026-05-31 — Campo de grupos adicionado no formulário de criação de treinamento
- [x] — 2026-06-01 — **Controle de acesso no Gestão:** Analista/Operador vê somente documentos do seu grupo ou que ele criou
- [x] — 2026-06-01 — `list_system_manager_documents(user=)` filtra por `access_groups ∩ user.content_groups` para não-admins
- [x] — 2026-06-01 — Filtro propagado para: listagem, árvore, contador da home, views de edição e visualização

---

## ⚡ FASE 3 — Módulo Formulário *(após FASE 0-G)*

> Gestão cria e publica formulários. Todos os usuários autenticados do grupo podem visualizar e responder.

### Parte 3A — Arquitetura e banco

- [x] — 2026-05-31 — Campo `sector` (FK nullable) adicionado a `Form` — migration `docforms/0002_form_sector.py` aplicada
- [x] — 2026-05-30 — App `apps.forms` criado com `label = "docforms"` (evita conflito com `django.forms`)
- [x] — 2026-05-30 — Model `Form`: title, slug, description, folder, access_groups (M2M), status, allow_multiple_responses, created_by, updated_by
- [x] — 2026-05-30 — Model `FormField`: form, label, field_type (texto/numero/data/selecao_unica/multipla_escolha), is_required, sort_order, options (JSON)
- [x] — 2026-05-30 — Model `FormResponse`: form, responded_by, responded_at, is_complete
- [x] — 2026-05-30 — Model `FormResponseAnswer`: response, field, value
- [x] — 2026-05-30 — Migration `docforms/0001_initial.py` criada e aplicada

### Parte 3B — Gestão de formulários (módulo Gestão)

- [x] — 2026-05-31 — Tela de criação de formulário redesenhada com padrão Speed/Ageis (Tailwind CSS)
- [x] — 2026-05-30 — Rota `/app/gestao/formularios/` — listagem com status, campos, respostas e ações
- [x] — 2026-05-30 — Rota `/app/gestao/formularios/criar/` — criação com editor dinâmico de campos via JavaScript
- [x] — 2026-05-30 — Rota `/app/gestao/formularios/<id>/editar/` — edição de formulário em rascunho
- [x] — 2026-05-30 — Rota `/app/gestao/formularios/<id>/publicar/` — publicar/despublicar formulário
- [x] — 2026-05-30 — Editor de campos: adicionar, reordenar e remover campos com JavaScript
- [x] — 2026-05-30 — Associar formulário a pasta e grupos de acesso
- [x] — 2026-05-30 — Sub-navegação do Gestão atualizada: "Formulario" aponta para `/app/gestao/formularios/`

### Parte 3C — Módulo Formulário (visualização e resposta)

- [x] — 2026-05-30 — Rota `/app/formularios/` — listagem filtrada por grupos do usuário
- [x] — 2026-05-30 — Rota `/app/formularios/<slug>/` — tela de resposta com campos dinâmicos
- [x] — 2026-05-30 — Campos renderizados dinamicamente: texto, número, data, seleção única, múltipla escolha
- [x] — 2026-05-30 — Resposta salva como `FormResponse` + `FormResponseAnswer` por campo
- [x] — 2026-05-30 — Bloqueio de dupla resposta quando `allow_multiple_responses = False`
- [x] — 2026-05-30 — Estado ativo do menu destaca "Formulário" em todas as rotas do módulo

### Parte 3D — Resultados e relatório (módulo Gestão)

- [x] — 2026-05-30 — Rota `/app/gestao/formularios/<id>/respostas/` — listagem de respostas por usuário com todos os campos
- [ ] — Exportação de respostas em CSV (futuro)

---

## ⚡ FASE 4 — Módulo Treinamento *(após FASE 0-G)*

> Gestão cria e publica treinamentos. Todos os usuários autenticados do grupo podem acessar e concluir.

### Parte 4A — Arquitetura e banco

- [x] — 2026-05-31 — Campo `sector` (FK nullable) adicionado a `Training` — migration `training/0002_training_sector.py` aplicada
- [x] — 2026-05-30 — App `apps.training` criado com `label = "training"`
- [x] — 2026-05-30 — Model `Training`: title, slug, description, folder, access_groups (M2M), status, estimated_duration_minutes, created_by, updated_by
- [x] — 2026-05-30 — Model `TrainingModule`: training, title, content_type (texto/video/pdf), content, sort_order
- [x] — 2026-05-30 — Model `TrainingEnrollment`: training, user, enrolled_at, completed_at, progress_percent
- [x] — 2026-05-30 — Model `TrainingModuleCompletion`: enrollment, module, completed_at
- [x] — 2026-05-30 — Migration `training/0001_initial.py` criada e aplicada

### Parte 4B — Gestão de treinamentos (módulo Gestão)

- [x] — 2026-05-30 — Rota `/app/gestao/treinamentos/` — listagem com status, módulos, inscritos e concluintes
- [x] — 2026-05-30 — Rota `/app/gestao/treinamentos/criar/` — criação com editor dinâmico de módulos via JavaScript
- [x] — 2026-05-30 — Rota `/app/gestao/treinamentos/<id>/editar/` — edição de treinamento em rascunho
- [x] — 2026-05-30 — Rota `/app/gestao/treinamentos/<id>/publicar/` — publicar/despublicar
- [x] — 2026-05-30 — Editor de módulos: Texto (textarea HTML), Video (URL com embed automático YouTube/Vimeo), PDF (URL + iframe)
- [x] — 2026-05-30 — Sub-navegação do Gestão atualizada: "Treinamento" aponta para `/app/gestao/treinamentos/`

### Parte 4C — Módulo Treinamento (visualização e progresso)

- [x] — 2026-05-30 — Rota `/app/treinamentos/` — listagem filtrada por grupos com progresso por treinamento
- [x] — 2026-05-30 — Rota `/app/treinamentos/<slug>/` — visão geral com lista de módulos e progresso
- [x] — 2026-05-30 — Rota `/app/treinamentos/<slug>/modulos/<id>/` — leitura de módulo com sidebar de navegação
- [x] — 2026-05-30 — Inscrição automática ao abrir o primeiro módulo (`enroll_user`)
- [x] — 2026-05-30 — Botão "Concluir e continuar" marca módulo e avança para o próximo
- [x] — 2026-05-30 — Progresso calculado automaticamente (concluídos / total * 100)
- [x] — 2026-05-30 — Estado ativo do menu destaca "Treinamento" em todas as rotas do módulo

### Parte 4D — Acompanhamento (módulo Gestão)

- [x] — 2026-05-30 — Rota `/app/gestao/treinamentos/<id>/progresso/` — total inscritos, concluintes, progresso médio
- [x] — 2026-05-30 — Tabela com conclusão de cada módulo por usuário
- [ ] — Exportação de progresso em CSV (futuro)

---

## ⚡ FASE 7 — Redesign Visual — Padrão Speed/Ageis *(migração de identidade visual completa)*

> O sistema atual usa CSS customizado com paleta azul/navy.
> Esta fase migra toda a interface para o padrão Speed/Ageis:
> **Tailwind CSS** + **Lucide Icons** + **Plus Jakarta Sans** + sidebar preta com acento amarelo.
>
> **Fonte de referência:** design system documentado em `componentes.md`, `cores-e-tipografia.md`, `layout.md` e `integracao.md`.

---

### Identidade visual a adotar

| Elemento | Atual (DocControl) | Novo (Speed/Ageis) |
|----------|-------------------|-------------------|
| Framework CSS | CSS customizado (~2.500 linhas) | Tailwind CSS (CDN) |
| Font | Barlow + Space Grotesk | Plus Jakarta Sans (300–800) |
| Ícones | CSS + Unicode | Lucide Icons (CDN) |
| Cor primária de ação | Azul `#4f7cff` | Amarelo `#FFC107` |
| Sidebar | Cinza escuro `#111214` | Preto `#0F0F0F` |
| Item ativo no menu | Fundo azul suave | Borda esquerda amarela + fundo `rgba(255,193,7,0.1)` |
| Cards | Border-radius 1rem, borda sutil | `rounded-[2rem]`, `shadow-sm`, `border-gray-100` |
| Botões primários | Fundo azul | Amarelo, `uppercase italic font-black` |
| Inputs | Focus ring azul | Focus ring amarelo (`ring-ageis-yellow`) |
| Background geral | `#f3f6fc` | `#F8F9FA` |
| Login | Dois painéis customizados | Esquerdo preto (branding) + direito claro (formulário) |

---

### Parte 7A — Setup das dependências (base de tudo)

- [x] — 2026-05-31 — Tailwind CSS CDN adicionado ao `login_reference.html` com cores `ageis-black` e `ageis-yellow`
- [x] — 2026-05-31 — Plus Jakarta Sans adicionado à tela de login
- [x] — 2026-05-31 — Lucide Icons CDN adicionado à tela de login
- [x] — 2026-05-31 — Tailwind CSS CDN adicionado ao `authenticated_base.html` com `preflight: false`
- [x] — 2026-05-31 — Cores `ageis-black` e `ageis-yellow` configuradas no template autenticado
- [x] — 2026-05-31 — Plus Jakarta Sans adicionado ao template autenticado
- [x] — 2026-05-31 — Lucide Icons CDN + `lucide.createIcons()` adicionados ao template autenticado
- [x] — 2026-05-31 — CSS global da sidebar: scrollbar, `.sidebar-link-active`, toggle, overlay mobile

---

### Parte 7B — Redesign do Layout Base e Sidebar ✅ Concluído

- [x] — 2026-05-31 — `authenticated_base.html` reescrito com `<aside id="sidebar">` + `<div id="main-wrapper" class="md:ml-64">`
- [x] — 2026-05-31 — Sidebar: `bg-ageis-black w-64 fixed top-0 left-0 z-50 -translate-x-full md:translate-x-0`
- [x] — 2026-05-31 — Barra de logos (howBE / speed / DC) + "Central Documentos" + subtítulo amarelo
- [x] — 2026-05-31 — Links: `text-gray-400 hover:bg-white/5 hover:text-white rounded-xl`
- [x] — 2026-05-31 — Item ativo: `sidebar-link-active` — `bg-ageis-yellow/10 text-ageis-yellow border-l-4 border-ageis-yellow`
- [x] — 2026-05-31 — Ícones Lucide em cada item (layout-dashboard, file-text, clipboard-list, graduation-cap, settings-2, shield-check)
- [x] — 2026-05-31 — Card do usuário: avatar gradiente amarelo→laranja, nome, badge de cargo, botão de logout vermelho
- [x] — 2026-05-31 — Botão de colapso desktop: círculo → aba lateral, ícone gira 180°, estado salvo no localStorage
- [x] — 2026-05-31 — Overlay mobile `bg-black/60 backdrop-blur-sm` com toggle mobile
- [x] — 2026-05-31 — Scrollbar sidebar customizada 4px, thumb `#2d2d2d`
- [x] — 2026-05-31 — `font-style: normal` em todos os itens do menu (removido italic herdado do CSS legado)

---

### Parte 7C — Redesign do Header ✅ Concluído

- [x] — 2026-05-31 — Header: `sticky top-0 z-30 bg-white/80 backdrop-blur-md border-b border-gray-200`
- [x] — 2026-05-31 — Hambúrguer mobile com Lucide `menu`
- [x] — 2026-05-31 — Breadcrumb: `Central Documentos / Nome da tela` em `uppercase tracking-widest`
- [x] — 2026-05-31 — Badge de status do sistema: dot `animate-pulse` verde + texto "Sistema Online"
- [x] — 2026-05-31 — Avatar com inicial do usuário em círculo amarelo no canto direito

---

### Parte 7D — Redesign da Tela de Login ✅ Concluído

- [x] — 2026-05-31 — Layout dois painéis: esquerdo escuro `bg-brand-black` + direito claro `bg-[#F8F9FA]`
- [x] — 2026-05-31 — Painel esquerdo: título `text-6xl font-black italic` com "Control" em amarelo, status "online" com dot verde pulsante, círculos decorativos no fundo
- [x] — 2026-05-31 — Painel direito: card `bg-white p-8 rounded-[2rem] shadow-sm border border-gray-100`
- [x] — 2026-05-31 — Inputs com `.login-input` — focus ring amarelo via `box-shadow: 0 0 0 3px rgba(255,193,7,0.25)`
- [x] — 2026-05-31 — Widget attrs do `DocControlAuthenticationForm` atualizados com classes Tailwind
- [x] — 2026-05-31 — Botão submit: `bg-brand-yellow text-black font-black py-4 rounded-2xl uppercase italic`
- [x] — 2026-05-31 — Erro: ícone SVG inline + `bg-red-50 border-red-100 rounded-2xl` + animação `shake`
- [x] — 2026-05-31 — Logo "DocControl" em texto visível em mobile acima do card
- [x] — 2026-05-31 — `login_reference.html` usa Tailwind CDN + Plus Jakarta Sans + cores custom configuradas

---

### Parte 7E — Redesign dos Componentes Globais

- [ ] — **Botão primário**: `bg-ageis-yellow text-black font-black py-3 px-6 rounded-2xl uppercase italic hover:opacity-90`
- [ ] — **Botão secundário**: `bg-ageis-black text-ageis-yellow font-black py-3 px-6 rounded-2xl uppercase italic hover:opacity-90`
- [ ] — **Botão neutro** (cancelar): `bg-gray-50 text-gray-500 font-semibold py-3 px-5 rounded-xl hover:bg-gray-100`
- [ ] — **Botão destrutivo**: `bg-red-50 text-red-600 font-semibold py-3 px-5 rounded-xl hover:bg-red-100 border border-red-100`
- [ ] — **Card padrão**: `bg-white p-6 rounded-[2rem] shadow-sm border border-gray-100`
- [ ] — **Card com hover**: `+ hover:shadow-2xl transition-all duration-200 cursor-pointer`
- [ ] — **Card de métrica**: eyebrow `text-[10px] font-black uppercase text-gray-400 tracking-widest` + número `text-3xl font-black`
- [ ] — **Inputs**: `p-4 bg-gray-50 border border-gray-100 rounded-2xl focus:ring-2 focus:ring-ageis-yellow`
- [ ] — **Labels de formulário**: `text-[10px] font-black uppercase text-gray-400 tracking-widest`
- [ ] — **Badges de status**: verde `bg-green-50 text-green-700 border-green-100 rounded-full px-3 py-1 text-xs font-semibold`
- [ ] — **Tabelas**: `bg-white rounded-[2rem] shadow-sm border border-gray-100` + header `text-[10px] font-black uppercase text-gray-400 tracking-widest`
- [ ] — **Alertas inline**: ícone Lucide + texto + fundo colorido por tipo (sucesso/erro/aviso)
- [ ] — **Modais**: overlay `bg-black/60 backdrop-blur-sm` + card `rounded-[2rem]` + footer com botões

---

### Parte 7F — Redesign do Dashboard (tela principal autenticada)

- [ ] — Hero do dashboard: título `text-2xl font-black italic tracking-tight`
- [ ] — Cards de métrica seguindo o padrão `rounded-[2rem] shadow-sm`
- [ ] — Background da área de conteúdo: `bg-[#F8F9FA]`
- [ ] — Padding do main: `p-6 md:p-10` com `max-w-7xl mx-auto`

---

### Parte 7G — Redesign do Módulo Documentos (Árvore Pública)

- [ ] — Painel da árvore: `bg-white rounded-[2rem] shadow-sm border border-gray-100`
- [ ] — Header do painel: label `text-[10px] font-black uppercase text-gray-400 tracking-widest` + título `font-black`
- [ ] — Nós da árvore (pastas): hover `bg-gray-50 rounded-xl`, selecionado `bg-ageis-yellow/10 text-ageis-black border-l-2 border-ageis-yellow`
- [ ] — Nós da árvore (documentos): ícone Lucide `file-text` + versão em `text-[10px] font-mono text-gray-400`
- [ ] — Badge de contagem: `bg-gray-100 text-gray-500 rounded-full text-[10px] font-black`
- [ ] — Substituir ícones CSS (`▤`, `▪`) por Lucide Icons (`folder`, `folder-open`, `file-text`)

---

### Parte 7H — Redesign do Módulo Gestão (Gerenciador de Documentos)

- [ ] — Sub-navegação do Gestão: abas com borda inferior amarela no item ativo
- [ ] — Tabela de documentos: `bg-white rounded-[2rem]` + header Tailwind + rows `hover:bg-gray-50`
- [ ] — Status pills: verde/amarelo/azul usando classes Tailwind de status
- [ ] — CTA "Criar documento": `bg-ageis-yellow text-black font-black uppercase italic rounded-2xl`
- [ ] — Filtros: inputs e selects com o padrão `rounded-2xl bg-gray-50 border-gray-100`
- [ ] — Editor de documentos: manter o editor rico atual; ajustar apenas o wrapper e botões para o novo padrão

---

### Parte 7I — Redesign do Módulo Administrador

- [ ] — Cards da home do Administrador: `bg-white rounded-[2rem] shadow-sm hover:shadow-2xl` com ícones Lucide
- [ ] — Tabelas de Usuários e Grupos: padrão Tailwind `rounded-[2rem]`
- [ ] — Formulários de criação/edição: inputs e labels no padrão Speed/Ageis
- [ ] — Botões de ação (salvar, cancelar, excluir): usar classes Tailwind de cada tipo

---

### Parte 7J — Redesign dos Módulos Formulário e Treinamento

- [ ] — Grid de cards (listagem de formulários/treinamentos): `grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4`
- [ ] — Card de formulário/treinamento: `bg-white rounded-[2rem] shadow-sm hover:shadow-2xl`
- [ ] — Barra de progresso do treinamento: `bg-ageis-yellow rounded-full h-1.5`
- [ ] — Tela de resposta de formulário: campos com padrão Tailwind, botão submit amarelo
- [ ] — Leitor de módulo de treinamento: sidebar com links `rounded-xl hover:bg-gray-50`, conteúdo com tipografia `text-gray-800`
- [ ] — Botão "Concluir e continuar": `bg-ageis-yellow text-black font-black uppercase italic`

---

### Parte 7K — Limpeza dos CSS Customizados Antigos

- [ ] — Avaliar o que do `app-shell.css` ainda é necessário após a migração para Tailwind
- [ ] — Avaliar o que do `modules.css` ainda é necessário
- [ ] — Manter `system-manager-documents.css` enquanto o editor rico precisar dos estilos específicos
- [ ] — Manter `documents-tree.css` enquanto o JS da árvore precisar das classes existentes
- [ ] — Remover CSS órfão (classes que não são mais usadas em nenhum template)
- [ ] — Documentar em ADR a decisão de migração para Tailwind

---

### Ordem de implementação recomendada

| Prioridade | Parte | Motivo |
|-----------|-------|--------|
| 1 | **7A** — Setup | Bloqueia tudo o mais |
| 2 | **7C** — Login | Primeira impressão do sistema |
| 3 | **7B** — Layout + Sidebar | Estrutura que todas as páginas usam |
| 4 | **7D** — Header | Complementa o layout base |
| 5 | **7E** — Componentes globais | Usados em todas as páginas |
| 6 | **7F** — Dashboard | Tela inicial |
| 7 | **7G** — Documentos | Módulo principal do produto |
| 8 | **7H** — Gestão | Interface interna |
| 9 | **7I** — Administrador | Módulo de configuração |
| 10 | **7J** — Forms + Training | Módulos de conteúdo |
| 11 | **7K** — Limpeza | Após validação visual completa |

---

## ⚡ FASE 8 — Camada de Setor na Árvore de Documentos *(próxima fase prioritária)*

> Adiciona uma camada organizacional **Setor** acima da árvore de pastas existente.
> Um Setor representa uma área da empresa (ex.: TI, Administração, Financeiro, RH).
> Cada documento pertence a um Setor. Usuários internos têm permissão de criação apenas para os Setores aos quais foram associados.

### Conceito e regras

| Regra | Descrição |
|-------|-----------|
| Todo documento pertence a um Setor | FK obrigatória de `Document` para `Sector` |
| A árvore pública exibe Setor como nível raiz | Setor → Pasta → Subpasta → Documento |
| Usuário só cria documentos nos seus Setores | M2M `User.sectors` controla onde pode criar/editar |
| Administrador cria em todos os Setores | Sem restrição por setor para perfil Administrador |
| Analista e Operador criam apenas nos Setores permitidos | Validação no service `create_document` |
| Setor é diferente de Grupo de Acesso | Grupo controla quem **vê** (leitura); Setor controla quem **cria** (escrita) |
| Um documento pode ter um Setor e múltiplos Grupos | As duas dimensões coexistem e são independentes |

**Exemplo prático:**
> Elias é do TI. Tem `sectors = [TI, Administração]`. Pode criar documentos para TI e Administração, mas não para RH. Os usuários finais do grupo "TI" veem os documentos publicados do setor TI.

---

### Parte 8A — Modelo de banco: `accounts.Sector` ✅ Concluído

- [x] — 2026-05-31 — Model `Sector` criado em `accounts/models.py` (name único, description, is_active, sort_order)
- [x] — 2026-05-31 — Campo `sectors` (M2M) adicionado em `accounts.User` → `Sector`
- [x] — 2026-05-31 — Campo `sector` (FK nullable) adicionado em `documents.Document` → `Sector`
- [x] — 2026-05-31 — Índice `documents_sector_status_idx` em `Document(sector, status)`
- [x] — 2026-05-31 — Migration `accounts/0003_sector_user_sectors.py` criada e aplicada
- [x] — 2026-05-31 — Migration `documents/0003_document_sector_...idx.py` criada e aplicada
- [x] — 2026-05-31 — Seed `accounts/0004_seed_default_sectors.py` criado e aplicado com 7 setores: TI, Administração, Financeiro, RH, Operações, Jurídico, Comercial
- [x] — 2026-05-31 — `SectorAdmin` registrado no Django Admin com contagem de membros
- [x] — 2026-05-31 — `UserAdmin` atualizado com campo `sectors` (filter_horizontal)
- [x] — 2026-05-31 — `DocumentAdmin` atualizado com campo `sector` nos fieldsets e filtros

### Parte 8B — Regras de permissão por Setor (services) ✅ Concluído

- [x] — 2026-05-31 — `get_user_allowed_sectors(user)` criado em `accounts/selectors.py` — Admin vê todos; Operador/Analista veem apenas os seus
- [x] — 2026-05-31 — `user_can_write_to_sector(user, sector)` criado — retorna bool sem lançar exceção
- [x] — 2026-05-31 — `_ensure_sector_permission(user, sector)` criado em `documents/services.py` — lança `PermissionDenied` com mensagem clara
- [x] — 2026-05-31 — `create_document` recebe `sector=` e valida permissão antes de salvar
- [x] — 2026-05-31 — `update_document_draft` recebe `sector=` e valida permissão antes de salvar
- [x] — 2026-05-31 — `SystemManagerDocumentForm` recebe `user=` e filtra dropdown de setores pelo `get_user_allowed_sectors`
- [x] — 2026-05-31 — `SystemManagerDocumentCreateView.get_form_kwargs` passa `user=request.user` ao form
- [x] — 2026-05-31 — `DocumentAdmin.save_model` passa `sector` para create/update services
- [x] — 2026-05-31 — `list_system_manager_documents` aceita `sector_id` como filtro opcional
- [x] — 2026-05-31 — `serialize_system_manager_documents` inclui `sector_name` nos dados serializados

### Parte 8C — Árvore pública com Setor como nível raiz ✅ Concluído

- [x] — 2026-05-31 — Nova estrutura da árvore: `Setor → Pasta → Subpasta → Documento`
- [x] — 2026-05-31 — `build_published_documents_tree_nodes` reescrito — Setor como nível raiz
- [x] — 2026-05-31 — Setor sem documentos publicados é omitido da árvore
- [x] — 2026-05-31 — Filtro de `access_groups` aplicado antes de agrupar por Setor
- [x] — 2026-05-31 — `build_system_manager_document_tree_nodes` reescrito com Setor + filtro por setor permitido para Operador/Analista
- [x] — 2026-05-31 — `_build_sector_subtree` criado — constrói nó de setor com pasta e documentos filhos
- [x] — 2026-05-31 — `list_system_manager_document_filter_options` inclui `sector_options` filtradas pelo usuário
- [x] — 2026-05-31 — Views passam `user=`, `sector_id=` para os builders e `system_manager_selected_sector` ao contexto
- [x] — 2026-05-31 — Template `document_tree_node.html` renderiza nó `kind=setor` com classes `.is-sector`
- [x] — 2026-05-31 — CSS da árvore com estilo visual diferenciado para setor: cor azul, pill azul, linha guia diferente
- [x] — 2026-05-31 — Filtro "Setor" adicionado na barra de filtros do Gerenciador

### Parte 8D — Árvore do Gerenciador com filtro de Setor ✅ Concluído em 8C

- [x] — 2026-05-31 — `build_system_manager_document_tree_nodes` exibe Setor como nível raiz (feito em 8C)
- [x] — 2026-05-31 — Filtro por Setor adicionado na listagem do Gerenciador (feito em 8C)
- [x] — 2026-05-31 — Operador/Analista veem apenas setores que têm permissão (feito em 8C)
- [x] — 2026-05-31 — `list_system_manager_document_filter_options` inclui `sector_options` (feito em 8C)

### Parte 8E — Formulário de criação de documento ✅ Concluído em 8B/8C

- [x] — 2026-05-31 — Campo `sector` adicionado ao `SystemManagerDocumentForm` (feito em 8B)
- [x] — 2026-05-31 — Dropdown de Setor filtrado por `get_user_allowed_sectors(user)` (feito em 8B)
- [x] — 2026-05-31 — Administrador vê todos os setores; Operador/Analista só os seus (feito em 8B)
- [x] — 2026-05-31 — `sector` passado para `create_document` e `update_document_draft` (feito em 8B)
- [x] — 2026-05-31 — `DocumentAdmin` atualizado com campo `sector` nos fieldsets e list_filter (feito em 8A)

### Parte 8F — Gestão de Setores (módulo Administrador) ✅ Concluído

- [x] — 2026-05-31 — `SectorAdmin` registrado no Django Admin (feito em 8A)
- [x] — 2026-05-31 — `SectorForm` criado em `admin_forms.py` com campos nome, descrição, is_active, sort_order e membros
- [x] — 2026-05-31 — `UserEditForm` atualizado com campo `sectors` (multi-select) + salva M2M corretamente
- [x] — 2026-05-31 — Views `AdminSectorsListView`, `AdminSectorCreateView`, `AdminSectorEditView` criadas
- [x] — 2026-05-31 — Templates `admin_sectors_list.html` e `admin_sectors_form.html` criados
- [x] — 2026-05-31 — Rotas `/app/administrador/setores/`, `/criar/` e `/<id>/editar/` registradas
- [x] — 2026-05-31 — Card "Setores" adicionado ao `admin_home.html`
- [x] — 2026-05-31 — Template de edição de usuário atualizado com seção "Setores" (criar não mostra, editar mostra)

### Parte 8H — Árvore Setor → Pasta → Item para Formulários e Treinamentos ✅ Concluído

- [x] — 2026-05-31 — `apps/core/tree_builders.py` criado com `build_sector_tree()` reutilizável pelos 3 módulos
- [x] — 2026-05-31 — `documents/selectors.py` refatorado para usar `build_sector_tree` (removido código duplicado)
- [x] — 2026-05-31 — `forms/selectors.py`: `build_published_forms_tree_nodes(user)` implementado
- [x] — 2026-05-31 — `training/selectors.py`: `build_published_trainings_tree_nodes(user)` implementado
- [x] — 2026-05-31 — `/app/formularios/` → árvore `Setor → Pasta → Formulário` com navegação direta ao clicar
- [x] — 2026-05-31 — `/app/treinamentos/` → árvore `Setor → Pasta → Treinamento` com navegação direta ao clicar
- [x] — 2026-05-31 — CSS diferenciado por `kind`: `formulario` (verde), `treinamento` (amarelo)
- [x] — 2026-05-31 — `FormMetaForm` e `TrainingMetaForm` atualizados com campo `sector` (dropdown filtrado por `get_user_allowed_sectors`)
- [x] — 2026-05-31 — `create_form` e `create_training` salvam `sector`

## ⚡ FASE 11 — Melhorias de UX e Controle de Acesso (2026-06-01)

### Parte 11A — Gestão de documentos: Visualizar e Editar

- [x] — 2026-06-01 — `GestaoDocumentEditorEditView` criada: editor completo pré-preenchido para documentos em Rascunho
- [x] — 2026-06-01 — `GestaoDocumentPreviewView` criada: preview de conteúdo (qualquer status) com metadados
- [x] — 2026-06-01 — Rota `/app/gestao/documentos/<id>/editar/` registrada
- [x] — 2026-06-01 — Rota `/app/gestao/documentos/<id>/visualizar/` registrada
- [x] — 2026-06-01 — Botões "Visualizar" (azul) e "Editar" (cinza, só Rascunho) adicionados na tabela de Gestão
- [x] — 2026-06-01 — Botão "Criar documento" na listagem agora aponta para `gestao-document-create` (editor moderno)
- [x] — 2026-06-01 — Proteção de URL: não-admins sem acesso ao grupo recebem 403 ao acessar diretamente

### Parte 11B — Leitor público de documento

- [x] — 2026-06-01 — Largura aumentada: `max-w-3xl` → `max-w-[1100px]` (aproveita mais a tela)
- [x] — 2026-06-01 — Botão "Tela cheia": expande leitor para `position:fixed;inset:0;z-index:9999`
- [x] — 2026-06-01 — Modo fullscreen: barra preta fixa no topo + conteúdo centralizado em 860px
- [x] — 2026-06-01 — Tecla Esc sai do modo tela cheia

### Parte 11C — Melhorias no formulário de criação/edição de documento

- [x] — 2026-06-01 — Campo "Responsável" removido do formulário e do template
- [x] — 2026-06-01 — Substituído por bloco read-only "Histórico": Criado por / Atualizado por
- [x] — 2026-06-01 — Tags: campo texto substituído por seletor visual de 11 cores (hex armazenado separado por vírgula)
- [x] — 2026-06-01 — Texto "Sem seleção = visível a todos" corrigido para "Sem seleção = ninguém pode ver"
- [x] — 2026-06-01 — Campo "Formulário vinculado" agora lista TODOS os formulários (rascunho e publicado), não só publicados
- [x] — 2026-06-01 — Status do formulário exibido no dropdown: `Formulário X (Rascunho)` / `Formulário X (Publicado)`

### Parte 11D — Controle de acesso por grupo no módulo Gestão

- [x] — 2026-06-01 — Analista/Operador vê somente: docs do seu grupo (`access_groups ∩ content_groups`) + docs que criou
- [x] — 2026-06-01 — Administrador: sem restrição — vê todos os documentos
- [x] — 2026-06-01 — `filter_by_access_groups` atualizado: sem grupo = invisível para todos (exceto Admin)
- [x] — 2026-06-01 — Regra propagada para Documentos, Formulários e Treinamentos (todas as árvores públicas)

### Parte 11E — Formulário vinculado ao documento (BR-029)

- [x] — 2026-06-01 — Revertido: dropdown mostra apenas formulários **publicados** (rascunhos não aparecem para vínculo)
- [x] — 2026-06-01 — Corrigido erro 404 ao acessar formulário vinculado em Rascunho pelo leitor público
- [ ] — Exibir aviso ao tentar vincular se o formulário ainda não estiver publicado

### Parte 11F — Home do Gestão: grid de conteúdo unificado

- [x] — 2026-06-01 — Grid com todos os Documentos, Formulários e Treinamentos na home do Gestão
- [x] — 2026-06-01 — Filtros por tipo (pills): Todos | Documentos | Formulários | Treinamentos — troca instantânea via JS
- [x] — 2026-06-01 — Paginação client-side de 20 itens: ao carregar exibe os 20 mais recentes
- [x] — 2026-06-01 — Ao mudar filtro, volta para página 1 automaticamente
- [x] — 2026-06-01 — Barra de paginação: "Mostrando X–Y de Z" + "Página N de M" + botões Anterior/Próxima
- [x] — 2026-06-01 — Botão "Editar" reformulado: fundo preto, texto branco — padrão do design system
- [x] — 2026-06-01 — Colunas: Tipo (badge colorido) | Título + criado por | Status | Pasta | Atualizado em | Ações
- [x] — 2026-06-01 — Controle de acesso: Analista/Operador filtra por grupo também em Forms e Trainings

---

## ⚡ FASE 9 — Aceite de Documento (Confirmação de Leitura)

> Permite que um documento seja configurado com exigência de aceite.
> Quando publicado e acessado, o usuário vê um botão "Li e aceito este documento" no final.
> Após o aceite, o botão não aparece mais — exceto se o documento for despublicado e republicado (nova versão).

### Regras de negócio

| Regra | Detalhe |
|-------|---------|
| `require_acceptance` | Campo booleano no Document — padrão `False` |
| Aceite por versão | O aceite é vinculado à versão publicada atual (`last_published_version`) |
| Reset automático | Ao despublicar + republicar (nova versão), todos precisam aceitar novamente |
| Um aceite por versão por usuário | Estrutura unique por `(document_version, user)` |
| Apenas autenticados | Usuário final precisa estar logado para aceitar |
| Administrador/Analista/Operador | Também precisam aceitar se `require_acceptance=True` |

### Parte 9A — Banco de dados

- [x] — 2026-05-31 — Campo `require_acceptance` (BooleanField, default=False) adicionado a `Document`
- [x] — 2026-05-31 — Model `DocumentAcceptance`: `document` FK, `document_version` FK, `user` FK, `accepted_at`
- [x] — 2026-05-31 — Constraint `unique_together("document_version", "user")`
- [x] — 2026-05-31 — Índice em `DocumentAcceptance(document, user)` para consulta rápida
- [x] — 2026-05-31 — Migrations criadas e aplicadas

### Parte 9B — Backend (service, selector, view)

- [x] — 2026-05-31 — `accept_document(document, user)` em `documents/services.py`
- [x] — 2026-05-31 — `user_has_accepted_current_version(document, user)` em `documents/selectors.py`
- [x] — 2026-05-31 — View `DocumentPublicReaderView` — leitor público de documento com aceite
- [x] — 2026-05-31 — View `DocumentAcceptView` — endpoint POST para registrar aceite
- [x] — 2026-05-31 — Rota `/app/documentos/<slug>/` — leitor público
- [x] — 2026-05-31 — Rota `/app/documentos/<slug>/aceitar/` — submissão de aceite

### Parte 9D — Formulário vinculado ao documento

> Extensão da FASE 9: um documento pode ter um formulário vinculado.
> Ao publicar o documento, o usuário precisa **responder o formulário** para ter o aceite registrado automaticamente.
> O botão "Li e aceito" é substituído por "Responder Formulário" quando há formulário vinculado.

| Regra | Detalhe |
|-------|---------|
| `Document.linked_form` | FK nullable para `Form` |
| Formulário vinculado presente | Mostra botão "Responder Formulário" no final do documento |
| Após resposta do formulário | Aceite é criado automaticamente para o documento |
| Sem formulário vinculado + `require_acceptance=True` | Mostra botão simples "Li e aceito" |
| Aceite por formulário conta como aceite | Mesmo modelo `DocumentAcceptance` usado |
| Reset na nova versão | Mesma regra — nova publicação exige nova resposta |

- [x] — 2026-05-31 — Campo `linked_form` (FK nullable) adicionado a `Document`
- [x] — 2026-05-31 — Migration aplicada
- [x] — 2026-05-31 — `submit_form_response` cria `DocumentAcceptance` para todos os docs vinculados com `require_acceptance=True`
- [x] — 2026-06-01 — `SystemManagerDocumentForm` com campo `linked_form` — agora exibe **todos** os formulários (rascunho + publicado) com status no label
- [x] — 2026-05-31 — Template do leitor público atualizado: botão de formulário ou aceite simples
- [x] — 2026-05-31 — FormDetailView redireciona para o documento após submissão quando veio de um documento

### Parte 9C — Frontend

- [x] — 2026-05-31 — Template `document_public_reader.html` com conteúdo do documento
- [x] — 2026-05-31 — Bloco de aceite no final: botão "Li e aceito" ou badge "Aceito em [data]"
- [x] — 2026-05-31 — Campo `require_acceptance` no formulário de criação/edição de documento
- [x] — 2026-05-31 — Árvore de documentos: clique em documento navega para leitor público
- [x] — 2026-05-31 — Leitor interno do Gerenciador também exibe status de aceite do usuário

---

### Parte 8G — Frontend: exibição do Setor na árvore ✅ Concluído em 8C

- [x] — 2026-05-31 — Template `document_tree_node.html` renderiza `kind=setor` com classe `.is-sector`
- [x] — 2026-05-31 — CSS: ícone `▦` azul, título maior, pill azul, linha guia diferenciada
- [x] — 2026-05-31 — Setor selecionado: fundo azul-soft + borda esquerda azul

---

### Ordem recomendada para construção da FASE 8

| Etapa | O que fazer |
|-------|------------|
| 1 | **8A** — Model + migrations (banco primeiro) |
| 2 | **8B** — Permissões no service (regra central) |
| 3 | **8C** — Árvore pública com Setor |
| 4 | **8D** — Gerenciador com filtro de Setor |
| 5 | **8E** — Form de criação com campo Setor |
| 6 | **8F** — Gestão de Setores no Administrador |
| 7 | **8G** — Visual do nó Setor na árvore |

---

## ⚡ FASE 10 — Melhorias na Tela de Criação de Documento

> **Diagnóstico:** A tela de criação de documento tem dois problemas críticos e lacunas de funcionalidade.
>
> **Problema 1 — Template incompleto:** os campos `sector`, `access_groups`, `require_acceptance` e `linked_form` existem no model, no form e no service, mas **nunca são renderizados na tela de criação/edição**. O usuário não consegue configurá-los pelo sistema — só via Django Admin.
>
> **Problema 2 — Sem estilo:** o template usa classes de `system-manager-documents.css` que não é carregado nessa rota, deixando a tela sem formatação visual.
>
> **Problema 3 — Campos de GED faltando:** um sistema profissional de gestão documental precisa de campos que ainda não existem no modelo.

---

### Parte 10F — Melhorias no Editor de Documento

> O editor atual usa `contenteditable` + `document.execCommand()` (deprecado mas funcional).
> Para documentos corporativos profissionais, faltam: cores, tamanhos de fonte, realce, blockquote, código inline.
> **Longo prazo:** migrar para **Quill.js** (CDN, sem build step, código armazenado como HTML — compatível com o sistema atual).

#### Recursos adicionados ao editor atual

- [x] — 2026-05-31 — **Paleta de cores** para texto (12 cores + picker customizado)
- [x] — 2026-05-31 — **Realce/marcador** de fundo (6 cores)
- [x] — 2026-05-31 — **Tamanho de fonte** (Pequeno, Normal, Grande, Muito grande, Enorme)
- [x] — 2026-05-31 — **Tachado** (strikethrough)
- [x] — 2026-05-31 — **Código inline** (monospace highlight)

#### Migração futura para Quill.js *(documentada para próxima fase)*

- [ ] — Avaliar Quill.js vs TipTap como substitutos do editor atual
- [ ] — Quill.js: CDN simples, armazena HTML, cores/fontes/tamanhos nativos, sem build step
- [ ] — TipTap: mais moderno, extensível, mas requer mais setup
- [ ] — Migrar sem quebrar o conteúdo existente (HTML atual é compatível com Quill)
- [ ] — Adicionar após migração: menções `@usuario`, comentários inline, histórico de edição

---

### Parte 10A — Corrigir o template de criação (campos ocultos + redesign Tailwind) ✅ Concluído

- [x] — 2026-05-31 — Template standalone `gestao_document_editor.html` criado com Tailwind CSS
- [x] — 2026-05-31 — 6 blocos organizados: Identificação, Classificação, Controle, Acesso, Aceite, Conteúdo
- [x] — 2026-05-31 — Campos agora visíveis: Setor, Pasta, Responsável, Grupos de acesso, Exigir aceite, Formulário vinculado
- [x] — 2026-05-31 — Editor visual rico preservado (Visual / HTML avançado) com todos os modais
- [x] — 2026-05-31 — Rota `/app/gestao/documentos/criar/` → `GestaoDocumentEditorCreateView`
- [x] — 2026-05-31 — Botão "Criar Documento" na gestao_home aponta para a nova rota

---

### Parte 10B — Novos campos no modelo `Document` ✅ Concluído

- [x] — 2026-05-31 — Migration `documents/0006_...` criada e aplicada com 6 novos campos
- [x] — 2026-05-31 — `SystemManagerDocumentForm` atualizado com todos os novos campos
- [x] — 2026-05-31 — `create_document` e `update_document_draft` aceitam e salvam os novos campos
- [x] — 2026-05-31 — `DocumentAdmin` atualizado com os novos campos nos fieldsets

#### Campo: Código do documento (`document_code`)

- [x] — 2026-05-31 — Adicionado `document_code = CharField(max_length=50, blank=True)` ao modelo
- [ ] — Formato sugerido: `PO-001` (políticas), `IT-023` (instrução de trabalho), `PR-005` (processo)
- [ ] — Campo único por setor (ou globalmente único) — a definir
- [ ] — Exibir código na árvore ao lado do título
- [ ] — Campo na tela de criação e na listagem do Gerenciador

#### Todos os campos adicionados:

- [x] — `document_code` (CharField 50) — código formal, exibido como prefixo `[PO-001]` na árvore
- [x] — `description` (TextField) — resumo curto exibido na árvore como caption e no leitor público
- [x] — `expires_at` (DateField) — badge "Vencido" na árvore e leitor ao ultrapassar
- [x] — `review_at` (DateField) — data de revisão programada
- [x] — `owner` (FK User) — responsável pelo documento, exibido no leitor público
- [x] — `tags` (CharField 500) — palavras-chave separadas por vírgula

---

### Parte 10C — Melhorias na listagem do Gerenciador ✅ Concluído

- [x] — 2026-05-31 — `serialize_system_manager_documents` inclui: `document_code`, `description`, `owner_name`, `expires_at`, `review_at`, `validity_status`, `require_acceptance`, `tags`
- [x] — 2026-05-31 — `validity_status`: retorna `expired`, `expiring_soon` ou `valid`
- [ ] — Adicionar colunas: código, responsável, data de validade na tabela HTML
- [ ] — Indicador visual de documentos vencidos (badge vermelho)
- [ ] — Indicador visual de documentos aguardando revisão (badge amarelo)
- [ ] — Filtro por data de validade (vencido / válido / a vencer em 30 dias)
- [ ] — Ordenação por data de validade

---

### Parte 10D — Melhorias na árvore pública de documentos ✅ Concluído

- [x] — 2026-05-31 — Código exibido como prefixo no título: `[PO-001] Política de TI`
- [x] — 2026-05-31 — Descrição usada como `caption` no nó da árvore
- [x] — 2026-05-31 — Badge "Vencido" para documentos com `expires_at` ultrapassado (status node)
- [ ] — Exibir código do documento ao lado do título (`PO-001 — Política de TI`) (estilo visual melhorado)
- [ ] — Exibir descrição como tooltip ou caption ao expandir o nó
- [ ] — Exibir badge "Vencido" em documentos com `expires_at` ultrapassado
- [ ] — Exibir data de validade no painel de detalhe

---

### Parte 10E — Melhorias na tela de leitura pública ✅ Concluído

- [x] — 2026-05-31 — Código exibido acima do título em badge monoespacado
- [x] — 2026-05-31 — Descrição exibida abaixo do título
- [x] — 2026-05-31 — Responsável, data de validade exibidos nos metadados do header
- [x] — 2026-05-31 — Badge "Vencido" em vermelho para documentos expirados
- [ ] — Exibir código do documento no header
- [ ] — Exibir descrição/resumo antes do conteúdo
- [ ] — Exibir responsável, data de validade e data de revisão nos metadados
- [ ] — Exibir histórico de versões publicadas (número, data, responsável)

---

### Ordem de prioridade recomendada

| Prioridade | Parte | Motivo |
|-----------|-------|--------|
| 🔴 Urgente | **10A** — Corrigir template | Campos existem mas não aparecem na UI — bloqueio de usabilidade |
| 🟠 Alta | **10B** — description + document_code | Essenciais para identificar documentos no mundo real |
| 🟡 Média | **10B** — expires_at + review_at | Compliance e governança documental |
| 🟡 Média | **10C** — Listagem melhorada | Visibilidade de documentos vencidos |
| 🟢 Baixa | **10B** — owner + tags | Organização avançada |
| 🟢 Baixa | **10D/10E** — Melhorias visuais | Polimento da UX |

---

## ⚡ FASE 5 — Rastreamento de Tempo de Uso *(implementar após FASE 3 e 4)*

> O sistema deve registrar automaticamente quanto tempo cada usuário fica com um documento, formulário ou treinamento aberto — desde o momento em que abre até o momento em que sai, fecha a aba ou fica inativo.
> Esses dados alimentam relatórios no módulo Gestão e permitem ao Administrador entender qual conteúdo é mais consumido.

### Conceito e regras

- Uma **sessão de visualização** começa quando o usuário abre o conteúdo e termina quando fecha, navega para outra tela ou fica inativo por mais de 5 minutos sem heartbeat
- Sessões sem encerramento explícito são consideradas abandonadas e encerradas automaticamente no backend após timeout de inatividade
- Rastreamento se aplica a: **Documento**, **Formulário** e **Treinamento**
- O usuário **não precisa fazer nada** — o rastreamento é automático e transparente

### Parte 5A — Modelo de banco: `ContentViewSession`

- [x] — 2026-05-30 — Model `ContentViewSession` criado no app `core`
- [x] — 2026-05-30 — Campos: `user`, `content_type` (documento/formulario/treinamento), `content_id`, `content_title`, `started_at`, `last_heartbeat_at`, `ended_at`, `duration_seconds`, `is_complete`
- [x] — 2026-05-30 — Índices em `(user, content_type, started_at)` e `(content_type, content_id, started_at)` e `(ended_at, last_heartbeat_at)`
- [x] — 2026-05-30 — Migration `core/0001_initial.py` criada e aplicada

### Parte 5B — Endpoints de rastreamento (API interna)

- [x] — 2026-05-30 — `POST /api/sessoes/iniciar/` — cria sessão, retorna `session_id`
- [x] — 2026-05-30 — `POST /api/sessoes/<id>/encerrar/` — encerra sessão, calcula `duration_seconds`, `is_complete = True`
- [x] — 2026-05-30 — `POST /api/sessoes/<id>/heartbeat/` — atualiza `last_heartbeat_at`
- [x] — 2026-05-30 — Todos exigem autenticação via `@login_required`

### Parte 5C — Lógica de timeout de abandono

- [x] — 2026-05-30 — Management command `close_abandoned_sessions` criado em `apps/core/management/commands/`
- [x] — 2026-05-30 — Encerra sessões com `last_heartbeat_at < now - 5min` e calcula duração estimada
- [x] — 2026-05-30 — Suporte a flags `--timeout` e `--dry-run`
- [ ] — Configurar execução periódica via cron ou scheduler no servidor (fora do escopo do MVP)

### Parte 5D — JavaScript de rastreamento (frontend)

- [x] — 2026-05-30 — `static/js/shared/session-tracker.js` criado com auto-inicialização via `data-*` attributes
- [x] — 2026-05-30 — Heartbeat a cada 30s com `setInterval`; pausado/retomado via `Page Visibility API`
- [x] — 2026-05-30 — `beforeunload` envia `encerrar` via `fetch` com `keepalive: true` + `sendBeacon` como fallback
- [x] — 2026-05-30 — Incluído em: `system_manager_document_reader.html`, `form_detail.html`, `training_module.html`

### Parte 5E — Relatórios de uso (Gestão e Administrador)

- [x] — 2026-05-30 — Tela de relatório em `/app/gestao/relatorios/uso/` com filtros por período e tipo
- [x] — 2026-05-30 — Top 10 conteúdos por tempo total + métricas por tipo de conteúdo
- [x] — 2026-05-30 — Tela de uso por usuário em `/app/administrador/relatorios/uso/` com filtros por período e grupo
- [x] — 2026-05-30 — Card "Relatório de uso" adicionado ao módulo Administrador

---

## ⚡ FASE 6 — Melhorias de Frontend e Interface Visual

> Todos os módulos novos (Formulário, Treinamento, Administrador, Relatórios, Grupos, Sub-navegação) foram construídos com HTML funcional mas sem CSS dedicado.
> Esta fase entrega um sistema visual consistente, legível e polido para todo o produto.

### Diagnóstico — o que está sem CSS

| Componente / Página | Estado atual |
|---------------------|-------------|
| Sub-nav do Gestão (`gestao_subnav.html`) | HTML sem estilo — abas sem visual |
| Cards do Administrador (`admin_home.html`) | Sem grid, sem estilo de card |
| Tabelas de Usuários e Grupos (`admin_table`) | HTML bruto |
| Formulários de criação (admin e gestão) | Classes usadas mas sem CSS correspondente |
| Grid de Formulários (`dc-forms-grid`) | Sem CSS — cards sem visual |
| Tela de resposta de formulário | Sem layout |
| Grid de Treinamentos (`dc-training-*`) | Sem CSS — sem barra de progresso, sem cards |
| Detalhe do treinamento e leitor de módulo | Sem layout de duas colunas |
| Páginas placeholder (Formulário/Treinamento) | Sem estilo visual |
| Relatórios de uso (Gestão e Admin) | HTML sem layout |
| Gestão subnav badges, estados `is-soon` | Sem visual |

---

### Parte 6A — Criar `modules.css` — CSS de todos os módulos novos

- [x] — 2026-05-31 — Criar `static/css/app/modules.css` (~600 linhas) com estilos completos para:
  - Sub-navegação do Gestão (tabs horizontais, estado ativo, badge Em breve)
  - Módulo Administrador: cards de home, seções com header/back/CTA, tabelas, formulários com fields, member lists
  - Módulo Formulário: grid de cards responsivo, tela de resposta com campos de input/radio/checkbox, tela de já respondido
  - Módulo Treinamento: grid de cards com progress bar, detalhe com lista de módulos, leitor com sidebar + main content, embed de vídeo
  - Páginas placeholder: hero, badge "Em breve", lista de funcionalidades previstas, empty state
  - Relatórios de uso: tabela de respostas, empty states
  - Editor dinâmico de campos: rows com header, grid, remoção, opções condicionais
  - Responsividade completa: 3 breakpoints (960px, 760px, 480px)
- [x] — 2026-05-31 — Incluir `modules.css` no `authenticated_base.html` — carregado em todas as páginas autenticadas

### Parte 6B — Melhorias no CSS existente

- [ ] — Revisar `app-shell.css` — melhorar espaçamento do dashboard, estado hover dos cards de métrica
- [ ] — Revisar `system-manager-documents.css` — melhorar legibilidade da tabela de documentos, status pills mais visuais
- [ ] — Revisar `documents-tree.css` — melhorar estados visuais da árvore, hover e seleção mais evidentes

### Parte 6C — Responsividade dos módulos novos

- [ ] — Garantir que o grid de cards (Formulário e Treinamento) funcione em mobile (1 coluna)
- [ ] — Garantir que o leitor de módulo de treinamento empilhe em mobile (sem sidebar fixa)
- [ ] — Garantir que as tabelas de admin e relatórios sejam legíveis em telas pequenas

### Parte 6D — Consistência global de UI

- [ ] — Padronizar espaçamento de seções e headers em todas as páginas novas
- [ ] — Criar componente CSS de "estado vazio" reutilizável e aplicar em todos os módulos
- [ ] — Garantir que botões usem os mesmos padrões visuais em admin, formulário e treinamento
- [ ] — Revisar estados de foco (`:focus-visible`) em todos os elementos interativos

---

## FASE 1 — Arquitetura de Sistema

### 1.1 Pilha tecnológica e estilo arquitetural

- [x] — anterior — Definir Django como framework principal
- [x] — anterior — Adotar monolito modular como padrão arquitetural do MVP
- [x] — anterior — Definir renderização server-side como estratégia principal
- [x] — anterior — Definir PostgreSQL como banco-alvo de produção
- [x] — anterior — Aceitar SQLite apenas para desenvolvimento local (nunca para produção)
- [x] — anterior — Definir Docker como ambiente local de desenvolvimento
- [x] — anterior — Tratar Django Admin como backoffice complementar — não como substituto das telas do produto
- [x] — anterior — Manter DRF disponível, mas não abrir API pública como fronteira principal do MVP

### 1.2 Estrutura de apps Django

- [x] — anterior — Criar app `accounts` — usuários, autenticação, perfis e controle de acesso
- [x] — anterior — Criar app `core` — componentes base, mixins, enums compartilhados e utilitários
- [x] — 2026-05-30 — Criar app `taxonomy` — árvore livre de pastas com modelo `DocumentFolder` auto-referencial (profundidade ilimitada)
- [x] — anterior — Criar app `documents` — CRUD, workflow, versionamento e consulta de documentos

### 1.3 Padrão de camadas por app

- [x] — anterior — `views.py` orquestra autenticação, contexto e template — sem regra de negócio ou query complexa
- [x] — anterior — `selectors.py` concentra consultas de leitura — queries de grid, árvore, filtros e contadores
- [x] — anterior — `services.py` é a única fronteira canônica de mutação — toda criação, edição e transição de status passa por aqui
- [x] — anterior — `forms.py` cuida de validação de entrada — desacoplado da lógica de domínio
- [x] — anterior — Toda mutação de documento passa obrigatoriamente por `documents/services.py` — sem escrita direta por view ou admin

### 1.4 Infraestrutura e deploy

- [x] — anterior — Ambiente Docker local documentado e funcional com `docker-compose.yml`
- [x] — anterior — WhiteNoise definido como estratégia de estáticos para deploy
- [ ] — Configurar banco PostgreSQL em ambiente de produção (substituir SQLite)
- [ ] — Validar deploy completo da aplicação em ambiente de produção

---

## FASE 2 — Banco de Dados

### 2.1 Entidade: Usuário — `accounts.User`

- [x] — anterior — Criar custom user model com `AUTH_USER_MODEL` antes da primeira migration funcional
- [x] — anterior — Campo `role` com choices: `usuario_final`, `operador`, `analista`, `administrador`
- [x] — anterior — Campos: `id`, `full_name`, `email`, `username`, `role`, `is_active`, `is_staff`, `is_superuser`, `created_at`, `updated_at`
- [x] — anterior — `email` único — pode ser usado como identificação no login
- [x] — anterior — Índice em `User(email)` para consulta de login
- [x] — anterior — Índice em `User(role, is_active)` para listagens administrativas

### 2.2 Entidade: Pasta — `taxonomy.DocumentFolder`

> Substituiu `DocumentType` + `DocumentSubcategory` em 2026-05-30. Estrutura agora é livre — sem limite de profundidade.

- [x] — 2026-05-30 — Campos: `id`, `parent` (FK self nullable), `name`, `description`, `sort_order`, `is_active`, `is_system`, `created_at`, `updated_at`
- [x] — 2026-05-30 — `parent` nulo = pasta raiz; `parent` preenchido = subpasta
- [x] — 2026-05-30 — Restrição `unique(parent, name)` — nome único dentro do mesmo pai
- [x] — 2026-05-30 — Restrição `unique(name)` para pastas raiz (parent nulo)
- [x] — 2026-05-30 — `is_system` marca pastas originadas do seed inicial
- [x] — 2026-05-30 — Índice em `DocumentFolder(parent, is_active, sort_order)` para montagem da árvore
- [x] — 2026-05-30 — Seed inicial com 7 pastas raiz e 40 subpastas: Processos, Políticas, Instruções de Trabalho, Manuais e Sistemas, Orientações, Informações Diárias, Base de Conhecimento
- [x] — 2026-05-30 — `get_full_path()` retorna caminho completo (ex.: `Processos / Processos Operacionais`)

### 2.3 Entidade: Documento — `documents.Document`

- [x] — 2026-05-30 — Campos: `id`, `title`, `slug` (único), `folder_id` (FK `DocumentFolder` nullable), `status`, `current_content`
- [x] — anterior — Campos de versionamento: `last_published_version_id` (FK nullable)
- [x] — anterior — Campos de auditoria operacional: `publication_requested_at`, `published_at`, `created_by_id` (FK User), `updated_by_id` (FK User), `created_at`, `updated_at`
- [x] — anterior — `status` com choices: `rascunho`, `aguardando_aprovacao`, `publicado`
- [x] — anterior — `current_content` armazena o conteúdo em trabalho (HTML canônico sanitizado)
- [x] — 2026-05-30 — `folder` nullable — documento sem pasta aparece na raiz sem classificação
- [x] — anterior — Índice em `Document(status)`
- [x] — 2026-05-30 — Índice em `Document(folder, status)` (substituiu índices por `document_type` e `subcategory`)
- [x] — anterior — Índice em `Document(slug)` único — para consulta pública
- [x] — anterior — Índice em `Document(published_at)`

### 2.4 Entidade: Versão Publicada — `documents.DocumentVersion`

- [x] — anterior — Campos: `id`, `document_id` (FK), `version_major`, `version_minor`, `version_label`, `content_snapshot`, `change_summary`, `is_major_change`, `published_by_id` (FK User), `published_at`, `created_at`
- [x] — anterior — Restrição `unique(document_id, version_major, version_minor)`
- [x] — anterior — Restrição `unique(document_id, version_label)`
- [x] — anterior — `content_snapshot` é o HTML canônico publicado — imutável após criação
- [x] — anterior — Índice em `DocumentVersion(document_id, published_at desc)` para histórico por documento

### 2.5 Entidade: Evento de Workflow — `documents.DocumentWorkflowEvent`

- [x] — anterior — Campos: `id`, `document_id` (FK), `action`, `from_status`, `to_status`, `requested_by_id` (FK User), `decided_by_id` (FK User nullable), `note`, `created_at`
- [x] — anterior — `action` com values: `create`, `request_publication`, `approve_publication`, `request_unpublish`, `approve_unpublish`, `edit_draft`
- [x] — anterior — `decided_by_id` nullable — preenchido apenas em ações de aprovação
- [x] — anterior — Índice em `DocumentWorkflowEvent(document_id, created_at desc)` para auditoria

### 2.6 Relacionamentos do banco

- [x] — anterior — `User 1---N Document` via `created_by` e `updated_by`
- [x] — anterior — `User 1---N DocumentVersion` via `published_by`
- [x] — anterior — `User 1---N DocumentWorkflowEvent` via `requested_by` e `decided_by`
- [x] — 2026-05-30 — `DocumentFolder 0..1---N DocumentFolder` via `parent` (auto-referencial — profundidade livre)
- [x] — 2026-05-30 — `DocumentFolder 1---N Document` via `folder` (nullable)
- [x] — anterior — `Document 1---N DocumentVersion`
- [x] — anterior — `Document 1---N DocumentWorkflowEvent`
- [x] — anterior — `Document 1---1 Document.last_published_version` (auto-referência opcional)

---

## FASE 3 — Regras de Negócio: Acesso e Autenticação

### BR-001 — Login obrigatório

- [x] — anterior — Todo usuário deve realizar login para acessar o sistema
- [x] — anterior — Redirecionamento da raiz para login quando não autenticado

### BR-002 — Cadastro de usuários pelo administrador

- [x] — anterior — Usuários são cadastrados inicialmente pelo Administrador
- [ ] — Tela web dedicada para cadastro de usuários no módulo Administrador Sistema (atualmente via Django Admin)

### BR-003 — Perfis do MVP

- [x] — anterior — MVP opera com 4 perfis: `usuario_final`, `operador`, `analista`, `administrador`

### BR-004 — Restrição do usuário final

- [x] — anterior — Perfil `usuario_final` tem acesso apenas à leitura de documentos publicados
- [x] — anterior — `usuario_final` não acessa telas administrativas nem o Gerenciador Sistema

### BR-005 — Proteção de rotas no backend

- [x] — anterior — Rotas internas e telas administrativas acessíveis apenas por usuários autenticados com permissão compatível
- [x] — anterior — Negação explícita no backend — não apenas pelo menu da interface

### BR-006 — Permissões do Operador

- [x] — anterior — Operador pode: criar documentos, editar rascunhos
- [ ] — Operador pode: solicitar publicação de rascunho pela tela web (atualmente via Django Admin)
- [ ] — Operador pode: solicitar retirada de publicação pela tela web (atualmente via Django Admin)

### BR-007 — Permissões do Analista

- [x] — anterior — Analista herda tudo do Operador
- [ ] — Analista pode: publicar documentos pela tela web (atualmente via Django Admin)
- [ ] — Analista pode: aprovar retirada de publicação pela tela web (atualmente via Django Admin)

### BR-008 — Permissões do Administrador

- [x] — anterior — Administrador tem acesso total ao fluxo de documentos do MVP
- [x] — anterior — Administrador acessa Django Admin como canal complementar de operação

---

## FASE 4 — Regras de Negócio: Tela de Login

### BR-050 — Layout visual da tela de login

- [x] — anterior — Tela de login segue layout aprovado: painel de identidade institucional + painel de autenticação

### BR-051 — Campos mínimos do login

- [x] — anterior — Tela de login apresenta: título do sistema, mensagem de apoio, campo de identificação, campo de senha e botão principal de entrada

### BR-052 — Formato desktop

- [x] — anterior — Em desktop, login prioriza card central dividido entre área institucional e área de formulário

### BR-053 — Responsividade

- [x] — anterior — Em dispositivos menores, login permanece legível, responsivo e coerente com a identidade visual

### BR-054 — Referência visual orientadora

- [x] — anterior — Referência visual aprovada orienta atmosfera, hierarquia, contraste e estilo — sem cópia literal de marcas ou textos de terceiros

### BR-055 — Redirecionamento pós-autenticação

- [x] — anterior — Após autenticação bem-sucedida, usuário é direcionado para a tela principal interna do sistema

---

## FASE 5 — Regras de Negócio: Tela Principal Autenticada

### BR-056 — Estrutura mínima da tela principal

- [x] — anterior — Tela principal apresenta: menu lateral, área principal de conteúdo, identificação do usuário autenticado e ação clara de sair do sistema

### BR-057 — Módulos do menu lateral

- [x] — anterior — Menu lateral usa estrutura dos módulos do produto: Documentos, Formulários, Academia Howbe, Gerenciador Sistema e Administrador Sistema

### BR-058 — Disponibilidade do menu por perfil e escopo do MVP

- [x] — anterior — Exibição e estado dos itens do menu respeitam o perfil do usuário e o escopo do MVP

### BR-059 — Referência visual da tela principal

- [x] — anterior — Referência visual aprovada orienta composição, hierarquia, espaçamento e atmosfera — sem cópia literal de sistemas de origem

### BR-060 — Painel inicial com resumo de Documentos

- [x] — anterior — Tela principal oferece painel inicial com informações resumidas do módulo de Documentos, priorizando indicadores relevantes para o perfil autenticado

### BR-061 — Módulos futuros no menu

- [x] — anterior — Módulos futuros (Formulários, Academia) aparecem no menu como itens indisponíveis ou navegáveis para placeholders — com clareza visual para o usuário

### BR-062 — Layout reutilizável para telas internas

- [x] — anterior — Navegação principal é um layout reutilizável para futuras telas internas — não uma página isolada

---

## FASE 6 — Regras de Negócio: Documentos e Classificação

### BR-009 — Criação de documentos dentro do sistema

- [x] — anterior — Todo documento do MVP deve ser criado dentro da própria aplicação

### BR-010 — Proibição de importação externa

- [x] — anterior — MVP não permite importação de documentos externos (Word, PDF, arquivos soltos)

### BR-011 — Campos obrigatórios do documento

- [x] — anterior — Todo documento deve ter: título, conteúdo, status e informação de versão publicada atual
- [x] — 2026-05-30 — Pasta é opcional — documento pode existir sem pasta (raiz sem classificação)

### BR-012 — Vínculo com pasta

> Regra atualizada em 2026-05-30: o modelo de 2 níveis fixos (tipo + subcategoria) foi substituído por `DocumentFolder` auto-referencial de profundidade livre.

- [x] — 2026-05-30 — Documento pode ser vinculado a qualquer pasta da árvore, independente do nível
- [x] — 2026-05-30 — Vínculo com pasta é opcional — sem pasta o documento aparece na raiz sem classificação

### BR-013 — Gestão de pastas pelo Administrador

- [x] — 2026-05-30 — Pastas podem ser criadas, editadas, ativadas, inativadas e excluídas pelo Administrador via Django Admin
- [x] — 2026-05-30 — Exclusão bloqueada pelo Django (`PROTECT`) quando há documentos ou subpastas vinculados

### BR-014 — Criação de subpastas em qualquer nível

- [x] — 2026-05-30 — Qualquer pasta pode receber subpastas — sem limite de profundidade
- [x] — 2026-05-30 — Ao criar pasta, o campo "Pasta pai" seleciona o nível desejado na hierarquia

### BR-015 — Árvore baseada em pastas ativas

- [x] — 2026-05-30 — Árvore de documentos é construída recursivamente a partir de pastas com `is_active = true`
- [x] — 2026-05-30 — Pastas sem documentos publicados ou subpastas com conteúdo são omitidas da árvore pública

### BR-046 — Campo de pasta no formulário de documento

> Substituiu o filtro dependente tipo/subcategoria. Agora é um único campo dropdown.

- [x] — 2026-05-30 — Dropdown de pasta exibe todas as pastas ativas com o caminho completo (ex.: `Processos / Processos Operacionais`)

### BR-047 — Sem conflito de pasta na edição

- [x] — 2026-05-30 — Pasta é um campo único e independente — não há mais conflito entre tipo principal e subcategoria incompatíveis

### BR-048 — Exclusão controlada de pastas

- [x] — 2026-05-30 — Exclusão de pasta bloqueada automaticamente pelo banco quando houver documentos ou subpastas dependentes — sem necessidade de validação extra no código

---

## FASE 7 — Regras de Negócio: Módulo Documentos — Árvore Pública

### BR-063 — Entrada no módulo Documentos

- [x] — anterior — Clicar em "Documentos" no menu abre a tela principal do módulo com navegação em árvore

### BR-064 — Árvore vertical expansível e recolhível

- [x] — 2026-05-30 — Árvore é vertical, expansível e recolhível, permitindo navegar progressivamente por pasta → subpasta (N níveis) → documentos

### BR-065 — Estados visuais da árvore

- [x] — anterior — Interação da árvore tem estados visuais claros: expandido, recolhido, item ativo, hover e foco

### BR-066 — Expansão sem recarregamento completo da página

- [x] — anterior — Expansão da árvore acontece sem recarregar desnecessariamente toda a página, preservando contexto visual

### BR-067 — Abertura de documentos publicados a partir da árvore

- [ ] — Nos níveis finais da árvore, usuário consegue identificar e ABRIR documentos publicados vinculados a cada pasta

### BR-068 — Layout da tela de documentos

- [x] — anterior — Tela do módulo Documentos pode usar painel vertical de árvore com área complementar de conteúdo, detalhes ou leitura

### BR-069 — Somente documentos publicados para usuário final

- [x] — anterior — Para usuários finais, árvore exibe apenas documentos com status `Publicado`

### BR-070 — Pasta sem subpastas exibe documentos diretamente

- [x] — 2026-05-30 — Quando pasta não tiver subpastas ativas, sistema exibe diretamente os documentos publicados ligados a essa pasta, mantendo consistência da navegação

### BR-071 — Preparação para crescimento de volume

- [x] — anterior — Árvore está estruturada para vários níveis expandidos sem comprometer legibilidade ou usabilidade

---

## FASE 8 — Regras de Negócio: Gerenciador Sistema

### BR-072 — Entrada no Gerenciador Sistema

- [x] — anterior — Clicar em "Gerenciador Sistema" abre a tela administrativa interna de documentos do MVP

### BR-073 — Grid com todos os documentos

- [x] — anterior — Tela do Gerenciador Sistema exibe grid com todos os documentos independente do status, respeitando a permissão do usuário autenticado

### BR-074 — CTA principal "Criar documento"

- [x] — anterior — Tela do Gerenciador Sistema apresenta botão principal "Criar documento" como ponto de entrada do fluxo de cadastro

### BR-075 — Bloqueio de acesso para usuário final

- [x] — anterior — Usuário final não visualiza nem acessa a tela administrativa do Gerenciador Sistema — negação explícita no backend

---

## FASE 9 — Regras de Negócio: Editor Visual de Documentos

### BR-076 — Editor visual como experiência principal de autoria

- [x] — anterior — Tela de criação de documentos usa editor visual rico como experiência principal

### BR-077 — Modos Visual e HTML avançado

- [x] — anterior — Editor oferece modos "Visual" e "HTML avançado", com "Visual" ativo por padrão

### BR-078 — Capacidades mínimas do modo Visual

- [x] — anterior — Modo Visual permite: formatação tipográfica básica, títulos, parágrafos, listas, alinhamentos e blocos de destaque

### BR-079 — Inserção de links, imagens e tabelas

- [x] — anterior — Editor permite inserção de links, imagens (por URL) e tabelas dentro do conteúdo

### BR-080 — Área ampla de edição

- [x] — anterior — Tela de criação prioriza área ampla de edição e reduz elementos laterais que concorram com a atividade de autoria

### BR-081 — Preservação de conteúdo na alternância de modos

- [x] — anterior — Alternância entre "Visual" e "HTML avançado" preserva o conteúdo já digitado, salvo limitações técnicas explicitamente tratadas

### BR-082 — Referência visual do editor

- [x] — anterior — Referência visual aprovada orienta toolbar, hierarquia, espaçamento e atmosfera do editor

---

## FASE 10 — Regras de Negócio: Status e Publicação

### BR-016 — Status inicial do documento

- [x] — anterior — Todo documento novo inicia com status `Rascunho`

### BR-017 — Status previstos no MVP

- [x] — anterior — Status válidos no MVP: `Rascunho`, `Aguardando aprovação`, `Publicado`

### BR-018 — Rascunho invisível para usuário final

- [x] — anterior — Documentos em `Rascunho` não aparecem para consulta do usuário final

### BR-019 — Aguardando aprovação invisível para usuário final

- [x] — anterior — Documentos em `Aguardando aprovação` não aparecem para consulta do usuário final

### BR-020 — Somente publicados na árvore pública

- [x] — anterior — Apenas documentos com status `Publicado` aparecem na árvore do módulo Documentos

### BR-021 — Grid do Gerenciador exibe todos os status

- [x] — anterior — Grid do Gerenciador Sistema exibe todos os documentos, independente do status

### BR-022 — Operador solicita publicação de rascunho

- [x] — 2026-06-01 — Botão no dropdown do status `RASCUNHO ▾` → `→ Solicitar publicação` → status muda para `Aguardando aprovação`
- [x] — 2026-06-01 — Evento `request_publication` registrado com `requested_by` e timestamps
- [x] — 2026-06-01 — Rotas: `POST /app/system-manager/documents/<id>/solicitar-publicacao/`

### BR-023 — Analista ou Administrador aprova publicação

- [x] — 2026-06-01 — Botão no dropdown do status `AGUARDANDO ▾` → `✓ Aprovar e publicar` → status muda para `Publicado`
- [x] — 2026-06-01 — Evento `approve_publication` registrado com `decided_by` e timestamps
- [x] — 2026-06-01 — Rota: `POST /app/system-manager/documents/<id>/publicar/`

### BR-024 — Operador solicita retirada de publicação

- [x] — 2026-06-01 — Botão no dropdown do status `PUBLICADO ▾` → `↩ Solicitar retirada` → status muda para `Aguardando aprovação`
- [x] — 2026-06-01 — Evento `request_unpublish` registrado com `requested_by`
- [x] — 2026-06-01 — Rota: `POST /app/system-manager/documents/<id>/solicitar-retirada/`

### BR-025 — Analista ou Administrador aprova retirada

- [x] — 2026-06-01 — Botão no dropdown `AGUARDANDO (retirada) ▾` → `✓ Aprovar retirada` → documento volta para `Rascunho`
- [x] — 2026-06-01 — Evento `approve_unpublish` registrado com `decided_by`
- [x] — 2026-06-01 — Documento deixa de aparecer na árvore pública
- [x] — 2026-06-01 — Rota: `POST /app/system-manager/documents/<id>/aprovar-retirada/`

---

### BR-026 — Analista ou Administrador rejeita solicitação de publicação *(a fazer)*

> **Contexto:** Hoje o aprovador só pode aprovar. Ele precisa poder **rejeitar** — devolvendo o documento ao autor com uma justificativa.

| Detalhe | Descrição |
|---------|-----------|
| Quem pode rejeitar | Analista e Administrador (mesmos que aprovam) |
| Status de origem | `aguardando_aprovacao` com `pending_action = publication` |
| Status de destino | `rascunho` (volta ao autor para correção) |
| `pending_action` resultante | `none` |
| Campo obrigatório | `note` — justificativa da rejeição (mínimo 1 caractere) |
| Evento registrado | `WorkflowAction.REJECT_PUBLICATION` com `decided_by` e `note` |
| Visibilidade no leitor | Nota de rejeição deve aparecer no histórico do documento |

**O que precisa ser construído:**

- [ ] — Adicionar `REJECT_PUBLICATION = "reject_publication"` em `WorkflowAction` (`documents/models.py`)
- [ ] — Criar service `reject_publication(*, document, decided_by, note)` em `documents/services.py`
  - Valida que `status == WAITING_APPROVAL` e `pending_action == PUBLICATION`
  - Valida que `note` não está vazio
  - Muda status para `DRAFT`, `pending_action` para `NONE`
  - Registra evento `REJECT_PUBLICATION` com `note`
- [ ] — Criar view `DocumentRejectPublicationView` (POST) em `documents/views.py`
- [ ] — Registrar rota `POST /app/system-manager/documents/<id>/rejeitar-publicacao/` em `urls.py`
- [ ] — No dropdown de status `AGUARDANDO (publicação)`, adicionar botão "✕ Rejeitar" para Analista/Admin
- [ ] — Botão "Rejeitar" abre um mini-formulário inline ou modal para digitar a justificativa
- [ ] — Após rejeitar: documento volta para Rascunho, nota aparece nas mensagens de feedback
- [ ] — Exibir nota de rejeição no histórico de workflow do documento (futuro)

---

### BR-027 — Analista ou Administrador rejeita solicitação de retirada *(a fazer)*

> **Contexto:** Mesma lacuna do BR-026, mas para o fluxo de retirada. O aprovador precisa poder **rejeitar** a solicitação de retirada, mantendo o documento publicado.

| Detalhe | Descrição |
|---------|-----------|
| Quem pode rejeitar | Analista e Administrador |
| Status de origem | `aguardando_aprovacao` com `pending_action = unpublish` |
| Status de destino | `publicado` (permanece publicado, solicitação negada) |
| `pending_action` resultante | `none` |
| Campo obrigatório | `note` — justificativa da rejeição |
| Evento registrado | `WorkflowAction.REJECT_UNPUBLISH` com `decided_by` e `note` |

**O que precisa ser construído:**

- [ ] — Adicionar `REJECT_UNPUBLISH = "reject_unpublish"` em `WorkflowAction`
- [ ] — Criar service `reject_unpublish(*, document, decided_by, note)` em `documents/services.py`
  - Valida que `status == WAITING_APPROVAL` e `pending_action == UNPUBLISH`
  - Valida que `note` não está vazio
  - Muda status para `PUBLISHED`, `pending_action` para `NONE`
  - Registra evento `REJECT_UNPUBLISH`
- [ ] — Criar view `DocumentRejectUnpublishView` (POST)
- [ ] — Registrar rota `POST /app/system-manager/documents/<id>/rejeitar-retirada/`
- [ ] — No dropdown de status `AGUARDANDO (retirada)`, adicionar botão "✕ Rejeitar retirada"
- [ ] — Mesmo comportamento de nota/modal do BR-026
- [x] — 2026-06-01 — Dropdown de status clicável com mensagens de sucesso/erro no topo da listagem

---

## FASE 11 — Regras de Negócio: Versionamento

### BR-026 — Controle de versão Maior.Menor

- [x] — anterior — Todo documento possui controle de versão no padrão `Maior.Menor` (ex.: `1.0`, `1.1`, `2.0`)

### BR-027 — Versão 1.0 na primeira publicação

- [x] — anterior — A primeira publicação oficial de um documento gera a versão `1.0`

### BR-028 — Edições em rascunho não geram versão publicada

- [x] — anterior — Edições em documentos ainda em `Rascunho` não geram nova versão publicada

### BR-029 — Nova versão apenas na publicação

- [x] — anterior — Nova versão oficial é gerada apenas quando o documento for publicado novamente

### BR-030 — Incremento automático de versão menor

- [ ] — Alterações comuns incrementam automaticamente a versão menor na nova publicação (ex.: 1.0 → 1.1)

### BR-031 — Incremento manual de versão maior

- [ ] — Alterações relevantes permitem que Analista ou Administrador escolham incrementar a versão maior no momento da publicação (ex.: 1.1 → 2.0)
- [ ] — Interface apresenta a opção de escolha de incremento no fluxo de aprovação de publicação

### BR-032 — Histórico preserva conteúdo, status, autor e data

- [x] — anterior — Histórico de versões preserva: conteúdo publicado (`content_snapshot`), usuário responsável e data da publicação

### BR-033 — Histórico é imutável

- [x] — anterior — Histórico de versões não é apagado fisicamente no MVP — versões publicadas são registros imutáveis

---

## FASE 12 — Regras de Negócio: Django Admin

### BR-042 — Entidades expostas no Django Admin

- [x] — 2026-05-30 — Usuários, pastas de documentos, documentos, versões publicadas e eventos de workflow disponíveis no Django Admin

### BR-043 — CRUD controlado no Django Admin

- [x] — anterior — Django Admin permite consulta, cadastro, edição, exclusão controlada e operações administrativas compatíveis com o fluxo do MVP

### BR-044 — Admin complementa, não substitui

- [x] — anterior — Django Admin complementa as telas da aplicação e não substitui a experiência funcional prevista para usuários de negócio

### BR-045 — Acesso ao Admin restrito ao Administrador

- [x] — anterior — Acesso ao Django Admin restrito a perfis administrativos autorizados, com foco inicial no Administrador

### BR-049 — Nomenclatura de negócio no Admin

- [x] — 2026-05-30 — Em telas orientadas a usuários de negócio e no backoffice, usar "Pastas de documentos" no lugar de "Taxonomy"

---

## FASE 13 — Regras de Negócio: Módulos e Escopo

### BR-034 — V1 foca exclusivamente em Documentos

- [x] — anterior — Versão 1 do produto foca exclusivamente no módulo de Documentos

### BR-035 — Formulários e Academia sem implementação no MVP

- [x] — anterior — Módulos Formulários e Academia Howbe existem no menu ou estrutura de navegação, mas sem implementação funcional no MVP

### BR-036 — Gerenciador Sistema concentra gestão interna

- [x] — anterior — Módulo Gerenciador Sistema concentra a gestão interna de documentos no MVP

### BR-037 — Administrador Sistema com funcionalidades mínimas

- [x] — 2026-05-31 — Módulo Administrador com tela própria: Usuários, Setores, Grupos de acesso, Pastas, Relatório de uso, Config. avançadas
- [x] — 2026-05-31 — Gestão de Usuários: listar, criar, editar (com setores e grupos) — `/app/administrador/usuarios/`
- [x] — 2026-05-31 — Gestão de Setores: listar, criar, editar com membros — `/app/administrador/setores/`
- [x] — 2026-05-31 — Gestão de Grupos de acesso: listar, criar, editar com membros — `/app/administrador/grupos/`
- [x] — 2026-06-01 — Gestão de Pastas de documentos: árvore com indentação, criar pasta pai, criar subpasta, editar — `/app/administrador/pastas/`
- [x] — 2026-06-01 — Senha mínima de 4 caracteres e e-mail opcional na criação de usuário
- [x] — 2026-05-31 — Acesso bloqueado no backend via `AdminRequiredMixin` — qualquer não-Administrador recebe PermissionDenied

---

## FASE 14 — Leitura e Visualização de Documentos

### DOC-001 — Abertura de documento a partir da árvore

- [ ] — Usuário final consegue clicar em um documento na árvore e abrir a tela de leitura do conteúdo publicado

### DOC-002 — Renderização segura do conteúdo

- [ ] — Tela de leitura renderiza o conteúdo HTML publicado usando apenas HTML previamente sanitizado e seguro contra XSS

### DOC-003 — Cabeçalho informativo na tela de leitura

- [ ] — Tela de leitura exibe: título, caminho completo da pasta, versão publicada atual e data de publicação

### DOC-004 — Navegação de volta para a árvore

- [ ] — Usuário consegue retornar para a árvore a partir da tela de leitura do documento sem perder o contexto de navegação

### DOC-005 — Histórico de versões acessível

- [ ] — Usuário interno (Operador, Analista, Administrador) consegue visualizar o histórico de versões de um documento no Gerenciador Sistema

---

## FASE 15 — Segurança

### SEC-001 — Sanitização de HTML no backend antes de salvar

- [x] — anterior — Todo HTML recebido da tela de criação ou edição é sanitizado no backend antes de persistir o rascunho

### SEC-002 — Sanitização de HTML antes de publicar snapshot

- [x] — anterior — Conteúdo é sanitizado novamente antes de consolidar o snapshot da versão publicada

### SEC-003 — Renderização segura de conteúdo publicado

- [ ] — Conteúdo publicado exibido na tela de leitura usa apenas HTML previamente higienizado — sem renderização direta de input não tratado

### SEC-004 — Imagens apenas por URL no MVP

- [x] — anterior — Na primeira versão, imagens entram apenas por URL ou referência controlada — sem pipeline de upload binário

### SEC-005 — Regras de fluxo validadas no backend

- [x] — anterior — Regras de workflow e permissões são validadas no backend — nunca apenas pela interface ou pelo menu

### SEC-006 — Links com atributos endurecidos

- [x] — anterior — Links no HTML canônico passam por validação e endurecimento de atributos na sanitização do backend

---

## Resumo de progresso (atualizado em 2026-06-01)

| Fase | Status |
|------|--------|
| FASE 0 — Menu e módulos | ✅ Concluído |
| FASE 0-G — Sistema de Grupos | ✅ Concluído |
| FASE 3 — Módulo Formulário | ✅ Concluído |
| FASE 4 — Módulo Treinamento | ✅ Concluído |
| FASE 5 — Rastreamento de Tempo | ✅ Concluído |
| FASE 6 — Melhorias de Frontend | ✅ Parcial (6A-6B feitos, 6C-6D a fazer) |
| FASE 7 — Redesign Speed/Ageis | ✅ Parcial (Login, Sidebar, Admin, Gestão feitos) |
| FASE 8 — Camada de Setor | ✅ Concluído |
| FASE 8H — Árvore Forms/Training | ✅ Concluído |
| FASE 9 — Aceite de Documento | ✅ Concluído |
| FASE 9D — Formulário vinculado | ✅ Concluído |
| FASE 10 — Melhorias criação documento | ✅ Concluído |
| FASE 10F — Melhorias editor | ✅ Parcial (cores/fontes adicionadas; migração Quill pendente) |

### Itens concluídos recentemente (2026-06-01)

- [x] — Workflow de publicação pela interface web (BR-022 a BR-025): dropdown clicável no status
- [x] — `DocumentRequestPublicationView`, `DocumentApprovePublicationView`, `DocumentRequestUnpublishView`, `DocumentApproveUnpublishView`
- [x] — Mensagens de sucesso/erro no topo da listagem do Gerenciador após ações de workflow
- [x] — Tela de leitura pública de documento (`/app/documentos/<slug>/`) com aceite e modo tela cheia
- [x] — Árvore pública: clique no documento abre leitor (onclick inline + JS)
- [x] — Gestão de Pastas: tela de listagem em árvore, criar pasta pai/subpasta, editar
- [x] — Todas as telas do Administrador redesenhadas no padrão Speed/Ageis (Tailwind)
- [x] — Controle de acesso por grupo no Gestão: Analista/Operador vê só docs/forms/trainings do seu grupo
- [x] — Regra invertida: sem grupo = ninguém pode ver (antes era "todos veem")
- [x] — Home do Gestão: grid unificado com Documentos + Formulários + Treinamentos, filtro por tipo, paginação de 20
- [x] — Editor de documento: campo "Responsável" removido, Tags virou seletor de cores, histórico de criação exibido
- [x] — Views de visualização e edição de documento pela interface (`GestaoDocumentPreviewView`, `GestaoDocumentEditorEditView`)
- [x] — Formulário vinculado: só formulários publicados aparecem para vínculo (corrige 404 em formulários Rascunho)
- [x] — Senha mínima de 4 caracteres; e-mail opcional na criação de usuários

### Pendentes de maior prioridade

| Item | Regra | Fase |
|------|-------|------|
| **Rejeitar publicação** | Aprovador rejeita solicitação, documento volta a Rascunho com nota | BR-026 |
| **Rejeitar retirada** | Aprovador rejeita solicitação, documento permanece Publicado com nota | BR-027 |
| Responsividade | Grid de cards e tabelas em mobile | FASE 6C |
| Migração editor Quill.js | Substituir execCommand por editor moderno | FASE 10F |
| CSV de respostas de formulário | Exportar respostas em planilha | FASE 3D |

### Pendências principais

| Item | Fase | Prioridade |
|------|------|-----------|
| Tela de leitura pública para usuário final (DOC-001) | Fase 14 | Alta |
| Incremento automático/manual de versão (BR-030/031) | Fase 11 | Média |
| Responsividade dos módulos novos | Fase 6C | Média |
| Migração editor para Quill.js | Fase 10F | Baixa |
| Exportação CSV de respostas de formulários | Fase 3D | Baixa |

---

*Criado em: 2026-05-30*
*Última atualização: 2026-06-01*
*Referências: BUSINESS_RULES.md, ARCHITECTURE.md, DATABASE.md, ROADMAP.md, fluxo.md*
