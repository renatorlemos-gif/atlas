# Acceptance Criteria Standard (BDD / Gherkin)

## 1. Objetivo

Estabelecer o padrão normativo para redação de **Critérios de Aceitação (Acceptance Criteria)** em formato BDD/Gherkin, garantindo que cada regra de negócio de uma User Story seja verificável deterministicamente por testes automatizados em relação **1:N** (`DEC-038`).

- **Localização Canônica:** Embutidos na **Seção 4** de `docs/specs/US-<numero>-<slug>.md` (ou, quando autônomos, usando [templates/product/ACCEPTANCE-CRITERIA.md](../../templates/product/ACCEPTANCE-CRITERIA.md) e [schemas/acceptance-criteria.schema.json](../../schemas/acceptance-criteria.schema.json)).

---

## 2. Estrutura Canônica BDD (Gherkin em Português)

Todo critério de aceitação comportamental DEVE ser expresso utilizando as palavras-chave estruturadas:

```gherkin
Cenário 1: [Título descritivo do comportamento e resultado esperado]
  Dado que [pré-condição ou estado inicial determinístico do sistema/ator]
  E [contexto adicional necessário]
  Quando [ação ou evento gatilho executado pelo ator ou sistema]
  Então [resultado observável, mudança de estado ou resposta exata esperada]
  E [efeito colateral verificável, persistência ou feedback visual]
```

---

## 3. Cobertura Obrigatória de Cenários por User Story

Para atingir a *Definition of Ready* ([governance/definition-of-ready.md](../../governance/definition-of-ready.md)) no Feature Definition Gate, o conjunto de critérios de aceitação de uma User Story DEVE cobrir obrigatoriamente as 3 dimensões abaixo:

| Dimensão | O que DEVE Validar | Exemplo Prático |
| :--- | :--- | :--- |
| **1. Caminho Feliz (Happy Path)** | Fluxo principal de sucesso com entradas válidas e permissões adequadas. | Alterar um peso válido ($1..21$) na gaveta recalcula o WSJF e reordena a tabela imediatamente. |
| **2. Fluxos de Erro e Exceção (Negative Path)** | Entradas inválidas, campos ausentes, falha de autorização (`401`/`403`) ou indisponibilidade. | Tentar salvar `Job Size = 0` bloqueia a submissão e exibe mensagem de erro sem corromper o estado. |
| **3. Condições de Fronteira (Boundary / Edge Cases)** | Valores limites (mínimo/máximo), listas vazias (`Empty State`), empates de ordenação ou cancelamento (`Esc`). | Pressionar `Esc` ou clicar fora da gaveta descarta edições não confirmadas ou preserva o estado conforme regra definida. |

---

## 4. Relação 1:N com Testes Automatizados (`DEC-038`)

Na transição para o **Delivery Gate (`PR Build`)**:
1. **Contrato Executável:** Os cenários BDD não são texto decorativo; eles constituem a especificação formal que o desenvolvedor deve transformar em suíte de testes dentro de `tests/`.
2. **Mapeamento 1:N:** Cada cenário BDD (`1`) DEVE ser coberto por um ou mais testes automatizados (`N` testes unitários/integração) que verifiquem suas asserções (`Então` / `E`).
3. **Auditoria Fail-Closed:** O `Agent Code Reviewer` (`scripts/ci/run-code-review.py`) confronta os cenários BDD de todas as User Stories da Feature contra os testes implementados no PR Build, reprovando com `BLOCKER` qualquer cenário BDD sem cobertura de teste correspondente.

---

## 5. Anti-Padrões Proibidos (`NÃO DEVE`)

- **Critérios Vagos ou Não-Observáveis:** *"Então o sistema processa os dados rapidamente e mostra uma tela amigável"* $\rightarrow$ **Proibido**. Especifique exatamente qual elemento, valor, status ou mensagem deve aparecer.
- **Múltiplos Gatilhos Independentes no Mesmo Cenário:** Evite encadear `Quando ... Então ... Quando ... Então` em um único cenário; divida em cenários numerados independentes.
- **Invenção de Regras Não Previstas no PRD (`DEC-009`):** Se uma condição de borda revelar ambiguidade de negócio, registre a dúvida para decisão humana antes de fechar o Feature Definition Gate.
