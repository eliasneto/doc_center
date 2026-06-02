# BUSINESS RULES

## Objetivo

Consolidar as regras oficiais de negocio do DocControl a partir do [`PRODUCT_BRIEF.md`](./PRODUCT_BRIEF.md). Este documento e a referencia principal para validacao funcional do MVP.

## Perfis iniciais

| Codigo | Perfil | Descricao resumida |
| --- | --- | --- |
| PERFIL-001 | Usuario final | Consulta apenas documentos publicados. Futuramente podera responder formularios e consumir conteudos da Academia. |
| PERFIL-002 | Operador | Cria, edita e solicita publicacao ou retirada de publicacao de documentos. |
| PERFIL-003 | Analista | Faz tudo que o Operador faz e tambem publica documentos e aprova retirada de publicacao. |
| PERFIL-004 | Administrador | Faz tudo que o Analista faz e tambem gerencia usuarios, tipos de documentos, configuracoes e controles internos. |

## Regras de acesso e autenticacao

| ID | Regra |
| --- | --- |
| BR-001 | Todo usuario deve realizar login para acessar o sistema. |
| BR-002 | Usuarios do sistema sao cadastrados inicialmente pelo administrador. |
| BR-003 | O MVP deve trabalhar com os perfis usuario final, operador, analista e administrador. |
| BR-004 | Na primeira versao, o perfil usuario final deve ter acesso apenas a leitura de documentos publicados. |
| BR-005 | Rotas internas e telas administrativas devem ficar acessiveis apenas para usuarios autenticados com permissao compativel. |
| BR-006 | O perfil Operador pode criar, editar, solicitar publicacao e solicitar retirada de publicacao de documentos. |
| BR-007 | O perfil Analista pode criar, editar, solicitar publicacao, publicar documentos e aprovar retirada de publicacao. |
| BR-008 | O perfil Administrador possui acesso total ao fluxo de documentos do MVP, alem das funcoes administrativas do sistema. |
| BR-050 | A tela de login do sistema deve seguir o layout visual aprovado como referencia de produto, com composicao institucional em duas areas: painel de identidade e painel de autenticacao. |
| BR-051 | A tela de login deve apresentar, no minimo, titulo do sistema, mensagem curta de apoio, campo de identificacao do usuario, campo de senha e botao principal de entrada. |
| BR-052 | Em desktop, a tela de login deve priorizar o formato de card central dividido entre area institucional e area de formulario. |
| BR-053 | Em dispositivos menores, a experiencia de login deve permanecer legivel, responsiva e coerente com a identidade visual aprovada, ainda que a composicao seja reorganizada verticalmente. |
| BR-054 | A referencia visual aprovada deve orientar o frontend quanto a atmosfera, hierarquia, contraste e estilo geral, sem obrigar reproducao literal de marcas, textos ou elementos de outro sistema. |
| BR-055 | Apos autenticacao bem-sucedida, o usuario deve ser direcionado para uma tela principal interna do sistema. |
| BR-056 | A tela principal interna deve apresentar, no minimo, menu lateral, area principal de conteudo, area de identificacao do usuario autenticado e acao clara de sair do sistema. |
| BR-057 | O menu lateral do MVP deve usar a estrutura de modulos do produto: Documentos, Formularios, Academia Howbe, Gerenciador Sistema e Administrador Sistema. |
| BR-058 | A exibicao e o estado de disponibilidade dos itens do menu devem respeitar o perfil do usuario e o escopo do MVP, podendo existir itens futuros visiveis como desabilitados ou marcados como em breve. |
| BR-059 | A referencia visual aprovada para a tela principal deve orientar composicao, hierarquia, espacamento e atmosfera visual, sem copia literal de nomes, marcas ou textos do sistema de origem. |
| BR-060 | A tela principal autenticada deve oferecer um painel inicial com informacoes resumidas do modulo de Documentos, priorizando indicadores relevantes para o perfil autenticado. |
| BR-061 | Enquanto modulos futuros nao tiverem implementacao funcional no MVP, suas entradas podem aparecer no menu como navegaveis para paginas-placeholder ou como itens indisponiveis, desde que isso fique claro para o usuario. |
| BR-062 | A navegacao principal deve ser pensada como um layout reutilizavel para futuras telas internas do sistema, e nao apenas como uma pagina isolada. |

## Regras de documentos

