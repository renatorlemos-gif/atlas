# Definition of Ready Standard

## 1. Objetivo

Este documento define os critérios mínimos exigidos pelo framework de Product Delivery para considerar uma iniciativa, funcionalidade ou User Story "Ready for Development" (Pronta para Desenvolvimento).

A centralização da Definition of Ready (DoR) visa garantir que o time de desenvolvimento receba requisitos consistentes e com redução drástica de incertezas de negócio, evitando retrabalho.

## 2. Gate Aplicável

Os critérios deste documento aplicam-se no momento do **Feature Definition Gate** (`PR Docs da Feature`), que cobre simultaneamente a **Feature** (seção 3) e suas **User Stories** (seção 4). Ao merge desse gate, o conjunto está *Ready for Development*.

## 3. Critérios da Feature (DoR da Feature)

Para que uma Feature seja considerada "Pronta", ela deve possuir:

1. **Status e conformidade:** `FEAT-XXX` em `status: Approved`, com `lint_artifacts.py` verde (schema, slug e rastreabilidade).
2. **Elegibilidade sob `WIP=1`:** É a primeira Feature elegível da fila em `docs/product/BACKLOG.md`: nenhuma Feature de maior prioridade permanece pendente e suas dependências estão concluídas.
3. **Racional de Priorização registrado:** A escolha da Feature está justificada por critérios explícitos e rastreáveis (prioridade declarada no PRD, dependências no `BACKLOG.md`, regras de Fast-Track da `DEC-047`). O agente não inventa prioridade de negócio: lacunas ficam registradas como `Questão em Aberto` e, se bloqueantes para a Feature, devem estar resolvidas (decisão humana registrada) ao merge do gate, nos termos do critério 6 da seção 4.
4. **Micro-triagem resolvida:** A triagem de UX e de Arquitetura da Feature foi preenchida e cada impacto identificado possui o artefato correspondente referenciado (ver seção 5).
5. **Desdobramento completo:** As User Stories previstas foram geradas, estão em `status: Ready` e são rastreáveis à Feature (`trace.feature`).

## 4. Critérios Mínimos da User Story (DoR da User Story)

Para que um artefato de produto (como uma User Story) seja considerado "Pronto", ele deve possuir:

1. **Objetivo compreensível:** O problema ou necessidade que está sendo resolvido está claro para a equipe técnica.
2. **Valor identificado:** Está claro por que essa entrega importa para o produto ou usuário final.
3. **Escopo definido:** Limites claros do que será construído e do que NÃO será construído foram estabelecidos, com a seção de limites preenchida de forma clara e restritiva (`O que NÃO fazer` no standard / `Não Inclui` no template).
4. **Critérios de Aceitação (Acceptance Criteria):** Estão claros, definidos de forma objetiva, verificáveis e escritos em formato BDD/Gherkin (`Dado` / `Quando` / `Então`, conforme `templates/product/ACCEPTANCE-CRITERIA.md`). Cobrem as 3 dimensões do [acceptance-criteria.md](../product/user-stories/acceptance-criteria.md) (caminho feliz, fluxos de erro/exceção e condições de fronteira), pois a Camada 2 do Agent Code Reviewer confronta o código e os testes com esses cenários (relação 1:N).
5. **Dependências conhecidas:** Identificação de qualquer dependência externa, de infraestrutura, de regras de outro sistema ou de outras histórias que precisem ser resolvidas previamente.
6. **Perguntas críticas resolvidas (verificável):** Nenhuma `Questão em Aberto` **bloqueante** relacionada à história permanece sem decisão registrada. É bloqueante a questão cuja resposta possa afetar severamente a arquitetura ou o fluxo do usuário. As questões ficam na seção `Perguntas em Aberto e Decisões` do PRD referenciado em `trace`; cada questão bloqueante deve constar como resolvida, com a decisão e o decisor humano registrados (o agente não decide regra de negócio, `DEC-009`). Questões não bloqueantes podem permanecer abertas, desde que explícitas e sem suposição embutida nos critérios de aceitação.
7. **Rastreabilidade estabelecida:** O artefato possui vínculos documentados (IDs, links) para suas origens (Discovery, PRD e IDs de Requisitos RF/RNF) para facilitar análise de impacto.
8. **Ausência de ambiguidades críticas:** Regras e termos vagos (como "rápido", "fácil", "suporta muitos") foram quantificados ou devidamente esclarecidos.
9. **Coerência Geral:** Os requisitos da história não entram em conflito lógico com as definições consolidadas no PRD (Requisitos Funcionais, Não Funcionais e Regras de Negócio da iniciativa).

## 5. Critérios Condicionais (Prontidão Técnica a partir da Micro-Triagem)

Os critérios abaixo aplicam-se **somente quando a micro-triagem da Feature (ou a avaliação de impacto residual da User Story) indicar o respectivo impacto**:

1. **Impacto em UX / interface:** A User Story referencia em `trace.user_journeys` a `UJ-XXX` correspondente e o protótipo funcional vinculado, por caminho relativo ao repositório (nunca `file:///`).
2. **Impacto em Arquitetura e Dados:** Existe `ADR-XXX` em `status: Approved` cobrindo a decisão técnica (referenciada em `trace.adrs`), o Modelo de Dados, Taxonomia e Ontologia correspondente (`DM-XXX` em `docs/architecture/` quando houver criação ou evolução de entidades/atributos, conforme `DEC-059`) e o contrato de API atualizado quando houver mudança de interface.
3. **Tratamento de dados pessoais (LGPD):** O PRD registra a base legal (Art. 7º), a finalidade do tratamento, os requisitos de privacidade (Privacy by Design) e o atendimento aos Direitos do Titular (Art. 18). A auditoria semântica é feita pelo Agent AppSec Reviewer na CI, que roda independentemente da triagem.

## 6. Verificação

- **Determinística (`lint_artifacts.py`):** Valida schema, status canônico, slugs, rastreabilidade e a regra de `WIP=1`.
- **Semântica (CI):** O Agent Spec Reviewer audita a cobertura dos cenários BDD frente ao PRD e a explicitação de incertezas (`DEC-009`); o Agent AppSec Reviewer audita os aspectos de privacidade e segurança. Os critérios desta DoR ainda não são carregados integralmente como contexto pelos reviewers, portanto sua checagem completa depende do revisor humano até que haja enforcement dedicado.
- **Humana:** O revisor do PR valida inclusive a priorização e o escopo da Feature (*request changes* no próprio PR).

## 7. Extensões de Projeto

A Definition of Ready acima reflete os critérios de prontidão do ponto de vista do **produto (Product Delivery)**.

Equipes ou projetos podem (e devem) adicionar critérios técnicos operacionais específicos de sua realidade (ex: "protótipo Figma anexado", "arquitetura revisada", "estimativa preenchida no Jira"), mantendo esta base como os requisitos mínimos e inegociáveis.
