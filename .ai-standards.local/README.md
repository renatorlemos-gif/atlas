# Local AI Standards Overlay

Este diretório é reservado para customizações, regras de negócio locais,
templates específicos ou exceções do projeto consumidor.

Arquivos e subdiretórios criados aqui:
- NUNCA são sobrescritos ou apagados durante execuções de update (`ai_standards.py update` / `update-standards.ps1`).
- Possuem precedência local sobre os padrões genéricos vendorados em `.ai-standards/`.

Exemplos de uso:
- Adicionar templates locais de arquitetura ou componentes customizados.
- Definir diretrizes específicas de stack ou regras regulatórias locais.
- Registrar exceções adicionais complementando `docs/governance/exceptions.md`.
