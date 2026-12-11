# Operations & Maintenance Standard (Sustentação e Operações)

## 1. Objetivo

Este documento define o padrão normativo para a documentação de **Sustentação, Operações e Resposta a Incidentes** (`docs/operations/`) em projetos aderentes ao `globo-agentic-framework`. O objetivo é estender a governança *Docs-as-Code* da fase de construção (*Build*) para a operação contínua (*Run & Maintain*), eliminando conhecimento tácito, procedimentos informais dispersos em chats e documentação operacional obsoleta fora do controle de versão.

---

## 2. Princípios Operacionais

1. **Sustentação como Código (Operations-as-Code):** Runbooks, soluções de contorno (*workarounds*), árvores de diagnóstico (*troubleshooting*) e matrizes de configuração operacional residem no Git sob `docs/operations/`, versionados junto com o código que sustentam.
2. **Rastreabilidade Bidirecional:** Todo procedimento operacional ou solução de contorno deve apontar para os artefatos de engenharia/produto associados (`PRD`, `FEAT`, `US`, `ADR`), permitindo identificar rapidamente quais mudanças de código aposentam um contorno ou exigem atualização de um runbook.
3. **Ciclo de Vida de Soluções de Contorno (Sunset Obrigatório):** Uma solução de contorno (`WA-XXX`) é, por definição, transitória. Ao ser criada, deve explicitar a causa raiz conhecida (*Known Issue*) e o critério de remoção definitiva. Quando a correção estrutural for entregue em produção, o status do workaround deve transitar para `Resolved` ou `Obsoleto`.
4. **Zero Segredos na Documentação (AppSec Guardrail):** Em conformidade com [secrets-management.md](../security/secrets-management.md), é **terminantemente proibido** incluir senhas, tokens, chaves privadas ou *connection strings* autenticadas em runbooks, workarounds ou em `CONFIGURATIONS.md`. Documentam-se apenas nomes de variáveis, valores default não-sensíveis e caminhos de referência no cofre de segredos (*Secret Manager / Vault*).

---

## 3. Estrutura Canônica de Diretórios (`docs/operations/`)

No repositório do projeto consumidor, a documentação de sustentação organiza-se em:

```text
docs/
└── operations/
    ├── runbooks/              # Procedimentos operacionais padrão (SOPs) e manutenções
    │   └── RB-001-<slug>.md
    ├── workarounds/           # Soluções de contorno temporárias para Known Issues
    │   └── WA-001-<slug>.md
    ├── troubleshooting/       # Guias de diagnóstico e triagem de incidentes (N1/N2/N3)
    │   └── TS-001-<slug>.md
    └── CONFIGURATIONS.md      # Catálogo vivo de variáveis de ambiente, feature flags e limites
```

> **Flexibilidade para Projetos Enxutos:** Projetos de menor porte podem armazenar os arquivos `RB-XXX-<slug>.md`, `WA-XXX-<slug>.md` e `TS-XXX-<slug>.md` diretamente em `docs/operations/` ou organizados nas subpastas canônicas acima.

---

## 4. Taxonomia dos Artefatos de Sustentação

### 4.1. Runbook / Procedimento Operacional Padrão (`RB-XXX`)
- **Template:** [templates/operations/RUNBOOK.md](../templates/operations/RUNBOOK.md)
- **Schema:** [schemas/runbook.schema.json](../schemas/runbook.schema.json)
- **Quando criar:** Sempre que uma funcionalidade ou componente exigir rotinas operacionais reprodutíveis (ex: reindexação de busca, expurgo de dados, rotação manual de chaves, chaveamento de contingência, migração assistida).
- **Requisitos obrigatórios:** Pré-requisitos de acesso, impacto no negócio, comandos de verificação prévia (*pre-flight*), passo a passo determinístico, validação de sucesso e procedimento de *rollback*.

### 4.2. Solução de Contorno / Workaround (`WA-XXX`)
- **Template:** [templates/operations/WORKAROUND.md](../templates/operations/WORKAROUND.md)
- **Schema:** [schemas/workaround.schema.json](../schemas/workaround.schema.json)
- **Quando criar:** Quando um incidente ou defeito não puder ser corrigido imediatamente por código e existir uma ação paliativa segura (via banco, fila, feature flag ou reprocessamento) para restaurar o serviço ou destravar usuários afetados.
- **Requisitos obrigatórios:** Assinatura exata do erro/sintoma, causa raiz conhecida, procedimento paliativo, efeitos colaterais/limitações e vínculo com o item de backlog (`FEAT-XXX` ou `US-XXX`) que entregará a correção definitiva.

### 4.3. Guia de Diagnóstico / Troubleshooting (`TS-XXX`)
- **Template:** [templates/operations/TROUBLESHOOTING.md](../templates/operations/TROUBLESHOOTING.md)
- **Schema:** [schemas/troubleshooting.schema.json](../schemas/troubleshooting.schema.json)
- **Quando criar:** Para consolidar a árvore de investigação de fluxos críticos ou integrações complexas, conectando sintomas e alertas de monitoramento aos respectivos Runbooks (`RB-XXX`) e Workarounds (`WA-XXX`).

### 4.4. Referência de Configurações Operacionais (`CFG-XXX` / `CONFIGURATIONS.md`)
- **Template:** [templates/operations/CONFIGURATIONS.md](../templates/operations/CONFIGURATIONS.md)
- **Schema:** [schemas/operational-config.schema.json](../schemas/operational-config.schema.json)
- **Quando criar/atualizar:** Sempre que o projeto introduzir ou alterar variáveis de ambiente, *feature flags* (*kill switches*), parâmetros de resiliência (timeouts, retries, circuit breakers) ou referências de segredos em produção.

---

## 5. Governança, Papéis e Integração com o Ciclo de Vida

1. **Responsabilidade e Acúmulo de Papel (`DEC-023` e `DEC-058`):**
   - A autoria e manutenção de `docs/operations/` pertencem à capacidade de **Engenharia de Sustentação e Operações (SRE / Operations & Support)**.
   - Em times ou esteiras agênticas que não possuam um agente ou especialista dedicado de SRE/Sustentação, essa responsabilidade é **automaticamente acumulada pelo Engenheiro de Software (Developer) e pelo Arquiteto / Tech Lead**, conforme [roles-and-responsibilities.md](../governance/roles-and-responsibilities.md).
2. **Integração com a Definition of Done (DoD):**
   - Conforme [definition-of-done.md](../governance/definition-of-done.md), se uma Feature ou User Story introduzir novas variáveis de ambiente, *feature flags* ou procedimentos operacionais necessários para a sustentação da entrega, a criação/atualização do respectivo artefato em `docs/operations/` deve compor o Pull Request de entrega.
   - Caso uma User Story resolva definitivamente um problema paliado por um `WA-XXX`, o fechamento da história deve atualizar o status do workaround correspondente para `Resolved`.
