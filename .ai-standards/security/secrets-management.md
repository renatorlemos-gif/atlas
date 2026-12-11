# Secrets Management Standard

## 1. Objetivo

Este padrão estabelece as diretrizes normativas para o ciclo de vida, armazenamento, injeção, rotação e proteção de segredos criptográficos, credenciais de acesso, chaves de API e certificados em todos os projetos de software geridos pelo framework.

---

## 2. Proibição Absoluta de Segredos em Código-Fonte

- **Zero Segredos em Repositórios:** É expressamente proibido comitar, versionar ou armazenar em texto claro qualquer tipo de segredo em repositórios Git, arquivos de código-fonte, scripts de build/automação, Dockerfiles ou arquivos de documentação técnica.
- São classificados como segredos mandatórios sob este controle:
  - Senhas de usuários e de bancos de dados;
  - Chaves de API (*API Keys*) e tokens de autenticação de serviços terceiros;
  - Tokens de autenticação de longa duração (Bearer Tokens, JWT secrets, Refresh Tokens);
  - Chaves privadas criptográficas (RSA, ECDSA, PGP, SSH keys);
  - Certificados digitais com chaves embutidas;
  - *Connection strings* contendo credenciais embutidas.

---

## 3. Armazenamento e Injeção de Segredos em Runtime

### 3.1. Uso de Secret Managers e Variáveis de Ambiente Protegidas
- Em ambientes de desenvolvimento local, testes, homologação e produção, os segredos devem ser injetados exclusivamente via:
  1. **Cofres de Segredos Dedicados (Secret Managers):** Provedores corporativos homologados (ex: HashiCorp Vault, GCP Secret Manager, AWS Secrets Manager, Azure Key Vault); ou
  2. **Variáveis de Ambiente Protegidas:** Injetadas no momento da inicialização do contêiner/processo a partir de mecanismos protegidos da esteira de CI/CD.
- Arquivos de configuração local (como `.env`) **devem obrigatoriamente constar no `.gitignore`** e nunca devem ser adicionados ao controle de versão. Deve ser mantido apenas um arquivo de modelo limpo (ex: `.env.example`) contendo nomes de variáveis sem valores reais.

---

## 4. Higienização de Bundles de Front-End e Clientes Móveis

- **Segregação Estrita de Contextos (Server vs Client):** Frameworks modernos de front-end (ex: Next.js, Nuxt, React, Vite) utilizam convenções de variáveis públicas para injeção no bundle do navegador (ex: prefixos `NEXT_PUBLIC_`, `VITE_`). Os desenvolvedores devem garantir que **apenas parâmetros verdadeiramente públicos e não sensíveis** recebam essa classificação.
- **Proibição de Chaves Administrativas no Cliente:** Nenhuma chave com permissão de escrita direta no banco de dados, token de serviço com acesso irrestrito a APIs ou chave privada de provedor de identidade deve ser exposta nos arquivos JavaScript entregues aos usuários finais.
- **Prevenção a Vazamento de PII em Artefatos Estáticos:** É vedado compilar arquivos estáticos contendo listas de e-mails de colaboradores, contatos internos ou metadados confidenciais embutidos no código-fonte cliente. Toda listagem dinâmica deve ser entregue via endpoints autenticados no backend.

---

## 5. Mascaramento e Ofuscação em Logs e Telemetria

- **Sanitização de Logs:** As aplicações devem implementar filtros automáticos na camada de logging para mascarar ou ofuscar qualquer ocorrência de senhas, tokens Bearer, chaves de API, números de cartão de crédito e dados pessoais sensíveis (CPF, RG).
- **Evidências de Testes e Documentação:** Ao registrar evidências de testes manuais, relatórios de homologação ou tutoriais operacionais, os autores devem substituir ou mascarar as credenciais reais por valores fictícios ou ofuscados (ex: `eyJhbGciOi...[REDACTED]`).

---

## 6. Rotação, Revogação e Resposta a Incidentes

- **Rotação Periódica:** Chaves de serviço e credenciais de bancos de dados devem seguir cronograma regular de rotação sem interrupção de serviço.
- **Revogação Imediata:** Caso seja identificado o vazamento ou commit inadvertido de qualquer segredo real em branch do repositório:
  1. A credencial deve ser sumariamente revogada e rotacionada no provedor de origem imediatamente (mesmo que o commit seja apagado do histórico Git);
  2. O incidente deve ser comunicado ao time responsável por Segurança da Informação;
  3. O histórico do repositório deve ser purgado com ferramentas especializadas de auditoria.
