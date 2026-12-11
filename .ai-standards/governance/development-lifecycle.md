# Development Lifecycle Standard (End-to-End Delivery)

## 1. Objetivo e Escopo

Este padrão define o ciclo de vida canônico de ponta a ponta (*End-to-End Software Delivery Lifecycle*) do `globo-agentic-framework`, integrando **Product Delivery** (Concepção, Triagem e Especificação) e **Technical Delivery** (Implementação TDD, Revisão Automatizada em CI e Fechamento Atômico de DoD), conforme consolidado em `DEC-035`, `DEC-043`, `DEC-045`, `DEC-049` e `DEC-053`.

### 1.1. Dentro do Escopo
1. **Concepção e Definição de Produto:** `Discovery` $\rightarrow$ `PRD Draft (com RF/RNF/RN/RES)` $\rightarrow$ `Solution Definition (Triagem de UX e Arquitetura)` $\rightarrow$ `PRD Approved (Solution Definition Gate)`.
2. **Feature Definition (`WIP=1`):** `Draft de Features Priorizadas` $\rightarrow$ `Seleção da 1ª Feature (sem intervenção humana)` $\rightarrow$ `Micro-Triagem (UX e Arquitetura)` $\rightarrow$ `User Stories BDD & Acceptance Criteria` $\rightarrow$ `Feature Definition Gate (PR Docs da Feature — Ready for Dev)`.
3. **Engenharia, Qualidade e Fechamento Atômico:** `Implementação TDD Red/Green` $\rightarrow$ `Code Review & AppSec CI + Atomic DoD Closure (Delivery Gate — PR Build)`.
4. **Feedback e Evolução do Backlog (`DEC-047`):** `Post-Delivery Feedback Review` $\rightarrow$ `Triagem em 3 Níveis (Micro / Meso / Macro)` $\rightarrow$ `Fast-Track Sequencial sob WIP=1 vs Backlog Priorizado`.

---

## 2. Princípios Operacionais do Ciclo de Vida

1. **Iteratividade Dual-Track Agile (`DEC-011` e `DEC-047`):** Descobertas técnicas, atas de reunião e feedbacks de entrega permitem retornar formalmente a etapas anteriores e refinar o backlog assincronamente (Track de Refinamento) enquanto a engenharia constrói (Track de Delivery).
2. **Explicitação de Incertezas (`DEC-009`):** Agentes de IA **NÃO DEVEM** inventar regras de negócio, métricas ou restrições técnicas. Lacunas devem ser registradas explicitamente como `Perguntas em Aberto e Decisões`.
3. **Análise de Impacto antes de Alterações (`DEC-008`):** Qualquer mudança em artefato `Approved` exige mapear os artefatos dependentes via campo `trace` do frontmatter antes da edição.
4. **Gestão de Obsolescência (`DEC-010`):** Artefatos substituídos não devem ser apagados silenciosamente; seu status deve transitar para `Obsoleto` (ou `Superseded` em ADRs), apontando para o artefato sucessor.
5. **Anti-Batching e Limite `WIP=1` na Construção (`DEC-028` e `DEC-047`):** O refinamento e a escrita de código operam estritamente sob **WIP=1**. Veta-se a concorrência simultânea de múltiplos agentes desenvolvendo código no mesmo repositório. Melhorias pequenas e independentes derivadas de feedback rodam de forma sequencial rápida (*Fast-Track Swarm sob WIP=1*).
6. **Segurança Contínua na CI (Independente de Triagem):** A triagem em PRDs e Features possui exatamente **2 checkboxes** (UX/UI e Arquitetura). Segurança **não participa da triagem**, pois o `Agent AppSec Reviewer` é sempre executado obrigatoriamente na esteira de CI em todos os Pull Requests.
7. **Feedback Mandatório Pós-Entrega (`DEC-047`):** Toda feature entregue na `main` dispara obrigatoriamente a captura de aprendizados e métricas operacionais, alimentando o ciclo evolutivo sem amnésia de contexto.

---

## 3. Fluxo End-to-End e Modelo de 2 PRs por Feature

