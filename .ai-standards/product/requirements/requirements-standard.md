# Requirements Standard (Taxonomia & Regras de Especificação)

## 1. Objetivo

Estabelecer o padrão normativo para elicitação, estruturação e especificação de **Requisitos de Produto**, transformando as necessidades mapeadas no Discovery em declarações formais, verificáveis e livres de ambiguidade que fundamentam o PRD, as Features e as User Stories.

Conforme deliberado na `DEC-053`, o documento intermediário `REQUIREMENTS-<slug>.md` foi descontinuado para eliminar duplicações e atritos no ciclo de concepção. Todos os requisitos funcionais, não funcionais, regras de negócio e restrições são formalizados diretamente dentro do artefato canônico **PRD (Product Requirements Document)** (`docs/product/PRD-<numero>-<slug>.md`).

- **Template Canônico:** [templates/product/PRD.md](../../templates/product/PRD.md) (Seções 5 e 6)
- **Schema JSON:** [schemas/prd.schema.json](../../schemas/prd.schema.json)
- **Caminho no Projeto Consumidor:** `docs/product/PRD-<numero>-<slug>.md`
- **Padrões Complementares:**
  - [Requisitos Funcionais (`RF-XXX`)](functional-requirements.md)
  - [Requisitos Não Funcionais (`RNF-XXX`)](non-functional-requirements.md)

---

## 2. Taxonomia de Requisitos

| Categoria | Prefixo Canônico | Definição Normativa |
| :--- | :---: | :--- |
| **Requisito de Negócio** | `RN-XXX` | Regra corporativa, política comercial, cálculo ou restrição legal que governa o domínio. |
| **Requisito Funcional** | `RF-XXX` | Comportamento, ação, transformação de dados ou resposta observável que o sistema DEVE executar. |
| **Requisito Não Funcional** | `RNF-XXX` | Atributo de qualidade, limite operacional, segurança, LGPD/privacidade, performance, disponibilidade ou acessibilidade. |
| **Restrição (Constraint)** | `RES-XXX` | Limitação técnica, arquitetural, regulatória ou de integração inegociável imposta ao produto. |

---

## 3. Diretrizes de Escrita e Qualidade Normativa

1. **Atomicidade (`DEVE`):** Cada identificador (`RF-001`, `RNF-001`) DEVE expressar uma única obrigação verificável. Evite conjunções múltiplas que combinem comportamentos distintos no mesmo item.
2. **Testabilidade Determinística (`DEVE`):** Todo requisito DEVE permitir a derivação direta de um teste de aceitação objetivo (passa/falha). Termos subjetivos (*"rápido"*, *"intuitivo"*, *"seguro"*, *"fácil"*) são **proibidos** sem métrica ou critério verificável.
3. **Neutralidade de Implementação (`DEVE`):** Requisitos definem **o quê** o sistema precisa garantir e sob quais regras, deixando **como** implementar para as etapas de Solution Definition (`ADR`/`UJ`) e Engenharia.
4. **Proibição de Invenção Agêntica (`DEC-009`):** Agentes de IA **NÃO DEVEM** inferir regras de cálculo, SLAs numéricos ou políticas de permissão ausentes no Discovery/insumos. Toda lacuna deve ser isolada na seção `Perguntas em Aberto e Decisões` do PRD.

---

## 4. Estrutura Canônica no PRD (Seções 5 e 6)

Os requisitos são organizados nas seções dedicadas do PRD:

### Seção 5: Requisitos Funcionais e Não Funcionais
- **5.1 Requisitos Funcionais (`RF-001`, `RF-002`...)**: Tabela contendo ID, Título, Descrição com verbo DEVE, Origem/Prioridade e Status.
- **5.2 Requisitos Não Funcionais (`RNF-001`, `RNF-002`...)**: Tabela contendo ID, Categoria (Performance, Segurança/LGPD, Observabilidade, etc.), Descrição, Limite/Métrica Verificável e Status.

### Seção 6: Regras de Negócio e Restrições Técnicas
- **6.1 Regras de Negócio (`RN-001`, `RN-002`...)**: Tabela contendo ID, Regra, Impacto no Domínio, Origem e Status.
- **6.2 Restrições do Sistema (`RES-001`, `RES-002`...)**: Tabela contendo ID, Restrição, Limitação Técnica/Regulatória e Status.

---

## 5. Rastreabilidade e Gestão de Mudanças (`DEC-008`, `DEC-018` e `DEC-053`)

- **Rastreabilidade Ascendente:** O PRD referencia o `docs/product/DISCOVERY.md` em `trace.discovery`.
- **Rastreabilidade Descendente:** Os identificadores `RF-XXX` e `RNF-XXX` definidos no PRD são referenciados diretamente nas `Feature Definitions` (`trace.requirements` em `docs/features/FEAT-XXX-<slug>.md`) e nas `User Stories` (`trace.requirements` em `docs/specs/US-XXX-<slug>.md`).
- **Impacto de Alteração:** Alterar ou remover um `RF-XXX`/`RNF-XXX` já aprovado exige atualizar a versão SemVer do PRD e revisar todas as Features e User Stories que o referenciam. Requisitos descontinuados devem ser marcados como `[Obsoleto]` mantendo seu ID histórico (nunca reutilize um ID numérico descartado).
