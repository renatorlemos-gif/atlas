# Authentication Standard

## 1. Objetivo

Este padrão estabelece as diretrizes normativas para mecanismos de identificação, autenticação, gerenciamento de sessão, proteção de credenciais e hashing seguro de senhas em todos os sistemas e APIs desenvolvidos sob o framework.

---

## 2. Modelos de Autenticação e Governança de Acesso

### 2.1. Single Sign-On (SSO) Corporativo e Administrativo
- **Obrigatoriedade de SSO em Módulos Administrativos:** Telas, módulos ou portais que contenham funcionalidades administrativas, operacionais ou de manutenção corporativa devem obrigatoriamente integrar-se ao Single Sign-On (SSO) corporativo.
- **Protocolos Homologados:**
  - **OpenID Connect (OIDC)** (Protocolo preferencial para aplicações modernas, SPAs e microsserviços);
  - **SAML 2.0** (Para federações corporativas legadas ou específicas).
- **Proibição de Telas Proprietárias:** É expressamente vedado construir telas de login locais/proprietárias com tabelas próprias de senhas para painéis administrativos internos ou corporativos.

### 2.2. Autenticação Pública de Usuários Externos
- Para aplicações voltadas exclusivamente a consumidores externos (público geral), admite-se autenticação por base própria de clientes ou provedores de identidade social/externa (OIDC).
- **Múltiplo Fator de Autenticação (MFA):** Mandatório em portais administrativos e corporativos. Para portais públicos externos, a necessidade de MFA deve ser orientada pela análise de risco e classificação dos dados tratados (ex: dados financeiros ou sensíveis exigem MFA).

---

## 3. Autenticação de APIs e Segurança de Tokens

### 3.1. Autenticação Mandatória em Endpoints de Negócio
- Todo endpoint de API que processe dados cadastrais, regras de negócio, persistência de dados ou cálculos deve exigir autenticação válida via token (OAuth2 Bearer Token / JWT) ou cookie de sessão criptografado.
- Requisições sem credencial devem retornar deterministicamente o status **`401 Unauthorized`**.

### 3.2. Fluxos OIDC Adequados (Code vs PKCE vs M2M)
1. **Aplicações Server-Side (Web Apps tradicionais com backend):** Devem utilizar o *Authorization Code Flow*, onde a troca do código pelo token ocorre com autenticação mútua via backend.
2. **Aplicações de Página Única (SPAs) e Clientes Móveis Nativos:** Devem utilizar obrigatoriamente o ***Authorization Code Flow with PKCE* (Proof Key for Code Exchange)** (RFC 7636).
3. **Comunicações entre Microsserviços (M2M):** Devem utilizar o *Client Credentials Flow*.

### 3.3. Armazenamento Seguro de Tokens no Cliente
- **Padrão Recomendado (BFF - Backend-for-Frontend):** Em SPAs, a abordagem recomendada é manter os tokens de autenticação exclusivamente no lado do servidor, intermediados por uma camada BFF que emite cookies de sessão protegidos (`HttpOnly`, `Secure`, `SameSite`).
- **Armazenamento em SPAs Puras:** Caso a SPA precise manipular tokens OIDC no cliente, eles devem ser mantidos exclusivamente em **memória volátil** da aplicação (variáveis JavaScript). É expressamente desaconselhado armazenar tokens em `localStorage` ou `sessionStorage`, pois qualquer vulnerabilidade de Cross-Site Scripting (XSS) permite a exfiltração imediata de credenciais.
- **Mecanismo de Renovação Silenciosa (*Silent Renew*):** Utilizar técnicas de renovação de token em segundo plano (*Silent Authentication*) para evitar retenção persistente de tokens no navegador.
- **Dispositivos Móveis:** Em iOS, utilizar o serviço de **`Keychain`**; em Android, utilizar **`EncryptedSharedPreferences`** com suporte a hardware security module (KeyStore).

### 3.4. Validação Criptográfica de Tokens
O backend deve validar:
1. **Assinatura:** Chave assimétrica (RS256/ES256) ou chave HMAC (HS256). Tokens com assinatura adulterada em qualquer byte devem responder `401 Unauthorized`.
2. **Algoritmo:** Rejeição sumária do algoritmo `none` e de tentativas de rebaixamento de chave.
3. **Claims Temporais:** Rejeitar tokens com data de expiração (`exp`) vencida ou data de ativação (`nbf`) futura.
4. **Emissor e Destinatário:** Validar conformidade de `iss` e `aud`.

---

## 4. Armazenamento Seguro de Senhas em Bancos de Dados (KDFs)

Quando a aplicação for estritamente autorizada a gerenciar senhas locais de usuários, a persistência de senhas deve cumprir as seguintes regras criptográficas:

1. **Uso Exclusivo de Funções de Derivação de Chave (KDF):**
   - **Argon2id (Algoritmo Preferencial):** Recomendado com parâmetros adequados de custo de memória, tempo de execução e paralelismo.
   - **Alternativas Homologadas:** `scrypt`, `bcrypt` (work factor >= 12) ou `PBKDF2` (com HMAC-SHA256 e pelo menos 600.000 iterações).
2. **Proibição Estrita de Hashes de Integridade Rápidos:**
   - É **terminantemente proibido** utilizar algoritmos clássicos de hash de mensagem para armazenamento de senhas (como **MD5, SHA-1, SHA-256, SHA-512**), mesmo que combinados com salt. Esses algoritmos foram projetados para alta velocidade e são vulneráveis a quebra por força bruta massiva acelerada por GPU.

---

## 5. Defesa de Interfaces de Autenticação e Força Bruta

### 5.1. Limitação de Taxa (Rate Limiting) e CAPTCHA
- Endpoints de autenticação (`/login`, `/token`, `/auth`) e recuperação de senha devem implementar *Rate Limiting* por IP de origem e por conta de usuário.
- Mecanismos de desafio automatizado (CAPTCHA) devem ser acionados para mitigar tentativas sucessivas de força bruta e *credential stuffing*.

### 5.2. Política de Complexidade de Senhas
- Mínimo de **10 caracteres**;
- Pelo menos **1 número**;
- Pelo menos **1 letra maiúscula**;
- Pelo menos **1 letra minúscula**;
- Pelo menos **1 caractere especial**.

### 5.3. Neutralidade Anti-Enumeração
- Mensagens de login, cadastro e recuperação de senha devem ser absolutamente neutras. É proibido diferenciar mensagens como "Usuário não encontrado" de "Senha incorreta".
- Tempos de resposta para usuários existentes e inexistentes devem ser uniformizados para mitigar ataques de temporização (*timing attacks*).

---

## 6. Atributos de Sessão (Cookies)

Todo cookie de sessão web deve conter:
- `Secure`: Transmissão exclusiva via HTTPS;
- `HttpOnly`: Bloqueio de acesso via JavaScript no DOM;
- `SameSite=Strict` ou `SameSite=Lax`: Mitigação de ataques CSRF;
- Delimitação restritiva de `Domain` e `Path`.
