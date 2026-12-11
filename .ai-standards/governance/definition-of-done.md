# Definition of Done Standard (Product Delivery)

## 1. Objetivo

Este documento define os critérios de prontidão que estabelecem quando um item de backlog (User Story, Feature Definition, etc.) pode ser considerado formalmente "Pronto" (Done) e entregue sob a ótica de Produto.

Quando a entrega é organizada Feature a Feature (conforme DEC-026), a conclusão de uma Feature requer que todas as User Stories associadas atendam individualmente aos critérios de DoD.

A *Definition of Done* atua como o gate de saída do ciclo de desenvolvimento, garantindo que o valor planejado foi materializado e está apto para o usuário.

## 2. Escopo

Conforme formalizado na DEC-035, a *Definition of Done* abrange tanto os critérios funcionais de **Product Delivery** quanto os **Critérios Técnicos Mínimos de Engenharia**. Projetos consumidores podem estender estes critérios por meio de regras locais, mas não podem reduzi-los sem registro formal em `docs/governance/exceptions.md`.

## 3. Critérios de Produto (DoD de Produto)

Para que um item seja considerado concluído pelo Product Owner, ele deve cumprir:

1. **Acceptance Criteria Atendidos:** Todos os cenários (positivos, negativos e limites) definidos na User Story foram implementados e validados com sucesso.
2. **Critérios de Qualidade (NFRs) Cumpridos:** Requisitos Não Funcionais associados (ex: tempo de resposta, limites de paginação) foram respeitados.
3. **Métricas e Telemetria (Observabilidade de Negócio):** Se a funcionalidade tem um objetivo de negócio (ex: aumentar conversão), a telemetria necessária para medir esse OKR/KPI está implementada e gerando dados.
4. **Feature Toggles / Rollout Configurado:** Se a entrega depende de liberação progressiva, as flags (toggles) estão operacionais e configuradas conforme a estratégia de Go-to-Market definida no PRD.
5. **Documentação Atualizada e Metadados Vivos (Fechamento Atômico de DoD — DEC-045):**
   - O histórico da User Story foi fechado e seu frontmatter YAML em `docs/specs/` foi formalmente atualizado para `status: Done` (com `updated_at` atualizado).
   - O Product Backlog (`docs/product/BACKLOG.md`) foi sincronizado: a Feature correspondente transita para status `Done` e a próxima Feature da fila tem suas dependências liberadas sob o limite de `WIP=1` (DEC-028).
   - O arquivo da Feature (`docs/features/FEAT-XXX-*.md`) tem seu frontmatter atualizado para `status: Done` (com `updated_at`), registrando a conclusão das histórias e atendimento dos critérios de aceite.
   - **Fechamento Atômico e Eliminação de PRs Administrativos (DEC-045):** A atualização dos metadados de documentação viva deve ser commitada na própria branch do PR de Código (PR Build) assim que a suíte de testes unitários atingir 100% Green, ou integrada como handoff no PR de especificação da próxima Feature. É terminantemente proibido abrir Pull Requests administrativos isolados exclusivamente para transicionar status de documentação.
   - Manuais, FAQs ou Release Notes voltados ao usuário (quando aplicável) foram atualizados.
   - Documentação de Sustentação e Operações (`docs/operations/`, `DEC-058`): caso a entrega introduza procedimentos operacionais, variáveis de ambiente, *feature flags* ou resolva definitivamente um *workaround* ativo, os respectivos artefatos (`RB-XXX`, `WA-XXX`, `TS-XXX` ou `CONFIGURATIONS.md`) foram criados ou atualizados na mesma branch.
   - O PRD foi ajustado caso decisões técnicas durante o desenvolvimento tenham alterado o escopo final.
6. **Aprovação do PO (Sign-off):** O Product Owner validou a entrega (em ambiente de homologação, staging ou via demonstração) e confirmou que ela resolve o problema de negócio original.

## 4. Critérios Técnicos Mínimos (DoD de Engenharia)

Para que a implementação de código de uma User Story seja considerada tecnicamente concluída, ela deve satisfazer obrigatoriamente os seguintes critérios:

1. **Testes Automatizados Passando (100% Green):** Todos os testes unitários e de integração cobrindo os cenários e regras da User Story devem estar implementados na pasta `tests/` e executando com sucesso (sem falhas) na suíte de testes.
2. **Rastreabilidade e Cobertura 1:N dos Acceptance Criteria:** Cada cenário de aceitação BDD da User Story deve possuir pelo menos um teste automatizado verificável associado, adotando a relação **1:N** (um cenário de negócio desdobrado em múltiplos testes unitários e de integração para validar caminhos felizes, regras de exceção e limites de borda). Nenhuma regra de negócio deve ser entregue sem testes correspondentes.
3. **Aderência às Decisões Arquiteturais (ADRs) e Modelos de Dados (`DM-XXX`):** A implementação deve respeitar rigorosamente os contratos de dados, a Linguagem Ubíqua, Taxonomia, Ontologia, Dicionário de Atributos/LGPD e decisões tecnológicas formalizadas nas ADRs e nos Modelos de Dados (`DM-XXX`) do projeto (`docs/architecture/`).
4. **Code Review Aprovado:** O Pull Request correspondente deve ter sido auditado e formalmente aprovado (Delivery Gate), atendendo ao `development/code-review/code-review-standard.md` e verificado via pipeline de CI (`scripts/ci/run-code-review.py` e revisor humano).
5. **Ausência de Vulnerabilidades Críticas e Segredos:** Nenhum segredo, token, chave de API ou credencial pode estar presente no código (*hardcoded*). Nenhuma vulnerabilidade crítica ou falha grave de segurança (ex: injeção de SQL, quebra de autenticação) permitida.
6. **Conformidade com o Coding Standard:** O código deve aderir às convenções do `development/coding/coding-standard.md` e linters configurados no projeto.

## 5. Customização pelo Projeto

O projeto consumidor deve utilizar esta DoD como baseline mínimo inegociável e combiná-la com requisitos específicos de sua stack (ex: cobertura mínima de código percentual, testes de carga, aprovações de compliance) para formar a DoD final do time. Quaisquer flexibilizações devem ser registradas em `docs/governance/exceptions.md`.
