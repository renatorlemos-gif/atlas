# Data Modeling, Taxonomy & Ontology Standard

## 1. Objetivo e Escopo

Estabelecer o padrão normativo para especificação de **Linguagem Ubíqua (Glossário de Domínio)**, **Taxonomia**, **Ontologia Conceitual** e **Modelagem de Dados Lógica/Física** no `globo-agentic-framework`, conforme consolidado na `DEC-059`.

Em soluções intensivas em dados (com dezenas de tabelas e centenas de atributos), embutir o dicionário de dados e árvores taxonômicas dentro do `PRD.md` ou de `ADR.md` pontuais gera inchaço documental (*context bloat*), truncamento em esteiras de CI e acoplamento indevido de versionamento. Por isso, o modelo semântico e estrutural de dados é formalizado através do artefato modular **`Data Model` (`DM-XXX-<slug>.md`)**.

- **Template Canônico:** [templates/architecture/DATA-MODEL.md](../../templates/architecture/DATA-MODEL.md)
- **Schema JSON:** [schemas/data-model.schema.json](../../schemas/data-model.schema.json)
- **Caminho no Projeto Consumidor:** `docs/architecture/DM-<numero>-<slug>.md` (ou `docs/architecture/data-models/DM-<numero>-<slug>.md`)
- **Schemas Físicos / Contratos Anexos (Opcional):** `docs/architecture/schemas/` ou `docs/contracts/` (para DDL SQL, JSON Schema, Avro, Protobuf ou GraphQL extensos).

---

## 2. Princípio de Modularidade por Subdomínio (*Bounded Context*)

1. **Proibição de Monolito Documental (`DEVE`):** Projetos com mais de 10–15 entidades **NÃO DEVEM** concentrar todas as tabelas do sistema em um único arquivo Markdown gigante.
2. **Particionamento Semântico (`DM-001`, `DM-002`...):** O modelo deve ser particionado por **Subdomínio / Bounded Context (DDD)** ou módulo funcional coerente (ex: `DM-001-nucleo-titulares-contratos.md`, `DM-002-catalogo-direitos-janelas.md`, `DM-003-faturamento-royalties.md`), mantendo cada arquivo abaixo de ~30k caracteres para leitura integral pelos agentes e revisores de CI.
3. **Separação entre Decisão (`ADR`) e Estado Vivo (`DM`):**
   - Use **`ADR-XXX`** para registrar *decisões arquiteturais e trade-offs* (ex: escolha de PostgreSQL vs. DynamoDB, estratégia de particionamento ou motor de busca).
   - Use **`DM-XXX`** como a *especificação viva e cumulativa* da taxonomia, ontologia e estrutura de tabelas/atributos daquele subdomínio, evoluindo sua versão SemVer a cada Feature entregue.

---

## 3. As 3 Camadas Obrigatórias do Artefato `DM-XXX`

Todo documento `DM-XXX-<slug>.md` estrutura o conhecimento de dados do subdomínio da camada mais conceitual para a física:

### 3.1. Camada Semântica: Linguagem Ubíqua e Taxonomia de Domínio
- **Glossário Canônico (Linguagem Ubíqua):** Define o termo oficial no negócio, seu identificador técnico no código/banco (`snake_case` ou `PascalCase`), sua definição estrita e os **sinônimos proibidos/ambíguos** que não devem ser usados em User Stories, APIs ou variáveis de código.
- **Taxonomia e Domínios de Valores (Enums):** Define classificações hierárquicas do domínio (ex: `TipoMidia > AudioVisual > Serie > Episodio`) e tabelas de domínios fechados (status canônicos, tipos e categorias permitidas).

### 3.2. Camada Ontológica e Conceitual
- **Predicados e Relações Semânticas:** Explicita como os conceitos se conectam e quais invariantes governam essas relações (ex: *"Um `Contrato` licencia 1..N `Direitos`; um `Direito` só é válido dentro de uma `JanelaExibicao` e `Territorio` autorizados"*).
- **Diagrama Conceitual / Entidade-Relacionamento (`erDiagram` Mermaid):** Representação visual obrigatória das entidades do subdomínio e suas cardinalidades (`||--o{`, `}o--o{`, etc.).

