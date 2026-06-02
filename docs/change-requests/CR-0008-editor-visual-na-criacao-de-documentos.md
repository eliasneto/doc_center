# CR-0008 - Editor visual na criacao de documentos

## Origem

Solicitacao do product owner para que a tela de `Criar documento` evolua do formulario basico atual para uma experiencia visual de autoria semelhante a referencia aprovada em imagem.

## Motivacao

O fluxo atual de criacao dentro do `Gerenciador Sistema` ja resolve cadastro minimo, mas ainda nao entrega uma experiencia de edicao rica para o conteudo do documento.

Sem essa evolucao:

- a criacao continua excessivamente dependente de campo textual simples;
- a formatacao do documento fica limitada para uso operacional do negocio;
- o usuario interno nao enxerga uma experiencia moderna de autoria dentro do proprio sistema.

## Decisao de produto

Fica aprovado que a tela de criacao de documentos do `Gerenciador Sistema` evolua para um editor visual rico, inspirado na referencia aprovada.

Essa tela deve:

1. manter o contexto do cadastro do documento dentro da aplicacao;
2. oferecer modo `Visual` como experiencia principal de autoria;
3. oferecer modo `HTML avancado` como alternativa para usuarios internos autorizados;
4. disponibilizar uma barra de ferramentas rica para formatacao e insercao de componentes;
5. preservar linguagem visual coerente com o layout autenticado do DocControl, sem copia literal da referencia externa.

## Escopo funcional aprovado

### Estrutura geral da tela

- a tela continua vinculada ao fluxo de `Criar documento` do `Gerenciador Sistema`;
- o topo deve deixar claro que o usuario esta montando o conteudo do documento;
- a area principal da tela deve priorizar o editor e reduzir distracoes laterais;
- a experiencia deve funcionar em desktop e mobile, com reorganizacao responsiva dos controles.

### Modos de edicao

- o editor deve ter, no minimo, os modos `Visual` e `HTML avancado`;
- o modo `Visual` deve abrir ativo por padrao;
- a troca de modo deve deixar evidente qual experiencia esta ativa;
- o sistema deve preservar o conteudo ao alternar entre os modos, respeitando os limites tecnicos da implementacao.

### Barra de ferramentas visual

- o modo `Visual` deve oferecer controles de tipografia e formatacao basica;
- a barra deve permitir, no minimo, aplicar negrito, italico, sublinhado, alinhamento e listas;
- o editor deve permitir aplicacao de estilos de titulo e paragrafo;
- a interface deve prever acoes para inserir links, imagens, tabelas e blocos de destaque;
- o editor pode expor atalhos de construcao estrutural, como adicionar ou remover linhas e colunas em blocos tabulares, quando tecnicamente viavel no recorte implementado.

### Area de conteudo

- a area de escrita deve ocupar a maior parte da tela;
- o estado inicial deve convidar o usuario a montar o primeiro rascunho visual da documentacao;
- o editor deve aceitar blocos de texto longos e formatacao progressiva;
- o conteudo criado continua pertencendo ao documento do MVP e deve respeitar as regras ja aprovadas de status e versionamento.

## Impacto esperado

### Frontend

- evolucao da tela de criacao para um workspace de autoria visual;
- composicao de toolbar rica e responsiva;
- alternancia clara entre modos `Visual` e `HTML avancado`;
- area ampla de edicao focada no conteudo.

### Backend

- adaptacao do contrato de persistencia do campo de conteudo para suportar edicao rica;
- validacoes compativeis com o modo visual e com o modo HTML avancado;
- preservacao das regras de criacao em `Rascunho`, permissao e classificacao do documento.

## Backlog impactado

- BG-006
- novo BG-024

## Fora do escopo desta mudanca

- importacao automatica de arquivos Word, PDF ou equivalentes;
- colaboracao simultanea em tempo real por varios usuarios;
- biblioteca completa de componentes personalizados sem aprovacao de novo recorte;
- publicacao automatica do documento sem passar pelo fluxo editorial oficial.

## Pendencias abertas

Fica aberta apenas a definicao tecnica do editor a ser adotado e do contrato final de persistencia do conteudo rico.

## Proximo agente recomendado

`software_architect`
