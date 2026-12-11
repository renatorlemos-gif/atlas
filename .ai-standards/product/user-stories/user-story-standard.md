# User Story Standard

## 1. Objetivo

Definir o padrão normativo para escrita, validação e fechamento de **User Stories (`US-XXX`)**, unidades fundamentais de especificação executável que conectam uma Feature aprovada (`FEAT-XXX`) à implementação orientada a testes (TDD) e à auditoria automatizada de CI.

- **Template Canônico:** [templates/product/USER-STORY.md](../../templates/product/USER-STORY.md)
- **Schema JSON:** [schemas/user-story.schema.json](../../schemas/user-story.schema.json)
- **Caminho Canônico no Projeto Consumidor:** `docs/specs/US-<numero>-<slug>.md` (ex: `docs/specs/US-001-edicao-inline-pesos.md`)
- **Padrão Complementar:** [Acceptance Criteria Standard](acceptance-criteria.md)

---

## 2. Diretrizes Normativas de Escrita (`DEC-024`, `DEC-028`, `DEC-038` e `DEC-045`)

1. **Nomenclatura com Slug Obrigatório (`DEC-024`):** Toda User Story DEVE ser salva em `docs/specs/` no formato `US-XXX-<slug>.md`. Nomes sem slug (como `US-001.md`) são bloqueados pelo `lint_artifacts.py`.
2. **Fatiamento Vertical e Critérios INVEST:** Cada User Story DEVE representar um incremento de valor testável e autocontido. Evite histórias puramente horizontais (*"Criar banco"*, *"Criar tela sem lógica"*) quando puderem ser entregues como fatia vertical funcional.
3. **Delimitação Explícita de Escopo Negativo ("O que NÃO fazer"):** A Seção 3 do template é **obrigatória** para impedir *scope creep* e alucinação de funcionalidades extras pelo agente desenvolvedor.
4. **Cenários BDD Gherkin e Cobertura 1:N (`DEC-038`):**
   - A Seção 4 DEVE conter cenários estruturados em `Dado / Quando / Então` cobrindo **caminho feliz**, **fluxos de erro/exceção** e **condições de limite (boundary)**.
   - Na fase de código (Delivery Gate), cada cenário BDD exigirá relação **1:N** com testes automatizados em `tests/` (auditado pelo `Agent Code Reviewer`).
5. **Transição de Status e Fechamento Atômico (`DEC-045`):**
   - `Draft` $\rightarrow$ Em elaboração pelo PO.
   - `Ready` $\rightarrow$ Aprovada no **Feature Definition Gate (`PR Docs` da Feature)** após validação humana e do `Agent Spec Reviewer`.
   - `In_Progress` $\rightarrow$ Em implementação local.
   - `Done` $\rightarrow$ Atualizada **atomicamente na própria branch do `PR Build` (Delivery Gate)** assim que os testes atingirem 100% Green (ou via *handoff* no `PR Docs` da Feature seguinte; proibido abrir PR administrativo isolado).

---

## 3. Estrutura Obrigatória e Frontmatter YAML

Toda User Story DEVE iniciar com o YAML Frontmatter abaixo, validado por `lint_artifacts.py`:

```yaml
---
id: US-001
type: user-story
title: "[Título Curto da História]"
status: Draft # [Draft | Ready | In_Progress | Done | Obsoleto]
version: 1.0.0
owner: "[Product Owner]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  feature: "docs/features/FEAT-001-<slug>.md"
  prd: "docs/product/PRD-001-<slug>.md"
  requirements:
    - "RF-001"
  adrs: []
  user_journeys: []
---
```

### Seções Mandatórias (conforme Template Oficial)
1. **Narrativa da História** — Formato canônico: **Como** `[persona/ator]`, **Quero** `[ação/capacidade]`, **Para que** `[benefício/valor mensurável]`.
2. **Contexto e Regras de Negócio** — Fórmulas, validações, permissões e restrições aplicáveis especificamente a esta história.
3. **Fora de Escopo ("O que NÃO fazer")** — Lista explícita do que o desenvolvedor **não deve** implementar nesta história.
4. **Critérios de Aceitação (Cenários BDD / Gherkin)** — Cenários numerados (`Cenário 1`, `Cenário 2`...) com `Dado`, `Quando`, `Então`, `E`.
5. **Notas Técnicas / Contratos (Opcional)** — Referências a endpoints, schemas ou componentes da ADR/User Journey.
6. **Dependências e Rastreabilidade** — Links relativos para `FEAT-XXX`, `PRD-XXX`, `ADR-XXX` e `UJ-XXX` (proibido `file:///`).

---

## 4. Checklist de Definition of Ready (Feature Definition Gate — Entrada em Desenvolvimento)

- [ ] A Feature pai (`FEAT-XXX`) já foi selecionada (`WIP=1`) e detalhada no mesmo PR do Feature Definition Gate (`status: Approved`);
- [ ] Nenhuma Feature de prioridade anterior está pendente de conclusão no `docs/product/BACKLOG.md`;
- [ ] O frontmatter YAML está completo, com `status: Ready` e links relativos válidos;
- [ ] Há cenários BDD cobrindo caminhos positivos, negativos e limites de borda;
- [ ] A seção `"O que NÃO fazer"` está preenchida de forma clara e restritiva.
