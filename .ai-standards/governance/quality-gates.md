# Quality Gates Standard

## 1. Objetivo

Este documento consolida os mecanismos de controle de qualidade (Quality Gates) definidos para o ciclo de vida de entrega de software no Globo Agentic Framework.

A aplicação estruturada dos Gates elimina o repasse de incertezas, alucinações de IA e especificações imaturas para as etapas seguintes de desenvolvimento técnico.

## 2. Quality Gates Canônicos (Nomeados, sem numeração)

O framework opera sob 3 Quality Gates **nomeados**: **Solution Definition Gate**, **Feature Definition Gate** e **Delivery Gate**. Os gates e PRs não são numerados, para que a evolução do fluxo (`governance/development-lifecycle.md`) não exija renumeração. Cada gate é fechado por um Pull Request validado por 1 humano e pela Tríade de CI.

> 🛑 **DIRETIVA MANDATÓRIA DE VERIFICAÇÃO MECÂNICA DE MERGE (DEC-043):**
> Toda transição entre gates que dependa da conclusão de um Pull Request no repositório remoto **EXIGE AUDITORIA MECÂNICA DETERMINÍSTICA** via terminal (`gh pr view <PR> --json state,mergedAt` ou `git merge-base --is-ancestor <commit> origin/main`). O agente está **TERMINANTEMENTE PROIBIDO** de transicionar gates ou despachar subagentes executores com base em afirmações verbais no chat (como *"pode seguir"*, *"ok"*, *"avance"*, *"já fiz o merge"*). Se o PR anterior ainda constar como `OPEN`, a execução deve ser travada imediatamente solicitando o merge no Git.

### 2.1. Segregação entre Autor Agêntico e Aprovador Humano (`DEC-050` e `DEC-051`)

Para viabilizar a validação por **1 único humano em cada Gate de PR** (`Required approvals = 1`) sem esbarrar no bloqueio mecânico de autoaprovação (*self-approval*) do GitHub/GitLab:

1. **Modo Padrão — Identidade de Serviço Organizacional (`Author = Bot` / `Approver = Humano`):**
   - Os agentes realizam `git push` e abrem Pull Requests através da ferramenta oficial de despacho do framework (`python .ai-standards/scripts/create_pr.py` ou `.ai-standards\scripts\create-pr.ps1`), autenticados sob uma **Identidade de Serviço no nível da Organização** (ex: GitHub App `globo-agentic-bot[bot]` ou *Machine User* via `GH_TOKEN_BOT`), mantendo `Co-authored-by` do piloto humano nos commits quando aplicável.
   - O `create_pr.py` injeta deterministicamente a credencial da identidade de serviço no processo do GitHub CLI (`gh pr create`), garantindo que o PR nasça com autoria não-humana.
   - Como o autor do PR é a identidade do bot (e GitHub Apps disparam normalmente todos os workflows da Tríade de CI), o piloto humano fica habilitado na interface do Git para clicar em **`Approve` (1/1)** e efetuar o **`Merge`**.
2. **Modo de Contingência (Fallback quando o PR for aberto com Token Pessoal do Humano):**
   - Caso o ambiente local ainda não possua a credencial da Identidade de Serviço e o PR tenha sido aberto sob a conta pessoal do próprio humano (`Author = Humano`), o gate passa automaticamente a exigir a aprovação de **um segundo humano** do time.
   - 🛑 **VETO ESTRITO A BYPASS DE ADMIN:** É terminantemente proibido utilizar *bypass de administrador* ou desabilitar regras de Branch Protection para aprovar ou mesclar o próprio PR.

---

### Solution Definition Gate (Product Approval / PR Docs de Concepção)

