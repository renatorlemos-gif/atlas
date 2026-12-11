# Roles and Responsibilities Standard

## 1. Objetivo

Este documento centraliza a definição de papéis humanos e capacidades de apoio agêntico no processo de Product Delivery. Ele atende ao princípio de centralizar regras compartilhadas para evitar duplicação em múltiplos artefatos e garantir consistência na governança do framework.

## 2. Princípios de Governança

- **Human Accountability:** Decisões de negócio, priorização e aprovação formal pertencem aos papéis humanos (Product Owner ou equivalentes). Agentes não devem assumir essas responsabilidades.
- **Capacidades em vez de Composição Fixa (DEC-023):** O framework define capacidades, limites, responsabilidades e gates, mas não impõe uma arquitetura ou composição fixa de agentes de IA. Nomes específicos de agentes (como "Requirements Agent") são tratados apenas como implementações de referência.
- **Incerteza Explícita:** Na ausência de informações de negócio, as lacunas devem ser expostas como perguntas e bloqueios para decisão humana. Hipóteses não devem ser transformadas silenciosamente em fatos aprovados.

---

## 3. Papéis Humanos

### 3.1 Product Owner (PO)

O Product Owner (ou papel equivalente definido pelo projeto) é o responsável final pelo produto.

**Responsabilidades:**
- validar o problema, oportunidade ou necessidade de negócio;
- definir objetivos e resultados esperados;
- tomar decisões de produto e resolver ambiguidades de negócio;
- validar o escopo;
- resolver conflitos de regras e prioridades;
- aprovar formalmente os artefatos (Discovery, PRD, User Stories, etc.) ao passar pelos Gates;
- criar Feature Definitions com prioridade explícita;
- aprovar Feature Definitions após triagem;
- aprovar mudanças relevantes e o impacto associado;
- realizar o fechamento formal de DoD e a sincronização do Product Backlog após o merge das entregas de engenharia (Fechamento Atômico de DoD);
- liderar o registro de feedback pós-entrega (`FB-FEAT-XXX`) e a triagem de desdobramentos nos 3 níveis (Micro, Meso, Macro — `DEC-047`);
- arbitrar a elegibilidade de melhorias independentes para execução imediata em *Fast-Track sequencial sob WIP=1* ou sequenciamento no backlog;
- garantir o alinhamento com a estratégia do negócio.

### 3.2 Product Analyst

O Product Analyst apoia o processo de entendimento e especificação do produto. O papel pode ser exercido de forma isolada, em conjunto com o PO, ou acumulado por outras pessoas dependendo da organização.

**Responsabilidades:**
- elicitar informações, necessidades de stakeholders e conceitos centrais do domínio de negócio (insumos de vocabulário e regras de domínio para a taxonomia/ontologia);
- apoiar a estruturação do Discovery, PRD, User Stories e Acceptance Criteria;
- identificar lacunas, conflitos terminológicos e ambiguidades;
- manter rastreabilidade entre os artefatos e necessidades mapeadas;
- apoiar análises de impacto quando há alterações de escopo ou regras;
- transformar expectativas subjetivas em critérios objetivos e verificáveis.

### 3.3 Tech Lead / Solution Architect

O papel responsável por garantir a viabilidade técnica, a modelagem semântica/estrutural de dados e a integridade sistêmica da solução antes do desenvolvimento.

**Responsabilidades:**
- ler e avaliar o PRD (Draft) para identificar gargalos ou riscos;
- realizar triagem de Arquitetura no nível de Feature;
- desenhar a arquitetura da solução (APIs, Banco de Dados, Integrações);
- registrar as decisões através de ADRs (Architecture Decision Records);
- estruturar e evoluir o **Modelo de Dados, Taxonomia, Ontologia e Linguagem Ubíqua** (`DM-XXX-<slug>.md` em `docs/architecture/`, conforme `DEC-059`), particionado por Subdomínio (*Bounded Context*) e contendo classificação LGPD/PII por atributo;
- aprovar a viabilidade técnica no Product Approval Gate.

