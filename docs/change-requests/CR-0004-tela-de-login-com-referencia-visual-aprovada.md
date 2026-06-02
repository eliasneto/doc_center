# CR-0004 - Tela de login com referencia visual aprovada

## Contexto

O produto precisa de uma tela de login com apresentacao mais intencional e alinhada a uma referencia visual aprovada pelo solicitante. A necessidade nao e mudar a regra de autenticacao do MVP, e sim definir com clareza a experiencia visual esperada para a entrada do sistema.

## Decisao de produto

Para o MVP, a tela de login do DocControl deve seguir uma referencia visual aprovada, inspirada no modelo apresentado pelo solicitante:

- card central destacado;
- composicao em duas areas principais;
- painel institucional de apresentacao;
- painel de autenticacao com formulario objetivo;
- contraste forte entre fundo externo e area principal de acesso.

## Regras aprovadas

### 1. Estrutura visual

- Em desktop, a tela deve priorizar um card central dividido entre painel institucional e painel de login.
- O painel institucional deve comunicar o nome do sistema, proposta resumida ou mensagem institucional curta.
- O painel de login deve concentrar titulo, apoio textual, campos e CTA principal.

### 2. Conteudo minimo

- Campo de identificacao do usuario.
- Campo de senha.
- Botao principal de entrada.
- Espaco para mensagens de erro ou orientacao.

### 3. Responsividade

- Em telas menores, a interface pode reorganizar os paines verticalmente.
- A adaptacao mobile deve preservar contraste, legibilidade, hierarquia e clareza de acao.

### 4. Uso da referencia

- A imagem enviada funciona como referencia visual aprovada para estilo, atmosfera, hierarquia e composicao.
- O frontend nao deve copiar literalmente marcas, textos ou identidades de outro sistema.
- A entrega final deve reinterpretar a referencia para a identidade do DocControl.

## Impacto esperado

- Melhorar a percepcao inicial de qualidade do sistema.
- Dar uma entrada mais profissional e coerente com o produto.
- Reduzir a sensacao de tela generica no primeiro contato do usuario.

## Itens impactados

- `BUSINESS_RULES.md`
- `BACKLOG.md`
- `ROADMAP.md`

## Agente recomendado para execucao

`frontend_layout`

Motivo: a mudanca e principalmente de experiencia visual, layout, responsividade e hierarquia de interface da tela de login.
