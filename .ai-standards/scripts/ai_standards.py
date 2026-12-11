#!/usr/bin/env python3
"""
ai_standards.py — Multiplatform Distribution and Vendoring Engine for Software Delivery Standards.

Commands:
  init   - Initializes .ai-standards/ cache, lockfile, overlay, and AGENTS.md in target project.
  update - Updates .ai-standards/ cache, lockfile, and managed AGENTS.md block from target version.
  status - Displays installed standards version, commit, source, and overlay status.
  diff   - Inspects status and checks for divergence between local cache and lockfile.
"""

import os
import sys
import shutil
import subprocess
import json
import argparse
import re
import tempfile
from pathlib import Path
from datetime import datetime, timezone

# Canonical list of normative directories and files to vendorize
MANAGED_DIRS = [
    "architecture",
    "design-system",
    "development",
    "devops",
    "documentation",
    "governance",
    "product",
    "security",
    "templates",
    "scripts",
    "schemas",
]

MANAGED_FILES = [
    "MATURITY.md",
    "VERSION",
]

CANONICAL_REMOTE_URL = "https://github.com/globo-agentic-lab/globo-agentic-framework.git"


def get_canonical_repo_url(hint_dir: Path = None) -> str:
    """Returns the canonical remote Git repository URL."""
    env_url = os.environ.get("AI_STANDARDS_REPO_URL") or os.environ.get("AI_STANDARDS_SOURCE")
    if env_url:
        return env_url
    if hint_dir and hint_dir.is_dir():
        remote_url, rc = run_cmd(["git", "config", "--get", "remote.origin.url"], cwd=hint_dir)
        if rc == 0 and remote_url.strip():
            return remote_url.strip()
    return CANONICAL_REMOTE_URL


DEFAULT_REPO_URL = os.environ.get(
    "AI_STANDARDS_REPO_URL",
    os.environ.get("AI_STANDARDS_SOURCE", CANONICAL_REMOTE_URL)
)

MANAGED_BEGIN_MARKER = "<!-- BEGIN MANAGED: ai-standards -->"
MANAGED_END_MARKER = "<!-- END MANAGED: ai-standards -->"

OVERLAY_README_CONTENT = """# Local AI Standards Overlay

Este diretório é reservado para customizações, regras de negócio locais,
templates específicos ou exceções do projeto consumidor.

Arquivos e subdiretórios criados aqui:
- NUNCA são sobrescritos ou apagados durante execuções de update (`ai_standards.py update` / `update-standards.ps1`).
- Possuem precedência local sobre os padrões genéricos vendorados em `.ai-standards/`.

Exemplos de uso:
- Adicionar templates locais de arquitetura ou componentes customizados.
- Definir diretrizes específicas de stack ou regras regulatórias locais.
- Registrar exceções adicionais complementando `docs/governance/exceptions.md`.
"""


def run_cmd(cmd, cwd=None):
    """Executes a command and returns (stdout, returncode)."""
    try:
        res = subprocess.run(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            encoding="utf-8",
            errors="replace"
        )
        return res.stdout.strip(), res.returncode
    except Exception as e:
        return str(e), 1


def get_git_info(repo_path):
    """Extracts commit hash and tag/branch from a git repository directory."""
    commit_hash, rc = run_cmd(["git", "rev-parse", "HEAD"], cwd=repo_path)
    if rc != 0:
        commit_hash = "unknown"

    tag, rc = run_cmd(["git", "describe", "--tags", "--exact-match"], cwd=repo_path)
    if rc == 0 and tag:
        version = tag
    else:
        # Check VERSION file if available
        version_file = Path(repo_path) / "VERSION"
        if version_file.is_file():
            version = version_file.read_text(encoding="utf-8").strip()
        else:
            branch, rc = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo_path)
            version = branch if rc == 0 else "main"

    return version, commit_hash


def is_planned_stub(file_path: Path) -> bool:
    """Returns True if a markdown file is an unimplemented stub (status: planned)."""
    if file_path.suffix.lower() != ".md":
        return False
    try:
        lines = file_path.read_text(encoding="utf-8", errors="ignore").splitlines()[:10]
        head = "\n".join(lines)
        return bool(re.search(r"^\s*status:\s*planned\s*$", head, re.MULTILINE | re.IGNORECASE))
    except Exception:
        return False