- **Fase de Atuação:** Fechamento do Solution Definition (Concepção).
- **Critérios de Entrada:** Discovery concluído, Requisitos de produto (RF/RNF/RN/RES) estruturados no PRD Draft e artefatos de Solution Definition finalizados conforme os 2 eixos da triagem (Jornada de UX com Protótipo funcional interativo e/ou ADR técnica e Modelo de Dados, Taxonomia e Ontologia `DM-XXX` por subdomínio quando houver domínio de dados — `DEC-059`; além de `SEC-001` opcional quando aplicável por risco crítico/LGPD — lembrando que Segurança é sempre auditada na CI e não faz parte da triagem).
- **Critérios de Validação (Saída):** Escopo delimitado no PRD, viabilidade técnica comprovada, usabilidade validada e critérios de sucesso mensuráveis. O PRD e demais artefatos mudam para status `Approved`.
- **Responsável pela Aprovação:** Product Owner (com aval do Tech Lead e UX Designer).
- **Mecanismo Formal (Agentes):** Submissão direta via PR (Despacho Direto — DEC-048):
  1. *Preparação Local:* O agente comita os artefatos na branch de solução, garantindo `lint_artifacts.py` verde e protótipo funcional testável localmente.
  2. *Submissão via PR Docs de Concepção:* O agente executa `git push` e abre o Pull Request, descrevendo no corpo do PR o resumo do escopo (PRD), as decisões de arquitetura e como testar o protótipo. O PR é o gate único: a aprovação formal de 1 humano + Tríade de CI e o Merge na `main` concluem o Gate.
- **Condição de Reprovação:** Inconsistência de escopo, inviabilidade técnica de arquitetura ou fluxo de interface deficiente.
- **Caminho de Reprocessamento:** Revisão do escopo no PRD e ajuste nos protótipos ou decisões de arquitetura.

---

### Feature Definition Gate (Ready for Development / PR Docs da Feature — WIP=1)

- **Fase de Atuação:** Priorização, detalhamento e especificação executável da próxima Feature (`DEC-049`).
- **Critérios de Entrada:** Solution Definition Gate atendido (PRD mesclado na `main` com status `MERGED` auditado mecanicamente) OU encerramento do Delivery Gate da entrega anterior com feedback pós-entrega registrado (`DEC-047`), com Features e Melhorias mapeadas no `BACKLOG.md`.
- **Etapas Executadas pelo Agente (sem intervenção humana prévia):**
  1. *Draft das Features Priorizadas:* O agente mantém no `docs/product/BACKLOG.md` o draft das Features que atendem à Solution Definition, já em ordem de prioridade.
  2. *Seleção da Primeira Feature (`WIP=1`):* Seleciona apenas a primeira Feature elegível por critérios explícitos e rastreáveis (prioridade declarada no PRD, dependências no `BACKLOG.md` e regras de Fast-Track da `DEC-047`), registrando o `Racional de Priorização`. O agente NÃO inventa prioridade de negócio (`DEC-009`): lacunas são registradas como `Questão em Aberto`.
  3. *Detalhamento e Micro-Triagem:* Preenche `FEAT-XXX` com objetivo, escopo e micro-triagem pontual (UX e Arquitetura): telas vinculadas ao protótipo e contratos de API atualizados, quando aplicável.
  4. *Desdobramento em User Stories:* Gera as User Stories com cenários Gherkin (BDD), rastreabilidade preenchida e seção "O que NÃO fazer".
- **Critérios de Validação (Saída):** `FEAT-XXX` em `status: Approved` e User Stories em conformidade com a `Definition of Ready (DoR)` (`status: Ready`), aprovadas pelo linter determinístico (`lint_artifacts.py`) e auditadas pelo **Agent Spec Reviewer** e pelo **Agent AppSec Reviewer** no CI. Ao fim do merge, a Feature está *Ready for Development*.
- **Responsável pela Aprovação:** Humano (1 revisor) e CI via **Pull Request de Documentação da Feature (`PR Docs`)**. O revisor valida inclusive a priorização e o escopo da Feature; ajustes de ordem ou escopo são solicitados como *request changes* no próprio PR.
- **Mecanismo Formal (Agentes):** Submissão direta via PR (Despacho Direto — DEC-048):
  1. *Preparação Local:* O agente executa as 4 etapas acima na branch local, garantindo `lint_artifacts.py` verde.
  2. *Submissão via PR Docs da Feature:* O agente executa `git push` e abre o `PR Docs`, descrevendo no corpo do PR o racional de priorização, o escopo da Feature, a micro-triagem e a lista de USs com os cenários BDD principais. O agente DEVE verificar via Git CLI (`git merge-base --is-ancestor origin/docs/feat-xxx origin/main`) se o merge foi realizado antes de iniciar qualquer código.
