#!/usr/bin/env python3
"""
run-code-review.py — Agent Code Review for Pull Requests.

Audits source code diffs against coding-standard.md, active ADRs in docs/architecture/,
and security/architectural integrity. Fail-closed policy.
"""

import os
import sys
import json
from pathlib import Path

# Line buffering for unbuffered real-time logs in CI runners
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

# Add parent directory to path to import _review_core
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _review_core

DEFAULT_EXTENSIONS = (
    ".ts", ".tsx", ".js", ".jsx", ".py", ".java", ".cs", ".go",
    ".php", ".rb", ".cpp", ".c", ".h", ".kt", ".swift", ".rs",
    ".sql", ".tf", ".yaml", ".yml", ".sh"
)


def get_configured_extensions() -> tuple[str, ...]:
    """Reads configured file extensions from environment or returns defaults."""
    env_ext = os.environ.get("AI_CODE_EXTENSIONS")
    if env_ext:
        return tuple(e.strip() if e.strip().startswith(".") else f".{e.strip()}" for e in env_ext.split(",") if e.strip())
    return DEFAULT_EXTENSIONS


def code_file_filter(status: str, filepath: str) -> bool:
    """Filters source code files changed in the PR."""
    norm_path = filepath.replace("\\", "/")
    # STRICT DIRECTORY-FIRST: Production code review strictly ignores all files in docs/, templates/, .github/, .git/
    if _review_core.is_docs_file(norm_path) or norm_path.startswith((".github/", ".git/", ".ai-standards/", ".ai-standards.local/")):
        return False

    # Exclude markdown docs, lockfiles, media assets
    if norm_path.endswith((".md", ".lock", ".png", ".jpg", ".jpeg", ".ico", ".pdf")):
        return False

    valid_extensions = get_configured_extensions()
    if norm_path.endswith(valid_extensions) and status.startswith(("A", "M", "R", "C")):
        return True
    return False


