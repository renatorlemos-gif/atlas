---
doc_type: meeting-minutes
schema_version: "1.0"
id: MTG-YYYY-MM-DD-<slug>
title: "[Título da Reunião]"
date: YYYY-MM-DD
project: <slug-do-projeto>
participants: [Nome Participante 1, Nome Participante 2]
status: draft
source: <arquivo-bruto-em-docs/product/inputs/>
---
# [Título da Reunião]

> **Instrução de Nomenclatura:** salvar em `docs/product/meetings/<id>.md` (ex: `MTG-2026-11-05-relatorio-de-informacoes-titulos.md`). O `id` é imutável e igual ao nome do arquivo.
>
> **Regras:** (1) O agente gera sempre `status: draft`; apenas um humano promove para `approved` preenchendo `approved_by` e `approved_at` (YYYY-MM-DD). (2) Agentes consomem apenas atas `approved`. (3) **Proposta nunca vira requisito**: só um item `R` aprovado pode ser promovido ao PRD, via fluxo formal. (4) Ata aprovada não é editada em silêncio: correção gera nova ata (ex: sufixo `-v2`). (5) Itens usam prefixos fixos por seção, numerados por ata: `D1`, `R1`, `P1`, `Q1`, `A1`. Seção sem conteúdo recebe `Nenhum registrado.`

## Contexto e Objetivo

[Por que a reunião aconteceu e o que se buscava decidir/alinhar.]

## Decisões

- **D1** — [Decisão tomada, de forma atômica e inequívoca.]

## Requisitos funcionais

- **R1** — [Requisito acordado na reunião, verificável e sem ambiguidade.]

## Propostas em aberto

- **P1** — [Proposta discutida e ainda NÃO aprovada. Não é requisito.]

## Dúvidas e pendências

- **Q1** — [Pergunta sem resposta, com responsável sugerido quando houver.]

## Ações

- **A1** — [Ação] — Responsável: [Nome] — Prazo: [YYYY-MM-DD]

## Contingências e riscos

- [Risco ou contingência levantada, com mitigação se discutida.]
