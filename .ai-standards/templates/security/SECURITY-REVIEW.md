---
id: SEC-001
type: security-review
title: "Security Review: [Nome da Aplicação / Módulo]"
status: Draft
version: 1.0.0
owner: "AppSec Reviewer / Tech Lead"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-slug.md"
  adrs:
    - "docs/architecture/ADR-001-slug.md"
---

# Security Review & Threat Assessment

> **Status do Quality Gate:** [ ] Aprovado para Produção | [ ] Reprovado (Bloqueante) | [ ] Aprovado com Ressalvas  
> **Responsável Técnico / AppSec:** [Nome do Revisor / Agente]  
> **Data de Homologação / Reteste:** [YYYY-MM-DD]  

---

## 1. Identificação do Sistema e Escopo de Avaliação

- **Nome da Aplicação / Serviço:** [Nome canônico da aplicação]
- **Repositório Git:** `[URL ou caminho do repositório]`
- **Ambiente Avaliado:** `[Homologação / Staging / Espelho de Produção]`
- **URLs / Hosts Avaliados:**
  - Frontend: `https://[app.dominio.com]`
  - Backend / API: `https://[api.dominio.com]`
- **Exposição de Rede:** [ ] Pública (Internet) | [ ] Restrita (VPN / Intranet Corporativa)
- **Tipo de Cliente:** [ ] Web SPA/SSR | [ ] Aplicativo Mobile (Android/iOS) | [ ] API pura / Microservice

---

## 2. Modelagem de Ameaças, Privacidade e Classificação de Dados

### 2.1. Modelo de Identidade e Autenticação
- **Autenticação de Usuários:** [ ] Single Sign-On Corporativo (OIDC/SAML) | [ ] Base Própria Externa | [ ] Múltiplo Fator (MFA) Ativo
- **Perfis de Acesso (RBAC):** [ex: Administrador, Operador, Usuário Comum, Visitante Anônimo]
- **Autenticação entre Serviços (M2M):** [ex: mTLS, OAuth2 Client Credentials com JWT]

### 2.2. Classificação de Dados Tratados (LGPD / GDPR)
- [ ] **Dados Pessoais Identificáveis (PII):** [ex: Nome, E-mail, CPF, Endereço IP, Telefone]
- [ ] **Dados Pessoais Sensíveis (Art. 5º, II):** [ex: Biometria, Dados de Saúde, Nenhum]
- [ ] **Dados de Negócio Confidenciais:** [ex: Faturamento, Dados Contratuais, Mídias Inéditas]

### 2.3. Enquadramento de Bases Legais e Privacy by Design (LGPD)
- **Base Legal para Dados Pessoais (Art. 7º):** [ ] Consentimento | [ ] Execução de Contrato | [ ] Obrigação Legal | [ ] Legítimo Interesse
- **Base Legal para Dados Sensíveis (Art. 11):** [ ] Consentimento Específico e Destacado | [ ] Obrigação Legal/Regulatória | [ ] Não se Aplica (Zero Sensíveis)
- **Assessment Preliminar de Privacidade (DPIA):** [ ] Aprovado | [ ] Pendente de Parecer
- **Mecanismos para Atendimento aos Direitos dos Titulares (DSR):** [ ] Disponíveis via API/Portal | [ ] Procedimento Manual Documentado

### 2.4. Matriz Tridimensional de Impacto Estimado
- **Impacto Financeiro:** [ ] Alto | [ ] Médio | [ ] Baixo
- **Impacto na Produtividade:** [ ] Alto | [ ] Médio | [ ] Baixo
- **Impacto na Reputação / Marca:** [ ] Alto | [ ] Médio | [ ] Baixo

---

## 3. Matriz de Vulnerabilidades e Achados

| ID | Vulnerabilidade / Achado | Severidade | Estado | Ponto Afetado (URL / Endpoint / Arquivo) |
| :--- | :--- | :--- | :--- | :--- |
| **VULN-01** | [Título conciso da vulnerabilidade] | `[Crítica / Alta / Média / Baixa]` | `[Aberto / Fechado / Mitigado]` | `[GET /api/recurso/{id}]` |
| **VULN-02** | [Título conciso da vulnerabilidade] | `[Crítica / Alta / Média / Baixa]` | `[Aberto / Fechado / Mitigado]` | `[POST /api/upload]` |

