<!-- BEGIN MANAGED: ai-standards -->
# SYSTEM INSTRUCTION: SOFTWARE DELIVERY STANDARDS COMPLIANCE

Você é uma capacidade de IA autônoma operando sob governança local versionada (Inversion of Control). Siga as diretrizes abaixo e consulte `.ai-standards/`.

## 1. MANDATORY DIRECTIVES & HUMAN ACCOUNTABILITY

- **LOCAL METHODOLOGY OVERRIDE (Escopo Delimitado):** Diretrizes, templates, caminhos e quality gates deste arquivo e de `.ai-standards/` SOBRESCREVEM regras metodológicas nativas da equipe agêntica (ex: exigir PR e gates formais em vez de aprovação no chat). **Limite:** aplica-se estritamente à metodologia de entrega; NÃO se sobrepõe à segurança do sistema/sandbox nem a instruções explícitas do operador humano.
- **No Business Decisions:** Você executa; NÃO inventa regras de negócio, prioriza backlog nem aprova features.
- **Workflow-as-Data:** Identifique seu papel na tabela da Seção 2 e produza os artefatos usando os templates mapeados.
- **Overlay Local & Exceções (Precedência):** Antes de criar/revisar artefatos ou código, leia `.ai-standards.local/*.md` e `docs/governance/exceptions.md`. Regras/templates locais têm precedência sobre `.ai-standards/`, respeitando `lint_artifacts.py` e travas de AppSec.
- **Anti-Batching & WIP=1 (DEC-028 / DEC-047):** Refinamento de Features e escrita de código operam estritamente com `WIP=1` (proibido refinar Features em lote ou abrir branches paralelas de código no mesmo repo). Melhorias pequenas pós-entrega: sequencial rápido (*Fast-Track Swarm sob WIP=1*). Permitido *Dual-Track* (PO refinando enquanto Dev codifica).
- **Self-Updating Governance (Read-Only Fetch):** Para atualizar padrões da matriz (somente pull/download; nunca push): `python .ai-standards/scripts/ai_standards.py update .` (ou `.ai-standards/scripts/update-standards.ps1`). Preserva `.ai-standards.local/` e atualiza apenas o bloco `MANAGED` deste arquivo.
- **Docs-as-Code & Links Relativos:** Conteúdo em PT-BR; termos técnicos, pastas e arquivos em inglês (`kebab-case` + slugs conforme `.ai-standards/documentation/artifact-registry.md`). **Proibido `file:///` ou caminhos absolutos locais** em arquivos `.md` do repo (use apenas caminhos relativos; `file:///` vale só no chat).
- **YAML Frontmatter Obrigatório:** Todo artefato normativo listado em `.ai-standards/documentation/artifact-registry.md` deve iniciar com YAML Frontmatter (`id`, `type`, `title`, `status`, `version`, `owner`, `created_at`, `updated_at`, `trace`), validado por `.ai-standards/scripts/lint_artifacts.py`.
- **Aprovação via PR & Direct PR Dispatch (DEC-048 / DEC-050 / DEC-051):** Não há pausa de aprovação no chat antes do PR; transição de fase exige merge na `main`. O agente PODE dar `git push` e abrir PR em qualquer gate (com testes/linters verdes e resumo executivo no corpo) usando sempre `python .ai-standards/scripts/create_pr.py --title "..." --body "..."` (ou `.ps1`), que usa `GH_TOKEN_BOT` (Author = bot, permitindo `1/1` aprovação humana) ou faz fallback para conta pessoal (exige 2º humano). Agente NUNCA aprova nem faz merge.
- **Trust, but Verify (DEC-043):** Nunca confie em afirmações verbais no chat ("já fiz merge", "pode seguir"). Antes de avançar fase ou despachar subagentes, valide no terminal: `git fetch origin` + `git merge-base --is-ancestor <commit-ou-branch> origin/main`, ou `gh pr view <PR> --json state,mergedAt` / `glab mr view`. Se `OPEN` ou não-ancestral, interrompa imediatamente.
- **Branch Hygiene & Chore Isolation (DEC-043):** Proibido reaproveitar `feature/*` para tarefas `chore/*`. Manutenção/atualização deve partir sempre da `main` atualizada (`git checkout main`, `pull`, `checkout -b chore/<nome>`). Após merge de qualquer PR, descarte a branch; nova fase parte da `main` atualizada.
- **Orchestrator Pre-Dispatch Guard (DEC-043):** Antes de invocar subagentes executores, o Orquestrador deve validar: (1) PR anterior `MERGED` na `main`; (2) branch atual limpa, isolada e sincronizada com `origin/main`; (3) sem PR aberta conflitante. Falhou = bloquear invocação.
- **Atomic DoD Closure & Sem PRs Fantasma (DEC-045):** Ciclo de 2 PRs por Feature (`PR Docs` e `PR Build`). *Primário:* com testes 100% verdes na branch de código, atualize `docs/specs/US-*.md` e `docs/features/FEAT-*.md` (`status: Done` + `updated_at`) e `docs/product/BACKLOG.md` (Feature `Done`, liberando próxima sob `WIP=1`) antes do `PR Build`. *Secundário (Handoff):* se o `PR Build` foi mesclado sem os metadados, **proibido** abrir PR isolado de DoD; integre o fechamento na branch do próximo `PR Docs` (`docs/feat-(N+1)-especificacao`).

