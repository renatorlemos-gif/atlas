# Artifact Registry Canônico

Este documento define a **tabela canônica e normativa de artefatos** do `globo-agentic-framework`. Todos os documentos de standards, templates de governança (`AGENTS.md`) e automações de CI devem referenciar os caminhos, formatos de identificação e padrões de nomenclatura aqui estabelecidos.

---

## 1. Tabela Canônica de Artefatos

| Tipo de Artefato | Etapa do Lifecycle | Template Canônico | Caminho no Projeto Consumidor | Padrão de ID | Nomenclatura do Arquivo (Obrigatória) |
|---|---|---|---|---|---|
| **Discovery** | Discovery | `templates/product/DISCOVERY.md` | `docs/product/` | `DISC-XXX` ou N/A | `DISCOVERY.md` ou `DISCOVERY-<slug>.md` |
| **PRD** | Product Definition | `templates/product/PRD.md` | `docs/product/` | `PRD-XXX` | `PRD-<numero>-<slug>.md` ou `PRD-<slug>.md` |
| **Feature Definition** | Feature Mapping | `templates/product/FEATURE-DEFINITION.md` | `docs/features/` | `FEAT-XXX` | `FEAT-<numero>-<slug>.md` |
| **User Story** | User Stories | `templates/product/USER-STORY.md` | `docs/specs/` | `US-XXX` | `US-<numero>-<slug>.md` |
| **Acceptance Criteria** | Acceptance Criteria | `templates/product/ACCEPTANCE-CRITERIA.md` | *(Embutido na US ou `docs/specs/`)* | `AC-XXX` | *(Seção 4 da US ou `AC-<numero>-<slug>.md`)* |
| **Backlog** | Feature Definition (Backlog) | `templates/product/BACKLOG-ITEM.md` | `docs/product/` | N/A | `BACKLOG.md` |
| **Ata de Reunião** | Discovery / Insumos (derivado de `inputs/`) | `templates/product/MEETING-MINUTES.md` | `docs/product/meetings/` | `MTG-AAAA-MM-DD-<slug>` | `MTG-AAAA-MM-DD-<slug>.md` (igual ao `id`) |
| **Feedback** | Feedback Loop / Backlog Evolution | `templates/product/FEEDBACK.md` | `docs/feedback/` | `FB-FEAT-XXX` | `FB-FEAT-<numero>-<slug>.md` |
| **User Journey** | Solution Definition (UX) | `templates/ux/USER-JOURNEY.md` | `docs/ux/` | `UJ-XXX` | `UJ-<numero>-<slug>.md` |
| **ADR** | Solution Definition (Arch) | `templates/architecture/ADR.md` | `docs/architecture/` | `ADR-XXX` | `ADR-<numero>-<slug>.md` |
| **Data Model (Modelo de Dados, Taxonomia & Ontologia)** | Solution Definition & Feature Definition (`DEC-059`) | `templates/architecture/DATA-MODEL.md` | `docs/architecture/` *(ou `docs/architecture/data-models/`)* | `DM-XXX` | `DM-<numero>-<slug>.md` |
| **Security Review** | Solution Definition (Security) / Gates | `templates/security/SECURITY-REVIEW.md` | `docs/security/` | `SEC-XXX` | `SEC-<numero>-<slug>.md` |
| **Runbook / SOP** | Operations & Maintenance (`DEC-058`) | `templates/operations/RUNBOOK.md` | `docs/operations/runbooks/` *(ou `docs/operations/`)* | `RB-XXX` | `RB-<numero>-<slug>.md` |
| **Workaround** | Operations & Maintenance (`DEC-058`) | `templates/operations/WORKAROUND.md` | `docs/operations/workarounds/` *(ou `docs/operations/`)* | `WA-XXX` | `WA-<numero>-<slug>.md` |
| **Troubleshooting Guide** | Operations & Maintenance (`DEC-058`) | `templates/operations/TROUBLESHOOTING.md` | `docs/operations/troubleshooting/` *(ou `docs/operations/`)* | `TS-XXX` | `TS-<numero>-<slug>.md` |
| **Operational Config** | Operations & Maintenance (`DEC-058`) | `templates/operations/CONFIGURATIONS.md` | `docs/operations/` | `CFG-XXX` | `CONFIGURATIONS.md`, `CONFIGURATIONS-<slug>.md` ou `CFG-<numero>-<slug>.md` |
| **Exceptions** | Governança | *(Standard em `governance/exceptions.md`)* | `docs/governance/` | `EXC-XXX` | `exceptions.md` ou `EXC-<numero>-<slug>.md` |

