# PRD Standard (Product Requirements Document)

## 1. Objetivo

Definir a estrutura normativa e o fluxo de aprovação do **PRD (Product Requirements Document)**, artefato central que consolida a visão do produto, objetivos de negócio mensuráveis, delimitação de escopo (In/Out), especificação formal de requisitos funcionais (`RF-XXX`), não funcionais (`RNF-XXX`), regras de negócio (`RN-XXX`), restrições (`RES-XXX`) e a **Triagem de Solution Definition** (`DEC-053`).

- **Template Canônico:** [templates/product/PRD.md](../../templates/product/PRD.md)
- **Schema JSON:** [schemas/prd.schema.json](../../schemas/prd.schema.json)
- **Caminho no Projeto Consumidor:** `docs/product/PRD-<numero>-<slug>.md` (ex: `docs/product/PRD-001-motor-priorizacao.md`)

---

## 2. Ciclo de Vida do PRD e Triagem de 2 Eixos (`DEC-020`, `DEC-045` e `DEC-053`)

1. **Elaboração (`status: Draft`):** O PRD é redigido a partir do `DISCOVERY.md` e dos insumos estruturados em `docs/product/inputs/`. Ele unifica a visão estratégica de produto e a especificação normativa de requisitos, eliminando a redundância de documentos intermediários separados.
2. **Triagem de Especialidades (Seção 10 — Estritamente 2 Checkboxes):**
   O PRD avalia o impacto técnico e de experiência por meio de **apenas 2 checkboxes de triagem**:
   - `[ ] Impacta Interface ou Fluxo de Usuário (Requer UX/UI)?` $\rightarrow$ Se marcado, exige a criação de `docs/ux/UJ-XXX-<slug>.md` e protótipo funcional aderente ao Design System ([design-system/visual-identity.md](../../design-system/visual-identity.md)).
   - `[ ] Requer Decisões Técnicas / Nova Arquitetura (Requer Architecture)?` $\rightarrow$ Se marcado, exige a criação de `docs/architecture/ADR-XXX-<slug>.md`.
   > **Diretriz sobre Segurança (Sem Triagem):** Segurança **NÃO participa dos checkboxes de triagem**. O `Agent AppSec Reviewer` é sempre executado obrigatoriamente na esteira de CI em todos os Pull Requests (`PR Docs` e `PR Build`), garantindo verificação contínua independente de triagem humana.
3. **Aprovação no Solution Definition Gate (`status: Approved`):** Concluída a Solution Definition, os artefatos são submetidos no **PR Docs de Concepção**. Após aprovação humana (1 humano revisor conforme `DEC-048`) e da CI (com merge verificado via Git CLI conforme `DEC-043`), o PRD atinge `status: Approved`, habilitando o Feature Definition Gate (`WIP=1`).

---

## 3. Estrutura Obrigatória e Frontmatter YAML

Todo PRD DEVE iniciar com o bloco YAML Frontmatter abaixo, validado deterministicamente por `lint_artifacts.py`:

```yaml
---
id: PRD-001
type: prd
title: "[Nome do Produto / Iniciativa]"
status: Draft # [Draft | Approved | Obsoleto]
version: 1.0.0
owner: "[Product Manager / Owner]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  discovery: "docs/product/DISCOVERY.md"
  adrs: []
  user_journeys: []
---
```

### Seções Mandatórias (conforme Template Oficial)
1. **Visão Geral do Produto** — Síntese executiva da solução proposta e valor gerado.
2. **Objetivos de Negócio (OKRs/KPIs)** — Metas mensuráveis (vedada a invenção de metas por IA sem insumo humano — `DEC-009`).
3. **Escopo e Fora de Escopo** — Fronteira explícita do que será entregue (In-Scope) e do que fica de fora (Out-of-Scope).
4. **Casos de Uso Principais (Jornada Macro)** — Fluxo da experiência do usuário fim a fim.
5. **Requisitos Funcionais e Não Funcionais** — Matriz de `RF-XXX` e `RNF-XXX` (regras em [product/requirements/functional-requirements.md](../requirements/functional-requirements.md) e [product/requirements/non-functional-requirements.md](../requirements/non-functional-requirements.md)).
6. **Regras de Negócio e Restrições Técnicas** — Matrizes de `RN-XXX` e `RES-XXX`.
7. **Dependências e Integrações** — Sistemas parceiros, APIs e mensageria.
8. **Plano de Go-to-Market / Lançamento** — Rollout gradual, feature flags e contingência.
9. **Perguntas em Aberto e Decisões** — Dúvidas pendentes e alinhamentos com stakeholders.
10. **Avaliação de Impacto e Triagem (Solution Definition Gate)** — Os 2 checkboxes canônicos (UX/UI e Arquitetura).
11. **Rastreabilidade** — Links relativos para Discovery, ADRs e User Journeys (proibido usar `file:///`).

---

## 4. Regras de Consistência e Evolução (`DEC-008`, `DEC-010` e `DEC-040`)

- **Proibição de Atalhos para Insumos Brutos (`DEC-040`):** O campo `trace.discovery` do PRD DEVE apontar para `docs/product/DISCOVERY.md`, nunca diretamente para arquivos soltos em `docs/product/inputs/` (salvo exceção formal em `docs/governance/exceptions.md`).
- **Versionamento e Impacto:** Alterações de escopo em um PRD `Approved` exigem incrementar o campo `version` (SemVer), atualizar `updated_at` e revisar as Features (`FEAT-XXX`) e User Stories (`US-XXX`) impactadas.
