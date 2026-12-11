---
id: PRD-001
type: prd
title: "[Título do PRD]"
status: Draft
version: 1.0.0
owner: "[Product Owner / Product Manager]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  discovery: "docs/product/DISCOVERY.md"
  adrs: []
  user_journeys: []
---
# Product Requirements Document (PRD)

## 1. Visão Geral do Produto
(Resumo executivo do que será construído, o problema que resolve e a proposta de valor)

## 2. Objetivos de Negócio (OKRs/KPIs)
- (Objetivo e métricas de sucesso mensuráveis — vedada a invenção de metas por IA sem insumo humano, DEC-009)

## 3. Escopo e Fora de Escopo
- **In-Scope:** (O que explicitamente será entregue)
- **Out-of-Scope:** (O que explicitamente NÃO será feito nesta iniciativa)

## 4. Casos de Uso Principais (Jornada Macro)
1. (Passo a passo macro da experiência do usuário do início ao fim)

## 5. Requisitos Funcionais e Não Funcionais

### 5.1. Requisitos Funcionais (RF)
> **Diretrizes:** Todo RF deve ser atômico, determinístico e testável, sem acoplamento prematuro de código ou layout (conforme `product/requirements/functional-requirements.md`).

| ID | Título | Descrição | Origem / Prioridade | Status |
|---|---|---|---|---|
| RF-001 | [Título da capacidade] | O sistema DEVE [comportamento observável e verificável sob dada condição]. | [Discovery / Must] | Draft |

### 5.2. Requisitos Não Funcionais (RNF)
> **Diretrizes:** Critérios mensuráveis e verificáveis de performance, segurança, LGPD/privacidade, disponibilidade ou observabilidade (conforme `product/requirements/non-functional-requirements.md`).

| ID | Categoria | Descrição | Limite / Métrica Verificável | Status |
|---|---|---|---|---|
| RNF-001 | Performance | [Critério de desempenho do sistema] | [Ex: p95 <= 300ms sob 1000 rps] | Draft |
| RNF-002 | Segurança / LGPD | [Tratamento de dados pessoais, criptografia, logs] | [Ex: Base Legal Art. 7 LGPD, anonimização em logs] | Draft |

## 6. Regras de Negócio e Restrições Técnicas

### 6.1. Regras de Negócio (RN)
| ID | Regra | Impacto no Domínio | Origem | Status |
|---|---|---|---|---|
| RN-001 | [Fórmula, cálculo, política comercial ou restrição legal] | [Impacto no comportamento ou validação] | [Insumos / Discovery] | Draft |

### 6.2. Restrições do Sistema (RES)
| ID | Restrição | Limitação Técnica / Regulatória | Status |
|---|---|---|---|
| RES-001 | [Restrição inegociável de tecnologia, infraestrutura ou conformidade] | [Ex: Compatível exclusivamente com API legada v2] | Draft |

## 7. Dependências e Integrações
- (Sistemas parceiros, APIs, mensageria, fornecedores externos)

## 8. Plano de Go-to-Market / Lançamento
- (Estratégia de rollout, feature flags, comunicação com stakeholders ou plano de contingência)

## 9. Perguntas em Aberto e Decisões
- (Decisões já tomadas e dúvidas críticas pendentes de validação humana — proibido inventar regras, DEC-009)

## 10. Avaliação de Impacto e Triagem (Solution Definition Gate)
- [ ] Impacta Interface ou Fluxo de Usuário? *(Se sim, requer `USER-JOURNEY.md` e protótipo funcional antes das Histórias)*
- [ ] Requer Decisões Técnicas / Nova Arquitetura / Modelagem de Dados? *(Se sim, requer `ADR.md`, contratos de API e/ou Modelo de Dados, Taxonomia e Ontologia `DM-XXX-<slug>.md` em `docs/architecture/` antes das Histórias — `DEC-059`)*
> *Nota:* Segurança e privacidade (LGPD) são auditadas deterministicamente pela esteira de CI em todos os PRs via `Agent AppSec Reviewer`, não dependendo de checkbox de triagem.

## 11. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório nos links abaixo (ex: `./DISCOVERY.md`, `../architecture/ADR-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **Discovery:** [Link relativo para `docs/product/DISCOVERY.md`]
- **Architecture / ADRs:** [Links relativos para ADRs em `docs/architecture/`]
- **User Journeys:** [Links relativos para USER-JOURNEYs em `docs/ux/`]