```mermaid
flowchart TD
    subgraph Concepcao["Concepção do Produto (PR Docs Inicial)"]
        INP["Insumos Brutos<br/>(docs/product/inputs/)"] --> DISC["Discovery<br/>(docs/product/DISCOVERY.md)"]
        DISC --> PRD_D["PRD Draft & Triagem 2 Eixos<br/>(docs/product/PRD-001-slug.md)"]
        PRD_D -->|Se Triagem UX = Sim| UJ["User Journey & Protótipo<br/>(docs/ux/UJ-001-slug.md)"]
        PRD_D -->|Se Triagem Arch = Sim| ADR["ADR & Contratos<br/>(docs/architecture/ADR-001-slug.md)"]
        PRD_D --> SG{"Solution Definition Gate<br/>(PR Docs de Concepção)"}
        UJ --> SG
        ADR --> SG
    end

    subgraph FeatureLoop["Loop Iterativo por Feature (WIP=1 | 2 PRs por Feature)"]
        SG -->|Merge Verificado via Git CLI| FP["Draft de Features Priorizadas<br/>(BACKLOG.md · critérios determinísticos)"]
        FP --> SEL["Seleção da 1ª Feature<br/>(WIP=1 · sem intervenção humana)"]
        SEL --> FEAT["Feature Definition & Micro-Triagem UX/Arq<br/>(docs/features/FEAT-XXX-slug.md)"]
        FEAT --> US["User Stories & BDD Gherkin<br/>(docs/specs/US-XXX-slug.md)"]
        US --> FG{"Feature Definition Gate: Ready for Dev<br/>(PR Docs da Feature · 1 humano + CI)"}
        FG -->|Merge Verificado via Git CLI| DEV["Implementação TDD Red/Green<br/>(src/ + tests/ + DoD Atômico)"]
        DEV --> DG{"Delivery Gate: Code/AppSec CI<br/>& Fechamento Atômico DoD<br/>(PR Build da Feature)"}
    end

    subgraph FeedbackEvolution["Feedback Loop & Evolução (DEC-047)"]
        DG -->|Disparo Pós-Merge| FB["Feedback Pós-Entrega<br/>(docs/feedback/FB-FEAT-XXX.md)"]
        FB --> TRIA{"Triagem PO<br/>(3 Níveis)"}
        TRIA -->|Micro: Ajuste US| BACKLOG_SYNC["Sincronização BACKLOG.md<br/>(Handoff no próximo PR Docs)"]
        TRIA -->|Meso: Nova US/Melhoria| DECISAO{"Elegível para Fast-Track<br/>(Independente e Baixo Raio)?"}
        DECISAO -->|Sim: Fast-Track Swarm| FP
        DECISAO -->|Não: Com Dependência| BK_WAIT["Backlog Priorizado / Bloqueado"]
        BK_WAIT --> FP
        TRIA -->|Macro: Impacto Estrutural| PRD_D
        BACKLOG_SYNC --> FP
    end
```

---

## 4. Detalhamento das Etapas

### 4.1. Discovery (`docs/product/DISCOVERY.md`)
- **Objetivo:** Compreender o problema de negócio, usuários afetados, dores, hipóteses e evidências antes de propor soluções.
- **Template e Padrão:** [templates/product/DISCOVERY.md](../templates/product/DISCOVERY.md) | [product/discovery/discovery-standard.md](../product/discovery/discovery-standard.md).

### 4.2. Product Definition & Solution Definition (`PRD-XXX`, `UJ-XXX`, `ADR-XXX`, `DM-XXX`, `SEC-XXX`)
- **Objetivo:** Delimitar visão, objetivos mensuráveis, escopo, especificação formal de requisitos (`RF-XXX`, `RNF-XXX`, `RN-XXX`, `RES-XXX`) e lista preliminar de Features no PRD (`status: Draft`), eliminando documentos intermediários redundantes (`DEC-053`).
- **Template e Padrão:** [templates/product/PRD.md](../templates/product/PRD.md) | [product/prd/prd-standard.md](../product/prd/prd-standard.md).
- **Triagem de Especialidades (2 Eixos):**
  1. **UX/UI (`UJ-XXX` + Protótipo):** Acionado se o checkbox de impacto visual/fluxo de tela for marcado.
  2. **Arquitetura & Dados (`ADR-XXX` e `DM-XXX`):** Acionado se o checkbox de decisão técnica/infraestrutura/contratos/dados for marcado. Decisões pontuais ficam em `ADR-XXX-<slug>.md`, enquanto a **Linguagem Ubíqua, Taxonomia, Ontologia e Dicionário de Entidades/Atributos** são estruturados de forma modular por subdomínio em `docs/architecture/DM-XXX-<slug>.md` (`DEC-059`), mantendo o PRD enxuto.
  - *Nota de Segurança:* Quando houver tratamento crítico de dados sensíveis (LGPD/DPIA), o arquiteto pode documentar `docs/security/SEC-XXX-<slug>.md`. Na esteira de CI, o `Agent AppSec Reviewer` audita todos os PRs automaticamente, sem depender de triagem.
- **Fechamento (Solution Definition Gate):** Os artefatos são submetidos no **PR Docs de Concepção** e transitam para `status: Approved`.

### 4.3. Feature Definition (`docs/features/FEAT-XXX-<slug>.md`)
- **Priorização pelo agente (`WIP=1`, sem intervenção humana):** Após verificação mecânica do merge do Solution Definition Gate via Git CLI (`DEC-043`), o agente monta o draft das Features priorizadas no `docs/product/BACKLOG.md` (atendendo à Solution Definition) e seleciona a primeira Feature elegível, registrando o `Racional de Priorização` (`DEC-049`).
- **Micro-Triagem e Detalhamento:** Para a Feature selecionada, o PO detalha `FEAT-XXX-<slug>.md` com escopo e micro-triagem (UX/Arch). A validação humana ocorre no PR do Feature Definition Gate (junto com as User Stories), e não no chat.

