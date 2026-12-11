# Security Quality Gates Standard

## 1. Objetivo

Este padrão estabelece os pontos de controle formais de segurança (Quality Gates) obrigatórios ao longo do ciclo de entrega de software. Ele define os critérios inegociáveis para que uma alteração progrida entre as fases de desenvolvimento, homologação e lançamento em produção.

---

## 2. A Esteira dos Controles de Segurança no Ciclo de Vida

> **Nota de Alinhamento com os Quality Gates (`governance/quality-gates.md`):** A validação de segurança em Pull Requests (**Agent AppSec Reviewer**) é sempre executada automaticamente na CI (nos Solution, Feature Definition e Delivery Gates) e **não depende de checkboxes de triagem de produto**. Os estágios abaixo detalham as verificações técnicas de segurança (`Sec-1` a `Sec-4`) desde o ambiente local até o Go-Live.

```mermaid
flowchart LR
    Sec1["Sec-1: Dev Local<br/>(Secret Lint & Testes)"] --> Sec2["Sec-2: CI / PR Docs & Build<br/>(AppSec Review, SAST & SCA)"]
    Sec2 --> Sec3["Sec-3: Homologação<br/>(Pentest & DAST - 5 dias)"]
    Sec3 --> Sec4["Sec-4: Reteste & Go-Live<br/>(Zero Críticos/Altos Abertos)"]
    Sec4 --> Prod["Ambiente de Produção"]
```

### 2.1. Controle Sec-1: Pré-Commit e Desenvolvimento Local
- **Objetivo:** Prevenir a inclusão de segredos e falhas óbvias no histórico de versão antes do envio para o repositório remoto.
- **Verificações Mandatórias:**
  - Verificação de segredos e chaves de API (*pre-commit hooks / secret detection*);
  - Testes unitários com casos de teste negativos cobrindo regras de autorização (`401` e `403`);
  - Arquivos sensíveis (`.env`, certificados, chaves privadas) presentes no `.gitignore`.

### 2.2. Controle Sec-2: Pull Requests e Integração Contínua (CI — Solution, Feature Definition e Delivery Gates)
- **Objetivo:** Validar a conformidade estática e semântica das especificações de segurança, do código-fonte e das dependências submetidas no Pull Request.
- **Verificações Mandatórias:**
  - **SCA (Análise de Composição de Software):** Zero CVEs de severidade Alta ou Crítica não mitigadas nas dependências e cumprimento da política de Cooldown de 72h;
  - **SAST (Static Application Security Testing):** Ausência de injeções de SQL/NoSQL, uso de funções inseguras ou variáveis não sanitizadas;
  - **Agent AppSec Review (`run-security-review.py`):** Avaliação semântica fail-closed pelo revisor automático contra os padrões normativos de segurança e LGPD do framework (executada sempre na CI, independente de triagem).

### 2.3. Controle Sec-3: Pré-Deploy e Homologação (Pentest)
- **Objetivo:** Avaliação dinâmica e empírica da postura de segurança da aplicação em ambiente espelho de produção.
- **Requisitos de Execução:**
  - **Obrigatoriedade de Pentest:** Mandatório antes do lançamento (*go-live*) de qualquer nova aplicação ou grande refatoração que envolva dados sensíveis, transações financeiras ou exposição pública na internet.
  - **Janela de Planejamento:** É mandatória uma janela mínima de **5 dias úteis** para a execução dos testes pela equipe de segurança (Red Team / AppSec).
  - **Escopo Mínimo de Teste:** Autenticação, autorização de recursos (IDOR), headers HTTP, injeção de HTML, upload de arquivos, CORS e robustez de probes de saúde.

### 2.4. Controle Sec-4: Reteste e Liberação para Produção
- **Objetivo:** Assegurar que todos os apontamentos gerados pelo relatório de intrusão foram devidamente corrigidos antes do deploy produtivo.
- **Condições de Aprovação:**
  - **Ciclo de Reteste Formal:** Todo achado classificado como Crítico ou Alto deve ser retestado e seu status formalmente alterado de `Aberto` para `Fechado`.
  - **Bloqueio Impeditivo:** É **terminantemente proibido** realizar o deploy em produção de qualquer sistema que contenha vulnerabilidades Críticas ou Altas com status `Aberto`.
  - Achados de severidade Média ou Baixa devem possuir plano de remediação com datas acordadas e registradas no documento de encerramento do Security Review.

---

