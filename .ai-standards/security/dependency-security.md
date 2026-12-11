# Dependency Security Standard

## 1. Objetivo

Este padrão estabelece as diretrizes normativas para o gerenciamento seguro, auditoria contínua, defesa da cadeia de suprimentos (*Supply Chain Security*) e mitigação de vulnerabilidades em componentes e bibliotecas de terceiros (Software Composition Analysis - SCA).

---

## 2. Defesa da Cadeia de Suprimentos (Supply Chain Defense)

### 2.1. Política de Cooldown de Pacotes (Janela de Quarentena de 72 Horas)
- **Motivação:** A grande maioria dos pacotes maliciosos publicados em *registries* públicos (como npm, PyPI, crates.io) é identificada e revogada pela comunidade de segurança nas primeiras horas ou dias após o lançamento. A adoção de um período de carência (*age gate*) previne a ingestão automática de pacotes recém-comprometidos.
- **Regra Mandatória:** Projetos devem configurar um tempo mínimo de espera (**cooldown de 3 dias / 72 horas**) antes de consumir novas versões lançadas em gerenciadores de pacotes.
- **Configurações por Ecossistema:**
  - **Node.js (npm):** `npm config set min-release-age 3 --location=project`
  - **Node.js (pnpm):** `pnpm config set minimumReleaseAge 4320 --location=project`
  - **Node.js (Yarn Berry):** `yarn config set npmMinimalAgeGate 4320`
  - **Python (uv):** Declarar no `pyproject.toml`:
    ```toml
    [tool.uv]
    exclude-newer = "3 days"
    ```
  - **Java (Maven / Gradle), Go, PHP:** Consumir obrigatoriamente através de repositórios proxy corporativos internos configurados com quarentena e cache imutável.

### 2.2. Prevenção a Ataques de Substituição (Dependency Confusion)
- Todos os pacotes corporativos internos e bibliotecas compartilhadas devem utilizar *scopes* ou *namespaces* explicitamente reservados (ex: `@organizacao/pacote`), garantindo que o gerenciador de pacotes não busque dependências privadas em repositórios públicos.

---

## 3. Gestão de Lockfiles e Reprodutibilidade de Builds

- **Versionamento Mandatório:** Arquivos de trava de dependências (`package-lock.json`, `pnpm-lock.yaml`, `poetry.lock`, `Pipfile.lock`, `go.sum`, etc.) devem ser obrigatoriamente versionados no Git.
- **Instalações Determinísticas em CI:** Ambientes de integração contínua devem executar apenas comandos de instalação estritos que honram o lockfile e proíbem atualização implícita (ex: `npm ci`, `poetry install --no-root`, `uv sync --frozen`).

---

## 4. Auditoria Contínua de Dependências (SCA) e SLAs de Bloqueio

- Todo pipeline de CI deve executar varreduras automatizadas de composição de software (SCA) a cada Pull Request.
- **Política de Bloqueio por Severidade de CVE:**

| Severidade da Vulnerabilidade (CVSS) | Ação no Pipeline de CI | SLA Máximo de Remediação | Condição para Produção |
| :--- | :--- | :--- | :--- |
| **Crítica (9.0 - 10.0)** | **Bloqueio Imediato (Exit Code != 0)** | **24 a 48 horas corridas** | **Deploy Proibido** sem mitigação formal documentada. |
| **Alta (7.0 - 8.9)** | **Bloqueio Imediato (Exit Code != 0)** | **Até 15 dias corridos** | **Deploy Proibido** sem mitigação formal documentada. |
| **Média (4.0 - 6.9)** | Alerta / Warning | Até 180 dias corridos | Deploy autorizado mediante planejamento no backlog. |
| **Baixa (0.1 - 3.9)** | Informativo / Log | Manutenção preventiva regular | Deploy autorizado (Risco controlado). |

---

## 5. Decomissionamento de Bibliotecas Obsoletas

- Bibliotecas de terceiros que atingiram o final de sua vida útil (*End-of-Life - EOL*), que foram descontinuadas pelos mantenedores ou que apresentem vulnerabilidades recorrentes sem correção disponível devem ser formalmente substituídas.
- O uso de bibliotecas legadas sem suporte ativo constitui débito técnico impeditivo para homologação de novos sistemas.

---

## 6. Procedimento de Exceção Formal

Caso uma biblioteca contenha uma vulnerabilidade de severidade Alta ou Crítica, mas a função afetada seja comprovadamente inalcançável e não haja correção imediata disponível:
- A equipe do projeto deve registrar uma exceção formal em `docs/governance/exceptions.md`, documentando a análise de risco, as mitigações em nível de infraestrutura/WAF e a data limite de revisão.
