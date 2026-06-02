# CR-0001 - MVP inicial do modulo de Documentos

## Status

Proposto

## Origem

Formalizacao inicial do produto a partir do [`PRODUCT_BRIEF.md`](../PRODUCT_BRIEF.md).

## Objetivo da mudanca

Transformar a visao do DocControl em um primeiro escopo executavel de produto, concentrado no MVP da versao 1 com foco em Documentos.

## Escopo aprovado para detalhamento tecnico

- Login com usuario e senha.
- Tela inicial autenticada com menu lateral.
- Modulo Documentos para consulta de documentos publicados.
- Modulo Gerenciador Sistema para gestao administrativa de documentos.
- Modulo Administrador Sistema para usuarios e estrutura administrativa da taxonomia de documentos.
- Criacao de documentos dentro do sistema.
- Edicao de documentos existentes.
- Controle de status `Rascunho`, `Aguardando aprovacao` e `Publicado`.
- Versionamento oficial em cada nova publicacao de documento.
- Grid administrativo com todos os documentos.
- Arvore publica exibindo apenas documentos publicados.
- Presenca estrutural de Formularios e Academia Howbe sem funcionalidade ativa.

## Fora do escopo desta mudanca

- Importacao de arquivos externos.
- Formularios funcionais.
- Academia Howbe funcional.
- Upload de videos ou slides.
- Fluxos complexos de aprovacao.
- Assinatura eletronica.
- Integracoes externas.
- Notificacoes por e-mail.
- Controle de aceite/leitura obrigatoria.

## Regras de negocio impactadas

- BR-001 a BR-037 em [`BUSINESS_RULES.md`](../BUSINESS_RULES.md).

## Impacto esperado

- Cria o baseline oficial do MVP para os agentes de arquitetura, implementacao, QA e revisao.
- Limita a primeira entrega ao dominio de Documentos para reduzir risco e acelerar validacao.
- Preserva espaco de evolucao futura para Formularios e Academia Howbe sem ampliar escopo tecnico agora.

## Decisoes incorporadas

- Governanca de aprovacao definida por perfil: Operador solicita, Analista publica e aprova retirada, Administrador possui acesso total ao fluxo.
- Politica de versao definida no padrao `Maior.Menor`, com `1.0` na primeira publicacao, incremento menor automatico e incremento maior manual por Analista ou Administrador.
- Taxonomia definida como parcialmente fixa, com tipos principais oficiais e subcategorias administraveis pelo Administrador Sistema.

## Documentos derivados desta CR

- [`BUSINESS_RULES.md`](../BUSINESS_RULES.md)
- [`ROADMAP.md`](../ROADMAP.md)
- [`BACKLOG.md`](../BACKLOG.md)

## Proximo agente recomendado

`software_architect`