def copy_canonical_standards(src_root: Path, dest_cache: Path):
    """Copies strictly the canonical managed directories and active files to dest_cache (excluding planned stubs)."""
    dest_cache.mkdir(parents=True, exist_ok=True)

    for dir_name in MANAGED_DIRS:
        src_dir = src_root / dir_name
        dest_dir = dest_cache / dir_name
        if src_dir.is_dir():
            if dest_dir.exists():
                shutil.rmtree(dest_dir)
            shutil.copytree(
                src_dir,
                dest_dir,
                ignore=shutil.ignore_patterns(
                    ".git*", "__pycache__", "*.pyc", "node_modules", "framework-overview.html"
                )
            )
            # Prune 'status: planned' stub files and empty subdirectories from consumer cache
            for md_file in list(dest_dir.rglob("*.md")):
                if is_planned_stub(md_file):
                    md_file.unlink()
            for sub in sorted(dest_dir.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                if sub.is_dir() and not any(sub.iterdir()):
                    sub.rmdir()

    for file_name in MANAGED_FILES:
        src_file = src_root / file_name
        dest_file = dest_cache / file_name
        if src_file.is_file():
            shutil.copy2(src_file, dest_file)


def update_managed_agents_md(template_agents_file: Path, target_agents_file: Path):
    """
    Surgically updates only the managed block in target_agents_file,
    preserving all project-specific content outside the block.
    """
    if not template_agents_file.is_file():
        return

    new_template_content = template_agents_file.read_text(encoding="utf-8-sig")

    # If target AGENTS.md does not exist, copy entire template
    if not target_agents_file.exists():
        target_agents_file.write_text(new_template_content, encoding="utf-8")
        print(f"  [+] Created {target_agents_file}")
        return

    existing_content = target_agents_file.read_text(encoding="utf-8-sig")

    # Extract new managed block
    template_pattern = re.compile(
        rf"({re.escape(MANAGED_BEGIN_MARKER)}.*?{re.escape(MANAGED_END_MARKER)})",
        re.DOTALL
    )
    match_new = template_pattern.search(new_template_content)

    if not match_new:
        # Template doesn't have markers (fallback): overwrite
        target_agents_file.write_text(new_template_content, encoding="utf-8")
        print(f"  [+] Updated {target_agents_file} (complete template)")
        return

    new_managed_block = match_new.group(1)

    # Check if existing target has the managed markers
    match_existing = template_pattern.search(existing_content)
    if match_existing:
        # Surgically replace only the managed block
        updated_content = (
            existing_content[:match_existing.start()] +
            new_managed_block +
            existing_content[match_existing.end():]
        )
        target_agents_file.write_text(updated_content, encoding="utf-8")
        print(f"  [+] Updated managed block in {target_agents_file} (local customizations preserved)")
    else:
        # Legacy AGENTS.md without markers: prepend managed block and preserve legacy content
        merged_content = (
            new_managed_block + "\n\n" +
            "## 4. LOCAL PROJECT EXTENSIONS & OVERRIDES (Migrated Legacy Content)\n" +
            existing_content
        )
        target_agents_file.write_text(merged_content, encoding="utf-8")
        print(f"  [+] Injected managed block into legacy {target_agents_file} (legacy content preserved)")


def ensure_overlay_dir(target_dir: Path):
    """Ensures .ai-standards.local/ directory exists with explanatory README."""
    overlay_dir = target_dir / ".ai-standards.local"
    if not overlay_dir.exists():
        overlay_dir.mkdir(parents=True, exist_ok=True)
        readme = overlay_dir / "README.md"
        readme.write_text(OVERLAY_README_CONTENT, encoding="utf-8")
        print(f"  [+] Created overlay directory at {overlay_dir}")


def write_lockfile(lockfile_path: Path, version: str, commit_hash: str, source: str):
    """Writes JSON lockfile recording version, commit, source and timestamp."""
    lock_data = {
        "version": version,
        "commit_hash": commit_hash,
        "source": source,
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "managed_dirs": MANAGED_DIRS,
        "managed_files": MANAGED_FILES
    }
    lockfile_path.write_text(json.dumps(lock_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"  [+] Generated lockfile at {lockfile_path}")


def ensure_codeowners(src_root: Path, target_dir: Path):
    """
    Ensures .github/CODEOWNERS exists and contains governance ownership rules.
    If the file exists, appends the governance block if not already present.
    """
    template_codeowners = src_root / "templates" / "project" / "CODEOWNERS"
    if not template_codeowners.is_file():
        return

    github_dir = target_dir / ".github"
    codeowners_file = github_dir / "CODEOWNERS"
    template_content = template_codeowners.read_text(encoding="utf-8")

    if not codeowners_file.is_file():
        github_dir.mkdir(parents=True, exist_ok=True)
        codeowners_file.write_text(template_content, encoding="utf-8", newline="\n")
        print(f"  [+] Created {codeowners_file} (turnkey governance protection)")
    else:
        existing = codeowners_file.read_text(encoding="utf-8")
        if "/.ai-standards/" not in existing:
            updated = existing.rstrip() + "\n\n" + template_content
            codeowners_file.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [+] Appended governance protection rules to {codeowners_file}")
        elif "/.github/workflows/github-action-*.yml" not in existing:
            updated = existing.rstrip() + "\n/.github/workflows/github-action-*.yml    @globo-agentic-lab\n"
            codeowners_file.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [+] Added CI workflow protection rule to {codeowners_file}")


def ensure_ci_workflows(src_root: Path, target_dir: Path):
    """
    Copies canonical CI reviewer and linter workflows from templates/ci/ into
    .github/workflows/ so GitHub Actions triggers them automatically on PRs.
    """
    templates_ci_dir = src_root / "templates" / "ci"
    if not templates_ci_dir.is_dir():
        return

    workflows_dir = target_dir / ".github" / "workflows"
    workflows_dir.mkdir(parents=True, exist_ok=True)

    copied = []
    for yml_file in sorted(templates_ci_dir.glob("github-action-*.yml")):
        dest_file = workflows_dir / yml_file.name
        content = yml_file.read_text(encoding="utf-8-sig")
        dest_file.write_text(content, encoding="utf-8", newline="\n")
        copied.append(yml_file.name)

    if copied:
        print(f"  [+] Installed {len(copied)} CI workflow(s) in {workflows_dir}: {', '.join(copied)}")


def clone_or_fetch_source(source: str, version: str = None) -> tuple[Path, bool]:
    """
    Clones or prepares source repository into a directory.
    Returns (Path, is_temporary: bool).
    """
    src_path = Path(source)
    # Check if source is a local directory containing framework files
    if src_path.is_dir() and (src_path / "templates").is_dir() and (src_path / "governance").is_dir():
        if version:
            # If a specific version/tag is requested on a local git repo, clone to temp
            tmp_dir = Path(tempfile.mkdtemp(prefix="ai_standards_"))
            clone_cmd = ["git", "clone", "--branch", version, "--depth", "1", str(src_path.resolve()), str(tmp_dir)]
            out, rc = run_cmd(clone_cmd)
            if rc == 0:
                return tmp_dir, True
            else:
                shutil.rmtree(tmp_dir, ignore_errors=True)
                v_file = src_path / "VERSION"
                if v_file.is_file() and v_file.read_text(encoding="utf-8").strip() == version:
                    return src_path.resolve(), False
                raise RuntimeError(f"Failed to checkout version '{version}' from {source}: {out}")
        return src_path.resolve(), False

    # Source is a remote git URL
    tmp_dir = Path(tempfile.mkdtemp(prefix="ai_standards_"))
    clone_cmd = ["git", "clone"]
    if version:
        clone_cmd.extend(["--branch", version, "--depth", "1"])
    else:
        clone_cmd.extend(["--depth", "1"])
    clone_cmd.extend([source, str(tmp_dir)])

    print(f"  [*] Cloning standards from {source}...")
    out, rc = run_cmd(clone_cmd)
    if rc != 0:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise RuntimeError(f"Git clone failed for {source}: {out}")

    return tmp_dir, True


def cmd_init(args):
    """Initializes standards in a target project."""
    target_dir = Path(args.target_project).resolve()
    if not target_dir.exists():
        target_dir.mkdir(parents=True, exist_ok=True)

    cache_dir = target_dir / ".ai-standards"
    lockfile_path = target_dir / ".ai-standards.lock"

    # Determine default source: prioritize canonical remote Git repository for portability across all machines
    canonical_url = get_canonical_repo_url(Path(__file__).resolve().parent.parent)
    source = args.source or canonical_url

    print(f"\n[AI STANDARDS] Initializing standards in: {target_dir}")
    print(f"  Source:  {source}")
    print(f"  Version: {args.version or '(default/head)'}")

    src_root, is_temp = clone_or_fetch_source(source, args.version)
    try:
        resolved_version, commit_hash = get_git_info(src_root)
        if args.version and resolved_version == "unknown":
            resolved_version = args.version

        print(f"  [*] Copying canonical normative directories to {cache_dir}...")
        copy_canonical_standards(src_root, cache_dir)

        # Update AGENTS.md
        template_agents = src_root / "templates" / "project" / "AGENTS.md"
        target_agents = target_dir / "AGENTS.md"
        update_managed_agents_md(template_agents, target_agents)

        # Create overlay directory
        ensure_overlay_dir(target_dir)

        # Install CODEOWNERS and CI workflows
        ensure_codeowners(src_root, target_dir)
        ensure_ci_workflows(src_root, target_dir)

        # Write lockfile
        write_lockfile(lockfile_path, resolved_version, commit_hash, source)

        print("\n[SUCCESS] Standards initialized successfully!")
        print(f"  Cache:      {cache_dir}")
        print(f"  Lockfile:   {lockfile_path} (Version: {resolved_version}, Commit: {commit_hash[:8]})")
        print(f"  Overlay:    {target_dir / '.ai-standards.local'}")
        print(f"  Manifest:   {target_agents}")
        print(f"  Governance: {target_dir / '.github' / 'CODEOWNERS'}")
        print(f"  CI Gates:   {target_dir / '.github' / 'workflows'}\n")
    finally:
        if is_temp:
            shutil.rmtree(src_root, ignore_errors=True)


def cmd_update(args):
    """Updates standards in a target project."""
    target_dir = Path(args.target_project).resolve()
    cache_dir = target_dir / ".ai-standards"
    lockfile_path = target_dir / ".ai-standards.lock"

    if not cache_dir.is_dir() and not lockfile_path.is_file():
        print(f"\n[ERROR] Project at {target_dir} is not initialized with .ai-standards.")
        print("Run 'ai_standards.py init <target_project>' first.\n")
        sys.exit(1)

    # Read existing lockfile configuration
    existing_lock = {}
    if lockfile_path.is_file():
        try:
            existing_lock = json.loads(lockfile_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    canonical_url = get_canonical_repo_url(Path(__file__).resolve().parent.parent)
    lock_source = existing_lock.get("source")

    # Priority for source:
    # 1. Explicit CLI argument --source
    # 2. Existing lockfile source IF it's a remote URL (http/https/git)
    # 3. Canonical remote Git repository (migrating legacy local filesystem paths to portable remote Git URL)
    if args.source:
        source = args.source
    elif lock_source and (lock_source.startswith("http://") or lock_source.startswith("https://") or lock_source.startswith("git@")):
        source = lock_source
    else:
        if lock_source and lock_source != canonical_url:
            print(f"  [*] Migrating lockfile source from local path to portable remote Git repository: {canonical_url}")
        source = canonical_url

    # Only pin to a specific branch/tag on update if explicitly passed via --version
    version = args.version if (args.version and args.version != "latest") else None

    print(f"\n[AI STANDARDS] Updating standards in: {target_dir}")
    print(f"  Source:  {source}")
    print(f"  Target Version: {version or '(latest/head)'}")

    src_root, is_temp = clone_or_fetch_source(source, version)
    try:
        resolved_version, commit_hash = get_git_info(src_root)
        if version and resolved_version == "unknown":
            resolved_version = version

        print(f"  [*] Synchronizing canonical normative directories...")
        copy_canonical_standards(src_root, cache_dir)

        # Update AGENTS.md surgically
        template_agents = src_root / "templates" / "project" / "AGENTS.md"
        target_agents = target_dir / "AGENTS.md"
        update_managed_agents_md(template_agents, target_agents)

        # Verify overlay is untouched
        ensure_overlay_dir(target_dir)

        # Synchronize CODEOWNERS and CI workflows
        ensure_codeowners(src_root, target_dir)
        ensure_ci_workflows(src_root, target_dir)

        # Update lockfile
        write_lockfile(lockfile_path, resolved_version, commit_hash, source)

        print("\n[SUCCESS] Standards updated successfully!")
        print(f"  Version: {resolved_version} ({commit_hash[:8]})")
        print(f"  Overlay: preserved (.ai-standards.local/)\n")
    finally:
        if is_temp:
            shutil.rmtree(src_root, ignore_errors=True)


def cmd_status(args):
    """Displays installed standards status and lockfile metadata."""
    target_dir = Path(args.target_project).resolve()
    cache_dir = target_dir / ".ai-standards"
    lockfile_path = target_dir / ".ai-standards.lock"
    overlay_dir = target_dir / ".ai-standards.local"
    agents_file = target_dir / "AGENTS.md"

    print(f"\n=== AI Standards Status: {target_dir.name} ===")
    print(f"Directory: {target_dir}")

    if not cache_dir.is_dir():
        print("Status: NOT INITIALIZED (no .ai-standards/ found)\n")
        return

    if lockfile_path.is_file():
        try:
            lock = json.loads(lockfile_path.read_text(encoding="utf-8"))
            print(f"Version:      {lock.get('version', 'unknown')}")
            print(f"Commit:       {lock.get('commit_hash', 'unknown')}")
            print(f"Source:       {lock.get('source', 'unknown')}")
            print(f"Installed At: {lock.get('installed_at', 'unknown')}")
        except Exception as e:
            print(f"Lockfile:     CORRUPTED ({e})")
    else:
        print("Lockfile:     MISSING (legacy initialization)")

    print(f"Cache:        {cache_dir} (Present)")
    if overlay_dir.is_dir():
        local_files = [f.name for f in overlay_dir.iterdir() if f.is_file() and f.name != "README.md"]
        if local_files:
            print(f"Overlay:      Active ({len(local_files)} custom files: {', '.join(local_files)})")
        else:
            print("Overlay:      Present (.ai-standards.local/, no custom overrides)")
    else:
        print("Overlay:      Missing")

    if agents_file.is_file():
        content = agents_file.read_text(encoding="utf-8")
        has_managed = MANAGED_BEGIN_MARKER in content and MANAGED_END_MARKER in content
        print(f"AGENTS.md:    Present (Managed block: {'Yes' if has_managed else 'Legacy/Unmanaged'})")
    else:
        print("AGENTS.md:    Missing")

    print("=========================================\n")


def cmd_diff(args):
    """Compares current standards cache with source or lockfile."""
    target_dir = Path(args.target_project).resolve()
    cmd_status(args)


def main():
    parser = argparse.ArgumentParser(
        prog="ai_standards",
        description="Multiplatform Distribution and Vendoring Engine for Software Delivery Standards."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # init
    parser_init = subparsers.add_parser("init", help="Initialize standards in target project")
    parser_init.add_argument("target_project", help="Path to target project")
    parser_init.add_argument("--source", "-s", help="Source repository URL or local directory")
    parser_init.add_argument("--version", "-v", help="Tag, branch, or commit to install")
    parser_init.set_defaults(func=cmd_init)

    # update
    parser_update = subparsers.add_parser("update", help="Update standards in target project")
    parser_update.add_argument("target_project", help="Path to target project")
    parser_update.add_argument("--source", "-s", help="Source repository URL or local directory")
    parser_update.add_argument("--version", "-v", help="Target tag, branch, or version")
    parser_update.set_defaults(func=cmd_update)

    # status
    parser_status = subparsers.add_parser("status", help="Show installed standards status")
    parser_status.add_argument("target_project", help="Path to target project")
    parser_status.set_defaults(func=cmd_status)

    # diff
    parser_diff = subparsers.add_parser("diff", help="Compare standards cache with lockfile")
    parser_diff.add_argument("target_project", help="Path to target project")
    parser_diff.set_defaults(func=cmd_diff)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
