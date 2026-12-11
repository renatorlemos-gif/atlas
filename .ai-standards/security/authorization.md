# Authorization Standard

## 1. Objetivo

Este padrão estabelece as regras normativas e os controles mandatórios para o controle de acesso, autorização e segregação de privilégios em sistemas, microsserviços e APIs do framework.

O objetivo central é erradicar falhas de controle de acesso (CWE-284 / OWASP A01:2021 - Broken Access Control), impedindo que usuários ou serviços executem ações não autorizadas ou acessem dados fora de seu domínio legítimo.

---

## 2. Princípio da Autorização Estrita no Servidor (Server-Side Enforcement)

### 2.1. A Falácia do Controle no Front-End
- **Zero Trust em Dados do Cliente:** Toda decisão de autorização deve ser computada e aplicada exclusivamente no backend (*server-side*).
- O fato de um botão, menu ou tela estar oculto no front-end **não constitui controle de segurança**. Atacantes rotineiramente interceptam e alteram respostas HTTP via proxys (ex: modificando flags como `perfilId: 3` para `perfilId: 1` ou `isAdmin: false` para `isAdmin: true`) para desbloquear interfaces locais.
- Qualquer endpoint que execute exportações, geração de relatórios, mutações cadastrais ou alterações em termos de uso deve validar se o usuário autenticado na sessão possui permissão explícita no servidor para aquela rota.

### 2.2. Resposta em Falha de Autorização
- Quando uma requisição é apresentada com credencial válida, porém o usuário/token não possui o papel ou escopo necessário para a operação, a aplicação deve responder obrigatoriamente com o status **`403 Forbidden`**.

---

## 3. Isolamento de Tenants e Prevenção a IDOR

### 3.1. Validação de Propriedade de Objetos (Ownership Check)
- Em rotas parametrizadas que recebem identificadores de recursos (ex: `/api/pedidos/{id}`, `/api/relatorios/{id}`, `/api/empresas/{id}`), o backend deve verificar explicitamente se o usuário autenticado é o legítimo proprietário ou pertence ao mesmo *tenant* do objeto solicitado antes de realizar a leitura, alteração ou exclusão.
- A mera existência de um token válido não autoriza o consumo indiscriminado de recursos de outros usuários ou clientes.

### 3.2. Proibição de Identificadores Sequenciais Previsíveis
- Identificadores numéricos auto-incrementais (`/resource/1001`, `/resource/1002`) não devem ser expostos externamente em URLs de APIs públicas ou de clientes. Esse padrão facilita ataques de enumeração automatizada e *scraping* de dados sensíveis.
- **Padrão Obrigatório:** Utilizar identificadores de alta entropia, globalmente únicos e não previsíveis, tais como **UUIDv4** ou **ULIDs** criptográficos.
- Em caso de consulta a identificadores inexistentes ou pertencentes a outros usuários, a aplicação deve responder com `404 Not Found` (ou `403 Forbidden` dependendo da política de privacidade) de forma consistente, impedindo que atacantes mapeiem a existência de registros válidos por variação de resposta.

---

## 4. Validação Contextual de Claims e Escopos de Token

- Serviços que operam com tokens estruturados (ex: JWT) devem validar as *claims* de autorização antes de executar as regras de negócio.
- Se o token restringir o acesso a determinados identificadores ou escopos (ex: *claims* com lista de parceiros, empresas ou categorias autorizadas), o backend deve confrontar os filtros e parâmetros da requisição contra o conteúdo do token.
- Tentativas de consultar dados fora das *claims* autorizadas devem ser rejeitadas sumariamente com `403 Forbidden`.

---

## 5. Restrição de Métodos HTTP e Superfície de Ataque

- Cada endpoint deve responder estritamente aos verbos HTTP explicitamente previstos no contrato de API:
  - Rotas de consulta devem suportar apenas `GET` ou `HEAD`.
  - Rotas de mutação devem aceitar apenas `POST`, `PUT`, `PATCH` ou `DELETE` conforme a semântica da operação.
- Métodos imprevistos ou perigosos (como `PUT` em rotas puramente informativas, `TRACE` ou métodos customizados) devem ser desabilitados nos servidores web e gateways, respondendo com **`405 Method Not Allowed`** ou **`404 Not Found`** sem desencadear efeitos colaterais.

---

## 6. Segregação de Privilégios em Chamadas de Serviço (Service-to-Service)

- Microsserviços e gateways integradores que executam consultas em bases centrais (como provedores de identidade, IAM ou bancos relacionais) **não devem** propagar credenciais de superadministrador (*Service Admin Tokens*) para consultar dados em nome de usuários comuns sem aplicar filtros de contexto.
- A autorização deve sempre considerar a identidade e os privilégios do usuário solicitante final (*delegated identity / on-behalf-of*), impedindo que vulnerabilidades em microsserviços intermediários causem vazamentos em escala corporativa.
