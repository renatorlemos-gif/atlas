---
id: UJ-001
type: user-journey
title: "Jornada de [Nome da Funcionalidade]"
status: Draft
version: 1.0.0
owner: "[Product Designer / UX]"
created_at: "YYYY-MM-DD"
updated_at: "YYYY-MM-DD"
trace:
  prd: "docs/product/PRD-001-<slug>.md"
  features: []
---
# UJ-[XXX]: Jornada de [Nome da Funcionalidade]

> **Instrução de Nomenclatura:** O nome do arquivo DEVE incluir o prefixo `UJ-` e um sufixo descritivo (slug) (ex: `UJ-001-fluxo-checkout.md`).

## 1. Objetivo da Jornada
(O que o usuário deseja alcançar neste fluxo específico? Como ele entra e como ele sai desta jornada?)

## 2. Perfis de Usuário (Personas)
* (Quais tipos de usuários navegarão por esse fluxo? Ex: Admin, Usuário Logado, Anônimo)

## 3. Fluxo de Telas (Step-by-Step)
1. **[Tela Inicial]:** O usuário acessa a página X e vê o componente Y.
2. **[Ação]:** O usuário clica no botão "Avançar".
3. **[Transição/Loading]:** O sistema exibe um estado de carregamento enquanto valida os dados.
4. **[Tela de Sucesso]:** O usuário é redirecionado para a tela Z.

## 4. Comportamentos de Exceção (Sad Paths)
* **Erro de Validação:** Se o campo X estiver vazio, exibir tooltip vermelho dizendo "Campo obrigatório".
* **Queda de Conexão/API offline:** Exibir modal de "Tente novamente mais tarde" sem perder os dados preenchidos.

## 5. Assets e Referências Visuais
> **Regra de Portabilidade:** Para arquivos versionados no repositório, utilize exclusivamente caminhos relativos (ex: `../prototypes/<feature>/index.html`). **Nunca** utilize URIs locais (`file:///...`).

* **Link do Figma / Mockup:** [Inserir URL externa HTTPS, se aplicável]
* **Protótipo Funcional (Código):** [Inserir caminho relativo, ex: `../prototypes/pagamentos/index.jsx` ou link do Storybook]

## 6. Rastreabilidade
* **PRD Relacionado:** [Link relativo para o PRD, ex: `../product/PRD-001-<slug>.md`]
* **Status:** [Draft | Review | Approved | Obsoleto]
