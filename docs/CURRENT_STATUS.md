# CURRENT STATUS

## Resumo geral

O DocControl esta em um estado funcional de MVP parcial, com autenticacao, dashboard autenticado e operacao administrativa do modulo de documentos disponiveis. Hoje, o fluxo principal de negocio roda pelo Django Admin, enquanto parte da experiencia visual interna ja foi entregue e outra parte ainda aguarda integracao final.

## Base funcional disponivel

### Plataforma e acesso

- autenticacao com usuario customizado e tela de login propria;
- redirecionamento da raiz para login ou dashboard;
- dashboard autenticado em `/app/` com cards reais por perfil;
- admin bootstrap para acesso inicial.

### Operacao de documentos

- classificacao de documentos administravel;
- fluxo de documentos com rascunho, solicitacao de publicacao, publicacao e retirada;
- versionamento publicado com historico;
- rota autenticada `/app/documents/` ligada ao backend com arvore de documentos publicados.

### Infraestrutura e experiencia interna

- ambiente Docker local documentado e funcional;
- shell visual reutilizavel para a area autenticada.

## Estado atual das entregas

### Entregas concluidas no estado atual

- `BG-012`: concluido em QA para o escopo atual validado.
- `BG-015`: concluido no Django Admin com nomenclatura de negocio e CRUD controlado de tipos principais.
- `BG-016`: concluido para Docker local.
- `BG-017`: concluido com filtro dependente de subcategoria por tipo principal no admin.
- `BG-018`: concluido com a tela de login integrada ao backend.
- `BG-019`: concluido com layout interno autenticado reutilizavel.
- `BG-020`: concluido com dashboard autenticado ligado a dados reais do backend.
- `BG-021`: concluido no recorte visual da tela do modulo `Documentos`.

## Proximo trabalho recomendado

### Pendencias de continuidade

- abrir a leitura de documentos publicados fora do Django Admin;
- evoluir a tela para abrir documentos reais a partir dos itens finais da arvore;
- manter a documentacao sincronizada conforme novas integracoes forem concluidas.
