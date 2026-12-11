# Security & Privacy Requirements Standard

## 1. Objetivo

Este padrão estabelece os requisitos técnicos e as condições de conformidade de segurança e privacidade que devem ser elicitados, especificados e atendidos nos artefatos de produto e engenharia (PRDs, Requisitos, Features, User Stories e Critérios de Aceite).

---

## 2. Governança de Privacidade de Dados (LGPD / Privacy-by-Design)

Todo sistema que manipule dados pessoais deve incorporar privacidade por concepção e por padrão (*Privacy by Design & by Default*) desde o Discovery:

### 2.1. Classificação de Dados Tratados
1. **Dados Pessoais Identificáveis (PII):** Informações que permitam identificar uma pessoa natural (Nome, e-mail, telefone, CPF, RG, endereço IP, geolocalização e cookies de sessão). Criptografia em trânsito (TLS 1.2+) e em repouso nos bancos de dados (AES-256-GCM).
2. **Dados Pessoais Sensíveis (Art. 5º, II da LGPD):** Dados sobre origem racial/étnica, convicção religiosa, opinião política, filiação sindical, saúde, vida sexual, dados genéticos ou biométricos. Exigem segregação física/lógica, consentimento destacado e controle de retenção rigoroso.
3. **Dados de Negócio Confidenciais:** Métricas financeiras, acordos contratuais e mídias inéditas/embargadas.

### 2.2. Enquadramento Mandatório de Base Legal
- Todo PRD ou documento de requisitos deve especificar formalmente a **base legal** para cada fluxo de dados pessoais coletado (Art. 7º da LGPD).
- **Restrição Crítica para Dados Pessoais Sensíveis:** É **expressamente proibido** fundamentar o tratamento de dados pessoais sensíveis em *Legítimo Interesse*, *Execução de Contrato* ou *Proteção de Crédito*. O tratamento de dados sensíveis exige consentimento específico ou hipóteses estritas do Art. 11 da LGPD.

### 2.3. Diretrizes para Consentimento Válido
- Quando a base legal adotada for o consentimento, ele deve ser livre, informado e inequívoco.
- **Proibição de Opções Pré-Marcadas:** É terminantemente vedado utilizar caixas de seleção pré-marcadas (*pre-ticked opt-in checkboxes*) ou consentimento presumido.
- O sistema deve auditar e registrar o aceite com timestamp UTC, IP e versão do termo aceito.

### 2.4. Ciclo de Vida: Assessment Preliminar (DPIA) e ROPA
1. **Avaliação Preliminar de Privacidade (DPIA):** Projetos que introduzam novos fluxos de dados pessoais devem submeter uma avaliação preliminar de risco durante a fase de concepção/Discovery.
2. **Registro de Operações de Tratamento (ROPA):** Sistemas em produção devem manter o inventário formalizado das operações de dados (finalidade, base legal, tempo de retenção, compartilhamento e descarte).

### 2.5. Arquitetura de Suporte aos Direitos dos Titulares (DSR)
Todo sistema que mantenha cadastro de usuários deve prover endpoints, fluxos de autoatendimento ou procedimentos operacionais para atender às solicitações dos titulares (Art. 18 LGPD):
- Confirmação de tratamento e Acesso aos dados;
- Correção de dados incompletos ou inexatos;
- Anonimização, bloqueio ou eliminação de dados desnecessários;
- Portabilidade de dados em formato interoperável estruturado (ex: JSON/CSV);
- Revogação de consentimento e exclusão definitiva da conta.
*(Ressalva: A organização pode resguardar segredos industriais e comerciais ao atender solicitações).*

---

## 3. Requisitos Mandatórios para Upload de Arquivos

1. **Whitelist Estrita de Extensões:** Permitir apenas as extensões necessárias para o negócio (ex: `.pdf`, `.docx`, `.xlsx`, `.png`, `.jpg`). Rejeição sumária de executáveis e scripts (`.exe`, `.bat`, `.sh`, `.py`, `.js`, `.vbs`, etc.).
2. **Validação de Assinatura Binária (Magic Bytes):** O backend deve inspecionar a assinatura binária real (*magic bytes* no cabeçalho e rodapé) do arquivo para confirmar seu tipo real, sem confiar no cabeçalho `Content-Type` ou na extensão enviada pelo cliente.
3. **Armazenamento e Isolamento:** Gravar fora da raiz web (*web root*), em *Object Storage* / Buckets isolados sem permissão de execução de scripts pelo servidor web.

---

## 4. Sanitização de Conteúdo Rico e Proteção contra Stored XSS

1. **Sanitização no Servidor (Server-Side Sanitization):** Em campos de texto rico (Rich Text / formatações), sanitizar todo o conteúdo no backend antes da persistência.
2. **Whitelist Estrita de Tags e Atributos:** Autorizar unicamente tags seguras de formatação tipográfica (ex: `<h1>` a `<h6>`, `<p>`, `<b>`, `<i>`, `<ul>`, `<li>`). Remover completamente tags perigosas (`<script>`, `<iframe>`, `<object>`, `<embed>`, `<link>`) e atributos com manipuladores JavaScript (`onclick`, `onerror`).

---

## 5. Requisitos Específicos para APIs e GraphQL

1. **Desativação Permanente de Introspecção em Produção:** Consultas de introspecção (`__schema`, `__type`) devem estar permanentemente desativadas em ambientes de produção.
2. **Limitação de Profundidade de Consulta (Query Depth Limiting):** Limitar a profundidade máxima de aninhamento de consultas para mitigar ataques de DoS por queries cíclicas.
3. **Análise de Complexidade de Consulta (Query Cost Analysis):** Bloquear queries com custo computacional excessivo.
4. **Supressão de Stack Traces:** Mensagens de erro padronizadas sem detalhes internos da infraestrutura.

---

## 6. Proteção contra Abuso e Rate Limiting

1. **Endpoints Críticos:** Endpoints de autenticação, recuperação de senhas, checkout, pagamentos e consultas pesadas devem possuir controle de taxa de requisições (*Rate Limiting*).
2. **Modelagem de Chaves:** Utilizar chaves centralizadas (API Key, Organization ID, Tenant ID) para quotas corporativas e chaves descentralizadas (IP do cliente, Client-ID) para proteção de borda.

---

## 7. Requisitos de Logs de Auditoria e Telemetria de Segurança

Toda aplicação deve gerar logs estruturados em formato JSON padronizado para eventos críticos de segurança, atendendo às 4 perguntas canônicas (4 Ws):

1. **Quem (Who):** Subject ID / UserID. **Proibição expressa de registrar tokens Bearer ou cookies de sessão**.
2. **O quê (What):** Ação executada, recurso acessado e código de status HTTP. Logar *qual* atributo foi modificado, mas **nunca o novo valor de campos confidenciais**.
3. **Onde (Where):** Nome da aplicação/serviço, host, caminho da rota (*path*) e método HTTP.
4. **Quando (When):** Timestamp padrão UTC formatado em ISO 8601.
5. **Rastreabilidade Distribuída:** Identificador de correlação único (**Request ID / Correlation ID - `rid`**) propagado entre todos os serviços.
6. **Zero Dados Sensíveis em Logs:** Proibição de registrar senhas, chaves criptográficas ou dados pessoais sensíveis não mascarados.
