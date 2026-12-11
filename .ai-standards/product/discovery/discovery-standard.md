# Discovery Standard

## 1. Objetivo

Estabelecer as regras normativas para condução e documentação da etapa de **Product Discovery**, garantindo que problemas de negócio, personas afetadas, evidências e hipóteses sejam compreendidos e registrados antes da definição de requisitos ou soluções técnicas.

- **Template Canônico:** [templates/product/DISCOVERY.md](../../templates/product/DISCOVERY.md)
- **Schema JSON:** [schemas/discovery.schema.json](../../schemas/discovery.schema.json)
- **Caminho no Projeto Consumidor:** `docs/product/DISCOVERY.md` (ou `docs/product/DISCOVERY-<slug>.md`)

---

## 2. Quando Conduzir ou Dispensar o Discovery

1. **Obrigatório (`DEVE`):** Novos produtos, novas iniciativas de negócio, problemas com causa-raiz incerta ou mudanças estruturais na jornada do usuário.
2. **Simplificado (`PODE`):** Evoluções de produtos existentes onde o contexto já é conhecido, bastando atualizar o `DISCOVERY.md` existente com o novo recorte.
3. **Dispensa Formal (`Exceção`):** Em correções técnicas restritas ou demandas regulatórias puramente determinísticas, a ausência de `DISCOVERY.md` exige registro formal em `docs/governance/exceptions.md` (conforme [governance/exceptions.md](../../governance/exceptions.md)) para liberação no `lint_artifacts.py`.

---

## 3. Regras Normativas de Conteúdo

1. **Foco no Problema, Não na Solução (`DEVE`):** O Discovery DEVE descrever a dor, a limitação operacional ou a oportunidade de negócio sem prescrever arquitetura técnica, banco de dados ou layout definitivo de telas.
2. **Separação entre Fatos, Hipóteses e Dúvidas (`DEC-009`):**
   - **Evidências / Fatos:** Dados quantitativos, logs, métricas atuais, atas e entrevistas documentadas em `docs/product/inputs/`.
   - **Hipóteses:** Suposições de negócio que precisam ser comprovadas.
   - **Questões em Aberto:** Lacunas de informação explícitas. Agentes de IA **NÃO DEVEM** inventar métricas de baseline, volumes operacionais ou dores não presentes nos insumos.
3. **Insumos Brutos vs. Artefato Canônico (`DEC-040` e `DEC-055`):**
   - Arquivos brutos (atas, transcrições `.txt`/`.md`, planilhas leves `.csv`) DEVEM ser armazenados em `docs/product/inputs/` (isentos de frontmatter e kebab-case).
   - O arquivo `docs/product/DISCOVERY.md` DEVE referenciar esses arquivos na lista `trace.inputs` do frontmatter YAML usando caminhos relativos (ou `FB-FEAT-XXX` quando o insumo decorrer de homologação/melhoria pós-entrega). Arquivos depositados em `docs/product/inputs/` sem referência em `trace` geram alerta `ORPHAN_INPUT_FILE` no `lint_artifacts.py`.

---

## 4. Estrutura Obrigatória e Frontmatter YAML

Todo documento de Discovery DEVE iniciar com o YAML Frontmatter validado por `lint_artifacts.py`:

```yaml
---
id: DISC-001
type: discovery
title: "Título do Discovery"
status: Draft # [Draft | Approved | Obsoleto]
version: 1.0.0
owner: "Product Manager / Analista de Requisitos"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  inputs:
    - "docs/product/inputs/ata-kickoff.md"
---
```

### Seções Mandatórias (conforme Template Oficial)
1. **Contexto** — Cenário atual e motivação da iniciativa.
2. **Declaração do Problema (Problem Statement)** — Descrição clara e objetiva do problema a ser resolvido.
3. **Público Afetado / Personas** — Perfis de usuários ou áreas impactadas.
4. **Evidências e Dados Disponíveis** — Fatos e insumos de `docs/product/inputs/`.
5. **Hipóteses** — O que se acredita que resolverá o problema e como será medido.
6. **Oportunidades e Direcionadores de Valor** — Benefícios esperados para o usuário e para o negócio.
7. **Riscos e Restrições Iniciais** — Limitações conhecidas de prazo, conformidade ou operação.
8. **Questões em Aberto** — Incertezas pendentes de resposta humana.

---

## 5. Critérios de Prontidão (Saída para PRD)

O Discovery está pronto para alimentar a etapa de elaboração do **PRD (Product Requirements Document)** ([product/prd/prd-standard.md](../prd/prd-standard.md)) quando:
- [ ] O problema central está enunciado sem ambiguidade;
- [ ] Os insumos utilizados estão listados em `trace.inputs` com links relativos válidos;
- [ ] Fatos comprovados estão claramente separados de hipóteses e perguntas em aberto;
- [ ] Não há prescrição prematura de implementação de código.