> *Nota de Arquitetura (`DEC-053`):* Requisitos Funcionais (`RF-XXX`), Requisitos Não Funcionais (`RNF-XXX`), Regras de Negócio (`RN-XXX`) e Restrições (`RES-XXX`) são estruturados diretamente nas Seções 5 e 6 do **PRD**, eliminando o documento físico intermediário `REQUIREMENTS.md`.

---

## 2. Regras de Nomenclatura e Slugs (DEC-024)

1. **Slugs Semânticos Obrigatórios (`DEVE`):**
   - Todo arquivo sequencial ou numerado DEVE conter um sufixo semântico em minúsculas (kebab-case), separado por hífen.
   - Exemplo Correto: `US-001-autenticacao-oauth.md`, `FEAT-002-gestao-carrinho.md`, `ADR-003-banco-postgresql.md`, `UJ-001-fluxo-checkout.md`, `SEC-001-threat-model.md`.
   - Exemplo Incorreto: `US-001.md`, `ADR-003.md`, `FEAT-2.md`, `SEC-001.md`.

2. **Formatação de Números Sequenciais:**
   - Devem utilizar preenchimento com zeros à esquerda com pelo menos três dígitos: `001`, `002`, `010`.

3. **Padronização de Prefixos:**
   - `FEAT-` para Feature Definitions.
   - `US-` para User Stories.
   - `FB-` para Registros de Feedback Pós-Entrega (`FB-FEAT-XXX`).
   - `ADR-` para Architectural Decision Records.
   - `DM-` para Modelos de Dados, Taxonomia e Ontologia por Subdomínio (`DEC-059`).
   - `SEC-` para Security Reviews e Threat Assessments.
   - `UJ-` para User Journeys (padronizado em substituição ao prefixo legado `UX-`).
   - `MTG-` para Atas de Reunião padronizadas (`MTG-AAAA-MM-DD-<slug>`, DEC-054). Itens internos usam `D`, `R`, `P`, `Q`, `A` numerados por ata.
   - `RB-` para Runbooks / Procedimentos Operacionais Padrão (`DEC-058`).
   - `WA-` para Soluções de Contorno / Workarounds (`DEC-058`).
   - `TS-` para Guias de Diagnóstico / Troubleshooting (`DEC-058`).
   - `CFG-` para Referências de Configurações Operacionais (`DEC-058`).
   - `RF-` para Requisitos Funcionais (identificadores normativos no PRD).
   - `RNF-` para Requisitos Não Funcionais (identificadores normativos no PRD).

---

## 3. Diretórios Canônicos no Projeto Consumidor

A árvore oficial de documentação de um projeto aderente ao framework é:

```
<project-root>/
├── .ai-standards/             # Cache local de padrões e templates (imutável, via vendoring)
│   ├── templates/
│   └── ...
├── .ai-standards.local/       # (Opcional) Overrides locais de governança
├── docs/
│   ├── product/               # Descoberta, PRD (com RF/RNF/RN) e backlog
│   │   ├── inputs/            # Atas, transcrições e insumos brutos (originais, sem frontmatter)
│   │   ├── meetings/          # Atas padronizadas (MTG-*, DEC-054), derivadas de inputs/
│   │   │   └── MTG-2026-11-05-<slug>.md
│   │   ├── DISCOVERY.md
│   │   ├── PRD-<slug>.md
│   │   └── BACKLOG.md
│   ├── features/              # Feature Definitions individuais
│   │   └── FEAT-001-<slug>.md
│   ├── specs/                 # Especificações detalhadas de User Stories
│   │   └── US-001-<slug>.md
│   ├── feedback/              # Registros de feedback pós-entrega (DEC-047)
│   │   └── FB-FEAT-001-<slug>.md
│   ├── ux/                    # Jornadas do usuário e fluxos visuais
│   │   └── UJ-001-<slug>.md
│   ├── architecture/          # Decisões Arquiteturais (ADRs), Modelos de Dados (DM-*) e schemas
│   │   ├── ADR-001-<slug>.md
│   │   └── DM-001-<slug>.md
│   ├── security/              # Security Reviews e Threat Assessments
│   │   └── SEC-001-<slug>.md
│   ├── operations/            # Sustentação, Runbooks, Workarounds e Configurações (DEC-058)
│   │   ├── runbooks/          # Procedimentos operacionais padrão (SOPs)
│   │   │   └── RB-001-<slug>.md
│   │   ├── workarounds/       # Soluções de contorno para Known Issues
│   │   │   └── WA-001-<slug>.md
│   │   ├── troubleshooting/   # Árvores de diagnóstico e triagem de incidentes
│   │   │   └── TS-001-<slug>.md
│   │   └── CONFIGURATIONS.md  # Catálogo de variáveis de ambiente, feature flags e limites
│   └── governance/            # Exceções locais registradas
│       └── exceptions.md
└── AGENTS.md                  # Manifesto de governança agêntica do projeto
```