| ID | Regra |
| --- | --- |
| BR-009 | Todo documento do MVP deve ser criado dentro da propria aplicacao. |
| BR-010 | O MVP nao deve permitir importacao de documentos externos como Word, PDF ou arquivos soltos. |
| BR-011 | Todo documento deve possuir titulo, tipo principal, conteudo, status e informacao de versao publicada atual. |
| BR-012 | Cada documento deve estar vinculado obrigatoriamente a um tipo principal e, preferencialmente, a uma subcategoria. |
| BR-013 | Os tipos principais de documento podem ser criados, editados, ativados, inativados e excluidos pelo Administrador Sistema, respeitando as regras de integridade do produto. |
| BR-014 | As subcategorias podem ser criadas, editadas, ativadas, inativadas e excluidas pelo Administrador Sistema, respeitando as regras de integridade do produto. |
| BR-015 | A arvore de documentos apresentada ao usuario final deve ser construida com base nos tipos principais e nas subcategorias ativas. |
| BR-046 | Ao selecionar um tipo principal no cadastro ou na edicao de documento, o campo de subcategoria deve exibir apenas subcategorias pertencentes ao tipo principal selecionado. |
| BR-047 | Se o usuario alterar o tipo principal e a subcategoria antes escolhida deixar de ser compativel, o sistema deve limpar ou bloquear a selecao invalida antes de salvar. |
| BR-048 | A exclusao de um tipo principal ou subcategoria so deve ser permitida quando nao houver documentos ou estruturas dependentes vinculadas; caso contrario, o sistema deve orientar uso de inativacao ou reclassificacao. |
| BR-063 | Ao clicar no item de menu `Documentos`, o sistema deve abrir a tela principal do modulo de Documentos com navegacao em arvore. |
| BR-064 | A arvore do modulo de Documentos deve ser vertical, expansivel e recolhivel, permitindo navegar progressivamente por tipo principal, subcategoria e documentos. |
| BR-065 | A interacao da arvore deve priorizar uma experiencia moderna e clara, com estados visuais de expandido, recolhido, item ativo, hover e foco. |
| BR-066 | A expansao da arvore deve acontecer sem recarregar desnecessariamente toda a pagina, preservando contexto visual e facilitando exploracao sequencial da hierarquia. |
| BR-067 | Nos niveis finais da arvore, o usuario deve conseguir identificar e abrir os documentos publicados vinculados a cada subcategoria ou tipo principal. |
| BR-068 | A tela do modulo de Documentos pode usar painel vertical principal de arvore com area complementar de conteudo, detalhes ou leitura, desde que a navegacao permanezca simples e objetiva. |
| BR-069 | Para usuarios finais, a arvore do modulo de Documentos deve exibir apenas documentos com status `Publicado`. |
| BR-070 | Quando um tipo principal nao possuir subcategorias ativas, o sistema pode exibir diretamente os documentos publicados ligados a esse tipo, mantendo a consistencia da navegacao. |
| BR-071 | A arvore deve estar preparada para crescimento de volume, com estrutura adequada para varios niveis expandidos sem comprometer legibilidade ou usabilidade. |
| BR-072 | Ao clicar em `Gerenciador Sistema`, o usuario interno autorizado deve acessar a tela administrativa interna de documentos do MVP. |
| BR-073 | A tela de documentos do `Gerenciador Sistema` deve exibir grid com todos os documentos, independentemente do status, respeitando a permissao do usuario autenticado. |
| BR-074 | A tela de documentos do `Gerenciador Sistema` deve apresentar um botao principal de `Criar documento` como ponto de entrada do fluxo de cadastro interno. |
| BR-075 | O usuario final nao deve visualizar ou acessar a tela administrativa de documentos do `Gerenciador Sistema`. |
| BR-076 | A tela de criacao de documentos do `Gerenciador Sistema` deve evoluir para um editor visual rico como experiencia principal de autoria. |
| BR-077 | O editor de criacao deve oferecer, no minimo, os modos `Visual` e `HTML avancado`, com `Visual` ativo por padrao. |
| BR-078 | O modo `Visual` deve permitir, no minimo, formatacao tipografica basica, titulos, paragrafos, listas, alinhamentos e blocos de destaque. |
| BR-079 | O editor deve permitir insercao de links, imagens e tabelas dentro do conteudo do documento, conforme os limites tecnicos aprovados para o MVP. |
| BR-080 | A tela de criacao deve priorizar uma area ampla de edicao e reduzir elementos laterais que concorram com a atividade principal de autoria. |
| BR-081 | A alternancia entre `Visual` e `HTML avancado` deve preservar o conteudo ja digitado, salvo limitacoes tecnicas explicitamente tratadas na implementacao. |
| BR-082 | A referencia visual aprovada para a criacao de documentos deve orientar toolbar, hierarquia, espacamento e atmosfera do editor, sem exigir copia literal de marcas, textos ou interface externa. |

