# Feature Definition Standard

## 1. Objetivo

Estabelecer o padrão normativo para decomposição de um PRD aprovado em **Feature Definitions (`FEAT-XXX`)**, estruturando fatias funcionais de valor de negócio que serão priorizadas individualmente (`WIP=1`) e desdobradas em User Stories executáveis.

- **Template Canônico:** [templates/product/FEATURE-DEFINITION.md](../../templates/product/FEATURE-DEFINITION.md)
- **Schema JSON:** [schemas/feature.schema.json](../../schemas/feature.schema.json)
- **Caminho Canônico no Projeto Consumidor:** `docs/features/FEAT-<numero>-<slug>.md` (ex: `docs/features/FEAT-001-motor-calculo-wsjf.md`)

---

## 2. Regras de Governança no Ciclo da Feature (`DEC-026`, `DEC-028` e `DEC-045`)

1. **Seleção Unitária (`WIP=1`):** É terminantemente proibido especificar ou refinar múltiplas Features em lote (*anti-batching*). Apenas **1 Feature por vez** (selecionada pelo agente a partir da priorização de `docs/product/BACKLOG.md`, validada pelo humano no PR do Feature Definition Gate) pode entrar em detalhamento.
2. **Micro-Triagem de 2 Eixos (Seção 3 do Template):**
   Cada Feature avalia a necessidade de detalhamento complementar em **2 checkboxes**:
   - `[ ] Requer Refinamento Visual (Prototipação de tela pelo UX Designer)?`
   - `[ ] Requer Decisão Técnica ou Contratos (ADR pelo Arquiteto/Tech Lead)?`
   *(Segurança não participa dos checkboxes de triagem, pois é sempre auditada automaticamente na CI pelo `Agent AppSec Reviewer`).*
3. **Aprovação no Feature Definition Gate (`status: Approved`):** O escopo da Feature e sua micro-triagem são aprovados junto com as User Stories (`US-XXX`) no PR Docs da Feature (1 humano + CI), sem homologação separada no chat.
4. **Fechamento Atômico no Delivery Gate (`status: Done` — `DEC-045`):** Concluída a implementação e atingido 100% Green nos testes automatizados, o arquivo `docs/features/FEAT-XXX-<slug>.md` transita para `status: Done` na própria branch do **PR Build** (junto com as User Stories e o `BACKLOG.md`), sendo proibida a abertura de PR administrativo isolado pós-merge.

---

## 3. Estrutura Obrigatória e Frontmatter YAML

Toda Feature Definition DEVE residir em `docs/features/` com slug semântico em kebab-case (`DEC-024`) e iniciar com o YAML Frontmatter abaixo:

```yaml
---
id: FEAT-001
type: feature
title: "[Título da Feature]"
status: Draft # [Draft | Triaged | Approved | Done | Obsoleto]
version: 1.0.0
owner: "[Product Owner]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  requirements:
    - "RF-001"
    - "RNF-001"
  adrs: []
  user_journeys: []
---
```

### Seções Mandatórias (conforme Template Oficial)
1. **Objetivo / Valor** — Qual entrega de valor tangível esta Feature proporciona ao usuário e ao negócio.
2. **Escopo (`Inclui` / `Não Inclui`)** — Delimitação clara das fronteiras funcionais desta fatia.
3. **Avaliação de Impacto e Triagem** — Os 2 checkboxes canônicos (Refinamento Visual UX e Decisão Técnica ADR).
4. **User Stories Previstas** — Lista das histórias (`US-001`, `US-002`...) que materializam a Feature.
5. **Prioridade** — Ordem relativa no `docs/product/BACKLOG.md`.
6. **Dependências** — Pré-requisitos técnicos ou de outras Features.
7. **Rastreabilidade** — Links relativos para o PRD, requisitos (`RF-XXX`, `RNF-XXX`), ADRs e User Journeys (vedado o uso de `file:///`).
8. **Status** — Estado atual no ciclo (`Draft | Triaged | Approved | Done | Obsoleto`).

---

## 4. Critérios de Qualidade (Checklist de Prontidão)

- [ ] O arquivo está salvo no diretório canônico `docs/features/FEAT-XXX-<slug>.md`;
- [ ] O escopo entrega valor de negócio verificável de ponta a ponta (não é apenas uma tarefa técnica isolada como *"criar tabela"*);
- [ ] A micro-triagem de UX e Arquitetura foi respondida;
- [ ] Todos os links internos utilizam caminhos relativos válidos (ex: `../product/PRD-001-<slug>.md`).
