---
id: RB-001
type: runbook
title: "[Título Semântico do Procedimento Operacional]"
status: Active
severity_target: High
estimated_duration: "15m"
version: 1.0.0
owner: "[SRE / Developer / Tech Lead]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
  adrs: []
  workarounds: []
---
# RB-[XXX]: [Título Semântico do Procedimento Operacional]

> **Instrução de Nomenclatura:** O nome do arquivo DEVE incluir o prefixo `RB-` seguido do número de 3 dígitos e sufixo descritivo (slug) em kebab-case (ex: `RB-001-reindexacao-catalogo.md`), armazenado em `docs/operations/runbooks/`.

## 1. Contexto e Gatilhos de Acionamento
- **Quando executar:** (Descreva o alarme de observabilidade, evento agendado, solicitação de negócio ou sintoma que dispara este procedimento)
- **Frequência / Tipo:** `[Rotina Planejada | Resposta a Incidente | Manutenção Sob Demanda]`
- **Pré-requisitos e Permissões:** (Acessos IAM/RBAC necessários, VPN, bastion host, ferramentas de CLI exigidas)

## 2. Riscos e Impacto Operacional
- **Impacto no Negócio / Usuário:** (Ex: Zero downtime, degradação temporária de leitura ou indisponibilidade parcial)
- **Janela Recomendada:** (Ex: Qualquer horário ou janela de manutenção de baixo tráfego)
- **Comunicação Prévia:** (Canais ou stakeholders que devem ser notificados antes do início)

## 3. Passo a Passo de Execução

### 3.1. Verificação de Estado Pré-Execução (Pre-Flight Check)
1. Confirme a saúde e o estado atual do componente antes de intervir:
   ```bash
   # comando ou consulta de verificação inicial
   ```

### 3.2. Execução do Procedimento
1. Execute a ação principal de manutenção ou recuperação:
   ```bash
   # comando ou script determinístico (nunca inclua segredos/senhas hardcoded)
   ```

## 4. Validação e Critérios de Sucesso
- [ ] Métrica/log X retornou ao patamar nominal.
- [ ] Healthcheck do serviço respondeu HTTP 200 / status saudável.
- [ ] Sem alertas ativos correlacionados no painel de monitoramento.

## 5. Procedimento de Aborto e Rollback
- Caso a etapa 3.2 apresente falha ou efeito colateral inesperado, execute imediatamente:
  ```bash
  # comando de reversão (rollback)
  ```

## 6. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório (ex: `../../features/FEAT-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **PRD / Feature Relacionada:** [FEAT-001](../features/FEAT-001-<slug>.md)
- **ADRs de Referência:** [ADR-001](../architecture/ADR-001-<slug>.md)
- **Status:** `[Draft | Active | Approved | Deprecated | Obsoleto]`
