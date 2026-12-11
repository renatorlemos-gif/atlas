#!/usr/bin/env python3
"""
run-spec-review.py — Agent Spec Review for Pull Requests.

Evaluates markdown specification changes (PRD, Feature, User Story, ADR, etc.)
grounded in real standards context, templates, and trace files from .ai-standards/.
Fail-closed policy.
"""

import os
import sys
import json
import re
from pathlib import Path

# Line buffering for unbuffered real-time logs in CI runners
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(line_buffering=True)

# Add parent directory to path to import _review_core
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _review_core

DOD_LINE_RE = re.compile(
    r"^(\s*(status|updated_at|version)\s*:|.*\[[xX]\].*|.*\bDone\b.*|.*\bConclu[íi]d[oa]\b.*|\s*)$",
    re.IGNORECASE
)


def is_dod_closure_only(entries: list[dict]) -> bool:
    """
    Returns True if all markdown changes in the PR are strictly Atomic DoD Closure
    updates (DEC-045) on existing US/FEAT/BACKLOG files (already validated deterministically
    by lint_artifacts.py), avoiding redundant LLM invocations on Code PRs (PR Build).
    """
    if not entries:
        return False
    for entry in entries:
        norm_path = entry["file"].replace("\\", "/")
        if entry["status"] != "M":
            return False
        if norm_path == "docs/product/BACKLOG.md":
            continue
        if not norm_path.startswith(("docs/specs/US-", "docs/features/FEAT-")):
            return False
        for line in entry.get("diff", "").splitlines():
            if line.startswith(("+++", "---", "@@", "diff ", "index ")):
                continue
            if line.startswith(("+", "-")):
                content = line[1:].strip()
                if content and not DOD_LINE_RE.match(content):
                    return False
    return True


def spec_file_filter(status: str, filepath: str) -> bool:
    """Filters markdown specification files changed in the PR."""
    norm_path = filepath.replace("\\", "/")
    if not norm_path.endswith(".md"):
        return False
    # STRICT DIRECTORY-FIRST: Spec Review strictly evaluates files under docs/ or templates/
    if not _review_core.is_docs_file(norm_path):
        return False
    # Ignore non-specification files (manifest, raw business inputs, READMEs, governance exceptions)
    # Note: lint_artifacts.py already validates AGENTS.md, inputs/, and README.md for BOM and forbidden file:/// URIs.
    if norm_path in ("AGENTS.md", "README.md", "CHANGELOG.md"):
        return False
    if norm_path.startswith(("docs/product/inputs/", "docs/governance/", "governance/")):
        return False
    if Path(norm_path).name in ("README.md", "exceptions.md"):
        return False
    # Only Added, Modified, Renamed, Copied
    if status.startswith(("A", "M", "R", "C")):
        return True
    return False


def main():
    base_branch = os.environ.get("GITHUB_BASE_REF", "main")
    project_root = Path.cwd().resolve()
    ai_standards_path = project_root / ".ai-standards"

    # Fallback to project root if .ai-standards is not present (running directly inside framework)
    if not ai_standards_path.is_dir():
        ai_standards_path = project_root

    print(f"\n[SPEC REVIEW] Iniciando Agent Spec Review contra base: origin/{base_branch}")

    try:
        entries = _review_core.get_git_diff_entries(base_branch, spec_file_filter)
    except Exception as e:
        print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha ao obter git diff: {e}")
        sys.exit(1)

    if not entries:
        print("[INFO] Nenhum arquivo markdown de especificação modificado na PR. Review aprovado.")
        sys.exit(0)

    if is_dod_closure_only(entries):
        print("[INFO] Alterações em docs/ limitam-se ao Fechamento Atômico de DoD (DEC-045), já validado pelo lint_artifacts.py. Spec Review via IA dispensado.")
        sys.exit(0)

    print(f"  [*] Arquivos de especificação identificados para revisão: {len(entries)}")
    for entry in entries:
        print(f"      - [{entry['status']}] {entry['file']}")

    # Build real context
    standards_context = _review_core.build_spec_context(project_root, ai_standards_path, entries)

    # Chunking
    chunks = _review_core.chunk_diff_entries(entries)
    print(f"  [*] Diffs agrupados em {len(chunks)} chunk(s) para análise.")

    # Schema definition for google-genai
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
Você é o Agente 'Spec Reviewer' da equipe de governança de software.
Sua missão é auditar alterações em especificações de produto, features, histórias e decisões arquiteturais.

CONTEXTO NORMATIVO REAL DO PROJETO:
{standards_context}

