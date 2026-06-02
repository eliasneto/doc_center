# ROADMAP

## Objetivo

Transformar o escopo do [`PRODUCT_BRIEF.md`](./PRODUCT_BRIEF.md) em uma sequencia de entregas clara para arquitetura, implementacao e validacao.

## Visao de releases

| Versao | Tema | Objetivo principal | Status |
| --- | --- | --- | --- |
| V1 | Documentos | Entregar autenticacao, administracao basica e ciclo completo de criacao, versionamento e publicacao de documentos. | Planejada |
| V2 | Formularios | Permitir criacao, publicacao, resposta e consulta de formularios internos. | Futuro |
| V3 | Academia Howbe | Entregar treinamentos, midias, avaliacoes, pesquisas e certificados. | Futuro |

## Roadmap da V1 - MVP Documentos

### Fase 1 - Fundacao de acesso

- Login com usuario e senha.
- Tela de login com referencia visual aprovada e identidade institucional clara.
- Protecao de acesso a area interna.
- Redirecionamento para tela inicial autenticada.
- Tela principal autenticada com menu lateral reutilizavel.
- Menu lateral com modulos previstos pelo produto.
- Painel inicial com resumo do modulo de Documentos.

### Fase 2 - Administracao basica

- Cadastro inicial de usuarios pelo administrador.
- Edicao, ativacao e inativacao de usuarios.
- Cadastro, manutencao e exclusao controlada de tipos principais e subcategorias pelo Administrador Sistema.
- Estrutura inicial de perfis com governanca definida para Operador, Analista e Administrador.
- Disponibilizacao complementar das entidades administrativas no Django Admin.
- Uso de nomenclatura de negocio para classificacao de documentos no lugar de termos tecnicos de interface.

### Fase 3 - Producao de documentos

- Criacao de documentos dentro do sistema.
- Edicao de documentos existentes.
- Botao principal de `Criar documento` na tela do `Gerenciador Sistema`.
- Editor visual rico na tela de criacao, com alternancia entre `Visual` e `HTML avancado`.
- Associacao de documento a tipo principal e subcategoria com filtro dependente do tipo selecionado.
- Status `Rascunho`, `Aguardando aprovacao` e `Publicado`.

### Fase 4 - Versionamento e rastreabilidade

- Geracao da versao inicial `1.0` na primeira publicacao.
- Incremento automatico de versao menor em publicacoes comuns.
- Incremento manual de versao maior por Analista ou Administrador em alteracoes relevantes.
- Preservacao de historico com autor e data.
- Registro de data de publicacao.

### Fase 5 - Consulta e publicacao

- Tela de documentos no `Gerenciador Sistema` para operacao interna.
- Grid administrativo com todos os documentos.
- Filtros minimos por status e tipo.
- Arvore de documentos exibindo apenas conteudos publicados.
- Navegacao vertical interativa no modulo `Documentos`, com expansao progressiva de tipo principal, subcategoria e documento.
- Experiencia de consulta simples para o usuario final.

### Fase 6 - Preparacao de evolucao

- Presenca estrutural dos modulos Formularios e Academia Howbe sem funcionalidade ativa.
- Organizacao do produto para expansao futura sem comprometer o MVP.

## Fora do roadmap da V1

- Importacao de documentos externos.
- Formularios funcionais.
- Academia Howbe funcional.
- Upload de videos e slides.
- Certificados, provas e pesquisas.
- Notificacoes por e-mail.
- Assinatura eletronica.
- Fluxos complexos de aprovacao.
- Integracoes externas.
- Controle formal de aceite ou ciencia de leitura.

## Marcos de saida esperados da V1

