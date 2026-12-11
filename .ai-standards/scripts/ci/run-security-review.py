#!/usr/bin/env python3
"""
run-security-review.py — Agent AppSec Reviewer for Pull Requests.

Audits code diffs, configuration/IaC, dependency manifests and security specifications
against security standards in security/*.md, active ADRs, and privacy/LGPD guidelines.
Fail-closed policy.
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

DEFAULT_CODE_EXTENSIONS = (
    ".ts", ".tsx", ".js", ".jsx", ".py", ".java", ".cs", ".go",
    ".php", ".rb", ".cpp", ".c", ".h", ".kt", ".swift", ".rs",
    ".sql", ".tf", ".yaml", ".yml", ".sh", ".dockerfile", ".json",
    ".html", ".htm", ".vue", ".svelte"
)

MANIFEST_FILES = (
    "package.json", "package-lock.json", "requirements.txt", "pyproject.toml",
    "pom.xml", "build.gradle", "go.mod", "go.sum", "cargo.toml", "gemfile",
    "composer.json", "dockerfile", "docker-compose.yml", "docker-compose.yaml"
)


def security_file_filter(status: str, filepath: str) -> bool:
    """
    Filters files relevant to AppSec review in the PR across both:
      - PR Docs (Solution & Feature Definition Gates): Markdown specifications in docs/**/*.md (PRD, REQUIREMENTS, ADR, US, FEAT, SEC).
      - PR Build (Delivery Gate): Production source code, IaC, and dependency manifests.
    Explicitly excludes UX prototypes (docs/prototypes/**) and raw inputs (docs/product/inputs/**).
    """
    norm_path = filepath.replace("\\", "/")
    lower_path = norm_path.lower()

    # 1. Strictly exclude UX prototypes (synthetic/mocked UI validation only, not production code or spec)
    if _review_core.is_prototype_file(norm_path):
        return False

    # 2. Ignore internal framework directories, git internals, raw inputs, and administrative files
    if lower_path.startswith((".github/", ".git/", ".ai-standards/", ".ai-standards.local/")):
        return False
    if lower_path.startswith(("docs/product/inputs/", "docs/governance/", "governance/")):
        return False
    if lower_path in ("agents.md", "readme.md", "changelog.md"):
        return False
    if Path(lower_path).name in ("readme.md", "exceptions.md"):
        return False

    # 3. Ignore binary assets and lockfiles
    if lower_path.endswith((".png", ".jpg", ".jpeg", ".ico", ".pdf", ".svg", ".lock")):
        return False

    if not status.startswith(("A", "M", "R", "C")):
        return False

    # 4. Include all normative documentation, specifications and API contracts under docs/** (Solution & Feature Definition Gates — Shift-Left)
    if _review_core.is_docs_file(norm_path):
        if lower_path.endswith((".md", ".yaml", ".yml", ".json")):
            return True
        return False

    # 5. Filename match for manifests / Dockerfiles (Delivery Gate — Supply Chain & Containers)
    filename = Path(norm_path).name.lower()
    if filename in MANIFEST_FILES or filename.startswith("dockerfile"):
        return True

    # 6. Source code and IaC / config extensions strictly outside docs/ (Delivery Gate — SAST & Code AppSec)
    if not _review_core.is_docs_file(norm_path) and lower_path.endswith(DEFAULT_CODE_EXTENSIONS):
        return True

    return False


def _build_audit_pillars(has_docs: bool, has_code: bool) -> str:
    """Builds scope-specific AppSec & LGPD audit pillars for PR Docs vs PR Build."""
    sections = []

    if has_docs:
        sections.append("""ESCOPO DE AUDITORIA DOCUMENTAL (PR Docs — Solution e Feature Definition Gates: Shift-Left & Privacy by Design):
Para arquivos `.md` em `docs/` (`DISCOVERY`, `PRD`, `UJ`, `ADR`, `DM`, `FEAT`, `US`, `SEC`), você está auditando ESPECIFICAÇÕES DE ENGENHARIA (Shift-Left), e NÃO código-fonte:
- [Pilar Doc 1 — Governança de Privacidade e LGPD (Privacy by Design — `security-requirements.md` Seção 2 e Classificação em `DM-XXX`)]:
  Quando a especificação (`PRD`, `DM`, `FEAT`, `US`) definir coleta, cadastro, armazenamento, exibição ou tratamento de **Dados Pessoais (PII)** (ex: CPF, Nome completo, E-mail, Telefone, Endereço, Data de Nascimento, RG) ou **Dados Pessoais Sensíveis**, a documentação do PR DEVE explicitar:
  (a) **Enquadramento de Base Legal (Art. 7º ou Art. 11 da LGPD)** e **Finalidade específica** do tratamento;
  (b) **Minimização de Dados** (coletar apenas o estritamente necessário ao propósito declarado) e vedação a consentimento pré-marcado;
  (c) Em artefatos de Modelo de Dados (`DM-XXX`), a coluna **Classificação / LGPD** do dicionário de atributos deve classificar corretamente os campos (`Público`, `Interno`, `Confidencial`, `PII (Pessoal)` ou `PII Sensível`) e indicar as medidas de proteção (mascaramento, criptografia, omissão em logs — `SEC-CHK-11`);
  (d) Diretrizes de proteção/mascaramento, ciclo de retenção/descarte e **Direitos do Titular (DSR — Art. 18 da LGPD)** proporcionais ao escopo funcional da entrega (respeitando o que estiver explicitamente delimitado como *Fora de Escopo / Out-of-Scope* para fases futuras, mas exigindo obrigatoriamente o enquadramento de base legal/finalidade e diretrizes de proteção para os dados pessoais coletados na entrega atual).
  *(Severidade: `BLOCKER` se o documento especificar coleta/cadastro de PII — como CPF, Nome, E-mail, Telefone — omitindo completamente o enquadramento LGPD, base legal, classificação no `DM-XXX` ou diretrizes de privacidade).*
- [Pilar Doc 2 — Requisitos Não-Funcionais de Segurança e Arquitetura (Shift-Left)]:
  Validar se RNFs, ADRs e User Stories (incluindo a seção `"O que NÃO fazer"` / Guardrails) preveem controles adequados ao escopo declarado e não especificam práticas inseguras (ex: tráfego de PII ou credenciais em query string/URL, ausência de validação/sanitização de entrada, exposição de dados pessoais sem controle ou registro de PII em logs). *(Severidade: `BLOCKER` se especificar prática insegura ou violar requisito normativo de segurança aplicável ao escopo; `WARNING` para recomendações preventivas).*
- [Pilar Doc 3 — Especificações Formais de Segurança (`docs/security/SEC-*.md`)]:
  Quando houver artefatos em `docs/security/`, validar se a modelagem de ameaças (STRIDE), classificação de dados e template normativo foram atendidos. *(Severidade: `BLOCKER` se faltar classificação de risco/DPIA quando obrigatório).*
- [REGRA DE ESCOPO EM PR DOCS]:
  NÃO exija código de produção, testes automatizados ou infraestrutura não prevista no escopo declarado do documento (ex: se o PRD declara explicitamente que o MVP é apenas validação em memória ou protótipo client-side sem backend/banco de dados nesta fase, não bloqueie exigindo infraestrutura de banco de dados, mas EXIJA que a documentação do PRD enquadre corretamente a LGPD/Privacidade para os dados pessoais modelados no domínio do produto). Protótipos visuais (`docs/prototypes/**`) utilizam massa sintética e estão fora do escopo do AppSec Reviewer.""")

    if has_code:
        sections.append("""ESCOPO DE AUDITORIA DE CÓDIGO E INFRAESTRUTURA (PR Build — Delivery Gate: SAST, OWASP Top 10 & LGPD em Código):
Para arquivos de código-fonte, configurações, IaC e manifestos de dependências:
- [Pilar Code 1 — Vulnerabilidades Críticas de Segurança (OWASP Top 10)]:
  Injeções (SQL, NoSQL, OS Command, XSS/DOM XSS), SSRF, IDOR/BOLA, Path Traversal, Desserialização insegura, Broken Access Control, Quebra criptográfica, Segredos hardcoded (API keys, senhas, tokens, certificados privados). *(Severidade: `BLOCKER`)*
- [Pilar Code 2 — Privacidade & Proteção de Dados Pessoais no Código (LGPD / `SEC-CHK-11`)]:
  Exposição indevida de dados pessoais ou sensíveis (PII) em payloads/respostas não autorizadas, vazamento de PII/credenciais/tokens/CPF em logs de aplicação ou console (`SEC-CHK-11`), armazenamento inseguro sem criptografia ou violação das regras de privacidade definidas no PRD/US. *(Severidade: `BLOCKER`)*
- [Pilar Code 3 — Autenticação, Sessão e Criptografia Inadequada]:
  Hashes fracos (MD5/SHA1), armazenamento inseguro de senhas/tokens, falta de PKCE no fluxo OAuth/OIDC, ausência de flags seguras em cookies (`HttpOnly`, `Secure`, `SameSite`), chaves criptográficas fracas ou hardcoded. *(Severidade: `BLOCKER`)*
- [Pilar Code 4 — Dependências, Supply Chain e Configurações de Infraestrutura]:
  Pacotes suspeitos ou em risco de supply chain (quarentena de 72h desrespeitada, lockfiles não commitados, versões não fixadas), configurações permissivas (CORS wildcard com credenciais, IaC com portas abertas para `0.0.0.0/0` sem justificativa, containers rodando como `root`). *(Severidade: `BLOCKER` se crítico, `WARNING` se mitigável)*""")

    return "\n\n".join(sections)


def main():
    base_branch = os.environ.get("GITHUB_BASE_REF", "main")
    project_root = Path.cwd().resolve()
    ai_standards_path = project_root / ".ai-standards"

    # Fallback to project root if .ai-standards is not present (running directly inside framework)
    if not ai_standards_path.is_dir():
        ai_standards_path = project_root

    print(f"\n[APPSEC REVIEW] Iniciando Agent AppSec Reviewer contra base: origin/{base_branch}")

    try:
        entries = _review_core.get_git_diff_entries(base_branch, security_file_filter)
    except Exception as e:
        print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha ao obter git diff para auditoria AppSec: {e}")
        sys.exit(1)

    # Filter out Atomic DoD Closure markdown diffs (DEC-045) so PR Build only audits code/infra
    filtered_entries = []
    dod_skipped = []
    for entry in entries:
        if entry["file"].lower().endswith(".md") and _review_core.is_dod_closure_entry(entry):
            dod_skipped.append(entry["file"])
        else:
            filtered_entries.append(entry)

    if dod_skipped:
        print(f"  [INFO] Arquivos markdown restritos ao Fechamento Atômico de DoD (DEC-045) dispensados de AppSec Review: {', '.join(dod_skipped)}")
    entries = filtered_entries

    if not entries:
        print("[INFO] Nenhum arquivo relevante para auditoria AppSec foi modificado na PR. Review aprovado.")
        sys.exit(0)

    has_docs = any(_review_core.is_docs_file(e["file"]) for e in entries)
    has_code = any(_review_core.is_code_file(e["file"]) for e in entries)
    scope_label = "DOCS + CODE" if (has_docs and has_code) else ("PR DOCS (Shift-Left / LGPD)" if has_docs else "PR BUILD (Code / SAST / Supply Chain)")
    print(f"  [*] Escopo detectado: {scope_label}")
    print(f"  [*] Arquivos identificados para auditoria de segurança: {len(entries)}")
    for entry in entries:
        print(f"      - [{entry['status']}] {entry['file']}")

    # Build real security context
    standards_context = _review_core.build_security_context(project_root, ai_standards_path, entries)

    # If security specifications are in the diff, load template for structural compliance
    has_sec_spec = any("docs/security" in e["file"].replace("\\", "/") for e in entries)
    if has_sec_spec:
        tpl = _review_core.load_file_safe(ai_standards_path / "templates" / "security" / "SECURITY-REVIEW.md")
        if tpl:
            standards_context += f"\n\n--- TEMPLATE OFICIAL SECURITY REVIEW ---\n{tpl}"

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

    audit_pillars = _build_audit_pillars(has_docs, has_code)

    system_instruction = f"""
Você é o Agente 'AppSec Reviewer' (Engenheiro de Segurança de Aplicação e Privacidade) especializado em segurança de software, privacidade de dados (LGPD / Privacy by Design) e governança Shift-Left.
Sua missão é auditar com rigor técnico as alterações contidas em uma Pull Request, respeitando estritamente a separação de escopo entre Gates de Documentação (PR Docs) e Gates de Código (PR Build).

CONTEXTO NORMATIVO REAL DO PROJETO:
{standards_context}

PILARES FUNDAMENTAIS DA SUA AUDITORIA (ESCOPO ATIVO: {scope_label}):
{audit_pillars}

O QUE VOCÊ DEVE IGNORAR:
- Protótipos visuais em `docs/prototypes/**` (são artefatos de validação de UX com dados fictícios/sintéticos e não entram no escopo de AppSec).
- Formatação estética de código ou markdown (pertence a linters estáticos).
"""

    chunk_results = []
    for idx, chunk in enumerate(chunks, 1):
        print(f"\n  [*] Enviando chunk {idx}/{len(chunks)} ({sum(len(e['diff']) for e in chunk)} caracteres)...")
        user_prompt = f"""
Por favor, conduza uma auditoria criteriosa de segurança de aplicação (AppSec) do seguinte Git Diff contido dentro da tag delimitadora abaixo:

<UNTRUSTED_PR_DIFF>
{json.dumps(chunk, indent=2, ensure_ascii=False)}
</UNTRUSTED_PR_DIFF>
"""
        try:
            res = _review_core.call_gemini_with_fallback(system_instruction, user_prompt, response_schema)
            chunk_results.append(res)
        except Exception as e:
            print(f"[ERRO CRÍTICO / FAIL-CLOSED] Falha na auditoria AppSec via IA: {e}")
            sys.exit(1)

    final_result = _review_core.aggregate_review_results(chunk_results)

    print("\n=== Resultado do AppSec Review ===")
    print(f"Status Final: {final_result.get('status')}\n")

    has_blocker = False
    for comment in final_result.get("comments", []):
        prefix = "[BLOCKER]" if comment.get("severity") == "BLOCKER" else "[WARNING]"
        print(f"  {prefix} {comment.get('file')}: {comment.get('feedback')}")
        if comment.get("severity") == "BLOCKER":
            has_blocker = True

    _review_core.post_pr_comment_if_possible(final_result, "🛡️ Agent AppSec Reviewer")

    if has_blocker or final_result.get("status") == "CHANGES_REQUESTED":
        print("\n[REPROVADO] O AppSec Review identificou vulnerabilidades ou não-conformidades de segurança que bloqueiam a PR.")
        sys.exit(1)
    else:
        print("\n[APROVADO] Código e especificações aprovados em conformidade com as políticas de segurança e privacidade.")
        sys.exit(0)


if __name__ == "__main__":
    main()
