---
id: DM-001
type: data-model
title: "[Nome do Subdomínio / Bounded Context]"
status: Draft
version: 1.0.0
owner: "[Tech Lead / Solution Architect]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
  adrs: []
---
# DM-[XXX]: [Nome do Subdomínio / Modelo de Dados, Taxonomia e Ontologia]

> **Instrução de Nomenclatura e Modularidade (`DEC-024` e `DEC-059`):** O nome do arquivo DEVE incluir um sufixo descritivo (slug) em kebab-case (ex: `DM-001-nucleo-contratos.md`). Em soluções com muitas tabelas, particione o modelo em múltiplos arquivos `DM-XXX-<subdominio>.md` por *Bounded Context* / módulo funcional para evitar arquivos monolíticos.

## 1. Escopo do Subdomínio (Bounded Context)
(Descreva a fronteira semântica deste subdomínio, quais capacidades de negócio ele suporta e como se relaciona com outros subdomínios do produto).

---

## 2. Linguagem Ubíqua e Glossário de Domínio (Camada Semântica)
> **Regra Normativa:** Todos os artefatos de produto (`PRD`, `FEAT`, `US`), contratos de API e nomes de classes/tabelas no código DEVEM utilizar exclusivamente o **Termo Canônico** e o **Identificador Técnico** abaixo, sendo proibido o uso dos sinônimos listados na última coluna.

| Termo Canônico (Negócio) | Identificador Técnico (`Code/DB`) | Definição Estrita e Invariantes | Sinônimos Proibidos / Ambíguos |
|---|---|---|---|
| [Ex: Titular de Direitos] | `right_holder` | [Pessoa física ou jurídica detentora legal de propriedade intelectual vinculada a um contrato] | [Ex: Fornecedor, Parceiro, Autor Genérico] |

---

## 3. Taxonomia e Domínios de Valores (Classificações & Enums)

### 3.1. Hierarquia Taxonômica do Domínio
(Descreva a árvore de classificação conceitual ou categorização aplicável aos dados deste subdomínio, se houver).
- **`[Categoria Raiz]`** $\rightarrow$ **`[Subcategoria]`** $\rightarrow$ **`[Tipo Folha]`** (Critério de classificação: ...)

### 3.2. Domínios Fechados / Enums Canônicos
| Domínio / Enum | Valores Permitidos (Canônicos) | Descrição / Regra de Transição de Estado |
|---|---|---|
| `[Ex: contract_status]` | `DRAFT`, `ACTIVE`, `SUSPENDED`, `EXPIRED` | [Transita de DRAFT para ACTIVE após assinatura; nunca retorna a DRAFT] |

---

## 4. Ontologia e Modelo Conceitual

### 4.1. Predicados e Relações Semânticas (Invariantes Ontológicas)
- **[Sujeito] $\rightarrow$ [Predicado / Verbo] $\rightarrow$ [Objeto] (Cardinalidade):** [Regra de negócio/invariante. Ex: *Um `Contrato` licencia `1..N` `Direitos de Exibição`; nenhum `Direito` existe de forma órfã sem `Contrato` válido.*]

### 4.2. Diagrama Entidade-Relacionamento (`erDiagram`)
```mermaid
erDiagram
    ENTIDADE_A ||--o{ ENTIDADE_B : "possui / licencia"
    ENTIDADE_A {
        uuid id PK
        string codigo_externo UK
        string status
        timestamp created_at
    }
    ENTIDADE_B {
        uuid id PK
        uuid entidade_a_id FK
        string categoria
    }
```

---

## 5. Dicionário de Dados Lógico/Físico e Classificação LGPD

> **Diretriz de Privacidade (Shift-Left):** Classifique obrigatoriamente cada atributo na coluna **Classificação / LGPD** como: `Público`, `Interno`, `Confidencial`, `PII (Pessoal)` ou `PII Sensível`. Atributos `PII` exigem explicitação de proteção (criptografia, hash, mascaramento e omissão em logs — `SEC-CHK-11`).

### 5.1. Entidade / Tabela: `[nome_fisico_tabela]`
- **Conceito na Ontologia:** `[Termo Canônico]`
- **Finalidade e Granularidade:** (O que cada linha/documento representa)
- **Volume Estimado & Padrão de Acesso:** (Ex: Leitura intensiva OLTP, 500k registros/ano, append-only)

| Atributo / Coluna | Tipo Lógico / Físico | Constraints (`PK/FK/UK/Null`) | Classificação / LGPD | Descrição, Regra de Domínio e Proteção |
|---|---|---|---|---|
| `id` | `UUID` | `PK, NOT NULL` | `Interno` | Identificador único imutável do registro. |
| `[documento_fiscal]` | `VARCHAR(14)` | `UK, NOT NULL` | `PII (Pessoal)` | CPF/CNPJ sem formatação. Mascarar em logs (`***.***.***-XX`), Base Legal Art. 7º V (Execução de Contrato). |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL, DEFAULT NOW()` | `Interno` | Data/hora de criação em UTC. |

---

## 6. Índices, Particionamento, Retenção e Evolução de Schema
- **Índices e Chaves de Busca:** (Liste índices compostos, parciais ou full-text necessários para atender aos RNFs de performance).
- **Estratégia de Deleção, Retenção e Expurgo (LGPD / TTL):** (Hard delete vs. Soft delete, prazo de retenção legal e rotina de anonimização/expurgo).
- **Diretrizes de Migração (Compatibilidade):** (Regras de evolução *expand-and-contract* / *zero-downtime* quando aplicável).

---

## 7. Schemas Físicos e Contratos Vinculados (Opcional)
> Quando houver scripts DDL SQL extensos, JSON Schemas, Avro, Protobuf ou especificações OpenAPI, armazene-os em arquivos dedicados sob `docs/architecture/schemas/` ou `docs/contracts/` e referencie-os abaixo com caminhos relativos.

- **Schemas / Contratos Físicos:** (Ex: `[Schema SQL](../architecture/schemas/001-init.sql)` ou N/A)

---

## 8. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório (ex: `../product/PRD-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **PRD Relacionado:** [Link relativo para `docs/product/PRD-001-<slug>.md`]
- **ADRs Relacionadas:** [Links relativos para `docs/architecture/ADR-XXX-<slug>.md`]
- **Features Cobertas:** [Links relativos para `docs/features/FEAT-XXX-<slug>.md`]
- **Status:** [Draft | Proposed | Approved | Superseded | Obsoleto]
