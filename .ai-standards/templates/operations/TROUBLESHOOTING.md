---
id: TS-001
type: troubleshooting
title: "[Guia de Diagnóstico para Fluxo ou Componente]"
status: Active
version: 1.0.0
owner: "[SRE / Developer / Tech Lead]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
  adrs: []
  runbooks: []
  workarounds: []
---
# TS-[XXX]: [Guia de Diagnóstico para Fluxo ou Componente]

> **Instrução de Nomenclatura:** O nome do arquivo DEVE incluir o prefixo `TS-` seguido do número de 3 dígitos e sufixo descritivo (slug) em kebab-case (ex: `TS-001-diagnostico-latencia-checkout.md`), armazenado em `docs/operations/troubleshooting/`.

## 1. Sintomas e Alertas Relacionados
- **Alertas / Dashboards:** (Nome dos alertas ou métricas que apontam para este guia)
- **Sintomas Percebidos:** (Ex: Timeouts intermitentes, fila acumulando mensagens, erro 502/504)

## 2. Árvore de Diagnóstico (Checklist de Triagem)
Execute as verificações na ordem abaixo para isolar a camada da falha:

1. **Camada de Entrada / API Gateway:**
   - O tráfego está chegando ao serviço? Há bloqueio de WAF/Rate Limit?
2. **Camada de Aplicação / Recursos:**
   - Há saturação de CPU/Memória, restarts de pods/containers ou exaustão de pool de conexões?
3. **Camada de Dados e Integrações Externas:**
   - O banco de dados apresenta locks ou queries lentas? Os serviços parceiros estão respondendo dentro do SLA?

## 3. Hipóteses Comuns e Ações Corretivas

| Sintoma Específico / Evidência no Log | Causa Provável | Ação Recomendada / Referência |
|---|---|---|
| `ConnectionTimeoutException` no serviço X | Indisponibilidade ou lentidão na integração externa | Acionar solução de contorno [WA-001](../workarounds/WA-001-<slug>.md) |
| Consumo de disco acima de 85% | Acúmulo de logs temporários não rotacionados | Executar procedimento [RB-001](../runbooks/RB-001-<slug>.md) |

## 4. Critérios de Escalonamento (N2 / N3)
- Quando acionar o time de Engenharia/Arquitetura (N3) ou fornecedor externo:
  - Se após seguir a árvore de diagnóstico o problema persistir por mais de `[X]` minutos.
  - Se houver indício de corrupção de dados ou incidente de segurança (neste caso, acionar protocolo AppSec imediatamente).

## 5. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório (ex: `../../architecture/ADR-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **Arquitetura / ADRs:** [ADR-001](../architecture/ADR-001-<slug>.md)
- **Runbooks e Workarounds:** [RB-001](../runbooks/RB-001-<slug>.md), [WA-001](../workarounds/WA-001-<slug>.md)
- **Status:** `[Draft | Active | Approved | Obsoleto]`