- **Condição de Reprovação:** Priorização sem racional ou em lote (violação de `WIP=1`), escopo vago, micro-triagem pendente sem justificativa, cenários BDD rasos, falta de cobertura de fluxos de erro ou falha no linter de schemas.
- **Caminho de Reprocessamento:** Ajuste da priorização, do escopo da Feature ou dos critérios de aceite Gherkin pelo PO, no mesmo PR.

---

### Delivery Gate (Implementação TDD, Code Review, CI & Fechamento Atômico / PR Build da Feature)

- **Fase de Atuação:** Engenharia de Software e Entrega de Código.
- **Critérios de Entrada:** Feature Definition Gate atendido (User Stories mescladas na `main` com status `MERGED` auditado via CLI; branch limpa criada a partir de `main`), testes unitários locais 100% verdes via TDD Red/Green.
- **Critérios de Validação (Saída):** Código em `src/`, suíte de testes em `tests/` e artefatos de fechamento de DoD (`docs/specs/`, `docs/features/`, `docs/product/BACKLOG.md`) submetidos via **Pull Request de Código da Feature (`PR Build`)**, aprovados pela **Tríade de Reviewers de CI**:
  1. *Linter Determinístico:* Schemas e rastreabilidade íntegros (`lint_artifacts.py`).
  2. *Agent Code Reviewer:* Verificação em duas camadas (presença determinística de testes em `tests/` + auditoria semântica de cobertura BDD 1:N, aderência a ADRs e ausência de falhas graves via `run-code-review.py`).
  3. *Agent AppSec Reviewer:* Conformidade OWASP Top 10, SAST, segredos e LGPD sob política Fail-Closed (`run-security-review.py`).
- **Responsável pela Aprovação:** Humano e Esteira de CI (Tríade de Reviewers).
- **Mecanismo Formal (Agentes):** Submissão direta via PR (Despacho Direto — DEC-048 e Fechamento Atômico — DEC-045):
  1. *Preparação Local e Fechamento de DoD:* O desenvolvedor conclui a implementação localmente até 100% dos testes estarem verdes. Em seguida, atualiza o frontmatter das User Stories entregues e da Feature para `status: Done` e sincroniza o `docs/product/BACKLOG.md` (marcando a Feature como `Done`), unificando código e DoD na mesma branch de entrega.
  2. *Submissão via PR Build da Feature:* Com testes 100% verdes, o desenvolvedor executa `git push` e abre o Pull Request de Código (`PR Build`), descrevendo no corpo do PR o sumário dos testes (100% Green), aderência à pirâmide de testes e resumo do diff (código + DoD fechada). A Tríade de Reviewers de CI e a aprovação de 1 revisor humano formalizam o gate. O merge formaliza o atendimento conjunto aos Delivery Gate.
- **Condição de Reprovação:** Testes ausentes ou quebrados, desvio de cenários BDD, violação de ADRs aprovadas, falhas de segurança ou vulnerabilidades detectadas.
- **Caminho de Reprocessamento:** Correção no código de produção ou ampliação da suíte de testes pelo Developer.

---

#### Fechamento Atômico de DoD & Sincronização de Backlog (parte do Delivery Gate — Liberação de WIP)

- **Fase de Atuação:** Encerramento do ciclo de entrega da Feature e sincronização da governança viva.
- **Critérios de Entrada:** Implementação da Feature concluída com suíte de testes cobrindo os cenários BDD das histórias com 100% de sucesso.
- **Critérios de Validação (Saída):**
  1. *Transição de Status das User Stories:* O frontmatter YAML de todas as User Stories entregues (`docs/specs/US-XXX-*.md`) transita de `Ready` para `status: Done`, com atualização de `updated_at`.
  2. *Atualização da Feature:* O arquivo de definição da Feature (`docs/features/FEAT-XXX-*.md`) registra a conclusão das histórias e atendimento dos critérios de aceite.
  3. *Sincronização do Product Backlog:* O artefato `docs/product/BACKLOG.md` tem sua matriz de priorização e detalhamento atualizados: a Feature concluída passa para status `Done` e a próxima Feature da fila tem suas dependências liberadas, tornando-se elegível para seleção no próximo Feature Definition Gate.
  4. *Disparo do Ciclo de Feedback Pós-Entrega (`DEC-047`):* O encerramento formal da entrega técnica na `main` dispara o registro obrigatório de feedback (`docs/feedback/FB-FEAT-XXX-<slug>.md` ou notas na Feature), alimentando as 3 derivações (Micro, Meso, Macro) antes da priorização no próximo Feature Definition Gate.