### 4.4. User Stories & Acceptance Criteria (`docs/specs/US-XXX-<slug>.md`)
- **Objetivo:** Decompor a Feature aprovada em fatias verticais menores, com cenários BDD (`Dado / Quando / Então`) cobrindo caminhos felizes, erros e limites, além da seção obrigatória `"O que NÃO fazer"`.
- **Feature Definition Gate (`PR Docs` da Feature):** A `FEAT` (`status: Approved`), as histórias (`status: Ready`) e o `BACKLOG.md` são submetidos via Pull Request de Documentação, validados por `lint_artifacts.py` e `run-spec-review.py`.

### 4.5. Implementação TDD & Fechamento Atômico de DoD (`src/`, `tests/`, `docs/`)
- **Objetivo:** Implementar código e testes automatizados em relação **1:N** com os cenários BDD (pelo menos 1 teste automatizado verificável para cada cenário Gherkin).
- **Delivery Gate (`PR Build` da Feature — `DEC-045`):**
  - Assim que os testes atingirem 100% Green localmente, o desenvolvedor atualiza na mesma branch o frontmatter das User Stories (`docs/specs/US-*.md`) e da Feature (`docs/features/FEAT-*.md`) para `status: Done`, sincronizando `docs/product/BACKLOG.md`.
  - É proibido abrir PRs administrativos isolados pós-merge apenas para atualizar status (`DEC-045`). Caso um PR de código tenha sido mesclado sem o fechamento documental, a atualização deve ocorrer por *handoff* dentro do `PR Docs` da próxima Feature.

### 4.6. Feedback Pós-Entrega & Evolução do Backlog (`docs/feedback/FB-FEAT-XXX-<slug>.md` — `DEC-047`)
- **Objetivo:** Capturar sistematicamente reações reais, atas de homologação, observabilidade e débitos técnicos após o merge da entrega na `main`, alimentando o ciclo evolutivo sem perda de contexto por agentes.
- **Template e Padrão:** [templates/product/FEEDBACK.md](../templates/product/FEEDBACK.md) | [product/backlog/backlog-management.md](../product/backlog/backlog-management.md).
- **Triagem em 3 Níveis (PO):**
  1. *Nível 1 (Micro):* Adequação de critérios de aceite de User Stories pendentes.
  2. *Nível 2 (Meso):* Criação de novas USs de melhoria (`Improvement`) ou correção (`Bugfix`) vinculadas à Feature no `BACKLOG.md`.
  3. *Nível 3 (Macro):* Identificação de novas necessidades de negócio impactando o PRD (novo ciclo a partir do Solution Definition Gate com incremento SemVer).
- **Regras Operacionais de Execução:**
  - *Fast-Track Sequencial sob WIP=1:* Melhorias independentes de negócio e com raio técnico isolado podem ser executadas imediatamente sob WIP=1 antes da próxima grande feature.
  - *Itens com Dependência:* Registrados no `BACKLOG.md` como dependentes/bloqueados aguardando priorização normal.
  - *Submissão sem PRs Fantasmas:* O artefato de feedback e as histórias derivadas sobem por *handoff* dentro do `PR Docs` da próxima demanda.

---

## 5. Matriz Consolidada dos 3 Quality Gates

A especificação normativa completa de cada gate reside em [governance/quality-gates.md](quality-gates.md):

| Gate | Nome Canônico | Artefatos-Alvo | Canal de Aprovação | Verificação Automatizada (CI) |
| :---: | :--- | :--- | :--- | :--- |
| **Solution Definition Gate** | **Product Approval Gate** | `DISCOVERY`, `PRD`, `UJ`, `ADR`, `DM` | **PR Docs de Concepção** | `lint_artifacts.py` + `Agent Spec Reviewer` + `Agent AppSec Reviewer` |
| **Feature Definition Gate** | **Ready for Development Gate** | `BACKLOG.md` (priorização) + `FEAT-XXX-<slug>.md` (`status: Approved`) + `US-XXX-<slug>.md` (`status: Ready`) | **PR Docs da Feature** | `lint_artifacts.py` + `Agent Spec Reviewer` + `Agent AppSec Reviewer` |
| **Delivery Gate** | **Code Review, CI & Atomic DoD Closure Gate** | `src/**` + `tests/**` + `US-XXX` (`Done`) + `FEAT-XXX` (`Done`) + `BACKLOG.md` | **PR Build da Feature** (fechamento atômico de DoD — `DEC-045`) | `lint_artifacts.py` + `Agent Code Reviewer` + `Agent AppSec Reviewer` |