## Regras de status e publicacao

| ID | Regra |
| --- | --- |
| BR-016 | Todo documento novo deve iniciar com status `Rascunho`. |
| BR-017 | Os status previstos no MVP sao `Rascunho`, `Aguardando aprovacao` e `Publicado`. |
| BR-018 | Documentos em `Rascunho` nao podem aparecer para consulta do usuario final. |
| BR-019 | Documentos em `Aguardando aprovacao` nao podem aparecer para consulta do usuario final. |
| BR-020 | Apenas documentos com status `Publicado` podem aparecer na arvore de documentos do modulo Documentos. |
| BR-021 | O grid do Gerenciador Sistema deve exibir todos os documentos, independentemente do status. |
| BR-022 | Quando o Operador solicitar publicacao de um rascunho, o documento deve ir para `Aguardando aprovacao`. |
| BR-023 | Quando Analista ou Administrador aprovarem a publicacao, o documento deve ir para `Publicado`. |
| BR-024 | Quando o Operador solicitar retirada de publicacao, o documento deve sair do estado operacional de publicado e ir para `Aguardando aprovacao` ate decisao de Analista ou Administrador. |
| BR-025 | Quando Analista ou Administrador aprovarem a retirada de publicacao, o documento deve voltar para `Rascunho`. |

## Regras de versionamento

| ID | Regra |
| --- | --- |
| BR-026 | Todo documento deve possuir controle de versao no padrao `Maior.Menor`. |
| BR-027 | A primeira publicacao oficial de um documento deve gerar a versao `1.0`. |
| BR-028 | Edicoes em documentos ainda em `Rascunho` nao devem gerar nova versao publicada. |
| BR-029 | Uma nova versao oficial deve ser gerada apenas quando um documento for publicado novamente. |
| BR-030 | Alteracoes comuns devem incrementar automaticamente a versao menor na nova publicacao. |
| BR-031 | Alteracoes relevantes devem permitir incremento manual da versao maior por Analista ou Administrador no momento da publicacao. |
| BR-032 | O historico de versoes deve preservar conteudo, status, usuario responsavel e data da alteracao. |
| BR-033 | O historico de versoes nao deve ser apagado fisicamente no MVP. |

## Regras de modulos e escopo

| ID | Regra |
| --- | --- |
| BR-034 | A versao 1 do produto deve focar exclusivamente no modulo de Documentos. |
| BR-035 | Os modulos Formularios e Academia Howbe podem existir no menu ou na estrutura de navegacao, mas nao devem ter implementacao funcional no MVP. |
| BR-036 | O modulo Gerenciador Sistema deve concentrar a gestao interna de documentos no MVP. |
| BR-037 | O modulo Administrador Sistema deve permitir, no minimo, cadastro e gestao basica de usuarios, alem da gestao de tipos principais e subcategorias de documentos. |

## Regras futuras ja reservadas no produto

| ID | Regra |
| --- | --- |
| BR-038 | Quando o modulo Formularios for implementado, os formularios tambem deverao ser criados dentro do proprio sistema. |
| BR-039 | A versao 2 deve focar em criacao, publicacao, resposta e consulta de formularios. |
| BR-040 | A versao 3 deve focar na Academia Howbe, incluindo treinamentos, videos, slides, provas, pesquisas e certificados. |
| BR-041 | Na primeira implementacao da Academia Howbe, o formato preferencial para slides deve ser PDF; PPTX fica como evolucao futura com conversao adequada. |

## Regras complementares de operacao via Django Admin