### 3.3. Camada Lógica/Física e Governança LGPD (Dicionário de Entidades e Atributos)
Para cada entidade/tabela/coleção do subdomínio, o dicionário DEVE especificar:
- **Atributo / Coluna**, **Tipo Lógico/Físico**, **Chaves/Restrições** (`PK`, `FK`, `UK`, `NOT NULL`, `DEFAULT`) e **Regra de Preenchimento / Descrição**.
- **Classificação de Segurança e Privacidade (LGPD / Shift-Left) por Atributo (`DEVE`):**
  Cada atributo deve ser classificado explicitamente como:
  - `Público` — Dado aberto sem restrição;
  - `Interno` — Dado operacional interno sem identificação pessoal;
  - `Confidencial` — Dado estratégico/comercial sensível ao negócio (ex: valores financeiros de contrato);
  - `PII (Pessoal)` — Dado pessoal identificável (Art. 5º, I da LGPD: CPF, e-mail, nome, telefone, IP);
  - `PII Sensível` — Dado pessoal sensível (Art. 5º, II da LGPD: saúde, biometria, menor de idade, etc.).
  > Atributos marcados como `PII` ou `PII Sensível` exigem indicação da estratégia de proteção (mascaramento, criptografia em repouso, hash/tokenização, anonimização em logs — `SEC-CHK-11`) e vínculo com a base legal documentada no PRD.
- **Índices, Retenção e Ciclo de Vida:** Índices de busca/performance, chaves de particionamento, política de *soft-delete*/arquivamento e tempo de retenção/expurgo (TTL/LGPD).

---

## 4. Responsabilidades por Papel e Integração no Ciclo de Vida (`DEC-023` e `DEC-059`)

Não há necessidade de um papel ou agente exclusivo: a governança de dados é compartilhada pelos papéis existentes ao longo dos 3 Quality Gates:

1. **Engenharia de Requisitos (`Analista de Requisitos / Product Analyst`):**
   - Durante o Discovery e a escrita do `PRD`, elicita com o usuário os conceitos centrais de negócio e regras de domínio (`RN-XXX`), evitando jargões conflitantes.
   - Quando a iniciativa envolver modelagem de entidades, taxonomias ou persistência, marca o checkbox **`[x] Requer Decisões Técnicas / Nova Arquitetura`** na Macro-Triagem do PRD.
2. **Arquitetura (`Tech Lead / Solution Architect`):**
   - **No Solution Definition Gate (`PR Docs de Concepção`):** Elabora o(s) artefato(s) `DM-XXX-<subdominio>.md` cobrindo as entidades estruturantes, taxonomia, ontologia e dicionário de atributos (além da `ADR` de escolha tecnológica de banco/storage).
   - **No Feature Definition Gate (`Micro-Triagem sob WIP=1`):** Cria um novo `DM-XXX` para um novo subdomínio ou evolui (`version` SemVer) o `DM-XXX` existente com as tabelas e atributos exigidos pela Feature priorizada.
3. **Gestão de Produto (`Product Owner`):**
   - Utiliza estritamente os termos canônicos da Linguagem Ubíqua e da Taxonomia dos `DM-XXX` ao redigir Features (`FEAT-XXX`) e User Stories BDD (`US-XXX`), referenciando os modelos aplicáveis em `trace.data_models`.
4. **Engenharia de Software (`Developer`):**
   - Implementa *models*, *schemas*, *migrations* retrocompatíveis, validações de domínio e controles de privacidade/mascaramento em 100% de conformidade com o `DM-XXX` aprovado.
5. **Tríade de Reviewers de CI:**
   - **Agent Spec Reviewer:** Audita a conformidade estrutural do `DM-XXX` e a consistência terminológica (Linguagem Ubíqua) entre `PRD`, `DM`, `FEAT` e `US`.
   - **Agent AppSec Reviewer:** Audita a classificação `PII`/`LGPD` no dicionário de atributos (Shift-Left no `PR Docs`) e verifica se o código (`PR Build`) protege esses atributos contra vazamento em logs/payloads.
   - **Agent Code Reviewer:** Confronta migrations, entidades e queries em `src/` com os tipos, constraints, índices e invariantes definidos no `DM-XXX`.
