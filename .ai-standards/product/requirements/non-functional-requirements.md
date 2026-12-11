# Non-Functional Requirements Standard (NFRs)

## 1. Objetivo

Estabelecer as regras para especificação de **Requisitos Não Funcionais (`RNF-XXX`)** documentados dentro do artefato canônico **PRD** (`docs/product/PRD-<numero>-<slug>.md`), garantindo que restrições operacionais, segurança, privacidade (LGPD), desempenho e confiabilidade sejam definidas de maneira **mensurável e verificável**.

---

## 2. Categorias Canônicas de RNFs

Todo projeto DEVE avaliar a aplicabilidade das seguintes categorias ao elicitar requisitos:

| Categoria | Foco de Especificação | Exemplos de Métricas Verificáveis |
| :--- | :--- | :--- |
| **Desempenho (Performance)** | Latência de resposta, throughput, tempo de renderização ou processamento em lote. | *"Tempo de resposta $p95 \le 300\text{ms}$ para listagem de até 500 registros."* |
| **Segurança (Security)** | Autenticação, autorização (RBAC/ABAC), proteção contra OWASP Top 10 e gestão de segredos. | *"Rotas de escrita DEVEM exigir autenticação JWT válida e retornar `401`/`403` determinísticos."* |
| **Privacidade e LGPD** | Minimização de PII, mascaramento em logs, retenção e direitos do titular. | *"Logs da aplicação NÃO DEVEM registrar CPF, e-mail ou tokens em texto claro."* |
| **Confiabilidade e Disponibilidade** | Tolerância a falhas, idempotência, recuperação de estado e SLA de disponibilidade. | *"Operações de importação DEVEM ser atômicas (rollback integral em caso de linha corrompida)."* |
| **Observabilidade** | Logs estruturados, métricas de negócio/técnicas e rastreamento (`Correlation ID`). | *"Erros de integração DEVEM gerar log estruturado JSON com `correlation_id` e código de falha."* |
| **Usabilidade e Acessibilidade** | Responsividade, navegação por teclado, contraste mínimo (WCAG) e clareza de feedback. | *"Contraste mínimo de texto de `4.5:1` (WCAG AA) e suporte completo a navegação via `Tab`/`Esc`."* |
| **Compatibilidade e Portabilidade** | Navegadores suportados, sistemas operacionais, resolução mínima ou restrições de runtime. | *"Compatível com versões evergreen de Chrome, Edge e Safari em desktop ($\ge 1280\text{px}$)."* |

---

## 3. Regras Normativas de Escrita (`DEVE` / `NÃO DEVE`)

1. **Proibição de Adjetivos Vagos (`NÃO DEVE`):** É terminantemente proibido escrever RNFs genéricos como *"O sistema deve ter alta disponibilidade"*, *"A interface deve ser rápida"* ou *"O código deve ser seguro"*.
2. **Estrutura Quantificável (`DEVE`):** Todo `RNF-XXX` DEVE especificar:
   - **Atributo de Qualidade** (ex: Latência, Segurança, Acessibilidade);
   - **Condição / Contexto** (ex: sob carga de $N$ itens, em rotas públicas, ao falhar conexão);
   - **Limiar ou Critério de Aceite Verificável** (ex: $\le 200\text{ms}$, retorno HTTP `403`, zero perda de dados).
3. **Vedação à Alucinação de SLAs (`DEC-009`):** Agentes de IA **NÃO DEVEM** inventar metas numéricas arbitrárias (como *"99,999% de uptime"* ou *"suportar 100.000 req/s"*) se o contexto do produto não exigir ou informar esses patamares. Quando um limite numérico depender de decisão humana, deve ser registrado como `Pendente de confirmação`.
4. **Alinhamento com os Padrões de Segurança (`security/**`):** Os RNFs de segurança e privacidade devem refletir as diretrizes normativas de [security/security-requirements.md](../../security/security-requirements.md), que serão auditadas automaticamente na CI pelo `Agent AppSec Reviewer`.

---

## 4. Rastreabilidade para Arquitetura e Testes

- RNFs que impactam escolhas tecnológicas ou topologia DEVEM ser vinculados às respectivas **ADRs** (`docs/architecture/ADR-XXX-<slug>.md`).
- RNFs verificáveis em nível de código ou contrato (ex: paginação máxima, códigos HTTP de autorização, validação de payload, acessibilidade de componentes) DEVEM ser desdobrados em cenários de aceitação nas **User Stories** (`docs/specs/US-XXX-<slug>.md`) e cobertos por testes automatizados.