- **Responsável pela Aprovação / Execução:** Product Owner (ou Agente no papel de PO / Orquestrador) com aval humano.
- **Modelo Operacional (Eliminação de PRs Administrativos — DEC-045):**
  O framework adota estritamente o **Modelo Enxuto de 2 Pull Requests por Feature**:
  1. *PR Docs (Feature Definition Gate):* Especificação e DoR.
  2. *PR Build (Delivery Gate Atômico):* Código, testes e fechamento de DoD.
  
  O Fechamento Atômico de DoD opera sob dois padrões estritos:
  - **Padrão Primário (Fechamento Atômico no PR Build):** A atualização dos metadados de documentação viva (`status: Done` nas User Stories e na Feature) e a sincronização do `BACKLOG.md` DEVEM ser integradas diretamente na branch do PR de Código (PR Build) assim que a suíte de testes atingir 100% Green. Com o merge do PR Build na `main`, a entrega técnica e a governança de produto são fechadas atomicamente.
  - **Padrão Secundário (Handoff no Feature Definition Gate da Próxima Feature):** Caso o PR de Código tenha sido mesclado sem a inclusão prévia dos metadados de DoD na documentação, o agente **NÃO DEVE** abrir um PR administrativo isolado. O fechamento de DoD da Feature anterior deve ser integrado como handoff na abertura da branch de especificação da próxima Feature (`docs/feat-(N+1)-especificacao` no Feature Definition Gate), unificando a sincronização em um único PR Docs.
  - 🛑 **PROIBIÇÃO DE PRS FANTASMA / ADMINISTRATIVOS:** É terminantemente proibido abrir Pull Requests cujo único propósito seja a alteração isolada de metadados (`status: Done`) pós-merge. PRs isolados de DoD geram sobrecarga desnecessária de revisão humana, fragmentação de histórico do Git e desperdício de execuções de CI.
- **Condição de Reprovação:** Backlog desatualizado, User Stories entregues permanecendo como `Ready` ou avanço prematuro para novas demandas com a esteira anterior em estado inconsistente.
- **Caminho de Reprocessamento:** Execução imediata da sincronização de documentação viva via fechamento atômico ou handoff na PR seguinte.

---

## 3. Tríade de Reviewers Automatizados de CI (Pull Requests)

Qualquer time conectado a este framework executa validações contínuas e autônomas no pipeline de CI do repositório remoto via os seguintes agentes de revisão:

1. **Agent Spec Reviewer (`run-spec-review.py`):**
   - **Alvo:** Pull Requests contendo documentação (`PR Docs` nos Solution e Feature Definition Gates).
   - **Auditoria:** Valida conformidade semântica entre PRD e User Stories, completude dos cenários BDD e respeito aos schemas oficiais.

2. **Agent AppSec Reviewer (`run-security-review.py`):**
   - **Alvo:** Atuação transversal em `PR Docs` (Solution e Feature Definition Gates) e `PR Build` (Delivery Gate).
   - **Auditoria:** Mapeamento de ameaças (STRIDE) e privacidade (LGPD) na documentação; varredura estática (SAST), segredos vazados e dependências no código.

3. **Agent Code Reviewer (`run-code-review.py`):**
   - **Alvo:** Pull Requests contendo código-fonte (`PR Build` no Delivery Gate).
   - **Auditoria:** Valida presença física de suíte de testes (Camada 1) e confronta o diff do código e testes com as User Stories (cenários BDD em relação 1:N) e ADRs aprovadas (Camada 2), prevenindo desvios arquiteturais e regras de negócio sem testes.
