# CR-0005 - Tela principal autenticada com menu e painel inicial

## Origem

Solicitacao do product owner para que o sistema tenha uma tela principal interna inspirada na referencia visual aprovada, com menu lateral e painel inicial.

## Motivacao

O produto ja possui a tela de login com linguagem visual definida, mas ainda precisa de uma tela principal interna coerente com essa identidade e com a navegacao prevista no `PRODUCT_BRIEF`.

Sem essa tela:

- o sistema ainda nao entrega a experiencia principal de uso apos o login;
- o menu do MVP nao aparece de forma consolidada para o usuario;
- frontend e backend ficam sem um contrato claro para layout autenticado, roteamento e painel inicial.

## Decisao de produto

Fica aprovado que o MVP passe a ter uma tela principal autenticada com:

1. menu lateral persistente;
2. area principal de conteudo;
3. identificacao do usuario autenticado;
4. acao de logout;
5. painel inicial com cards de resumo do modulo de Documentos.

A referencia visual enviada deve ser tratada como inspiracao aprovada para estrutura, espacamento, atmosfera e hierarquia, mas o frontend deve reinterpretar o resultado para a identidade do DocControl sem copiar literalmente marcas, textos ou nomes do sistema de origem.

## Escopo funcional aprovado

### Estrutura principal

- menu lateral no lado esquerdo;
- area central para conteudo;
- cabecalho ou barra utilitaria superior quando fizer sentido;
- rodape discreto opcional;
- layout reutilizavel para outras paginas internas.

### Menu lateral do MVP

O menu deve refletir a estrutura do produto:

- Documentos
- Formularios
- Academia Howbe
- Gerenciador Sistema
- Administrador Sistema

Itens fora do escopo funcional da V1 podem aparecer como indisponiveis, em breve ou placeholder, desde que isso fique claro visualmente.

### Painel inicial

O painel inicial deve exibir boas-vindas e resumo visual do modulo de Documentos.

Para a primeira entrega, os indicadores podem comecar com dados reais simples do backend ou com estado vazio coerente, desde que a estrutura esteja pronta para evolucao.

### Regras de acesso

- usuario autenticado entra na tela principal apos login;
- visibilidade e disponibilidade do menu respeitam o perfil autenticado;
- usuario final nao recebe opcoes internas incompatíveis com seu perfil;
- administradores e perfis internos podem acessar areas internas compativeis com suas permissoes.

## Impacto esperado

### Frontend

- criacao de um layout autenticado reutilizavel;
- criacao do menu lateral principal;
- criacao do painel inicial com cards de resumo;
- criacao de estados visuais para item ativo, item futuro e area vazia;
- responsividade para desktop e mobile.

### Backend

- rota principal autenticada apos login;
- injecao de contexto do usuario autenticado;
- definicao do menu conforme perfil e permissao;
- exposicao dos dados minimos do painel inicial;
- placeholders ou redirecionamentos controlados para modulos ainda nao implementados.

## Backlog impactado

- BG-001
- BG-005
- BG-009
- BG-010
- BG-018
- novo BG-019
- novo BG-020

## Pendencias abertas

Nenhuma pendencia de produto aberta nesta decisao.
