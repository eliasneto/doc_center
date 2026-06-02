# MANUAL USUARIO

## Objetivo

Orientar o uso do DocControl no estado atual do sistema, sem assumir telas ou fluxos que ainda nao estao ligados no produto.

## Perfis existentes

- `Usuario final`: consulta documentos publicados quando a experiencia de leitura estiver conectada ao modulo.
- `Operador`: cria, edita e solicita publicacao ou retirada de publicacao.
- `Analista`: faz o fluxo do Operador e tambem aprova publicacoes e retiradas.
- `Administrador`: possui acesso total ao fluxo e ao Django Admin.

## Como acessar

1. Abra `http://localhost:8092/login/`.
2. Informe usuario e senha.
3. Apos autenticacao, o sistema redireciona para `/app/`.

## Tela inicial autenticada

Ao entrar no sistema, o usuario acessa um painel principal com:

- identificacao do usuario autenticado;
- acao de sair do sistema;
- menu lateral com modulos do produto;
- cards de resumo do modulo de documentos.

Os indicadores do painel variam conforme o perfil:

- `Usuario final`: ve contagem de documentos publicados, tipos ativos e subcategorias ativas.
- perfis internos: ve documentos publicados, rascunhos ativos e itens aguardando aprovacao.

## Operacao atual do MVP

No estado atual do projeto, a operacao funcional do MVP de documentos acontece principalmente pelo Django Admin em `http://localhost:8092/admin/`.

Por la, o Administrador pode:

- gerir usuarios;
- gerir tipos principais e subcategorias;
- cadastrar documentos;
- solicitar e aprovar publicacao;
- solicitar e aprovar retirada de publicacao;
- consultar versoes publicadas e eventos de workflow.

## Fluxo de documento

O comportamento atual segue este ciclo:

1. o documento nasce em `Rascunho`;
2. um usuario interno solicita publicacao;
3. o documento vai para `Aguardando aprovacao`;
4. um Analista ou Administrador aprova;
5. o documento passa para `Publicado` e recebe versao oficial.

Quando um documento publicado precisa sair de circulacao:

1. um usuario interno solicita retirada;
2. o documento volta para `Aguardando aprovacao`;
3. um Analista ou Administrador aprova a retirada;
4. o documento retorna para `Rascunho`.

## Limitacoes atuais

- a tela visual do modulo `Documentos` ja abre em `/app/documents/`, mas ainda nao faz leitura detalhada do documento;
- a abertura de documentos publicados fora do Django Admin ainda depende da proxima integracao do frontend com o backend;
- os modulos `Formularios` e `Academia Howbe` aparecem apenas como estrutura futura.