### 3.4 UX / Product Designer

O papel responsável por traduzir os requisitos de negócio em fluxos interativos e utilizáveis.

**Responsabilidades:**
- desenhar a jornada do usuário e criar protótipos de interface;
- realizar triagem de UX no nível de Feature;
- garantir a usabilidade e consistência visual;
- documentar os caminhos felizes e fluxos de exceção visual (Sad Paths);
- fornecer o artefato de *User Journey* como insumo para a escrita das User Stories.

### 3.5 Software Engineer / Desenvolvedor

O papel responsável por implementar as soluções técnicas e assegurar a qualidade e testabilidade do software entregue.

**Responsabilidades:**
- implementar o código de produção (`src/`) aderente aos padrões de codificação (`coding-standard.md`) e às ADRs vigentes;
- construir obrigatoriamente a suíte de testes automatizados (`tests/`) cobrindo as regras de negócio das User Stories;
- adotar a prática de TDD (Red/Green) e garantir uma cobertura 1:N dos cenários de aceitação BDD (cada cenário deve ter pelo menos um teste verificável associado, desdobrado em testes unitários, testes de integração e/ou casos de borda);
- garantir que todos os testes passem localmente (100% Green) antes de submeter o Pull Request (PR Build);
- documentar e atualizar artefatos de sustentação em `docs/operations/` (`RB-XXX`, `WA-XXX`, `TS-XXX`, `CONFIGURATIONS.md`) quando a entrega introduzir rotinas operacionais, variáveis de ambiente, *feature flags* ou resolver definitivamente um *workaround* ativo (`DEC-058`);
- atuar prontamente sobre apontamentos do Agent Code Reviewer, AppSec Reviewer e revisores humanos.

### 3.6 SRE / Operations & Support Engineer (ou acumulado por Tech Lead / Desenvolvedor)

O papel responsável por garantir a operabilidade, resiliência em produção, resposta a incidentes e documentação de sustentação (`docs/operations/`, `DEC-058`). Em squads ou esteiras que não possuam especialista ou agente dedicado de SRE/Sustentação, estas responsabilidades são **automaticamente acumuladas pelo Software Engineer (Desenvolvedor) e pelo Tech Lead / Solution Architect**.

**Responsabilidades:**
- elaborar e manter Runbooks / Procedimentos Operacionais Padrão (`RB-XXX-<slug>.md` em `docs/operations/runbooks/`) para rotinas de manutenção, recuperação e operação assistida;
- documentar Soluções de Contorno (`WA-XXX-<slug>.md` em `docs/operations/workarounds/`) para incidentes e *Known Issues*, garantindo o vínculo rastreável com o item de backlog que entregará a correção definitiva e a transição para `Resolved` após o fix;
- estruturar Guias de Diagnóstico / Troubleshooting (`TS-XXX-<slug>.md` em `docs/operations/troubleshooting/`) conectando alertas e sintomas às ações corretivas;
- manter o catálogo de Configurações Operacionais (`docs/operations/CONFIGURATIONS.md` ou `CFG-XXX-<slug>.md`) atualizado com variáveis de ambiente, *feature flags*, limites/timeouts e referências de segredos (respeitando a proibição estrita de segredos *hardcoded*).

---

## 4. Papéis e Capacidades Abstratas (Humano ou Agente)

As tarefas do ciclo de vida podem ser assistidas ou validadas por agentes de IA ou especialistas humanos. O repositório central não prescreve a tecnologia do agente, mas sim a *responsabilidade* que a entidade deve assumir. Os projetos consumidores devem mapear sua estrutura para cobrir os seguintes papéis:

