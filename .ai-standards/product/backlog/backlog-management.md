# Backlog Management Standard

## 1. Objetivo

Estabelecer as regras normativas para estruturação, priorização, controle de fluxo (`WIP=1`) e sincronização atômica do **Product Backlog** em projetos governados pelo `globo-agentic-framework`.

- **Template Canônico:** [templates/product/BACKLOG-ITEM.md](../../templates/product/BACKLOG-ITEM.md)
- **Caminho Canônico no Projeto Consumidor:** `docs/product/BACKLOG.md` (arquivo único matricial do produto)

---

## 2. Princípios de Governança do Backlog (`DEC-028`, `DEC-039`, `DEC-045` e `DEC-047`)

1. **Fonte Única de Verdade (`docs/product/BACKLOG.md`):** Todo projeto DEVE manter sua fila priorizada de Features, Stories e Melhorias centralizada no arquivo `docs/product/BACKLOG.md`, validado pelo `lint_artifacts.py` e auditado pelo `Agent Spec Reviewer`.
2. **Priorização Automática e Revisável (`DEC-049`):** O agente estrutura e calcula índices (ex: WSJF, RICE, MoSCoW) e seleciona a próxima Feature (`WIP=1`) por critérios explícitos e rastreáveis (prioridade declarada no PRD, dependências no `BACKLOG.md` e regras de Fast-Track da `DEC-047`), registrando o `Racional de Priorização` na FEAT e no corpo do PR. O agente **NÃO DEVE** inventar prioridade de negócio (`DEC-009`): se PRD e BACKLOG não fornecerem sinal suficiente, a lacuna é registrada como `Questão em Aberto`. O humano valida ou reordena a priorização no PR do **Feature Definition Gate**.
3. **Limite Estrito `WIP=1` e Anti-Batching (`DEC-028` e `DEC-039`):**
   - Apenas **1 Feature por vez** pode ter suas User Stories detalhadas e promovidas para `status: Ready`.
   - O `Agent Spec Reviewer` bloqueia com severidade `BLOCKER` qualquer Pull Request que tente promover uma Feature `N+1` para `Ready` enquanto a Feature `N` anterior ainda não constar como `Done` no `BACKLOG.md`.
4. **Sincronização Atômica de DoD (`DEC-045`):**
   - Quando a implementação de uma Feature atinge 100% Green nos testes (Delivery Gate), a atualização da linha correspondente em `docs/product/BACKLOG.md` para `Done` (ou `[x] Concluído`) DEVE ocorrer **na mesma branch do PR Build** (junto com `status: Done` nas User Stories e na Feature).
   - Caso o PR de código tenha sido mesclado sem atualizar o `BACKLOG.md`, a sincronização DEVE ocorrer via *handoff* dentro da branch de especificação (`PR Docs`) da próxima Feature. É **terminantemente proibido** abrir Pull Requests administrativos isolados apenas para atualizar o `BACKLOG.md`.
5. **Tipologias e Derivações de Feedback (`DEC-047` e `DEC-055`):**
   - O backlog suporta tipos canônicos de itens: `Feature`, `Story`, `Improvement`, `Bugfix` e `Spike`.
   - Demandas derivadas de feedback pós-entrega (`docs/feedback/FB-FEAT-XXX-<slug>.md`) são incorporadas ao backlog mantendo rastreabilidade com a Feature originária (`trace.inputs` no `FB-FEAT-XXX` para atas/insumos brutos de homologação e `trace.feedback` nas User Stories `US-XXX` derivadas).
6. **Fast-Track Sequencial sob WIP=1 vs Gestão de Dependências (`DEC-047`):**
   - *Melhorias Independentes (Fast-Track Swarm):* Itens do tipo `Improvement` ou `Bugfix` que não possuam dependências de negócio e apresentem baixo raio de impacto técnico (sem colidir com arquivos da próxima feature) podem ser executados sequencialmente sob `WIP=1` logo após o feedback, entregando valor em minutos antes da próxima feature estruturante.
   - *Itens Dependentes:* Qualquer melhoria que dependa de requisitos futuros ou sobreponha arquivos em desenvolvimento ativo DEVE ser marcada com status `Blocked` ou `Pending Dependency`, registrando a dependência bloqueadora.
   - 🛑 *Veto a Código Concorrente:* É terminantemente proibido abrir branches paralelas de código para múltiplos agentes. O paralelismo é permitido exclusivamente no *Dual-Track de Refinamento* (PO/IA refinando backlog enquanto Dev/IA codifica).

---

## 3. Estrutura Canônica do `docs/product/BACKLOG.md`

O arquivo `docs/product/BACKLOG.md` DEVE apresentar a tabela matricial de acompanhamento das demandas do produto, contendo no mínimo:

```markdown
# Product Backlog

| Prioridade | ID | Tipo | Título | Rastreabilidade | Dependências | Status | DoR |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 1 | [FEAT-001](../features/FEAT-001-slug.md) | Feature | Gestão de Pagamentos | `PRD-001` | Nenhuma | `Done` | Sim |
| 2 | [US-001](../specs/US-001-slug.md) | Improvement | Ajuste no feedback de erro do Pix | `FEAT-001`, `FB-FEAT-001` | Nenhuma (Fast-Track) | `Ready` | Sim |
| 3 | [FEAT-002](../features/FEAT-002-slug.md) | Feature | Checkout Transparente | `PRD-001` | `FEAT-001` | `Ready` | Sim |
| 4 | [US-002](../specs/US-002-slug.md) | Improvement | Suporte a parcelamento em 2 cartões | `FEAT-001`, `FB-FEAT-001` | `FEAT-002` (Bloqueada) | `Draft` | Não |
| 5 | [FEAT-003](../features/FEAT-003-slug.md) | Feature | Carteira Digital | `PRD-001` | `FEAT-002` | `Draft` | Não |
```

### Regras de Integridade para o Linter (`lint_artifacts.py`)
- Todos os links no `BACKLOG.md` DEVEM utilizar caminhos relativos válidos (ex: `../features/FEAT-001-<slug>.md` ou `../specs/US-001-<slug>.md`), sendo proibido o uso de URIs absolutas (`file:///`).
- O status exibido para cada Feature e User Story no `BACKLOG.md` DEVE refletir fielmente o campo `status` do frontmatter YAML dos respectivos arquivos em `docs/features/` e `docs/specs/`.
