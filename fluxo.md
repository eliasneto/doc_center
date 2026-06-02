# Fluxo do Sistema — Central Documentos

---

## FLUXO 1 — Da configuração inicial à publicação de um documento

> Quem executa: **Administrador** (etapas 1–4) + **Operador ou Analista** (etapas 5–10)

---

### ETAPA 1 — Criar o Setor

> **Onde:** Administrador → Setores → + Nova pasta pai

1. Acesse o menu lateral → **Administrador**
2. Clique em **Setores**
3. Clique em **Criar setor**
4. Preencha: nome (ex: `TI`), descrição, ordem de exibição
5. Deixe "Setor ativo" ligado
6. Na seção **Membros do setor**, selecione os usuários que poderão **criar e editar** documentos neste setor
7. Clique em **Criar setor**

> **Resultado:** O setor aparece como nível raiz na árvore de documentos.

---

### ETAPA 2 — Criar o Grupo de Acesso

> **Onde:** Administrador → Grupos de acesso → Criar grupo

1. Acesse **Administrador → Grupos de acesso**
2. Clique em **Criar grupo**
3. Preencha: nome (ex: `Equipe TI`), descrição
4. Na seção **Membros do grupo**, selecione os usuários que poderão **visualizar** os conteúdos associados a este grupo
5. Clique em **Criar grupo**

> **Resultado:** O grupo fica disponível para ser vinculado a documentos, formulários e treinamentos.

---

### ETAPA 3 — Criar a Árvore de Pastas

> **Onde:** Administrador → Pastas de documentos

1. Acesse **Administrador → Pastas de documentos**
2. Clique em **+ Nova pasta pai** para criar a pasta raiz (ex: `Processos`)
   - O campo "Pasta pai" não aparece — esta é a pasta do topo
   - Preencha nome, descrição e ordem
3. Na listagem, clique em **+ Subpasta** ao lado da pasta pai para criar níveis internos (ex: `Processos Operacionais`)
   - O campo "Pasta pai" já vem preenchido com a pasta pai selecionada
4. Repita o passo 3 para criar quantas subpastas precisar

> **Resultado:** Árvore de pastas disponível para classificar documentos na criação.

---

### ETAPA 4 — Criar o Usuário

> **Onde:** Administrador → Usuarios → Criar usuario

1. Acesse **Administrador → Usuarios**
2. Clique em **Criar usuario**
3. Preencha os dados pessoais: nome completo, e-mail, nome de usuário, perfil
4. Defina a senha inicial
5. Salve o usuário
6. Abra o usuário para **edição** e configure:
   - **Setores:** selecione os setores onde este usuário pode criar documentos
   - **Grupos de acesso:** selecione os grupos cujo conteúdo este usuário pode visualizar
7. Clique em **Salvar alterações**

> **Resultado:** Usuário criado com permissões de escrita (setores) e leitura (grupos) definidas.

---

### ETAPA 5 — Login do Operador / Analista

1. Usuário acessa a URL do sistema e faz login com suas credenciais
2. É direcionado ao **Dashboard** com resumo dos documentos

---

### ETAPA 6 — Criar o Documento

> **Onde:** Gestão → Criar Documento

1. No menu lateral, clique em **Gestão**
2. Clique no card **Criar Documento**
3. Preencha a coluna esquerda (metadados):
   - **Título** e **Código** (ex: `PO-001`)
   - **Setor** (somente os setores que o usuário tem permissão aparecem)
   - **Pasta** (organização na árvore)
   - **Responsável** e **Tags**
   - **Data de validade** e **Data de revisão** (se aplicável)
   - **Grupos de acesso** (quem poderá visualizar — vazio = todos veem)
   - **Exigir aceite** (se o usuário precisa confirmar a leitura)
   - **Formulário vinculado** (opcional — o aceite ocorre ao responder o formulário)
4. Escreva o conteúdo no **editor visual** (coluna direita)
   - Use Expandir editor para tela cheia
5. Clique em **Salvar rascunho**

> **Resultado:** Documento criado com status `Rascunho`. Não visível para usuários finais ainda.

---

### ETAPA 7 — Solicitar Publicação (Operador)

> Esta etapa é executada pelo **Operador** (não pode publicar diretamente).

1. Acesse **Gestão → Documentos**
2. Localize o documento em `Rascunho`
3. Clique em **Solicitar publicação**
4. Status muda para `Aguardando aprovação`

> **Resultado:** Documento aguarda aprovação do Analista ou Administrador.

---

### ETAPA 8 — Aprovar e Publicar (Analista ou Administrador)

> Esta etapa é executada pelo **Analista** ou **Administrador**.

