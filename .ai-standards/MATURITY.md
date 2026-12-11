# Matriz de Maturidade do Framework

Este documento estabelece o nível de maturidade e normatividade de cada domínio dentro do `globo-agentic-framework`. Ele orienta desenvolvedores e agentes de IA sobre quais áreas possuem padrões plenamente operacionais e quais estão em fase de expansão ou planejamento.

---

## 1. Níveis de Maturidade

| Nível | Definição | Implicação para Agentes e Projetos |
|---|---|---|
| **Maduro (Normativo)** | Padrões completos, detalhados, com templates, gates e validação em CI. | **Obrigatório:** Agentes e desenvolvedores DEVEM seguir rigorosamente as regras e templates. Violações bloqueiam gates. |
| **Em Expansão (Transição)** | Padrões essenciais estabelecidos (ADRs, Coding Standards, Code Review, DoDs mínimas), com detalhamento contínuo de especialidades. | **Normativo com flexibilidade:** Seguir os padrões vigentes e documentar decisões técnicas específicas de projeto via ADRs locais (`docs/architecture/`). |
| **Planejado (Não Normativo)** | Tópicos mapeados na arquitetura do framework contendo stubs estruturados (`status: planned`). | **Informativo:** Não impõe regras normativas na versão atual. Projetos consumidores devem adotar convenções padrão de engenharia ou documentar exceções. |

---

## 2. Matriz de Maturidade por Domínio

| Domínio | Diretório | Nível de Maturidade | Status dos Artefatos | Observações / Próximos Passos |
|---|---|---|---|---|
| **Governança** | `governance/` | 🟢 **Maduro** | Normativo | Quality Gates, Definition of Ready, Definition of Done, Papéis e Exceções consolidados. |
| **Product Delivery** | `product/` | 🟢 **Maduro** | Normativo | Discovery, PRD (com RF/RNF/RN), Features, User Stories, Acceptance Criteria e Backlog 100% especificados. |
| **Documentação** | `documentation/` | 🟢 **Maduro** | Normativo | Documentation-as-Code e Artifact Registry canônico ativos. |
| **Design System** | `design-system/` | 🟢 **Maduro** | Normativo | Identidade Visual institucional e diretrizes de componentes para prototipação UX. |
| **Schemas** | `schemas/` | 🟢 **Maduro** | Normativo | JSON Schemas para validação determinística de todos os artefatos de produto e arquitetura. |
| **Verificabilidade & CI** | `scripts/` | 🟢 **Maduro** | Operacional | Linter determinístico (`lint_artifacts.py`), self-check (`framework_check.py`) e revisores hardened (`_review_core.py`). |
| **Arquitetura** | `architecture/` | 🟡 **Em Expansão** | Parcialmente Normativo | Template de ADR (`templates/architecture/ADR.md`) e Modelagem de Dados, Taxonomia e Ontologia (`architecture/data/data-modeling.md` e `templates/architecture/DATA-MODEL.md`, `DEC-059`) normativos; guias detalhados de APIs e eventos planejados. |
| **Desenvolvimento** | `development/` | 🟡 **Em Expansão** | Parcialmente Normativo | `coding-standard.md`, `code-review-standard.md` e gates de CI ativos; padrões de branch/commit/testes planejados. |
| **DevOps & Operações** | `devops/` | 🟡 **Em Expansão** | Parcialmente Normativo | Sustentação e Operações (`devops/operations-and-maintenance.md` e templates `RB`, `WA`, `TS`, `CFG` em `templates/operations/`) normativos (`DEC-058`); CI/CD avançado, IaC e esteiras de release planejados. |
| **Segurança** | `security/` | 🟢 **Maduro** | Normativo | Padrões de desenvolvimento seguro, autenticação, autorização, segredos, privacidade (LGPD), supply chain e template de Security Review consolidados. |

---

## 3. Diretriz para Consumo em Projetos

1. Quando uma tarefa envolver domínios **Maduros**, a conformidade com os templates e standards locais de `.ai-standards/` é mandatória.
2. Quando uma tarefa envolver domínios **Em Expansão**, aplique os padrões existentes (como `coding-standard.md` e geração de ADRs) e registre quaisquer convenções específicas do projeto em `docs/architecture/ADR-XXX-<slug>.md`.
3. Quando uma tarefa envolver tópicos **Planejados**, siga as melhores práticas consolidadas de mercado para a stack do projeto, registrando decisões em ADRs sempre que houver impacto arquitetural.