CRITÉRIOS DE AVALIAÇÃO:
1. Conformidade com Templates e Schemas: os artefatos respeitam a estrutura, campos obrigatórios e YAML Frontmatter.
2. Incertezas Explícitas (DEC-009): dúvidas, premissas e perguntas em aberto devem estar explicitadas (proibido inventar regras).
3. Rastreabilidade Cruzada e Links Relativos (DEC-018): os links de trace e do corpo do documento apontam para caminhos relativos válidos no repositório (é proibido o uso de URIs absolutas locais como 'file:///...'). Artefatos como PRD devem referenciar o artefato canônico 'DISCOVERY.md', e não apontar diretamente para insumos brutos em 'docs/product/inputs/' (salvo exceção formal em exceptions.md).
4. Nomenclatura com Slug (DEC-024): arquivos de artefatos canônicos devem conter slugs em kebab-case. Nota: arquivos dentro de 'docs/product/inputs/' são insumos brutos de negócio e estão ISENTOS da regra de kebab-case em inglês e de YAML Frontmatter.
5. Coerência de Status, Linguagem Ubíqua e Visão Global da PR: o status do documento reflete a maturidade no lifecycle. Quando existirem artefatos de Modelo de Dados (`DM-XXX`), verifique se Features e User Stories respeitam a Linguagem Ubíqua, Taxonomia e Ontologia definidas (proibindo sinônimos ambíguos). Consulte sempre o MANIFESTO GLOBAL DO PULL REQUEST antes de alegar que um artefato referenciado não foi incluído na PR.
6. Governança de Backlog, Limite de WIP=1 e Fechamento de DoD (DEC-028, DEC-039 e DEC-045):
   - Verifique se a promoção de uma nova Feature ou User Stories respeita o limite de WIP=1. Uma nova Feature só pode ter suas User Stories aprovadas/promovidas para 'Ready' se a Feature de prioridade anterior no 'BACKLOG.md' já constar como concluída (status 'Done' e histórias correspondentes em 'Done').
   - É válido e esperado (DEC-045) que um PR de código (Fechamento Atômico) ou o PR Docs da Feature seguinte (Handoff no Feature Definition Gate) atualize o status das User Stories e da Feature concluída para 'Done' junto com a matriz do 'BACKLOG.md'.
   - Se o Pull Request introduzir ou promover User Stories em 'Ready' para uma Feature subsequente enquanto o Backlog indicar que uma Feature prioritária anterior ainda está pendente ou não concluída, aponte severidade BLOCKER por violação de WIP=1 e ausência do Fechamento Atômico de DoD.
   - Verifique se o 'BACKLOG.md' foi atualizado coerentemente caso o escopo do PR altere a maturidade ou status de features.
"""

    chunk_results = []
    for idx, chunk in enumerate(chunks, 1):
        print(f"\n  [*] Enviando chunk {idx}/{len(chunks)} ({sum(len(e['diff']) for e in chunk)} caracteres)...")
        user_prompt = f"""
Por favor, revise o seguinte diff de especificações (Chunk {idx} de {len(chunks)}) contido dentro da tag delimitadora abaixo.
Lembre-se de consultar o MANIFESTO GLOBAL DO PULL REQUEST no contexto do sistema para saber todos os arquivos que compõem a PR completa:

<UNTRUSTED_PR_DIFF>
{json.dumps(chunk, indent=2, ensure_ascii=False)}
</UNTRUSTED_PR_DIFF>
"""
        try:
            res = _review_core.call_gemini_with_fallback(system_instruction, user_prompt, response_schema)
            chunk_results.append(res)
        except Exception as e:
            print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha na auditoria de IA: {e}")
            sys.exit(1)

    final_result = _review_core.aggregate_review_results(chunk_results)

    print("\n=== Resultado do Spec Review ===")
    print(f"Status Final: {final_result.get('status')}\n")

    has_blocker = False
    for comment in final_result.get("comments", []):
        prefix = "[BLOCKER]" if comment.get("severity") == "BLOCKER" else "[WARNING]"
        print(f"  {prefix} {comment.get('file')}: {comment.get('feedback')}")
        if comment.get("severity") == "BLOCKER":
            has_blocker = True

    # Post PR comment if GitHub environment is available
    _review_core.post_pr_comment_if_possible(final_result, "Agent Spec Review")

    if has_blocker or final_result.get("status") == "CHANGES_REQUESTED":
        print("\n[REPROVADO] O Spec Review identificou apontamentos impeditivos que bloqueiam o gate.")
        sys.exit(1)
    else:
        print("\n[APROVADO] Todas as especificações atendem aos padrões normativos.")
        sys.exit(0)


if __name__ == "__main__":
    main()