| Marco | Resultado esperado |
| --- | --- |
| M1 | Usuario acessa uma tela de login coerente com a identidade do produto, autentica com sucesso e navega pelo menu principal. |
| M1.1 | Usuario autenticado aterrissa em uma tela principal interna com layout reutilizavel, menu lateral, identificacao de perfil e resumo inicial do modulo de Documentos. |
| M2 | Administrador consegue cadastrar usuarios e gerir a classificacao de documentos, incluindo tipos principais e subcategorias. |
| M3 | Usuario interno cria e atualiza documentos com versionamento. |
| M3.1 | Usuario interno acessa `Gerenciador Sistema`, visualiza a listagem administrativa de documentos e encontra um CTA claro para `Criar documento`. |
| M3.2 | Usuario interno abre a tela de criacao e encontra um editor visual rico, com modos `Visual` e `HTML avancado`, barra de ferramentas contextual e area ampla de autoria. |
| M4 | Documento publicado aparece apenas na arvore publica; documentos nao publicados permanecem fora dela. |
| M4.1 | O modulo `Documentos` oferece navegacao em arvore vertical moderna e interativa, com expansao progressiva da hierarquia publicada. |
| M5 | Administrador consegue operar o backoffice essencial tambem pelo Django Admin. |
| M6 | Base do produto fica pronta para receber futuras versoes de Formularios e Academia Howbe. |

## Dependencias e riscos de produto

| ID | Item | Tipo | Observacao |
| --- | --- | --- | --- |
| DEP-001 | Arquitetura de dados para documentos, tipos administraveis, subcategorias e historico | Dependencia | Proximo passo recomendado para o backend ou software_architect, conforme prioridade de execucao. |
| DEP-002 | Contrato tecnico do editor de documentos | Dependencia | Necessaria para escolher o editor, definir persistencia do conteudo rico e alinhar limites entre modo visual e HTML avancado. |
| DEP-003 | Definicao do escopo minimo de entidades expostas no Django Admin | Dependencia | Necessaria para garantir consistencia entre backoffice tecnico e fluxos do produto. |
| DEP-004 | Comportamento de filtro dependente entre tipo principal e subcategoria | Dependencia | Necessaria para evitar selecoes invalidas e reduzir erro operacional no cadastro de documentos. |
| DEP-005 | Definicao da rota principal autenticada e do contrato de dados do painel inicial | Dependencia | Necessaria para integrar o layout do frontend com navegacao e contadores reais do backend. |
| DEP-006 | Contrato de dados da arvore publicada do modulo Documentos | Dependencia | Necessaria para conectar a tela interativa de documentos a tipos principais, subcategorias e documentos publicados. |
| DEP-007 | Contrato da tela administrativa de documentos do `Gerenciador Sistema` | Dependencia | Necessaria para alinhar grid, filtros, permissao e CTA de criacao antes da implementacao. |
| RSK-001 | Complexidade do fluxo de retirada de publicacao | Risco | O fluxo usa os mesmos status do MVP e exige clareza de UX para nao confundir solicitacao e aprovacao. |
| RSK-002 | Classificacao de alteracao comum versus relevante | Risco | O sistema precisara orientar quando cabera versao maior manual. |
| RSK-003 | Divergencia entre regras das telas e operacoes do Django Admin | Risco | O comportamento administrativo deve respeitar as mesmas regras de negocio do MVP. |
| RSK-004 | Exclusao de tipos principais ou subcategorias com uso ativo | Risco | A regra de exclusao controlada precisa bloquear remocao com vinculos e orientar inativacao ou reclassificacao. |

## Proximo recorte recomendado

O proximo recorte de execucao deve ser a especificacao tecnica da V1 com foco em:

1. criacao da tela do modulo `Documentos` com arvore vertical interativa;
2. definicao da rota do modulo e do contrato de dados da hierarquia publicada;
3. abertura progressiva de tipo principal, subcategoria e documento;
4. manutencao da consistencia entre navegacao publica, layout interno e regras de publicacao;
5. definicao da tela administrativa de documentos no `Gerenciador Sistema`, incluindo listagem e CTA de criacao;
6. especificacao tecnica do editor visual da tela de criacao de documentos.