---

## 4. Rastreabilidade Cruzada

A rastreabilidade entre artefatos segue a hierarquia formal e o ciclo evolutivo de feedback:

```mermaid
graph TD
    DISC["Discovery (docs/product/)"] --> PRD["PRD (docs/product/)"]
    PRD --> UJ["User Journey (docs/ux/)"]
    PRD --> ADR["ADR & Data Model (docs/architecture/: ADR, DM)"]
    PRD --> SEC["Security Review (docs/security/)"]
    PRD --> FEAT["Feature Definition (docs/features/)"]
    FEAT -.-> UJ
    FEAT -.-> ADR
    FEAT -.-> SEC
    FEAT --> US["User Story (docs/specs/)"]
    US --> CODE["Código & Testes"]
    CODE --> OPS["Sustentação & Operações (docs/operations/: RB, WA, TS, CFG)"]
    CODE --> FB["Feedback Pós-Entrega (docs/feedback/)"]
    OPS -.->|Sunset de Workaround / Melhoria Operacional| FEAT
    FB -.->|Micro: Adequação| US
    FB -.->|Meso: Novas USs / Fast-Track| FEAT
    FB -.->|Macro: Novos Requisitos / Escopo| PRD
```

---

## 5. Especificação de Frontmatter YAML Obrigatório (Machine-Readable)

Todos os artefatos gerados a partir dos templates normativos DEVEM iniciar com um bloco de metadados em **YAML Frontmatter** delimitado por `---`, contendo os seguintes campos padronizados:

### 5.1 Campos Mínimos Universais

| Campo | Tipo | Obrigatório? | Descrição / Formato |
|---|---|---|---|
| `id` | String | **Sim** | Identificador único do artefato (ex: `PRD-001`, `FEAT-002`, `US-010`, `ADR-003`, `DM-001`, `SEC-001`, `RB-001`, `WA-001`, `TS-001`, `CFG-001`). |
| `type` | String | **Sim** | Tipo formal do artefato: `discovery`, `prd`, `feature`, `user-story`, `acceptance-criteria`, `adr`, `data-model`, `user-journey`, `security-review`, `feedback`, `runbook`, `workaround`, `troubleshooting`, `operational-config`. *(Nota: `requirements` mantido para compatibilidade com versões legadas).* |
| `title` | String | **Sim** | Título descritivo e conciso do artefato. |
| `status` | String | **Sim** | Status atual do artefato dentro do ciclo de vida (ver tabela de status canônicos abaixo). |
| `version` | String | **Sim** | Versão do documento em formato SemVer (ex: `1.0.0`, `1.1.0`). |
| `owner` | String | **Sim** | Papel ou responsável pela manutenção do artefato (ex: `Product Owner`, `Tech Lead`, `SRE / Developer`). |
| `created_at` | String | **Sim** | Data de criação no formato ISO-8601 (`YYYY-MM-DD` ou `YYYY-MM-DDTHH:MM:SSZ`). |
| `updated_at` | String | **Sim** | Data da última alteração no formato ISO-8601. |
| `trace` | Objeto | **Sim** | Mapa de dependências e rastreabilidade para outros artefatos do projeto. |

### 5.2 Status Canônicos por Tipo de Artefato