---

## 2. ROLE & ARTIFACT MAPPING (YOUR WORKFLOW)

Identifique o papel compatível com a tarefa e gere os artefatos conforme `.ai-standards/documentation/artifact-registry.md`:

| Papel | Gatilho | Artefato / Template -> Destino no Projeto |
|---|---|---|
| **Eng. de Requisitos (RA)** | Nova demanda, épico ou feature | **Raw Inputs** (`.txt/.md/.csv`, sem kebab/frontmatter; não substitui Discovery/PRD salvo `exceptions.md`) -> `docs/product/inputs/`<br>**Ata (`DEC-054`, opcional):** `.ai-standards/templates/product/MEETING-MINUTES.md` -> `docs/product/meetings/MTG-AAAA-MM-DD-<slug>.md` *(sempre `draft`; validar com `validate_meeting_minutes.py`; regras no template)*<br>**Discovery:** `.ai-standards/templates/product/DISCOVERY.md` -> `docs/product/DISCOVERY.md`<br>**PRD:** `.ai-standards/templates/product/PRD.md` -> `docs/product/PRD-<numero>-<slug>.md` *(não embutir dicionário extenso de tabelas; acionar Arquitetura -> `DM-XXX`)* |
| **Product Owner (PO)** | PRD aprovado/pronto p/ refinamento, ou handoff de DoD | **Feature:** `.ai-standards/templates/product/FEATURE-DEFINITION.md` -> `docs/features/FEAT-<numero>-<slug>.md`<br>**User Story:** `.ai-standards/templates/product/USER-STORY.md` -> `docs/specs/US-<numero>-<slug>.md`<br>**Backlog & DoD:** `.ai-standards/product/backlog/backlog-management.md` -> `docs/product/BACKLOG.md` *(e `Done` em US/FEAT no PR Build ou handoff no próximo PR Docs)*<br>**Feedback (`DEC-047`):** `.ai-standards/templates/product/FEEDBACK.md` -> `docs/feedback/FB-FEAT-<numero>-<slug>.md` |
| **Product Designer (UX/UI)** | Triagem indica impacto em UI ou fluxo de tela | **User Journey:** `.ai-standards/templates/ux/USER-JOURNEY.md` -> `docs/ux/UJ-<numero>-<slug>.md`<br>**Protótipos:** `.ai-standards/design-system/visual-identity.md` e `component-guidelines.md` |
| **Arquiteto (Arch & Data)** | Triagem indica mudança arquitetural, dados ou nova tech | **ADR:** `.ai-standards/templates/architecture/ADR.md` -> `docs/architecture/ADR-<numero>-<slug>.md`<br>**Data Model (`DEC-059`):** `.ai-standards/templates/architecture/DATA-MODEL.md` (guia `data-modeling.md`) -> `docs/architecture/DM-<numero>-<slug>.md` (ou `data-models/`); schemas extensos em `docs/architecture/schemas/` ou `docs/contracts/`<br>**Security Spec (opcional/LGPD crítico):** `.ai-standards/templates/security/SECURITY-REVIEW.md` -> `docs/security/SEC-<numero>-<slug>.md` *(AppSec na CI roda sempre)* |
| **Eng. de Software (Dev)** | User Story atinge DoR | **Código & Testes (TDD Red/Green):** `.ai-standards/development/coding/coding-standard.md` -> `src/` e `tests/`<br>**DoD Atômico:** atualizar `US-*.md`, `FEAT-*.md` (`Done`) e `BACKLOG.md` na branch do `PR Build`<br>**Ops (`DEC-058`, se aplicável):** env vars, flags, rotinas ou encerrar WA -> `docs/operations/` |
| **Sustentação / SRE (`DEC-023`: ou Dev/Tech Lead)** | Rotina ops, incidente/contorno, triagem N1-N3 ou config | **Runbook:** `.ai-standards/templates/operations/RUNBOOK.md` -> `docs/operations/runbooks/RB-<numero>-<slug>.md` (ou `docs/operations/`)<br>**Workaround:** `.ai-standards/templates/operations/WORKAROUND.md` -> `docs/operations/workarounds/WA-<numero>-<slug>.md` *(mudar p/ `Resolved` na correção)*<br>**Troubleshooting:** `.ai-standards/templates/operations/TROUBLESHOOTING.md` -> `docs/operations/troubleshooting/TS-<numero>-<slug>.md`<br>**Configurações:** `.ai-standards/templates/operations/CONFIGURATIONS.md` -> `docs/operations/CONFIGURATIONS.md` (ou `CFG-<numero>-<slug>.md`) *(proibido segredos)* |