### 4.1 Papéis Locais (Assistência e Geração)
Atuam nos Workspaces Locais:
* **Assistente Local (Produto/Design):** Apoia a tradução de ideias em especificações formais (PRD, US) e a estruturação de feedbacks pós-entrega (`FB-FEAT-XXX`). Suas capacidades incluem estruturar conteúdo de atas, extrair contextos, sugerir métricas, mapear derivações e analisar impactos de mudança e dependências. Não possui poder de aprovar escopo nem priorizar o backlog.
* **Redator de Atas (Meeting Minutes Writer):** Transforma transcrições e anotações brutas (`docs/product/inputs/`) em atas padronizadas (`MTG-*`, `templates/product/MEETING-MINUTES.md`, `DEC-054`) em `docs/product/meetings/`. Deve: (1) gerar sempre `status: draft`; (2) registrar fielmente o que foi dito, sem inventar decisões, requisitos, responsáveis ou prazos, e expor lacunas como Dúvidas (`Q`); (3) manter Propostas (`P`) separadas de Requisitos (`R`): proposta nunca vira requisito; (4) apontar a fonte bruta no campo `source`; (5) validar com `python .ai-standards/scripts/validate_meeting_minutes.py` antes de abrir PR. Não pode aprovar a ata (`approved_by`/`approved_at` são exclusivos de um humano participante ou responsável) nem editar ata `approved` em silêncio: correções geram nova ata. Agentes consomem apenas atas `approved`.
* **Assistente Local (Desenvolvimento):** Apoia a escrita de código de produção, implementação de testes automatizados (unitários e integração cobrindo os cenários BDD das User Stories em modelo 1:N) e refatorações no Workspace Local, preparando o artefato para envio via PR em conformidade com a Definition of Done. Opera sob limite estrito de `WIP=1`.
* **Assistente Local (Sustentação e Operações — ou acumulado por Desenvolvimento/Arquitetura):** Apoia a criação e atualização de Runbooks (`RB-XXX`), Soluções de Contorno (`WA-XXX`), Guias de Troubleshooting (`TS-XXX`) e Configurações Operacionais (`CFG-XXX` / `CONFIGURATIONS.md`) em `docs/operations/` (`DEC-058`), garantindo rastreabilidade com `PRD`/`FEAT`/`US`/`ADR` e conformidade com a política de zero segredos expostos.

### 4.2 Papéis de Integração (Review e Validação)
Atuam de forma independente no Repositório Remoto (via PRs):
* **Reviewer de Especificação:** Tem perfil questionador e analítico. Foca em encontrar lacunas lógicas nas regras de negócio e validar a consistência cruzada entre artefatos.
* **Reviewer de Código:** Tem perfil técnico rigoroso. Foca na validação estrita do código gerado (diff) em relação aos requisitos documentados (`.md`) e à aderência aos *Coding Standards*.
* **Especialista de Segurança (Sec/AppSec):** Atua como validador transversal para antecipar vetores de ataque no design (Security Design Gate) e no código fonte.

### 4.3 Limites Globais para Agentes
Qualquer agente implementado pelas equipes **não deve**:
- Inventar necessidades, restrições ou métricas não fundamentadas.
- Decidir prioridades de negócio autonomamente.
- Aprovar PRD, User Stories, Acceptance Criteria ou qualquer gate de Produto em nome do Product Owner.
- Abrir branches paralelas de código para escrita concorrente no mesmo repositório: agentes operam sob `WIP=1` na construção de software (`DEC-047`).
- Realizar o merge de Pull Requests (ou aprovar o próprio PR): `git push` e abertura de PR são permitidos após linters/testes locais verdes, preferencialmente sob a **Identidade de Serviço Organizacional do Agente (`DEC-050`)**, mas o merge e a aprovação são exclusivos do humano revisor (Despacho Direto — DEC-048). É proibido o uso de *bypass de administrador* para contornar bloqueios de autoaprovação.
- Ocultar incertezas críticas: o agente deve parar e formular perguntas caso a ausência de informação impeça a conclusão segura de uma definição.
