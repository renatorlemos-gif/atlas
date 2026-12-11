---
id: CFG-001
type: operational-config
title: "[Referência de Configurações Operacionais e Variáveis de Ambiente]"
status: Active
version: 1.0.0
owner: "[Tech Lead / SRE / Developer]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
  adrs: []
---
# CFG-[XXX]: [Referência de Configurações Operacionais e Variáveis de Ambiente]

> **Instrução de Nomenclatura:** O arquivo pode ser nomeado como `CONFIGURATIONS.md`, `CONFIGURATIONS-<slug>.md` ou `CFG-<numero>-<slug>.md` (ex: `docs/operations/CONFIGURATIONS.md` ou `docs/operations/CFG-001-parametros-producao.md`).
>
> ⚠️ **REGRA INEGOCIÁVEL DE SEGURANÇA (APPSEC / ZERO SECRETS):** É **estritamente proibido** registrar senhas, chaves privadas, tokens, connection strings com credenciais ou valores reais de segredos neste documento. Documente apenas o **nome da variável**, sua **finalidade**, **valores padrão não-sensíveis** e o **caminho de referência no cofre de segredos** (Secret Manager / Vault).

## 1. Variáveis de Ambiente e Parâmetros da Aplicação

| Nome da Variável | Obrigatória? | Tipo | Valor Default (Dev) | Descrição e Impacto Operacional |Requer Restart? |
|---|---|---|---|---|---|
| `APP_ENV` | Sim | `string` | `development` | Define o perfil de execução (`development`, `staging`, `production`). | Sim |
| `HTTP_TIMEOUT_MS` | Não | `integer` | `5000` | Timeout padrão para chamadas HTTP externas em milissegundos. | Sim |
| `LOG_LEVEL` | Não | `string` | `INFO` | Nível de verbosidade de logs (`DEBUG`, `INFO`, `WARN`, `ERROR`). | Não |

## 2. Referências de Segredos (Secret Manager / Vault)

| Variável Injetada | Provedor / Cofre | Caminho de Referência (Sem Valor Real) | Política de Rotação | Responsável |
|---|---|---|---|---|
| `DB_PASSWORD` | Secret Manager / Vault | `projects/<env>/secrets/db-password` | 90 dias (Automática) | SRE / Infra |
| `EXTERNAL_API_KEY` | Secret Manager / Vault | `projects/<env>/secrets/external-api-key` | Semestral | Tech Lead |

## 3. Feature Flags e Toggles Operacionais (Kill Switches)

| Flag / Toggle | Valor Padrão | Escopo / Feature | Comportamento quando `true` | Comportamento quando `false` (Fallback) |
|---|---|---|---|---|
| `FF_ENABLE_NEW_CHECKOUT` | `false` | `FEAT-001` | Ativa o novo fluxo de processamento. | Mantém o fluxo legado estável (Kill Switch de contingência). |

## 4. Limites Operacionais, Quotas e Timeouts de Integração

| Dependência / Serviço | Timeout | Max Retries / Backoff | Circuit Breaker | Impacto em Caso de Indisponibilidade |
|---|---|---|---|---|
| API de Pagamentos | `3000ms` | `3x (Exponential)` | Abre após 50% de falha em 1 min | Funcionalidade degradada; ver [WA-001](workarounds/WA-001-<slug>.md) |

## 5. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório (ex: `../architecture/ADR-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **PRD Relacionado:** [PRD-001](../product/PRD-001-<slug>.md)
- **ADRs Relacionadas:** [ADR-001](../architecture/ADR-001-<slug>.md)
- **Status:** `[Draft | Active | Approved | Obsoleto]`