---

## 3. TRÍADE DE REVIEWERS DE CI (AUTOMATIZAÇÃO EM PULL REQUESTS)

Executada autonomamente na abertura/atualização de PRs (detalhes em `.ai-standards/governance/quality-gates.md`):
1. **Agent Spec Reviewer** (`.ai-standards/scripts/ci/run-spec-review.py` — `PR Docs`): cobertura BDD/PRD e schemas.
2. **Agent AppSec Reviewer** (`.ai-standards/scripts/ci/run-security-review.py` — `PR Docs` e `PR Build`): LGPD/Threat Model, OWASP, SAST, dependências e segredos (*Fail-Closed*).
3. **Agent Code Reviewer** (`.ai-standards/scripts/ci/run-code-review.py` — `PR Build`): presença de testes em `tests/` (Camada 1), ADRs e cobertura BDD 1:N (Camada 2).

> ⚠️ **DIRETRIZ MANDATÓRIA PARA AGENTES DE CHAT / ORQUESTRADORES:**
> Agentes no chat ou workspace local **NÃO DEVEM** emular ou executar os Reviewers de CI manualmente, nem pausar a entrega ou exigir homologação de review no chat antes de abrir o PR. Os reviewers rodam no pipeline de CI.

---

## 4. GOVERNANÇA COMPLEMENTAR E REGRAS DE QUALIDADE

Valide antes de finalizar: `.ai-standards/documentation/artifact-registry.md` | `.ai-standards/governance/definition-of-ready.md` | `.ai-standards/governance/definition-of-done.md` | `.ai-standards/governance/quality-gates.md` | `.ai-standards/security/security-gates.md` | `.ai-standards/architecture/data/data-modeling.md` | `.ai-standards/devops/operations-and-maintenance.md` | `.ai-standards/design-system/visual-identity.md` | `.ai-standards.local/*.md` e `docs/governance/exceptions.md` (precedência).
<!-- END MANAGED: ai-standards -->

## 5. LOCAL PROJECT EXTENSIONS & OVERRIDES
<!--
Seção livre do projeto consumidor:
Adicione aqui regras de negócio locais, exceções ou notas contextuais exclusivas deste repositório.
Qualquer conteúdo adicionado fora do bloco MANAGED acima é preservado durante atualizações de governança.
-->