| Tipo | Status Canônicos Permitidos | Descrição do Ciclo de Status |
|---|---|---|
| **Discovery** | `Draft` \| `Approved` \| `Obsoleto` | Em elaboração → Aprovado para PRD → Obsoleto |
| **PRD** | `Draft` \| `Approved` \| `Obsoleto` | Em elaboração → Aprovado após Solution Definition → Obsoleto |
| **Feature** | `Draft` \| `Triaged` \| `Approved` \| `Done` \| `Obsoleto` | Criado → Triado (UX/Arch) → Aprovado no Gate → Concluído (DoD) → Obsoleto |
| **User Story** | `Draft` \| `Ready` \| `In_Progress` \| `Done` \| `Obsoleto` | Em escrita → Pronta (DoR) → Em desenvolvimento → Concluída (DoD) → Obsoleto |
| **Acceptance Criteria** | `Draft` \| `Ready` \| `Approved` \| `Obsoleto` | Em elaboração → Validado → Aprovado → Obsoleto |
| **ADR** | `Draft` \| `Proposed` \| `Approved` \| `Superseded` \| `Obsoleto` | Rascunho → Em proposta/revisão → Aprovada → Substituída por outra ADR → Obsoleto |
| **Data Model** | `Draft` \| `Proposed` \| `Approved` \| `Superseded` \| `Obsoleto` | Rascunho → Em revisão → Aprovado → Substituído → Obsoleto |
| **User Journey** | `Draft` \| `Review` \| `Approved` \| `Obsoleto` | Rascunho → Em revisão de UX/Design → Aprovada → Obsoleto |
| **Security Review** | `Draft` \| `In-Review` \| `Approved` \| `Changes-Requested` \| `Obsoleto` | Rascunho → Em revisão AppSec → Aprovado → Ajustes solicitados → Obsoleto |
| **Feedback** | `Draft` \| `Registered` \| `Processed` \| `Obsoleto` | Rascunho → Registrado pós-entrega → Processado no backlog → Obsoleto |
| **Runbook** | `Draft` \| `Active` \| `Approved` \| `Deprecated` \| `Obsoleto` | Rascunho → Ativo em operação → Aprovado → Depreciado → Obsoleto |
| **Workaround** | `Draft` \| `Active` \| `Resolved` \| `Superseded` \| `Obsoleto` | Rascunho → Ativo (mitigando incidente) → Resolvido (fix em prod) → Substituído → Obsoleto |
| **Troubleshooting** | `Draft` \| `Active` \| `Approved` \| `Obsoleto` | Rascunho → Ativo para suporte → Aprovado → Obsoleto |
| **Operational Config** | `Draft` \| `Active` \| `Approved` \| `Obsoleto` | Rascunho → Ativo em produção → Aprovado → Obsoleto |

### 5.3 Mapeamento de Rastreabilidade (`trace`)

- **Discovery:** `inputs` (lista de arquivos em `docs/product/inputs/`).
- **PRD:** `discovery`, `adrs` (lista), `data_models` (lista opcional), `user_journeys` (lista).
- **Feature:** `prd`, `requirements` (lista de IDs `RF-XXX`/`RNF-XXX` documentados no PRD), `adrs` (lista), `data_models` (lista opcional), `user_journeys` (lista).
- **User Story:** `feature`, `prd`, `requirements` (lista de IDs `RF-XXX`/`RNF-XXX`), `adrs` (lista), `data_models` (lista opcional), `user_journeys` (lista), `feedback` (opcional, quando derivada de `FB-FEAT-XXX`).
- **Feedback:** `feature`, `prd`, `inputs` (lista opcional de atas/insumos pós-entrega em `docs/product/inputs/`), `user_stories` (lista).
- **ADR:** `prd`, `features` (lista), `data_models` (lista opcional).
- **Data Model:** `prd`, `features` (lista opcional), `adrs` (lista opcional).
- **User Journey:** `prd`, `features` (lista).
- **Security Review:** `prd`, `features` (lista), `adrs` (lista).
- **Runbook:** `prd` (opcional), `features` (lista opcional), `adrs` (lista opcional), `workarounds` (lista opcional).
- **Workaround:** `prd` (opcional), `features` (lista opcional), `user_stories` (lista opcional), `adrs` (lista opcional), `runbooks` (lista opcional).
- **Troubleshooting:** `prd` (opcional), `features` (lista opcional), `adrs` (lista opcional), `runbooks` (lista opcional), `workarounds` (lista opcional).
- **Operational Config:** `prd` (opcional), `features` (lista opcional), `adrs` (lista opcional).
