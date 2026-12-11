---
id: "FB-FEAT-001"
type: "feedback"
feature_id: "FEAT-001"
title: "[Registro de Feedback — Nome da Feature]"
status: Registered
version: 1.0.0
owner: "[Product Owner]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  feature: "docs/features/FEAT-001-<slug>.md"
  prd: "docs/product/PRD-001-<slug>.md"
  inputs: []
  user_stories:
    - "docs/specs/US-001-<slug>.md"
---
# FB-FEAT-00X — [Registro de Feedback — Nome da Feature]

> **Instrução de Nomenclatura:** O nome do arquivo DEVE incluir o prefixo `FB-` seguido do ID da Feature e slug (ex: `FB-FEAT-001-gestao-pagamentos.md`).

## 1. Contexto da Entrega e Insumos
- **Feature Avaliada:** [FEAT-001 — Título da Feature](../features/FEAT-001-<slug>.md)
- **Data da Homologação / Entrega:** YYYY-MM-DD
- **Participantes / Stakeholders:** (ex: PO, Tech Lead, Usuários Piloto, Operações)
- **Fontes de Entrada:**
  - [ ] Reunião / Demo com Stakeholders (ata/notas em `docs/product/inputs/` ou anotações abaixo)
  - [ ] Testes de Usabilidade / Homologação com Usuários
  - [ ] Métricas de Uso / Telemetria / Observabilidade
  - [ ] Apontamentos Técnicos de Code Review / Débito Técnico Posterior

## 2. Avaliação da Solução Entregue
### 2.1. O que funcionou conforme o esperado (Success)
- (Destaques positivos e comportamentos validados com sucesso)

### 2.2. Dores, Lacunas e Atritos Identificados (Gaps & Pains)
- (Problemas de usabilidade, fluxos confusos, lentidão ou ausência de comportamentos esperados)

## 3. Matriz de Triagem de Desdobramentos
Classificação dos encaminhamentos decididos pelo Product Owner:

### Nível 1 (Micro) — Adequações em User Stories Existentes
*(Ajustes de critérios de aceite BDD ou escopo de histórias pendentes no backlog)*
- **US Afetada:** [US-XXX] — Ajustar cenário Gherkin para considerar (...)

### Nível 2 (Meso) — Novas User Stories / Itens de Melhoria
*(Criação de novos itens no BACKLOG.md vinculados a esta Feature ou evolução)*
- **Item Proposto:** [Título da Melhoria / Correção]
  - **Tipo:** `Improvement` | `Bugfix`
  - **Dependência:** Nenhuma (Independente) OU Depende de `FEAT-YYY`
  - **Elegibilidade Fast-Track:** [Sim (Independente e Baixo Raio de Impacto) | Não (Dependente / Aguarda Backlog)]

### Nível 3 (Macro) — Impacto Estrutural no PRD / Requisitos
*(Mudança de hipóteses, novas capacidades de negócio ou alteração de RF/RNF)*
- **Requisito Afetado:** [RF-XXX / RNF-XXX / Novo Requisito]
- **Impacto no PRD:** (Exige incremento SemVer no PRD e aprovação via Solution Definition Gate revisado)

## 4. Decisão de Encaminhamento do PO
- [ ] **Fast-Track Sequencial sob WIP=1:** Melhoria independente e prioritária a ser executada imediatamente antes da próxima feature.
- [ ] **Backlog Priorizado:** Itens registrados no `docs/product/BACKLOG.md` aguardando planejamento / resolução de dependências.
- [ ] **Arquivado / Não Fazer:** Feedback registrado para histórico, mas sem ação no produto.