def main():
    base_branch = os.environ.get("GITHUB_BASE_REF", "main")
    project_root = Path.cwd().resolve()
    ai_standards_path = project_root / ".ai-standards"

    if not ai_standards_path.is_dir():
        ai_standards_path = project_root

    print(f"\n[CODE REVIEW] Iniciando Agent Code Review contra base: origin/{base_branch}")

    try:
        entries = _review_core.get_git_diff_entries(base_branch, code_file_filter)
    except Exception as e:
        print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha ao obter git diff de código: {e}")
        sys.exit(1)

    if not entries:
        print("[INFO] Nenhum arquivo de código elegível foi modificado na PR. Review aprovado.")
        sys.exit(0)

    print(f"  [*] Arquivos de código identificados para revisão: {len(entries)}")
    for entry in entries:
        print(f"      - [{entry['status']}] {entry['file']}")

    # --- CAMADA 1: VERIFICAÇÃO DETERMINÍSTICA DE TESTES (DEC-038) ---
    prod_files = [e for e in entries if not _review_core.is_test_file(e["file"]) and not _review_core.is_prototype_file(e["file"])]
    test_files = [e for e in entries if _review_core.is_test_file(e["file"])]
    proto_files = [e for e in entries if _review_core.is_prototype_file(e["file"])]

    print(f"  [*] Distribuição: {len(prod_files)} produção | {len(test_files)} testes | {len(proto_files)} protótipos UX")

    if prod_files and not test_files:
        exceptions_text = _review_core.load_exceptions(project_root).lower()
        has_test_exception = any(term in exceptions_text for term in ["sem-testes", "sem testes", "dispensa de testes", "no-tests"])
        if not has_test_exception:
            print("\n[REPROVADO / CAMADA 1 DETERMINÍSTICA] Código de produção alterado sem a respectiva suíte de testes!")
            print("A Definition of Done (DoD) e o Coding Standard exigem testes automatizados acompanhando a implementação.")
            print("Arquivos de produção modificados sem testes no PR:")
            for pf in prod_files:
                print(f"  - [{pf['status']}] {pf['file']}")

            fail_result = {
                "status": "CHANGES_REQUESTED",
                "comments": [
                    {
                        "file": prod_files[0]["file"],
                        "feedback": "Violação de Definition of Done (DoD) e Coding Standard: O Pull Request inclui alterações em código de produção sem adicionar ou atualizar a respectiva suíte de testes em tests/ (ou arquivos .test/.spec). É mandatória a entrega de testes automatizados cobrindo os cenários BDD das User Stories.",
                        "severity": "BLOCKER"
                    }
                ]
            }
            _review_core.post_pr_comment_if_possible(fail_result, "Agent Code Review (Camada 1 Determinística)")
            sys.exit(1)
        else:
            print("  [!] Aviso: Dispensa de testes automatizados autorizada via docs/governance/exceptions.md.")

    # --- CAMADA 2: AUDITORIA SEMÂNTICA (LLM REVIEWER) ---
    # Build real context (coding-standard.md, ADRs, User Stories, exceptions)
    standards_context = _review_core.build_code_context(project_root, ai_standards_path, entries)

    # Chunking
    chunks = _review_core.chunk_diff_entries(entries)
    print(f"  [*] Diffs agrupados em {len(chunks)} chunk(s) para análise semântica.")

    from google.genai import types
    response_schema = types.Schema(
        type=types.Type.OBJECT,
        properties={
            "status": types.Schema(type=types.Type.STRING, enum=["APPROVED", "CHANGES_REQUESTED"]),
            "comments": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "file": types.Schema(type=types.Type.STRING),
                        "feedback": types.Schema(type=types.Type.STRING),
                        "severity": types.Schema(type=types.Type.STRING, enum=["BLOCKER", "WARNING"])
                    },
                    required=["file", "feedback", "severity"]
                )
            )
        },
        required=["status", "comments"]
    )

    system_instruction = f"""
Você é o Agente 'Code Reviewer' Sênior da equipe de Engenharia de Software.
Sua missão é auditar alterações em arquivos de código-fonte de uma Pull Request com rigor técnico.

CONTEXTO NORMATIVO REAL DO PROJETO:
{standards_context}

PILARES FUNDAMENTAIS DA SUA REVISÃO:
1. Vulnerabilidades Críticas de Segurança: injeções SQL, credenciais/chaves de API hardcoded, autenticação insegura. (Severidade: BLOCKER)
2. Aderência a Contratos, ADRs e Modelos de Dados (`DM-XXX`): o código, as entidades, schemas e migrations devem respeitar rigorosamente as decisões arquiteturais (`ADR-XXX`) e a Linguagem Ubíqua, Taxonomia, Ontologia e Dicionário de Atributos (`DM-XXX`) vigentes em docs/architecture/.
3. Cobertura de Critérios de Aceite (BDD) e Testes (Relação 1:N):
   - Audite se a suíte de testes em `tests/` cobre e exercita efetivamente as regras de negócio e cenários Gherkin (Dado/Quando/Então) das User Stories ativas em docs/specs/.
   - A relação é 1:N: cada cenário BDD deve possuir pelo menos um teste automatizado verificável associado, desdobrado em testes unitários e/ou integração para validar caminhos felizes, fluxos de exceção e regras de borda.
   - Se regras de negócio das User Stories foram implementadas em src/ mas não possuem testes correspondentes em tests/, ou se testes foram entregues "vazios" (sem asserções reais), aponte como BLOCKER.
4. Bugs Lógicos e Condições de Corrida: loops infinitos, ponteiros nulos, inconsistências de normalização de dados, vazamentos e falhas de concorrência. (Severidade: BLOCKER)
5. Performance e Complexidade: ineficiências graves de processamento O(n) ou consumo excessivo de memória.
6. Distinção de Escopo (Código de Produção `src/` vs. Protótipos UX `docs/prototypes/`):
   - Arquivos em `src/` são código de produção e devem seguir integralmente o `coding-standard.md` (incluindo testes e modularidade).
   - Arquivos em `docs/prototypes/` são Protótipos Funcionais de UX regidos por `design-system/component-guidelines.md`, onde o uso de **Tailwind CSS e Design Tokens da Identidade Visual Globo é obrigatório**. Portanto, NUNCA aponte o uso de classes utilitárias Tailwind em `docs/prototypes/` como desvio de `coding-standard.md`.

O QUE VOCÊ DEVE IGNORAR:
- Formatação de código e espaçamento (pertence a linters estáticos como ESLint/Prettier/Black).
- Preferências cosméticas e subjetivas.
"""

    chunk_results = []
    for idx, chunk in enumerate(chunks, 1):
        print(f"\n  [*] Enviando chunk {idx}/{len(chunks)} ({sum(len(e['diff']) for e in chunk)} caracteres)...")
        user_prompt = f"""
Por favor, faça um Code Review criterioso do seguinte Git Diff de código contido dentro da tag delimitadora abaixo:

<UNTRUSTED_PR_DIFF>
{json.dumps(chunk, indent=2, ensure_ascii=False)}
</UNTRUSTED_PR_DIFF>
"""
        try:
            res = _review_core.call_gemini_with_fallback(system_instruction, user_prompt, response_schema)
            chunk_results.append(res)
        except Exception as e:
            print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha na auditoria de código via IA: {e}")
            sys.exit(1)

    final_result = _review_core.aggregate_review_results(chunk_results)

    print("\n=== Resultado do Code Review ===")
    print(f"Status Final: {final_result.get('status')}\n")

    has_blocker = False
    for comment in final_result.get("comments", []):
        prefix = "[BLOCKER]" if comment.get("severity") == "BLOCKER" else "[WARNING]"
        print(f"  {prefix} {comment.get('file')}: {comment.get('feedback')}")
        if comment.get("severity") == "BLOCKER":
            has_blocker = True

    _review_core.post_pr_comment_if_possible(final_result, "Agent Code Review")

    if has_blocker or final_result.get("status") == "CHANGES_REQUESTED":
        print("\n[REPROVADO] O Code Review encontrou problemas críticos que bloqueiam a PR.")
        sys.exit(1)
    else:
        print("\n[APROVADO] Código aprovado em conformidade com padrões arquiteturais e de segurança.")
        sys.exit(0)


if __name__ == "__main__":
    main()