1. Acesse **Gestão → Documentos**
2. Localize o documento em `Aguardando aprovação`
3. Clique em **Publicar**
4. Status muda para `Publicado`
5. A versão `1.0` é criada automaticamente
6. O documento aparece na árvore pública do módulo **Documentos**

> **Resultado:** Documento publicado e visível para os usuários autorizados.

---

### Resumo do fluxo de publicação

```
Administrador        Operador / Analista         Sistema
──────────────       ─────────────────────       ─────────────────────────
Cria setor
Cria grupo
Cria pastas
Cria usuário
                     Login
                     Cria documento              → status: Rascunho
                     Solicita publicação         → status: Aguardando aprovação
                     Aprova publicação           → status: Publicado
                                                 → versão 1.0 criada
                                                 → aparece na árvore pública
```

---

---

## FLUXO 2 — Usuário final acessando um documento publicado

> Quem executa: **Usuário Final** (qualquer perfil autenticado com acesso ao grupo)

---

### ETAPA 1 — Login

1. Usuário acessa a URL do sistema
2. Informa suas credenciais (usuário e senha)
3. Clica em **Entrar no sistema**
4. É direcionado ao **Dashboard**

---

### ETAPA 2 — Acessar o módulo Documentos

1. No menu lateral, clique em **Documentos**
2. A árvore de documentos é exibida, organizada por:
   ```
   Setor
     └── Pasta raiz
           └── Subpasta
                 └── Documento
   ```
3. Apenas documentos **publicados** e que pertencem a um **grupo que o usuário faz parte** aparecem
   - Se o documento não tiver grupo definido, é visível para todos

---

### ETAPA 3 — Navegar na árvore e abrir o documento

1. Clique em um **Setor** para expandir as pastas
2. Clique em uma **Pasta** para ver as subpastas e documentos
3. Clique no nome do **Documento** para abrir o leitor

---

### ETAPA 4 — Ler o documento

Na tela de leitura, o usuário vê:
- **Código** do documento (ex: `PO-001`)
- **Título** e **Descrição / Resumo**
- **Metadados:** versão atual, data de publicação, responsável, data de validade
- Badge `Vencido` se o documento passou da data de validade
- **Conteúdo completo** do documento

---

### ETAPA 5A — Aceite simples (sem formulário vinculado)

> Apenas quando o documento tem `Exigir aceite = Sim` e nenhum formulário vinculado.

1. No final do documento, aparece o bloco:
   > *"Este documento requer que você confirme ter lido e compreendido o conteúdo."*
2. Clique em **Li e aceito este documento**
3. O aceite é registrado com data e hora
4. Na próxima visita ao mesmo documento, aparece:
   > *"Documento aceito em DD/MM/AAAA às HH:MM"*

---

### ETAPA 5B — Aceite via formulário (formulário vinculado)

> Quando o documento tem um formulário vinculado.

1. No final do documento, aparece o bloco:
   > *"Para confirmar que você leu, responda o formulário vinculado: [Nome do formulário]"*
2. Clique em **Responder Formulário**
3. O formulário abre com o banner:
   > *"Ao concluir este formulário, sua leitura do documento vinculado será confirmada automaticamente."*
4. Preencha todos os campos obrigatórios
5. Clique em **Enviar resposta**
6. O sistema registra a resposta do formulário **e** cria o aceite do documento automaticamente
7. O usuário é redirecionado de volta para o documento, que agora exibe:
   > *"Formulário respondido e documento aceito"*

---

### ETAPA 6 — Republicação (reset de aceite)

> Quando o documento é **despublicado e republicado**, uma nova versão é criada.

- O aceite anterior pertence à versão antiga
- Na nova versão publicada, o usuário precisará aceitar novamente (etapa 5A ou 5B)
- Isso garante que todos confirmem ter lido a versão mais atual

---

### Resumo do fluxo do usuário final

```
Usuário Final                           Sistema
─────────────────────────────────────   ──────────────────────────────────────
Login
Abre módulo Documentos                  → exibe árvore filtrada por grupo
Navega: Setor > Pasta > Subpasta
Clica no documento                      → abre leitor público

[SEM aceite requerido]
  Lê o documento
  Sai normalmente

[COM aceite simples]
  Clica "Li e aceito"                   → DocumentAcceptance criado
  Próxima visita: badge "Aceito em..."

[COM formulário vinculado]
  Clica "Responder Formulário"
  Preenche e envia                      → FormResponse criado
                                        → DocumentAcceptance criado automaticamente
  Redirecionado ao documento            → badge "Formulário respondido e aceito"

[Documento republicado]
  Usuário precisa aceitar novamente     → aceite da versão antiga não vale
```

---

*Gerado em: 2026-05-31 | Central Documentos v1.0.0*
