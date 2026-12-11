---
id: WA-001
type: workaround
title: "[Solução de Contorno para Sintoma ou Incidente]"
status: Active
version: 1.0.0
owner: "[SRE / Developer / Tech Lead]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
  user_stories: []
  adrs: []
  runbooks: []
---
# WA-[XXX]: [Solução de Contorno para Sintoma ou Incidente]

> **Instrução de Nomenclatura:** O nome do arquivo DEVE incluir o prefixo `WA-` seguido do número de 3 dígitos e sufixo descritivo (slug) em kebab-case (ex: `WA-001-reprocessamento-fila-pagamentos.md`), armazenado em `docs/operations/workarounds/`.

## 1. Sintoma e Erro Observado
- **Comportamento Anômalo:** (O que o usuário ou sistema experimenta quando o problema ocorre?)
- **Assinatura Técnica (Logs / Erros):** (Mensagens de erro exatas, códigos HTTP, stacktraces ou métricas que identificam a ocorrência)
- **Severidade / Impacto:** `[Crítico | Alto | Médio | Baixo]`

## 2. Causa Raiz Conhecida (Known Issue)
- (Explicação técnica objetiva do motivo pelo qual a falha ocorre e por que a correção definitiva ainda não está em produção — ex: limitação de fornecedor externo, aguardo de janela de migração de banco ou bug complexo em fila de desenvolvimento).

## 3. Procedimento Paliativo (Passo a Passo)
1. **Identificação dos registros/recursos afetados:**
   ```bash
   # consulta ou comando de diagnóstico para isolar os itens impactados
   ```
2. **Ação de Contorno (Mitigação):**
   ```bash
   # comando, script ou procedimento operacional para destravar o fluxo
   ```
3. **Verificação imediata:**
   - Confirme que o estado do registro/serviço foi normalizado.

## 4. Efeitos Colaterais e Limitações
- **Riscos do Contorno:** (Ex: perda de idempotência se executado duas vezes, necessidade de ressincronização manual posterior, impacto em relatórios)
- **Restrições:** (O que o operador **NÃO** deve fazer durante a aplicação deste contorno)

## 5. Critério de Remoção Definitiva (Sunset)
- **Correção Definitiva Vinculada:** (Indique a Feature, User Story ou item do `BACKLOG.md` que eliminará a necessidade deste contorno)
- **Condição de Aposentadoria:** Assim que a correção definitiva for entregue em produção, atualize o `status` deste documento no frontmatter para `Resolved` ou `Obsoleto`.

## 6. Rastreabilidade
> **Regra de Portabilidade:** Utilize exclusivamente caminhos relativos ao repositório (ex: `../../features/FEAT-001-<slug>.md`). **Nunca** utilize URIs locais (`file:///...`).

- **Feature / US Relacionada:** [FEAT-001](../features/FEAT-001-<slug>.md)
- **Runbook Associado:** [RB-001](../runbooks/RB-001-<slug>.md)
- **Status:** `[Draft | Active | Resolved | Superseded | Obsoleto]`
