# CR-0007 - Tela de documentos no Gerenciador Sistema com criacao

## Origem

Solicitacao do product owner para que o item de menu `Gerenciador Sistema` passe a abrir a tela interna de documentos, com listagem administrativa e botao claro para criar novo documento.

## Motivacao

O MVP ja preve a gestao interna de documentos e o fluxo de criacao dentro da aplicacao, mas ainda falta consolidar essa experiencia em uma tela propria do modulo administrativo interno.

Sem essa definicao:

- o item `Gerenciador Sistema` permanece sem funcao clara para o usuario interno;
- a criacao de documentos fica dispersa entre backlog tecnico e canais complementares como o Django Admin;
- o fluxo principal de operacao interna nao fica evidente no menu da aplicacao.

## Decisao de produto

Fica aprovado que o item de menu `Gerenciador Sistema` abra uma tela interna de documentos voltada a perfis operacionais do MVP.

Essa tela deve:

1. listar todos os documentos internos compativeis com a permissao do usuario;
2. exibir, no minimo, os filtros administrativos basicos ja previstos para o MVP;
3. apresentar um botao principal de `Criar documento`;
4. usar o mesmo layout autenticado do restante da aplicacao;
5. servir como ponto principal de entrada para criacao e gestao interna de documentos fora do Django Admin.

## Escopo funcional aprovado

### Entrada pelo menu

- o clique em `Gerenciador Sistema` deve abrir a tela administrativa interna de documentos;
- o item deve ficar disponivel apenas para perfis internos compativeis com o MVP;
- o usuario final nao deve acessar essa area.

### Tela de documentos do Gerenciador Sistema

- exibir grid administrativo com todos os documentos;
- mostrar, no minimo, titulo, tipo principal, status, versao, criador, data de criacao e ultima atualizacao;
- permitir filtros minimos por status e tipo principal;
- manter linguagem visual coerente com a area autenticada.

### Acao de criar documento

- a tela deve ter um CTA principal de `Criar documento`;
- o botao deve levar ao fluxo de cadastro de documento dentro da aplicacao;
- o novo documento deve nascer em `Rascunho`, respeitando as regras ja oficiais do MVP;
- a criacao continua sem importacao de arquivos externos no escopo atual.

## Impacto esperado

### Frontend

- criacao da tela interna de documentos do `Gerenciador Sistema`;
- definicao visual do grid administrativo;
- destaque claro do botao principal de criacao;
- estado vazio coerente quando ainda nao houver documentos.

### Backend

- rota autenticada do `Gerenciador Sistema`;
- fornecimento da listagem administrativa de documentos;
- filtros minimos por status e tipo principal;
- rota e contrato do fluxo de criacao de documento.

## Backlog impactado

- BG-006
- BG-010
- novo BG-023

## Fora do escopo desta mudanca

- importacao de documentos externos;
- editor rico avancado fora do recorte atual do MVP;
- substituicao do Django Admin como canal complementar administrativo;
- filtros avancados, busca textual completa ou paginacao sofisticada, salvo se forem necessarios tecnicamente em outra rodada.

## Pendencias abertas

Nenhuma pendencia de produto aberta nesta decisao.

## Proximo agente recomendado

`software_architect`