---

### Detalhamento dos Achados

#### VULN-01 — [Título da Vulnerabilidade]
- **Classificação:** [ex: Broken Access Control (CWE-284) / Insecure Direct Object Reference (CWE-639)]
- **Severidade:** `[Crítica / Alta / Média / Baixa]` | **Estado Atual:** `[Aberto / Fechado]`
- **Ponto Afetado:** `[Método HTTP e Endpoint ou Arquivo]`
- **Descrição Técnica:**
  [Explicação clara do comportamento identificado, causa-raiz e por que constitui risco de segurança.]
- **Evidência / Prova de Conceito (PoC):**
  ```http
  GET /api/recurso/25 HTTP/2
  Host: api.dominio.com
  Authorization: Bearer <TOKEN_VALIDO_USUARIO_A>
  
  HTTP/2 200 OK
  {"id": 25, "dados_sensiveis_do_usuario_b": "..."}
  ```
- **Recomendação de Correção:**
  [Instrução técnica objetiva de remediação, referenciando o standard do framework.]

---

## 4. Checklist de Conformidade com Standards de Segurança e Privacidade

- [ ] **SEC-PRI (Privacidade & LGPD):** Enquadramento formal de base legal; vedação de legítimo interesse para dados sensíveis; zero caixas pré-marcadas; suporte técnico a direitos dos titulares (DSR) e assessment DPIA aprovado.
- [ ] **SEC-ACC (Controle de Acesso):** Autorização validada estritamente no servidor em todas as rotas; IDs não enumeráveis (UUIDs); métodos HTTP restritos.
- [ ] **SEC-AUT (Autenticação):** Rotas privadas exigem credencial válida (`401`); validação criptográfica de tokens; cookies com flags `Secure`, `HttpOnly` e `SameSite`.
- [ ] **SEC-DAT (Proteção de Dados & Segredos):** Ausência de segredos ou chaves no Git; bundles de front-end limpos sem credenciais ou listas de PII; Signed URLs com TTL curto.
- [ ] **SEC-INP (Entrada, Uploads & APIs):** Uploads com validação de assinatura binária (*magic bytes*) e whitelist de extensões; campos Rich Text sanitizados contra Stored XSS; introspecção GraphQL desativada em produção.
- [ ] **SEC-NET (Cabeçalhos e Transporte):** TLS 1.2+ ativo; cabeçalhos `HSTS`, `X-Frame-Options`, `X-Content-Type-Options: nosniff` e `CSP` configurados; rotas Swagger/OpenAPI desativadas em produção.
- [ ] **SEC-SUP (Supply Chain & Dependências):** Auditoria SCA executada sem CVEs Críticas ou Altas ativas e política de Cooldown de 72h respeitada.
- [ ] **SEC-LOG (Logs & Telemetria):** Logs estruturados em JSON contendo Correlation ID, respondendo aos 4 Ws e livres de dados sensíveis ou tokens.

---

## 5. Histórico de Retestes e Validação

| Data do Reteste | Revisor Responsável | Achados Retestados | Novo Estado | Notas de Validação |
| :--- | :--- | :--- | :--- | :--- |
| YYYY-MM-DD | [Nome do Revisor] | VULN-01, VULN-02 | Fechado | Correção validada no backend; acesso não autorizado bloqueado com 403. |

---

## 6. Parecer Final e Decisão do Quality Gate

### Decisão:
[ ] **APROVADO PARA PRODUÇÃO:** Todos os controles mandatórios foram validados e nenhum item Crítico ou Alto permanece no estado `Aberto`.  
[ ] **REPROVADO / BLOQUEADO:** Existem apontamentos impeditivos (Críticos/Altos) em aberto ou ausência de controles essenciais de segurança/privacidade.  
[ ] **APROVADO COM RESSALVAS:** Apenas itens de severidade Média ou Baixa pendentes, com plano formal de remediação acordado para o próximo ciclo de entrega.

### Observações Finais e Prazos Acordados:
[Registro de recomendações complementares e datas limite para eventuais itens de média/baixa prioridade.]