| ID | Regra |
| --- | --- |
| BR-042 | As entidades administrativas e operacionais do MVP devem tambem estar disponiveis no Django Admin para uso do Administrador do sistema. |
| BR-043 | O Django Admin deve permitir consulta, cadastro, edicao, exclusao controlada e operacoes administrativas compativeis com o fluxo do MVP para usuarios, classificacao de documentos, documentos, status e historico de versoes. |
| BR-044 | O uso do Django Admin complementa as telas da aplicacao e nao substitui a experiencia funcional prevista para os usuarios de negocio. |
| BR-045 | O acesso ao Django Admin deve ficar restrito a perfis administrativos autorizados pela empresa, com foco inicial no Administrador. |
| BR-049 | Em telas orientadas a usuarios de negocio e no backoffice administrativo, a nomenclatura de interface deve usar `Classificacao de documentos` no lugar de `Taxonomy`. |

## Estrutura inicial de classificacao

Os tipos principais iniciais sugeridos para o MVP sao:

1. Processos
2. Politicas
3. Instrucoes de Trabalho
4. Manuais e Sistemas
5. Orientacoes
6. Informacoes Diarias
7. Base de Conhecimento

Cada tipo principal deve permitir a estrutura inicial descrita no [`PRODUCT_BRIEF.md`](./PRODUCT_BRIEF.md), incluindo subcategorias como `Processos Operacionais`, `Politicas Institucionais`, `Tutoriais de Uso de Sistemas` e equivalentes.

Essa estrutura inicial deve ser tratada como carga recomendada de partida e nao como lista fixa imutavel do MVP. O Administrador Sistema pode evoluir os tipos principais e subcategorias conforme a governanca da empresa, respeitando as regras de integridade definidas neste documento.

Para usuarios de negocio, administradores operacionais e futuras telas do sistema, o agrupamento tecnico hoje associado a taxonomia deve ser apresentado com a nomenclatura `Classificacao de documentos`.

## Diretriz de tela principal

Para a primeira entrega da area autenticada, a tela principal deve reinterpretar a referencia visual aprovada como um painel interno do DocControl, com identidade propria.

As diretrizes minimas de produto para essa tela sao:

1. menu lateral escuro e persistente como elemento principal de navegacao;
2. area central clara para conteudo, com destaque para boas-vindas e resumo operacional;
3. agrupamento dos modulos do sistema de forma legivel e orientada a negocio;
4. bloco de usuario autenticado e saida do sistema visiveis no layout;
5. cards ou indicadores iniciais ligados ao contexto de Documentos no MVP;
6. estrutura pronta para ser reaproveitada nas demais telas internas.

## Diretriz de tela do Gerenciador Sistema

Para o modulo `Gerenciador Sistema`, a experiencia principal interna do MVP deve concentrar a gestao de documentos.

As diretrizes minimas de produto para essa tela sao:

1. a entrada do modulo acontece ao clicar em `Gerenciador Sistema` no menu principal;
2. a tela deve listar documentos em formato administrativo claro e orientado a operacao;
3. o CTA `Criar documento` deve ficar evidente como acao principal;
4. os filtros minimos por status e tipo principal devem ficar disponiveis;
5. a linguagem visual deve permanecer coerente com o layout autenticado do DocControl.

## Diretriz de tela de documentos

Para o modulo `Documentos`, a experiencia principal de consulta deve acontecer por uma arvore vertical interativa.

As diretrizes minimas de produto para essa tela sao:

1. a entrada do modulo acontece ao clicar em `Documentos` no menu principal;
2. a arvore deve permitir expandir tipo principal, depois subcategoria e depois documentos;
3. a navegacao deve deixar claro em qual nivel o usuario esta;
4. a interface deve parecer moderna, leve e orientada a exploracao;
5. o comportamento da arvore deve servir tanto para estado vazio quanto para estrutura populada;
6. a tela deve estar pronta para evoluir depois com busca, filtros e leitura integrada.

## Diretriz de tela de criacao de documentos

Para o fluxo de `Criar documento` do `Gerenciador Sistema`, a experiencia principal deve assumir formato de workspace de autoria visual.

As diretrizes minimas de produto para essa tela sao:

1. o modo `Visual` deve ser a entrada principal do editor;
2. o modo `HTML avancado` deve existir como alternativa complementar para usuarios internos;
3. a toolbar deve expor acoes claras de formatacao, estrutura e insercao de conteudo;
4. a area de escrita deve dominar a composicao da pagina;
5. a tela deve parecer uma experiencia de edicao moderna e orientada a producao de documentacao;
6. a interface deve permanecer coerente com o layout autenticado do DocControl.

## Pendencias de produto registradas

No momento, nao ha pendencias de produto abertas para o escopo funcional do MVP de Documentos. Novas duvidas de escopo devem ser registradas em backlog ou em novo change request.