## 3. Modelagem de Ameaças no Início do Ciclo (Shift-Left)

A modelagem de ameaças deve ocorrer antes do início da implementação, respondendo às 4 perguntas canônicas:

1. **Em que estamos trabalhando?** Mapeamento do diagrama de arquitetura, fluxo de dados e fronteiras de confiança.
2. **O que pode dar errado?** Identificação de ameaças contra o modelo STRIDE (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege).
3. **O que iremos fazer sobre isso?** Seleção preventiva dos controles técnicos normativos do framework.
4. **Fizemos um trabalho bom o suficiente?** Validação da eficácia dos controles implementados nos Quality Gates.

---

## 4. SLAs Formais de Remediação de Vulnerabilidades

| Severidade da Vulnerabilidade (CVSS) | SLA Máximo de Remediação | Impacto no Pipeline de CI / Produção |
| :--- | :--- | :--- |
| **Crítica (9.0 - 10.0)** | **Até 24 a 48 horas corridas** | **Bloqueio Impeditivo:** Deploy expressamente proibido. |
| **Alta (7.0 - 8.9)** | **Até 15 dias corridos** | **Bloqueio Impeditivo:** Deploy expressamente proibido sem plano formal. |
| **Média (4.0 - 6.9)** | Até 180 dias corridos | Alerta: Correção planejada no backlog de engenharia. |
| **Baixa (0.1 - 3.9)** | Manutenção regular | Informativo: Risco controlado. |

---

## 5. Matriz Tridimensional de Classificação de Risco

| Dimensão de Impacto | Alto | Médio | Baixo |
| :--- | :--- | :--- | :--- |
| **Financeiro** | Prejuízo financeiro direto na casa de milhões; perda de contratos estratégicos; multas regulatórias severas. | Perdas financeiras moderadas na casa de milhares, absorvíveis operacionalmente. | Pouca ou nenhuma perda financeira sem expressividade material. |
| **Produtividade / Operação** | Paralisação de sistemas corporativos críticos sem alternativa manual de contingência. | Impacto moderado na operação com soluções manuais temporárias viáveis. | Pouco ou nenhum impacto nos fluxos de trabalho diários. |
| **Imagem e Reputação** | Exposição pública com vazamento de dados sensíveis; pichação de portais institucionais; quebra irreversível de reputação de marca. | Repercussão moderada em mídia setorial ou reclamações de clientes sem dano sistêmico. | Baixo ou nenhum dano relevante à marca. |

---

## 6. Checklist Mínimo de Homologação Técnica (Pentest Pass Criteria)

Para que um sistema seja considerado tecnicamente aprovado nos testes dinâmicos de segurança, ele deve atender comprovadamente aos seguintes critérios:

- [ ] **SEC-CHK-01:** Rotas privadas acessadas sem token retornam deterministicamente `401 Unauthorized`.
- [ ] **SEC-CHK-02:** Tokens com payload ou assinatura adulterada retornam deterministicamente `401 Unauthorized`.
- [ ] **SEC-CHK-03:** Tentativas de acesso a recursos fora das *claims* ou de outro tenant retornam deterministicamente `403 Forbidden`.
- [ ] **SEC-CHK-04:** Requisições com payloads ou queries malformadas retornam `400 Bad Request` sem vazar stack trace.
- [ ] **SEC-CHK-05:** Cabeçalhos de segurança (`HSTS`, `X-Frame-Options`, `X-Content-Type-Options`, `CSP`) ativos nas respostas HTTP.
- [ ] **SEC-CHK-06:** Cookies de sessão contêm flags `Secure`, `HttpOnly` e `SameSite`.
- [ ] **SEC-CHK-07:** Uploads rejeitam arquivos executáveis e validam a assinatura binária real (*magic bytes*).
- [ ] **SEC-CHK-08:** Campos Rich Text sanitizam rigorosamente tags perigosas (`<script>`, `<iframe>`) no backend.
- [ ] **SEC-CHK-09:** Introspecção GraphQL e endpoints de documentação (`/docs`, `/openapi.json`) desativados em produção.
- [ ] **SEC-CHK-10:** Dependências cumprindo política de Cooldown de 72h e zero CVEs Críticas/Altas abertas.
- [ ] **SEC-CHK-11:** Logs estruturados em JSON contendo Correlation ID e ausência total de segredos ou PII.
- [ ] **SEC-CHK-12:** Guardrails ativos para qualquer integração com modelos de IA e tool calling com confirmação humana.
