# Secure Development Standard

## 1. Objetivo

Este padrão estabelece as diretrizes e os princípios fundamentais para o desenvolvimento seguro de software (Secure SDLC) no âmbito do framework. O objetivo é assegurar que a segurança da informação seja incorporada de forma preventiva (*Security-by-Design* e *Shift-Left Security*) em todas as etapas do ciclo de vida, desde a concepção de requisitos até a implementação, validação, uso de agentes de IA e deploy em produção.

---

## 2. Princípios Norteadores de Segurança

Toda arquitetura e implementação de código deve aderir incondicionalmente a quatro princípios fundamentais:

### 2.1. Zero Trust no Cliente (Server-Side Enforcement)
- **A interface do usuário (UI) não é barreira de segurança:** Qualquer validação, verificação de privilégios ou controle de integridade realizado no cliente (navegador web, aplicativo mobile ou cliente desktop) é meramente cosmético e conveniente para o usuário, mas não seguro.
- **Autorização estrita no backend:** Todas as decisões de controle de acesso, integridade de dados e permissões devem ser revalidadas e aplicadas no lado servidor (*server-side*) a cada requisição HTTP/gRPC.
- É expressamente vedado confiar em parâmetros, atributos ou *payloads* manipuláveis pelo cliente (como `role`, `perfilId`, `isAdmin`, `tenantId`).

### 2.2. Defesa em Profundidade (Defense-in-Depth)
Múltiplas camadas independentes de controle:
1. **Borda e Rede:** Criptografia TLS 1.2+, WAF, anti-DDoS, controle de proxies de saída (*egress filtering*) e cabeçalhos HTTP restritivos.
2. **Autenticação:** Single Sign-On (SSO) corporativo, tokens assinados criptograficamente, *rate limiting* e proteção contra força bruta.
3. **Autorização:** Isolamento de tenants, validação de ownership de recursos e mapeamento de escopos/claims.
4. **Validação de Entrada:** Schemas estritos, tipagem forte, sanitização de conteúdo rico e validação binária de uploads.
5. **Inteligência Artificial Segura:** Guardrails de entrada e saída para modelos de linguagem e agentes autônomos.
6. **Armazenamento e Dados:** Criptografia em repouso (AES-256-GCM), KDFs para senhas (Argon2id), mascaramento de PII e segregação de segredos em Secret Managers.

### 2.3. Mínimo Privilégio e Mínima Superfície de Ataque
- Usuários, microsserviços, agentes de IA e integrações devem operar com o menor conjunto de privilégios estritamente necessário para cumprir sua função.
- Rotas obsoletas, endpoints de campanhas passadas, introspecção de APIs em produção e métodos HTTP não utilizados devem ser desativados.

### 2.4. Tratamento Seguro de Falhas (Fail-Safe Defaults)
- Em caso de exceção não prevista, timeout de serviço, token corrompido ou falha de dependência externa, o comportamento padrão do sistema deve ser **negar o acesso** (*deny by default*) e retornar um erro sanitizado, sem vazar detalhes internos da infraestrutura.

---

## 3. Diretrizes para o Desenvolvimento de Front-End

1. **Manipulação Segura do DOM (Anti-DOM XSS):**
   - É expressamente vedado atribuir entradas fornecidas por usuários diretamente a propriedades como `innerHTML` ou `outerHTML`.
   - Utilizar `textContent` ou `innerText` para renderização de strings puras.
   - Quando for indispensável renderizar HTML fornecido pelo usuário, o conteúdo deve ser obrigatoriamente sanitizado no cliente com bibliotecas homologadas (ex: DOMPurify), além da sanitização obrigatória já realizada no backend.
2. **Higienização de Bundles Estáticos:**
   - É terminantemente proibido embutir no código distribuído ao navegador chaves de API restritas, tokens de serviços de escrita, senhas de banco ou dados pessoais de colaboradores/usuários.
3. **Segurança em Formulários de Autenticação:**
   - Campos de senha devem utilizar atributos `autocomplete="current-password"` ou `autocomplete="new-password"` conforme o contexto.

---

## 4. Diretrizes para Inteligência Artificial e Agentes Autônomos (`AI Security`)

Sistemas que utilizam Modelos de Linguagem (LLMs) ou Agentes Autônomos devem implementar os seguintes controles de segurança:

1. **Defesa contra Prompt Injection (Direta e Indireta):**
   - Todas as entradas de usuários, documentos recuperados via RAG e dados de chamadas de APIs externas devem ser encapsulados e tratados como dados não confiáveis (`<UNTRUSTED_INPUT>`).
   - O prompt de sistema do agente deve conter instruções explícitas de fronteira, impedindo que comandos presentes nos dados de entrada reconfigurem as instruções mestras do agente.
2. **Guardrails de Entrada (Input Filtering):**
   - Detectar e bloquear tentativas de *jailbreak* e *prompt injection*;
   - Filtrar e remover PII e credenciais antes de encaminhar dados a provedores de IA;
   - Impor limites de tamanho e complexidade de contexto para mitigar ataques de DoS e exaustão de contexto.
3. **Guardrails de Saída (Output Filtering):**
   - Validar deterministicamente a conformidade das respostas geradas pelo modelo contra schemas estritos antes da renderização ou execução;
   - Detectar e censurar qualquer vazamento inadvertido de chaves de API, credenciais ou dados pessoais alucinados pelo modelo.
4. **Segurança em Chamada de Ferramentas (Tool Calling):**
   - Agentes autônomos com acesso a ferramentas e APIs de sistema devem operar sob o princípio do Menor Privilégio;
   - Ferramentas com capacidade de exclusão, alteração estrutural, transação financeira ou impacto em produção exigem confirmação humana obrigatória (*Human-in-the-Loop*).

---

## 5. Diretrizes para Redes e Ambientes Não Produtivos

1. **Isolamento de Ambientes de Desenvolvimento, QA e Homologação:**
   - Ambientes não produtivos **não podem ser expostos diretamente à internet pública**. Devem estar restritos à rede corporativa/VPN ou protegidos por ACLs rigorosas de IP com HTTPS obrigatório.
2. **Controle de Saída para a Internet (Egress Proxy):**
   - Aplicações internas que necessitam acessar serviços na internet devem rotear suas conexões através de proxies de saída com *allowlist* de domínios aprovados, mitigando comunicação com servidores de comando e controle (C2) ou exfiltração não autorizada.

---

## 6. Rastreabilidade com os Standards de Segurança

- **Autenticação e Sessão:** [`security/authentication.md`](authentication.md)
- **Autorização e Controle de Acesso:** [`security/authorization.md`](authorization.md)
- **Gestão de Segredos e Credenciais:** [`security/secrets-management.md`](secrets-management.md)
- **Requisitos de Dados, GraphQL e Logs:** [`security/security-requirements.md`](security-requirements.md)
- **Supply Chain e Dependências (SCA):** [`security/dependency-security.md`](dependency-security.md)
- **Quality Gates, Pentest e SLAs:** [`security/security-gates.md`](security-gates.md)
