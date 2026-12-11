#!/usr/bin/env python3
"""
create_pr.py — Agnostic, Deterministic Pull Request Dispatch Tool for Software Delivery Standards.

Implements DEC-050 and DEC-051:
- Automatically binds the Agent Organizational Service Identity (GH_TOKEN_BOT -> GH_TOKEN)
  so that PRs are created under bot authorship (Author = Bot), enabling a single human
  pilot to review, approve (1/1), and merge.
- Runs pre-flight deterministic validations (lint_artifacts.py) when available to prevent
  broken PRs from triggering redundant CI failures.
- Cross-platform: identical execution on Windows, macOS, Linux, and containerized environments.
- Fallback-aware: warns clearly and proceeds with personal user credentials if GH_TOKEN_BOT
  is not configured, adhering to the Second-Human Approval Fallback policy.

Usage:
  python create_pr.py --title "feat: title" --body "description" [additional gh pr create flags]
  python create_pr.py -t "feat: title" -b "description"
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def run_cmd(cmd: list[str], cwd: Path = None, env: dict = None) -> tuple[str, int]:
    """Executes a command and returns (output, returncode)."""
    try:
        res = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            encoding="utf-8",
            errors="replace"
        )
        output = (res.stdout + "\n" + res.stderr).strip()
        return output, res.returncode
    except Exception as e:
        return str(e), 1


def find_project_root() -> Path:
    """Finds the root directory of the current git repository."""
    out, rc = run_cmd(["git", "rev-parse", "--show-toplevel"])
    if rc == 0 and out.strip():
        return Path(out.strip()).resolve()
    return Path.cwd().resolve()


def run_preflight_lint(root_dir: Path) -> bool:
    """Runs deterministic linter on artifacts if present before opening PR."""
    linter_paths = [
        root_dir / ".ai-standards" / "scripts" / "lint_artifacts.py",
        root_dir / "scripts" / "lint_artifacts.py",
    ]
    linter_script = next((p for p in linter_paths if p.is_file()), None)
    if not linter_script:
        return True

    print("  [*] Executando pre-flight lint determinístico de artefatos...")
    out, rc = run_cmd([sys.executable, str(linter_script), "--root", str(root_dir)], cwd=root_dir)
    if rc != 0:
        print(f"\n[ERRO DE GOVERNANÇA] O linter determinístico de artefatos reprovou as mudanças locais:")
        print(out)
        print("\nCorrija as inconsistências acima antes de submeter o Pull Request.")
        return False
    return True


def ensure_current_branch(root_dir: Path) -> str:
    """Ensures that the current branch is not main/master."""
    branch, rc = run_cmd(["git", "branch", "--show-current"], cwd=root_dir)
    branch = branch.strip()
    if rc != 0 or not branch:
        raise RuntimeError("Não foi possível identificar a branch atual do repositório.")
    if branch in ("main", "master"):
        raise RuntimeError(
            f"Tentativa de abrir PR a partir da branch principal '{branch}'. "
            "Crie e comite em uma branch de trabalho dedicada (ex: docs/..., feat/..., chore/...)."
        )
    return branch


def read_windows_user_env(name: str) -> str:
    """Reads a persistent User environment variable from the Windows registry (empty if unavailable)."""
    if sys.platform != "win32":
        return ""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
            val, _ = winreg.QueryValueEx(key, name)
            return str(val).strip() if val else ""
    except Exception:
        return ""


def prepare_environment() -> tuple[dict, str]:
    """
    Prepares subprocess environment with service identity token injection (DEC-050).
    Returns (env_dict, identity_mode_description).
    """
    child_env = os.environ.copy()
    bot_token = os.environ.get("GH_TOKEN_BOT") or os.environ.get("AGENT_SERVICE_TOKEN")

    # On Windows, check User Environment Registry if not present in current process
    if not bot_token:
        bot_token = read_windows_user_env("GH_TOKEN_BOT")

    if bot_token and bot_token.strip():
        child_env["GH_TOKEN"] = bot_token.strip()
        child_env["GITHUB_TOKEN"] = bot_token.strip()
        mode = "BOT_SERVICE_IDENTITY (GH_TOKEN_BOT)"
    else:
        mode = "USER_CREDENTIAL_FALLBACK"

    return child_env, mode


def main():
    if not shutil.which("gh"):
        print("[ERRO] GitHub CLI ('gh') não foi encontrado no PATH do sistema.", file=sys.stderr)
        print("Instale a CLI oficial do GitHub (https://cli.github.com) ou configure-a no ambiente.", file=sys.stderr)
        sys.exit(1)

    root_dir = find_project_root()

    # Pre-flight checks
    try:
        branch = ensure_current_branch(root_dir)
    except RuntimeError as e:
        print(f"[ERRO] {e}", file=sys.stderr)
        sys.exit(1)

    # Check if --skip-lint is requested
    args = sys.argv[1:]
    skip_lint = "--skip-lint" in args
    filtered_args = [a for a in args if a != "--skip-lint"]

    if not skip_lint:
        if not run_preflight_lint(root_dir):
            sys.exit(1)

    # Prepare auth environment
    child_env, auth_mode = prepare_environment()

    if auth_mode.startswith("BOT_SERVICE_IDENTITY"):
        print(f"  [+] Identidade de Serviço detectada ({auth_mode}).")
        print(f"  [+] PR será aberto sob autoria do Bot (habilitando aprovação única 1/1 pelo piloto humano).")
    else:
        print("  [!] [AVISO] Variável GH_TOKEN_BOT não detectada no ambiente.", file=sys.stderr)
        print("  [!] O PR será aberto sob as credenciais pessoais do usuário logado na CLI ('gh').", file=sys.stderr)
        print("  [!] Regra DEC-050: PRs abertos pelo próprio usuário exigirão aprovação formal de um segundo humano (sem bypass).", file=sys.stderr)

    # Auto-add --head branch if not explicitly specified
    if not any(a in filtered_args for a in ("--head", "-H")):
        filtered_args = ["--head", branch] + filtered_args

    # Execute gh pr create with forwarded arguments
    cmd = ["gh", "pr", "create"] + filtered_args
    print(f"  [*] Executando: gh pr create {' '.join(filtered_args)}")

    res = subprocess.run(
        cmd,
        cwd=root_dir,
        env=child_env,
        text=True
    )
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()
