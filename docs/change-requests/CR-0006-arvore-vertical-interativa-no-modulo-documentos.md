# CR-0006 - Arvore vertical interativa no modulo Documentos

## Origem

Solicitacao do product owner para que o item de menu `Documentos` abra uma tela com arvore vertical moderna e interativa, expandindo progressivamente tipos principais, subcategorias e documentos.

## Motivacao

O modulo de Documentos e o coracao funcional do MVP, entao sua experiencia de navegacao precisa ser clara, intuitiva e visualmente forte.

O comportamento desejado e:

- entrar no modulo pelo menu principal;
- visualizar uma arvore vertical;
- expandir niveis progressivamente;
- navegar ate os documentos de forma natural.

## Decisao de produto

Fica aprovado que a tela do modulo `Documentos` use uma arvore vertical interativa como experiencia principal de consulta.

Essa arvore deve:

1. abrir a partir do clique no item de menu `Documentos`;
2. suportar expansao e recolhimento de niveis;
3. navegar por tipo principal, subcategoria e documento;
4. evidenciar item ativo e hierarquia atual;
5. manter uma linguagem visual moderna, limpa e responsiva.

## Estrutura funcional aprovada

### Hierarquia da arvore

- Tipo principal
- Subcategoria
- Documento

Quando um tipo principal nao tiver subcategoria ativa aplicavel, o sistema pode exibir os documentos diretamente abaixo dele.

### Regras de exibicao

- para o usuario final, aparecem apenas documentos publicados;
- a arvore pode carregar toda a estrutura inicial de uma vez ou expandir por demanda, desde que a UX seja fluida;
- a expansao nao deve quebrar o contexto de navegacao do usuario;
- estados vazios devem ser tratados com clareza.

### Experiencia esperada

- arvore vertical com boa legibilidade;
- indicacao visual de itens expansivos;
- animacao ou transicao leve ao abrir e fechar niveis;
- destaque de item selecionado;
- comportamento responsivo para desktop e mobile.

### Area complementar da tela

A arvore pode ocupar a lateral ou parte principal da tela, com uma area complementar para:

- resumo do item selecionado;
- lista de documentos do ramo atual;
- visualizacao do documento aberto;
- estado orientativo quando nada estiver selecionado.

## Impacto esperado

### Frontend

- criacao da tela do modulo `Documentos`;
- construcao do componente de arvore reutilizavel;
- definicao de estados de expansao, recolhimento e selecao;
- tratamento visual de ramo vazio, loading e item ativo.

### Backend

- rota do modulo `Documentos`;
- entrega da hierarquia publicada para a arvore;
- suporte a abertura de documento a partir do item selecionado;
- preparacao para evolucao futura com filtros e busca.

## Backlog impactado

- BG-009
- novo BG-021
- novo BG-022

## Pendencias abertas

Nenhuma pendencia de produto aberta nesta decisao.
