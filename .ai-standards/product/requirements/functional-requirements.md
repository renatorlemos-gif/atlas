# Functional Requirements Standard

## 1. Objetivo

Definir as regras de especificação para **Requisitos Funcionais (`RF-XXX`)** documentados dentro do artefato canônico **PRD** (`docs/product/PRD-<numero>-<slug>.md`), assegurando que cada comportamento esperado do sistema seja descrito de forma completa, atômica e diretamente traduzível em Features e cenários BDD.

---

## 2. Anatomia de um Requisito Funcional (`RF-XXX`)

Cada Requisito Funcional DEVE conter os seguintes elementos essenciais:

| Elemento | Descrição | Exemplo |
| :--- | :--- | :--- |
| **ID Único** | Prefixo `RF-` seguido de 3 dígitos sequenciais (`RF-001`, `RF-002`). | `RF-001` |
| **Título Curto** | Nome sintético da capacidade em voz ativa. | `Cálculo Automático de Score WSJF` |
| **Declaração Normativa** | Ação determinística que o sistema `DEVE` realizar a partir de um gatilho/entrada. | *"O sistema DEVE recalcular o índice WSJF do item sempre que qualquer peso componente for alterado."* |
| **Regras e Exceções** | Condições de guarda, validações de entrada e comportamento em caso de erro. | *"Caso `Job Size` seja 0 ou nulo, o sistema DEVE rejeitar a operação com erro de validação."* |
| **Prioridade** | Classificação objetiva (`Must`, `Should`, `Could`). | `Must` |

---

## 3. Comportamentos que DEVEM Ser Cobertos

Ao especificar um conjunto de Requisitos Funcionais, o autor (humano ou agente) DEVE explicitar:

1. **Entradas e Pré-Condições:** Dados obrigatórios, formatos aceitos, limites de tamanho/faixa e estado prévio exigido.
2. **Processamento e Regras de Domínio:** Fórmulas de cálculo, transições de estado permitidas, ordenações e filtros aplicáveis.
3. **Saídas e Pós-Condições:** Resultado retornado ao ator, efeitos colaterais persistidos ou eventos emitidos.
4. **Tratamento de Fluxos Alternativos e Erros:** Comportamento determinístico para entradas inválidas, registros inexistentes, conflitos de estado (idempotência/duplicidade) ou falta de permissão.

---

## 4. Anti-Padrões Proibidos (`NÃO DEVE`)

| Anti-Padrão | Exemplo Incorreto (Proibido) | Correção Normativa |
| :--- | :--- | :--- |
| **Ambiguidade / Subjetividade** | *"O sistema deve filtrar os itens de forma flexível e inteligente."* | *"O sistema DEVE permitir filtrar itens por `Status` (múltipla escolha) e ` Busca Textual` no título."* |
| **Acoplamento Precoce de UI/Código** | *"Criar um `useEffect` que chama `POST /api/v1/calc` ao clicar no botão azul."* | *"O sistema DEVE recalcular e exibir a classificação atualizada imediatamente após a alteração de um critério."* |
| **Requisito Composto (Mega-RF)** | *"O sistema deve importar CSV, validar colunas, calcular WSJF, exportar PDF e enviar e-mail."* | Decompor em `RF-001` (Importação), `RF-002` (Cálculo) e `RF-003` (Exportação). |
| **Alucinação de Regra (`DEC-009`)** | Inventar limite de *"máximo 50 itens por página"* sem base no Discovery. | Registrar na seção `Questões em Aberto`: *"Qual o limite máximo de itens ou política de paginação?"* |

---

## 5. Checklist de Qualidade para Revisão (DoR de Requisitos)

- [ ] Todos os requisitos possuem ID único no formato `RF-XXX` sem duplicidade;
- [ ] Cada `RF-XXX` descreve um comportamento observável e testável;
- [ ] Condições de erro e validação de fronteira estão declaradas (não apenas o caminho feliz);
- [ ] Nenhum requisito contradiz regras de negócio (`RN-XXX`) ou o escopo do `DISCOVERY.md`;
- [ ] Dúvidas de negócio foram isoladas em `Questões em Aberto` em vez de preenchidas por suposição.
