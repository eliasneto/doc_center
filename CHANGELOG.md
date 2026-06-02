# CHANGELOG

## 2026-05-13

### Documentacao

- ativada a rota autenticada `/app/documents/` com carga da arvore publicada no backend e navegacao real pelo menu lateral;
- sincronizada a documentacao tecnica com o `CR-0003`, refletindo classificacao de documentos administravel, filtro dependente de subcategoria e fim da politica de `DocumentType` somente leitura;
- criado o `ADR-0004` para registrar a nova politica de `DocumentType` editavel com exclusao controlada;
- atualizado `CURRENT_STATUS.md` com o estado real do projeto apos backend, QA e Docker local;
- preenchido o `README.md` com onboarding, rotas principais, execucao local e indice da documentacao;
- criados `docs/INSTALLATION.md`, `docs/MANUAL_USUARIO.md` e `docs/MANUAL_TECNICO.md` para reduzir lacunas de onboarding tecnico e operacional;
- atualizado `docs/FRONTEND_GUIDE.md` para refletir que login e dashboard autenticado ja estao integrados ao backend, mantendo apenas a tela do modulo `Documentos` como pendencia de integracao.
